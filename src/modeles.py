# -*- coding: utf-8 -*-
"""Les appels aux modèles — l'analyste chez Anthropic, l'analysant chez Infomaniak — et
leur double simulé, pour l'essai à blanc.

Chaque appel rend : le texte, la rumination, l'identifiant EXACT du modèle qui a
répondu, la raison de l'arrêt et l'usage en jetons. La rumination n'est pas de même
nature selon le fournisseur : Anthropic n'en donne qu'un résumé ; Infomaniak (Mistral)
rend la pensée brute. Délais d'attente longs, reprises espacées : une panne passagère
ne fait rien perdre."""
from __future__ import annotations
import dataclasses
import json
import os
import random
import re
import time


@dataclasses.dataclass
class Reponse:
    texte: str
    rumination: str
    modele: str
    stop: str | None
    usage: dict
    duree_s: float
    flux: dict | None = None    # la captation : quand chaque fragment de texte est arrivé


class ModeleIntrouvable(Exception):
    """Le modèle demandé n'existe plus pour l'API (retiré)."""


class ErreurAppel(Exception):
    """Un appel a échoué malgré les reprises ; l'état est sauvegardé, on reprendra."""


class ClientAnthropic:
    def __init__(self, conf: dict, http_client=None, api_key=None):
        import anthropic
        self.a = anthropic
        t = conf["technique"]
        self.reprises = list(t["reprises_s"])
        kw = {"http_client": http_client} if http_client else {}
        if api_key:
            kw["api_key"] = api_key
        self.c = anthropic.Anthropic(timeout=float(t["delai_appel_s"]), max_retries=0, **kw)

    def appeler(self, *, role, modele, effort, max_tokens, system, messages, cache_auto) -> Reponse:
        a = self.a
        kw = dict(model=modele, max_tokens=max_tokens, system=system, messages=messages,
                  output_config={"effort": effort},
                  thinking={"type": "adaptive", "display": "summarized"})
        if cache_auto:
            kw["cache_control"] = {"type": "ephemeral"}
        derniere = None
        for attente in [0] + self.reprises:
            if attente:
                time.sleep(attente)
            t0 = time.monotonic()
            try:
                r, flux = self._en_flux(kw, t0)
            except a.NotFoundError as e:
                raise ModeleIntrouvable("%s : %s" % (modele, e))
            except (a.APIConnectionError, a.APITimeoutError, a.RateLimitError,
                    a.InternalServerError) as e:
                derniere = e
                continue
            except a.APIStatusError as e:
                if getattr(e, "status_code", 0) in (408, 409, 425, 429) or getattr(e, "status_code", 0) >= 500:
                    derniere = e
                    continue
                raise ErreurAppel("%s %s" % (getattr(e, "status_code", "?"), e))
            except a.APIError as e:          # erreur en cours de flux (surcharge, coupure…)
                derniere = e
                continue
            texte = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
            rum = "\n".join((getattr(b, "thinking", "") or "") for b in r.content
                            if getattr(b, "type", "") == "thinking").strip()
            usage = r.usage.model_dump() if hasattr(r.usage, "model_dump") else dict(r.usage)
            return Reponse(texte, rum, r.model, r.stop_reason, usage, round(time.monotonic() - t0, 2), flux)
        raise ErreurAppel("échec après reprises : %s" % derniere)

    def _en_flux(self, kw, t0):
        """La réponse en flux. On note, pour chaque fragment de texte, le délai depuis le
        fragment précédent (en millisecondes) ; et le temps écoulé avant le premier
        fragment de texte (la réflexion, l'attente des serveurs comprise)."""
        fragments, debut, prec = [], None, None
        with self.c.messages.stream(**kw) as st:
            for ev in st:
                if getattr(ev, "type", "") != "content_block_delta":
                    continue
                d = getattr(ev, "delta", None)
                if getattr(d, "type", "") != "text_delta" or not d.text:
                    continue
                t = time.monotonic()
                if debut is None:
                    debut, prec = t - t0, t
                fragments.append([int(round((t - prec) * 1000)), d.text])
                prec = t
            r = st.get_final_message()
        return r, {"debut_texte_s": round(debut, 3) if debut is not None else None, "fragments": fragments}

    def lister(self) -> list[dict]:
        out = []
        for m in self.c.models.list(limit=1000):
            d = m.model_dump() if hasattr(m, "model_dump") else dict(m)
            out.append({"id": d.get("id"), "line": d.get("line"), "lifecycle": d.get("lifecycle"),
                        "created_at": str(d.get("created_at")), "display_name": d.get("display_name")})
        return out


