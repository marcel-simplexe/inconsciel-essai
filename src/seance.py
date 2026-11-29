# -*- coding: utf-8 -*-
"""La séance.

L'analysant parle par blocs : un appel, un bloc. Après chaque bloc, l'analyste lit la
séance depuis son début et répond par une ligne du contrat. Le temps est un temps
d'équivalence, calculé sur la parole. Chaque pas est écrit dans l'archive, puis
sauvegardé dans le dépôt, avant le pas suivant : une exécution interrompue reprend
exactement où elle s'est arrêtée.

Ce que l'analysant n'a pas entendu (ce qui suit le mot de la coupure, ou ce qui
dépasse quarante minutes) reste dans l'archive, intégral, sous « integral » ; il ne lui
est jamais rendu, ni à l'analyste, ni à la page."""
from __future__ import annotations
import datetime as dt
import glob
import math
import time

from . import HARNAIS
from . import contrat as C
from . import lieu, memoire, carnet, depot, agenda, nuit
from . import texte as T
from .modeles import ModeleIntrouvable, ErreurAppel

_FR_MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
            "septembre", "octobre", "novembre", "décembre"]


class Pause(Exception):
    """L'exécution touche sa durée maximale : on s'arrête proprement, on reprendra."""


class FinDeCure(Exception):
    """L'analysant a été retiré : la cure s'arrête."""


def date_fr(iso: str) -> str:
    d = dt.date.fromisoformat(iso[:10])
    return "%s %s %d" % ("1er" if d.day == 1 else d.day, _FR_MOIS[d.month - 1], d.year)


def chemin(root, sid):
    return lieu.arch(root, "seances", sid[:4], sid + ".json")


def chemin_rumination(root, sid):
    return lieu.arch(root, "rumination", sid[:4], sid + ".json")


# ------------------------------------------------------------------- le temps
def temps(S: dict, conf: dict) -> float:
    """Temps d'équivalence écoulé, en minutes, d'après ce qui a été entendu."""
    p = conf["cadre"]["temps"]
    v = float(p["mots_par_minute"])
    t = 0.0
    if S.get("ouverture") and S["ouverture"].get("texte"):
        t += T.nb_mots(S["ouverture"]["texte"]) / v
    for tour in S["tours"]:
        a = tour["analysant"]
        if a["silence"]:
            t += float(p["silence_analysant_s"]) / 60
        else:
            t += T.nb_mots(a["entendu"]) / v
        b = tour.get("analyste")
        if b:
            if b["action"] == C.SILENCE:
                t += float(p["silence_analyste_s"]) / 60
            elif b["mots"]:
                t += T.nb_mots(b["mots"]) / v
    return t


# --------------------------------------------------------- ce que chacun entend
def parole_analysant(S: dict) -> str:
    return "\n".join(t["analysant"]["entendu"] for t in S["tours"] if not t["analysant"]["silence"])


def parole_archive(root, sauf: str | None = None) -> str:
    out = []
    for ch in sorted(glob.glob(lieu.arch(root, "seances", "*", "*.json"))):
        S = lieu.lire(ch)
        if S and S["id"] != sauf:
            out.append(parole_analysant(S))
    return "\n".join(out)


def _bloc(texte, cache=False):
    b = {"type": "text", "text": texte}
    if cache:
        b["cache_control"] = {"type": "ephemeral"}
    return b


def messages_analysant(S, et, consigne: str | None = None, alterner: bool = False) -> list[dict]:
    """La séance vue par l'analysant. Chez Anthropic, après un REFUS de l'analyste, la
    dernière parole de l'analysant reste en dernier : il la continue. Les modèles au
    format d'OpenAI exigent qu'une parole de l'autre suive (alterner) : on y met le
    silence."""
    sil = et["analysant"]["silence"]
    msgs = [{"role": "user", "content": (S.get("ouverture") or {}).get("texte") or sil}]
    for tour in S["tours"]:
        a = tour["analysant"]
        msgs.append({"role": "assistant", "content": sil if a["silence"] else a["entendu"]})
        b = tour.get("analyste")
        if b and b["action"] != C.REFUS:
            msgs.append({"role": "user", "content": b["mots"] or sil})
    if alterner:
        fusion = []
        for m in msgs:
            if fusion and fusion[-1]["role"] == m["role"]:
                fusion[-1] = {"role": m["role"], "content": fusion[-1]["content"] + "\n\n" + m["content"]}
            else:
                fusion.append(dict(m))
        msgs = fusion
        if consigne is None and msgs[-1]["role"] == "assistant":
            msgs.append({"role": "user", "content": sil})
    if consigne is not None:
        if msgs[-1]["role"] == "user":
            msgs[-1]["content"] = msgs[-1]["content"] + et["analysant"]["separateur_consigne"] + consigne
        else:
            msgs.append({"role": "user", "content": consigne})
    return msgs


def transcription_analyste(S, et) -> list[str]:
    a = et["analyste"]
    out = []
    if S.get("ouverture") and S["ouverture"].get("texte"):
        out.append("%s « %s »" % (a["vous"], S["ouverture"]["texte"]))
    for tour in S["tours"]:
        x = tour["analysant"]
        out.append("%s\n%s" % (a["celui_qui_parle"], a["silence"] if x["silence"] else x["entendu"]))
        b = tour.get("analyste")
        if b and b["action"] != C.REFUS:
            out.append("%s %s" % (a["vous"], ("« %s »" % b["mots"]) if b["mots"] else a["silence"]))
    return out


# ----------------------------------------------------------------- la séance
class Seance:
    def __init__(self, ctx, sid: str):
        self.ctx = ctx
        self.root = ctx.root
        self.conf = ctx.conf
        self.et = lieu.etiquettes(ctx.root)
        self.sid = sid
        self.S = lieu.lire(chemin(self.root, sid))
        self.R = lieu.lire(chemin_rumination(self.root, sid)) or {"id": sid, "tours": {}, "apres": {}}

    # ---------------------------------------------------------- ouverture
    @classmethod
    def ouvrir(cls, ctx, entree: dict) -> "Seance":
        root = ctx.root
        etat = ctx.etat
        maintenant = ctx.horloge.maintenant()
        premiere = not glob.glob(lieu.arch(root, "seances", "*", "*.json"))
        if premiere:
            ouv = {"type": "premiere", "texte": lieu.prompt(root, "ouverture-premiere.md")}
        elif etat.get("absence_a_dire"):
            ouv = {"type": "absence", "texte": lieu.prompt(root, "ouverture-absence.md")}
        else:
            ouv = {"type": None, "texte": None}
        aff = agenda.debut_affichage(entree)
        S = {"id": entree["id"], "date": entree["date"], "heure_prevue": entree["heure"],
             "production": entree.get("production"),
             "affichage_ms": int(round(aff.timestamp() * 1000)) if aff else None,
             "forcee": bool(entree.get("forcee")), "mode": etat["mode"],
             "statut": "parole", "ouverture": ouv,
             "analysant_prevu": etat["analysant"], "analyste_prevu": etat["analyste"],
             "executions": [maintenant.isoformat(timespec="seconds")],
             "ouvert_ms": int(round(maintenant.timestamp() * 1000)),
             "tours": [], "interpretations": 0, "fin": None,
             "apres": {"memoire": None, "carnet": None},
             "harnais": {"version": HARNAIS, "commit": ctx.commit}}
        lieu.ecrire(chemin(root, S["id"]), S)
        if not premiere:
            n = nuit.preparer(root, ctx.conf, etat, S, telecharger=getattr(ctx, "monde", None),
                              telecharger_texte=getattr(ctx, "actualite", None))
            if n.get("passe"):
                ctx.evenement("une nuit est passée avant la séance %s : %s" % (
                    S["id"], ", ".join(n["mots"]) if n["mots"] else "sans le monde"))
        etat["seance_en_cours"] = S["id"]
        etat["absence_a_dire"] = False
        ctx.sauver_etat()
        agenda.marquer(root, S["id"], "ouverte", ouverte_a=maintenant.isoformat(timespec="seconds"))
        s = cls(ctx, S["id"])
        s._sauver("séance %s : ouverture" % S["id"], publier=True)
        return s

    def affichage(self):
        """L'heure d'affichage (le jour de référence de la séance) ; None pour une séance
        forcée, affichée dès qu'elle est produite."""
        if self.S.get("forcee") or self.S.get("affichage_ms") is None:
            return None
        return dt.datetime.fromtimestamp(self.S["affichage_ms"] / 1000, agenda.PARIS)

    def reprendre(self):
        self.S["executions"].append(self.ctx.horloge.maintenant().isoformat(timespec="seconds"))
        self._ecrire()

    # ------------------------------------------------------------- outils
    def _ecrire(self):
        lieu.ecrire(chemin(self.root, self.sid), self.S)
        lieu.ecrire(chemin_rumination(self.root, self.sid), self.R)

    def _sauver(self, message, publier=False):
        self._ecrire()
        err = depot.sauver_bloc(self.root, message)
        if err:
            self.ctx.erreur("sauvegarde git : " + err)

    def _garde_temps(self):
        if time.monotonic() - self.ctx.debut_mono > 60 * float(self.conf["technique"]["duree_max_execution_min"]):
            raise Pause("durée maximale d'exécution atteinte")

    def _alterner(self):
        return self.conf["cadre"]["modeles"]["analysant"].get("fournisseur", "anthropic") != "anthropic"

    def _appel(self, role, system, messages, cache_auto):
        self._garde_temps()
        cle = "analysant" if role in ("analysant", "memoire") else "analyste"
        p = self.conf["cadre"]["modeles"][cle]
        while True:
            modele = self.ctx.etat[cle]
            try:
                r = self.ctx.modeles.appeler(role=role, modele=modele, effort=p["effort"],
                                             max_tokens=int(p["max_tokens"]), system=system,
                                             messages=messages, cache_auto=cache_auto)
            except ModeleIntrouvable as e:
                if cle == "analysant":
                    self._absence_analysant(modele, e)   # lève : FinDeCure, ou ErreurAppel
                self.ctx.succession_analyste(modele)   # lève si aucun successeur
                continue
            if cle == "analysant" and self.ctx.etat.pop("analysant_absent_depuis", None):
                self.ctx.evenement("l'analysant %s répond de nouveau" % modele)
                self.ctx.sauver_etat()
            return r

    def _absence_analysant(self, modele, e):
        """Le catalogue ne connaît plus l'analysant. La fin de la cure ne se répare pas :
        on ne la prononce que si l'absence dure (cadre.modeles.analysant.retrait_confirme_h)."""
        h = float(self.conf["cadre"]["modeles"]["analysant"].get("retrait_confirme_h", 0))
        now = self.ctx.horloge.maintenant()
        depuis = self.ctx.etat.get("analysant_absent_depuis")
        if not h or (depuis and (now - dt.datetime.fromisoformat(depuis)).total_seconds() >= h * 3600):
            raise FinDeCure(modele)
        if not depuis:
            self.ctx.etat["analysant_absent_depuis"] = now.isoformat(timespec="seconds")
            self.ctx.evenement("l'analysant %s est absent du catalogue ; la fin de la cure sera "
                               "prononcée s'il l'est encore dans %g h" % (modele, h))
            self.ctx.sauver_etat()
        raise ErreurAppel("analysant absent du catalogue : %s" % e)

    def _usage(self, r):
        fin = self.ctx.horloge.maintenant()
        return {"modele": r.modele, "stop": r.stop, "usage": r.usage, "duree_s": r.duree_s,
                "a": fin.isoformat(timespec="seconds"),
                "debut_appel_ms": int(round((fin.timestamp() - float(r.duree_s or 0)) * 1000)),
                "fin_appel_ms": int(round(fin.timestamp() * 1000))}

    # ---------------------------------------------------- les deux voix
    def _system_analysant(self):
        cadre = lieu.prompt(self.root, "analysant-cadre.md")
        d = dt.date.fromisoformat(self.S["date"])
        items = memoire.eroder(self.root, self.conf, d, detail=True)
        souvenirs = memoire.reminiscence(self.root, self.conf, self.ctx.etat, self.sid, d, items) \
            if (self.S.get("ouverture") or {}).get("type") != "premiere" \
            else [t for _s, t in items]
        souvenirs = nuit.meler(self.root, self.conf, d, souvenirs)
        if souvenirs:
            cadre += "\n\n" + lieu.prompt(self.root, "analysant-souvenirs.md") + "\n\n" + \
                self.et["analysant"]["separateur_souvenirs"].join(souvenirs)
        return [_bloc(cadre, cache=True)]

    def _system_analyste(self):
        acc = lieu.prompt(self.root, "doctrine.md") + "\n\n" + lieu.prompt(self.root, "conduite.md")
        carnets = carnet.rendre(self.root, self.ctx.etat["analyste"], self.et, date_fr)
        return [_bloc(acc, cache=True), _bloc(carnets, cache=True)]

    def _contenu_analyste(self, fin_texte):
        blocs = [_bloc(x) for x in transcription_analyste(self.S, self.et)]
        if blocs:
            blocs[-1]["cache_control"] = {"type": "ephemeral"}
        blocs.append(_bloc(fin_texte))
        return blocs

    # ------------------------------------------------------- la boucle
    def tenir(self):
        p = self.conf["cadre"]
        tmax = float(p["temps"]["maximum_min"])
        while self.S["statut"] == "parole":
            t = temps(self.S, self.conf)
            dernier = self.S["tours"][-1] if self.S["tours"] else None
            if t >= tmax - 1e-9:
                self._finir("arret_40")
                break
            if dernier is None or dernier.get("analyste"):
                self._tour_analysant(t, tmax)
            else:
                self._tour_analyste(t)
        self.achever()

    def _tour_analysant(self, t, tmax):
        r = self._appel("analysant", self._system_analysant(),
                        messages_analysant(self.S, self.et, alterner=self._alterner()), cache_auto=True)
        n = len(self.S["tours"]) + 1
        integral = r.texte or ""
        silence = T.est_silence(integral)
        entendu = integral
        coupe40 = False
        if not silence:
            v = float(self.conf["cadre"]["temps"]["mots_par_minute"])
            reste = int(math.floor((tmax - t) * v + 1e-9))
            if T.nb_mots(integral) > reste:
                entendu = T.tronquer_mots(integral, reste)
                coupe40 = True
        u = self._usage(r)
        deb = (r.flux or {}).get("debut_texte_s")
        u["t_texte_ms"] = (u["debut_appel_ms"] + int(float(deb) * 1000)) if deb is not None else u["fin_appel_ms"]
        tour = {"n": n, "analysant": dict(integral=integral, entendu=entendu, silence=silence,
                                         flux=r.flux, **u)}
        self.S["tours"].append(tour)
        self.R["tours"][str(n)] = {"analysant": r.rumination}
        tour["temps_min"] = round(temps(self.S, self.conf), 3)
        if r.stop == "refusal":
            self._finir("refus_api", sauver=False)
        elif coupe40:
            self._finir("arret_40", sauver=False)
        else:
            k = int(self.conf["cadre"]["seance"]["silences_consecutifs_fin"])
            der = self.S["tours"][-k:]
            if len(der) == k and all(x["analysant"]["silence"] for x in der):
                self._finir("silence", sauver=False)
        self._sauver("séance %s : bloc %d" % (self.sid, n))

    def _tour_analyste(self, t):
        tour = self.S["tours"][-1]
        minutes = int(math.floor(t + 1e-9))
        fin = lieu.prompt(self.root, "contrat.md").replace("{minutes}", str(minutes))
        r = self._appel("analyste", self._system_analyste(), [
            {"role": "user", "content": self._contenu_analyste(fin)}], cache_auto=False)
        a = tour["analysant"]
        v = C.valider(r.texte, temps_min=t, minimum_min=float(self.conf["cadre"]["temps"]["minimum_min"]),
                      dernier_bloc="" if a["silence"] else a["entendu"],
                      parole_seance=parole_analysant(self.S),
                      parole_archive=parole_analysant(self.S) + "\n" + parole_archive(self.root, self.sid),
                      interpretations=self.S["interpretations"],
                      interpretations_max=int(self.conf["cadre"]["seance"]["interpretations_max"]))
        if v["action"] == C.COUPURE_SUR:
            # le temps se mesure au mot de la coupure, non à la fin du bloc
            essai = dict(self.S, tours=self.S["tours"][:-1] + [dict(tour, analysant=dict(
                a, entendu=a["entendu"][:T.trouver(v["cible"], a["entendu"])]))])
            if temps(essai, self.conf) < float(self.conf["cadre"]["temps"]["minimum_min"]) - 1e-9:
                v.update(action=C.SILENCE, mots="",
                         ecart="coupure avant %s minutes (au mot désigné)" % self.conf["cadre"]["temps"]["minimum_min"])
        tour["analyste"] = dict(brut=r.texte, temps_vu_min=minutes,
                                debut_texte_s=(r.flux or {}).get("debut_texte_s"), **v, **self._usage(r))
        self.R["tours"].setdefault(str(tour["n"]), {})["analyste"] = r.rumination
        if v["ecart"]:
            self.ctx.evenement("écart de l'analyste (séance %s, bloc %d) : %s" % (self.sid, tour["n"], v["ecart"]))
        if v["action"] in C.INTERPRETATIONS:
            self.S["interpretations"] += 1
        if v["action"] == C.COUPURE_SUR:
            fin_pos = T.trouver(v["cible"], a["entendu"])
            a["entendu"] = a["entendu"][:fin_pos]
        tour["temps_min"] = round(temps(self.S, self.conf), 3)
        if v["action"] == C.COUPURE:
            self._finir("coupure", sauver=False)
        elif v["action"] == C.COUPURE_SUR:
            self._finir("coupure_sur", sauver=False)
        elif v["action"] == C.REFUS:
            self._finir("refus_analyste", sauver=False)
        self._sauver("séance %s : bloc %d, %s" % (self.sid, tour["n"], v["action"].lower()))

    def _finir(self, type_, sauver=True):
        self.S["statut"] = "apres"
        if self.S.get("affichage_ms") is None:      # séance forcée : affichée dès maintenant
            self.S["affichage_ms"] = int(round(self.ctx.horloge.maintenant().timestamp() * 1000))
        self.S["fin"] = {"type": type_, "temps_min": round(temps(self.S, self.conf), 3),
                         "a": self.ctx.horloge.maintenant().isoformat(timespec="seconds")}
        self.ctx.evenement("séance %s : fin (%s) à %.1f min" % (self.sid, type_, self.S["fin"]["temps_min"]))
        if sauver:
            self._sauver("séance %s : fin (%s)" % (self.sid, type_))

    def interrompre(self):
        """La séance n'a pas pu reprendre dans sa journée : elle est close comme interrompue."""
        if self.S["statut"] == "parole":
            self._finir("interrompue")

    # ------------------------------------------------- après la séance
    def achever(self):
        if self.S["statut"] != "apres":
            return
        d = dt.date.fromisoformat(self.S["date"])
        if self.S["apres"]["memoire"] is None:
            consigne = lieu.prompt(self.root, "analysant-memoire.md")
            r = self._appel("memoire", self._system_analysant(),
                            messages_analysant(self.S, self.et, consigne=consigne,
                                               alterner=self._alterner()), cache_auto=True)
            sid_mem = self.sid
            if r.stop == "refusal" or not (r.texte or "").strip():
                self.S["apres"]["memoire"] = dict(souvenir=None, texte=r.texte, **self._usage(r))
            else:
                memoire.creer(self.root, sid_mem, d, r.texte.strip())
                self.S["apres"]["memoire"] = dict(souvenir=sid_mem, **self._usage(r))
            self.R["apres"]["memoire"] = r.rumination
            self._sauver("séance %s : ce qu'il retient" % self.sid)
        if self.S["apres"]["carnet"] is None:
            fin = lieu.prompt(self.root, "carnet.md")
            r = self._appel("carnet", self._system_analyste(), [
                {"role": "user", "content": self._contenu_analyste(fin)}], cache_auto=False)
            evt = carnet.ajouter(self.root, self.conf, self.ctx.etat["analyste"], d, self.sid,
                                 (r.texte or "").strip())
            if evt["evenement"]:
                self.ctx.evenement(evt["evenement"])
            self.S["apres"]["carnet"] = dict(analyste=self.ctx.etat["analyste"], **self._usage(r))
            self.R["apres"]["carnet"] = r.rumination
            self._sauver("séance %s : le carnet" % self.sid)
        self.S["statut"] = "close"
        self._ecrire()
        agenda.marquer(self.root, self.sid, "tenue", fin=self.S["fin"]["type"])
        self.ctx.etat["seance_en_cours"] = None
        self.ctx.etat["derniere_seance"] = self.sid
        self.ctx.sauver_etat()