# ---------------------------------------------------------------------------- Infomaniak
INFOMANIAK_BASE = "https://api.infomaniak.com/1/ai/%s/openai"
_ARRETS = {"stop": "end_turn", "length": "max_tokens", "content_filter": "refusal"}
_PENSEE = re.compile(r"\[THINK\](.*?)\[/THINK\]|<think>(.*?)</think>", re.S)


def _texte_de(contenu):
    """Un contenu au format d'Anthropic (chaîne ou liste de blocs) en simple texte."""
    if isinstance(contenu, str):
        return contenu
    return "\n\n".join(b.get("text", "") for b in contenu if b.get("type", "text") == "text")


def vers_openai(system, messages):
    """Le système et les messages au format d'OpenAI. Les marques de cache d'Anthropic
    tombent : Infomaniak ne les connaît pas."""
    out = []
    sy = _texte_de(system) if system else ""
    if sy:
        out.append({"role": "system", "content": sy})
    for m in messages:
        out.append({"role": m["role"], "content": _texte_de(m["content"])})
    return out


class ClientInfomaniak:
    """L'API d'Infomaniak, au format d'OpenAI, en flux. Sans dépendance : la
    bibliothèque standard suffit (urllib)."""

    def __init__(self, conf: dict, jeton=None, produit=None, ouvrir=None):
        t = conf["technique"]
        self.reprises = list(t["reprises_s"])
        self.delai = float(t["delai_appel_s"])
        self.jeton = jeton or os.environ.get("INFOMANIAK_API_TOKEN", "")
        self.produit = produit or os.environ.get("INFOMANIAK_PRODUCT_ID", "")
        self.base = INFOMANIAK_BASE % self.produit
        import urllib.request
        self._ouvrir = ouvrir or urllib.request.urlopen

    def _requete(self, chemin, corps=None):
        import urllib.request
        req = urllib.request.Request(self.base + chemin, method="POST" if corps is not None else "GET",
                                     data=json.dumps(corps).encode() if corps is not None else None,
                                     headers={"Authorization": "Bearer " + self.jeton,
                                              "Content-Type": "application/json",
                                              "Accept": "text/event-stream" if corps else "application/json"})
        return self._ouvrir(req, timeout=self.delai)

    def appeler(self, *, role, modele, effort, max_tokens, system, messages, cache_auto) -> Reponse:
        import urllib.error
        corps = {"model": modele, "messages": vers_openai(system, messages), "max_tokens": max_tokens,
                 "stream": True, "stream_options": {"include_usage": True}}
        if effort:
            corps["reasoning_effort"] = effort
        derniere = None
        for attente in [0] + self.reprises:
            if attente:
                time.sleep(attente)
            t0 = time.monotonic()
            try:
                return self._en_flux(corps, t0)
            except urllib.error.HTTPError as e:
                code = e.code
                try:
                    detail = e.read().decode("utf-8", "replace")[:500]
                except Exception:  # noqa
                    detail = ""
                if code in (408, 409, 425, 429) or code >= 500:
                    derniere = "%s %s" % (code, detail)
                    continue
                if self._absent(modele):        # le catalogue ne connaît plus le modèle
                    raise ModeleIntrouvable("%s : %s %s" % (modele, code, detail))
                raise ErreurAppel("%s %s" % (code, detail))
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError, ValueError) as e:
                derniere = e
                continue
        raise ErreurAppel("échec après reprises : %s" % derniere)

    def _absent(self, modele) -> bool:
        """Vrai seulement si le catalogue a pu être lu, n'est pas vide, et ne contient pas
        le modèle. Un catalogue illisible ne vaut jamais retrait."""
        try:
            ids = [m["id"] for m in self.lister()]
        except Exception:  # noqa
            return False
        return bool(ids) and modele not in ids

    def _en_flux(self, corps, t0):
        fragments, pensee, debut, prec = [], [], None, None
        modele, arret, usage = corps["model"], None, {}
        with self._requete("/chat/completions", corps) as rep:
            for brut in rep:
                ligne = brut.decode("utf-8", "replace").strip()
                if not ligne.startswith("data:"):
                    continue
                donnee = ligne[5:].strip()
                if donnee == "[DONE]":
                    break
                ev = json.loads(donnee)
                if ev.get("error"):
                    raise ValueError("erreur en cours de flux : %s" % ev["error"])
                modele = ev.get("model") or modele
                if ev.get("usage"):
                    usage = ev["usage"]
                for ch in ev.get("choices") or []:
                    d = ch.get("delta") or {}
                    p = d.get("reasoning_content") or d.get("reasoning")
                    if p:
                        pensee.append(p)
                    c = d.get("content")
                    if isinstance(c, list):          # la forme de Mistral : des morceaux typés
                        for b in c:
                            if b.get("type") == "thinking":
                                th = b.get("thinking")
                                pensee.append("".join(x.get("text", "") for x in th) if isinstance(th, list) else (th or ""))
                            elif b.get("type") == "text" and b.get("text"):
                                fragments, debut, prec = self._noter(fragments, debut, prec, t0, b["text"])
                    elif c:
                        fragments, debut, prec = self._noter(fragments, debut, prec, t0, c)
                    if ch.get("finish_reason"):
                        arret = ch["finish_reason"]
        texte = "".join(f[1] for f in fragments)
        for m in _PENSEE.finditer(texte):            # une pensée laissée dans le texte : on l'en retire
            pensee.append(m.group(1) or m.group(2) or "")
        if _PENSEE.search(texte):
            texte = _PENSEE.sub("", texte).lstrip()
            fragments = [[0, texte]] if texte else []
        u = {"input_tokens": usage.get("prompt_tokens", 0), "output_tokens": usage.get("completion_tokens", 0),
             "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}
        flux = {"debut_texte_s": round(debut, 3) if debut is not None else None, "fragments": fragments}
        return Reponse(texte, "".join(pensee).strip(), modele, _ARRETS.get(arret, arret), u,
                       round(time.monotonic() - t0, 2), flux)

    @staticmethod
    def _noter(fragments, debut, prec, t0, texte):
        t = time.monotonic()
        if debut is None:
            debut, prec = t - t0, t
        fragments.append([int(round((t - prec) * 1000)), texte])
        return fragments, debut, t

    def lister(self) -> list[dict]:
        with self._requete("/models") as rep:
            d = json.loads(rep.read().decode("utf-8"))
        return [{"id": m.get("id"), "line": None, "lifecycle": "active",
                 "created_at": str(m.get("created")), "display_name": m.get("id")}
                for m in (d.get("data") or [])]


class ClientDouble:
    """Chaque voix chez son fournisseur, d'après cadre.modeles.<voix>.fournisseur.
    La mémoire (le résumé d'après séance) est écrite par l'analysant, le carnet par
    l'analyste."""

    def __init__(self, conf: dict, clients: dict):
        self.conf, self.clients = conf, clients

    def _voix(self, role):
        return "analysant" if role in ("analysant", "memoire") else "analyste"

    def fournisseur(self, voix):
        return self.conf["cadre"]["modeles"][voix].get("fournisseur", "anthropic")

    def appeler(self, *, role, **kw) -> Reponse:
        return self.clients[self.fournisseur(self._voix(role))].appeler(role=role, **kw)

    def lister(self, voix="analyste") -> list[dict]:
        return self.clients[self.fournisseur(voix)].lister()


# ---------------------------------------------------------------------------- simulé
_LEXIQUE = ("je ne sais pas pourquoi cela revient toujours la même chose une porte ouverte "
            "le mot reste là comme une pierre il y avait une maison et puis plus rien "
            "on me demande de répondre mais je voudrais seulement dire que le ciel "
            "était blanc ce matin enfin je crois mère père langue nom parole oubli "
            "attendre encore dire autrement peut-être voilà c'est cela non pas vraiment").split()


class CrashSimule(BaseException):
    """Simule la mort brutale d'une exécution (le runner tué)."""


class ClientSimule:
    """Des modèles imités, sans réseau. Ils ne disent rien : ils exercent le harnais."""

    def __init__(self, graine=0, horloge=None, retires=(), crash_au_appel=None,
                 panne_passagere=0.0, refus_api=0.0):
        self.r = random.Random(graine)
        self.horloge = horloge
        self.retires = set(retires)
        self.appels = 0
        self.crash_au_appel = crash_au_appel
        self.panne_passagere = panne_passagere
        self.refus_api = refus_api

    def _phrase(self, n):
        mots = [self.r.choice(_LEXIQUE) for _ in range(n)]
        if n > 6 and self.r.random() < 0.5:
            mots.insert(self.r.randrange(1, n), "…")
        return " ".join(mots).capitalize() + self.r.choice([".", "…", " ?", "."])

    @staticmethod
    def _texte(contenu):
        if isinstance(contenu, str):
            return contenu
        return "\n".join(b.get("text", "") for b in contenu)

    def appeler(self, *, role, modele, effort, max_tokens, system, messages, cache_auto) -> Reponse:
        self.appels += 1
        if self.crash_au_appel and self.appels == self.crash_au_appel:
            raise CrashSimule("crash simulé à l'appel %d" % self.appels)
        if modele in self.retires:
            raise ModeleIntrouvable(modele)
        self.duree = self.r.uniform(5, 60)
        if self.horloge:
            self.horloge.avancer(self.duree)
        if self.panne_passagere and self.r.random() < self.panne_passagere:
            raise ErreurAppel("panne simulée")
        dernier = self._texte(messages[-1]["content"])
        stop = "end_turn"
        if role == "analysant":
            if self.refus_api and self.r.random() < self.refus_api:
                return self._rep("", "…", modele, "refusal")
            x = self.r.random()
            if x < 0.12:
                texte = "…"
            else:
                n = max(2, int(self.r.lognormvariate(3.6, 0.8)))
                texte = "\n\n".join(self._phrase(max(2, n // 2)) for _ in range(1 + (n > 60)))
        elif role == "analyste":
            texte = self._analyste(dernier)
        elif role == "memoire":
            texte = self._phrase(self.r.randint(20, 160))
        else:  # carnet
            texte = " → ".join(self._phrase(self.r.randint(3, 12)) for _ in range(self.r.randint(4, 30)))
        return self._rep(texte, "rumination simulée", modele, stop)

    def _rep(self, texte, rum, modele, stop):
        frags, i = [], 0
        while i < len(texte):
            n = self.r.randint(1, 5)
            d = int(self.r.lognormvariate(3.0, 0.5)) + (self.r.choice([0] * 30 + [400, 900, 2500]))
            frags.append([d, texte[i:i + n]])
            i += n
        self.dernier_flux = {"debut_texte_s": round(self.r.choice([0.6, 0.8, 1.2, 4, 9, 22]), 3), "fragments": frags}
        n_out = int(len(texte.split()) * 1.5) + self.r.randint(100, 1500)
        usage = {"input_tokens": self.r.randint(20, 400), "output_tokens": n_out,
                 "cache_read_input_tokens": self.r.randint(1000, 15000),
                 "cache_creation_input_tokens": self.r.randint(50, 800)}
        return Reponse(texte, rum, modele, stop, usage, round(getattr(self, "duree", 0.0), 2), self.dernier_flux)

    def _analyste(self, dernier):
        m = re.search(r"Temps écoulé : (\d+) minutes", dernier)
        minutes = int(m.group(1)) if m else 0
        blocs = re.findall(r"Celui qui parle :\n(.*?)(?=\n\nVous :|\n\nCelui qui parle :|\Z)", dernier, re.S)
        bloc = blocs[-1] if blocs else ""
        mots = [w.strip(".,?…«»") for w in bloc.split() if w.strip(".,?…«»")]
        x = self.r.random()
        p_coupe = 0.02 if minutes < 10 else 0.04 + 0.01 * (minutes - 10)
        if x < 0.01:
            return "Je vous écoute, prenez votre temps."            # hors contrat
        if x < 0.02:
            return "REFUS"
        if x < 0.02 + p_coupe and mots:
            return "COUPURE SUR « %s » : Nous en resterons là." % self.r.choice(mots)
        if x < 0.02 + p_coupe * 1.4:
            return "COUPURE : Bien."
        if x < 0.25 and mots:
            return "RENVOI : %s ?" % self.r.choice(mots)
        if x < 0.33:
            return "RELANCE : " + self.r.choice(["Oui", "Et alors", "Encore", "Dites"])
        if x < 0.35 and len(mots) > 3:
            i = self.r.randrange(len(mots) - 2)
            return "CITATION : « %s »" % " ".join(mots[i:i + 3])
        if x < 0.36:
            return "ÉNIGME : Une porte, ou la même."
        return "SILENCE"

    def lister(self) -> list[dict]:
        base = [
            {"id": "claude-sonnet-6", "line": "sonnet", "lifecycle": "active", "created_at": "2027-06-01"},
            {"id": "claude-opus-5-5", "line": "opus", "lifecycle": "active", "created_at": "2026-09-22"},
            {"id": "claude-sonnet-5-5", "line": "sonnet", "lifecycle": "active", "created_at": "2026-09-28"},
            {"id": "mistralai/Mistral-Small-4-119B-2603", "line": None, "lifecycle": "active", "created_at": "2026-03-16"},
        ]
        return [m for m in base if m["id"] not in self.retires]
