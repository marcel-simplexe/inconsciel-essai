# -*- coding: utf-8 -*-
"""Une exécution de la machine (lancée chaque heure par GitHub Actions).

Dans l'ordre : récupérer une séance interrompue ; vérifier l'armement et le gel ;
écrire l'agenda de la semaine ; reprendre ou clore la séance en cours ; consigner les
absences ; ouvrir la séance due ; régénérer la page ; écrire une ligne au registre ;
sauvegarder. Aucune dépendance à une heure exacte : une séance a lieu à la première
exécution qui suit son heure, tant que la fenêtre du jour n'est pas close."""
from __future__ import annotations
import datetime as dt
import os
import subprocess
import sys
import time
import traceback

from . import HARNAIS
from . import lieu, agenda, gel, depot
from .horloge import depuis_env, hhmm_minutes, PARIS
from .modeles import ErreurAppel
from .seance import Seance, Pause, FinDeCure


class Contexte:
    def __init__(self, root, conf, horloge, modeles):
        self.root, self.conf, self.horloge, self.modeles = root, conf, horloge, modeles
        self.etat = lieu.lire(lieu.arch(root, "etat.json"), {}) or {}
        self.evts: list[str] = []
        self.errs: list[str] = []
        self.debut_mono = time.monotonic()
        self.derniere_publication = 0.0
        self.monde = None                    # la source du ciel (None : Open-Meteo)
        self.actualite = None                # la source des titres (None : config)
        if os.environ.get("INCONSCIEL_MONDE_SIMULE") == "1":
            from .nuit import monde_simule, actualite_simulee
            self.monde, self.actualite = monde_simule, actualite_simulee
        self.commit = os.environ.get("GITHUB_SHA") or _git_sha(root)

    def evenement(self, s):
        self.evts.append(s)

    def erreur(self, s):
        self.errs.append(s)

    def dormir(self, secondes: float):
        from .horloge import HorlogeSimulee
        if isinstance(self.horloge, HorlogeSimulee):
            self.horloge.avancer(secondes)
        else:
            time.sleep(secondes)

    def sauver_etat(self):
        lieu.ecrire(lieu.arch(self.root, "etat.json"), self.etat)

    def succession_analyste(self, ancien: str):
        """L'analyste a été retiré : le Sonnet le plus récent prend sa place."""
        try:
            liste = self.modeles.lister()
        except Exception as e:  # noqa
            raise ErreurAppel("liste des modèles indisponible : %s" % e)
        fam = self.conf["cadre"]["modeles"]["famille_successeur_analyste"]

        def famille(m):
            return m.get("line") or (fam if fam in (m.get("id") or "") else None)
        cands = [m for m in liste if famille(m) == fam and (m.get("lifecycle") or "active") == "active"
                 and m["id"] != ancien]
        if not cands:
            raise ErreurAppel("analyste %s retiré, et aucun successeur disponible" % ancien)
        nouveau = max(cands, key=lambda m: str(m.get("created_at") or ""))["id"]
        quand = self.horloge.maintenant().isoformat(timespec="seconds")
        self.etat["analyste"] = nouveau
        self.etat.setdefault("analystes", []).append({"id": nouveau, "depuis": quand, "remplace": ancien})
        lieu.ajouter_ligne(lieu.arch(self.root, "succession.jsonl"),
                           {"a": quand, "role": "analyste", "retire": ancien, "successeur": nouveau,
                            "liste": liste})
        self.evenement("succession : l'analyste %s est retiré ; %s prend sa place" % (ancien, nouveau))
        self.sauver_etat()


def _git_sha(root):
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, timeout=10)
        return r.stdout.strip() or None
    except Exception:  # noqa
        return None


def _fin_de_cure(ctx, modele):
    quand = ctx.horloge.maintenant().isoformat(timespec="seconds")
    ctx.etat["cure"] = {"terminee": True, "a": quand, "raison": "analysant retiré : %s" % modele}
    sid = ctx.etat.get("seance_en_cours")
    if sid:
        s = Seance(ctx, sid)
        s.S["statut"] = "close"
        s.S["fin"] = s.S.get("fin") or {"type": "fin_de_cure", "a": quand}
        s._ecrire()
        agenda.marquer(ctx.root, sid, "tenue", fin="fin_de_cure")
        ctx.etat["seance_en_cours"] = None
    lieu.ajouter_ligne(lieu.arch(ctx.root, "succession.jsonl"),
                       {"a": quand, "role": "analysant", "retire": modele, "successeur": None})
    ctx.evenement("l'analysant %s est retiré : la cure s'arrête" % modele)
    ctx.sauver_etat()


def executer(ctx: Contexte) -> None:
    root, conf, etat = ctx.root, ctx.conf, ctx.etat
    now = ctx.horloge.maintenant()
    if not etat.get("arme"):
        ctx.evenement("machine non armée")
        return
    if (etat.get("cure") or {}).get("terminee"):
        ctx.evenement("la cure est terminée")
        return
    if etat["mode"] == "oeuvre":
        rupture = gel.verifier(root)
        if rupture:
            for r in rupture:
                ctx.erreur("GEL ROMPU — " + r)
            ctx.erreur("aucune séance n'est tenue tant que le cadre diffère de celui de l'armement")
            return
    if now.date() < dt.date.fromisoformat(etat["lancement"]):
        ctx.evenement("avant le lancement (%s)" % etat["lancement"])
        return

    agenda.assurer(root, etat, conf, now)

    t = conf["technique"]
    n_essais = int(t.get("essais_apres_echec", 6))
    for essai in range(n_essais + 1):
        try:
            _tenir(ctx)
            return
        except Pause as p:
            ctx.evenement("pause : %s ; la prochaine exécution reprendra" % p)
            return
        except FinDeCure as f:
            _fin_de_cure(ctx, str(f))
            return
        except ErreurAppel as e:
            reste = 60 * float(t["duree_max_execution_min"]) - (time.monotonic() - ctx.debut_mono)
            attente = float(t.get("attente_apres_echec_s", 300))
            if essai == n_essais or reste < attente + 600:
                ctx.erreur("appel : %s ; la séance reprendra à la prochaine exécution" % e)
                return
            ctx.evenement("appel en échec (%s) ; nouvel essai dans %d s" % (e, attente))
            ctx.dormir(attente)


def _tenir(ctx: Contexte) -> None:
    """Produire la veille, afficher le jour même : une séance se produit à partir de son
    heure de production (la veille, même heure), et doit être finie avant son heure
    d'affichage. Sinon : interrompue si elle avait commencé, absente sinon."""
    root, etat = ctx.root, ctx.etat
    for _ in range(4):                         # au plus quelques productions par exécution
        now = ctx.horloge.maintenant()
        # 1. la séance en production, ou ce qui reste à faire après elle
        sid = etat.get("seance_en_cours")
        if sid:
            s = Seance(ctx, sid)
            aff = s.affichage()
            if s.S["statut"] == "parole":
                if aff is None or now < aff:
                    ctx.evenement("reprise de la séance %s au bloc %d" % (sid, len(s.S["tours"]) + 1))
                    s.reprendre()
                    s.tenir()
                else:
                    ctx.evenement("séance %s interrompue : son heure d'affichage est passée" % sid)
                    s.interrompre()
                    s.achever()
            else:
                s.achever()
            continue

        # 2. les absences : l'heure d'affichage est passée, et rien n'a été produit
        for ch, ag in agenda.toutes(root):
            change = False
            for e in ag["seances"]:
                aff = agenda.debut_affichage(e)
                if e["statut"] == "prevue" and aff is not None and now >= aff:
                    e["statut"] = "absente"
                    e["constatee_le"] = now.isoformat(timespec="seconds")
                    change = True
                    etat["absence_a_dire"] = True
                    lieu.ajouter_ligne(lieu.arch(root, "absences.jsonl"),
                                       {"id": e["id"], "date": e["date"], "heure": e["heure"],
                                        "constatee_le": e["constatee_le"]})
                    ctx.evenement("absence : la séance %s n'a pas été produite à temps" % e["id"])
            if change:
                lieu.ecrire(ch, ag)
                ctx.sauver_etat()

        # 3. la production due
        dues = []
        for _ch, ag in agenda.toutes(root):
            for e in ag["seances"]:
                aff = agenda.debut_affichage(e)
                if e["statut"] == "prevue" and agenda.debut_production(e) <= now and (aff is None or now < aff):
                    dues.append(e)
        if not dues:
            return
        e = sorted(dues, key=lambda x: agenda.debut_production(x))[0]
        ctx.evenement("production de la séance %s (affichage le %s à %s)" % (e["id"], e["date"], e["heure"]))
        s = Seance.ouvrir(ctx, e)
        s.tenir()


def registre(ctx: Contexte, debut: dt.datetime) -> None:
    fin = ctx.horloge.maintenant()
    ligne = {"execution_utc": debut.astimezone(dt.timezone.utc).isoformat(timespec="seconds"),
             "paris": debut.isoformat(timespec="seconds"), "fin_paris": fin.isoformat(timespec="seconds"),
             "harnais": HARNAIS, "commit": ctx.commit, "mode": ctx.etat.get("mode"),
             "fait": ctx.evts, "erreurs": ctx.errs}
    lieu.ajouter_ligne(lieu.arch(ctx.root, "registre", debut.strftime("%Y-%m") + ".jsonl"), ligne)


def client(conf):
    if os.environ.get("INCONSCIEL_SIMULE") == "1":
        from .modeles import ClientSimule
        crash = os.environ.get("INCONSCIEL_CRASH_AU_APPEL")
        return ClientSimule(graine=int(os.environ.get("INCONSCIEL_GRAINE_SIMULEE", "0")),
                            crash_au_appel=int(crash) if crash else None)
    from .modeles import ClientAnthropic, ClientInfomaniak, ClientDouble
    voulus = {conf["cadre"]["modeles"][v].get("fournisseur", "anthropic") for v in ("analysant", "analyste")}
    fabriques = {"anthropic": lambda: ClientAnthropic(conf), "infomaniak": lambda: ClientInfomaniak(conf)}
    return ClientDouble(conf, {f: fabriques[f]() for f in voulus})


def main() -> int:
    root = lieu.racine()
    restaure = depot.restaurer(root)
    conf = lieu.config(root)
    horloge = depuis_env()
    debut = horloge.maintenant()
    ctx = None
    code = 0
    try:
        ctx = Contexte(root, conf, horloge, client(conf))
        if restaure:
            ctx.evenement(restaure)
        executer(ctx)
    except Exception as e:  # noqa — tout est consigné, rien n'est perdu
        code = 1
        if ctx is None:
            ctx = Contexte.__new__(Contexte)
            ctx.root, ctx.conf, ctx.horloge, ctx.etat = root, conf, horloge, \
                (lieu.lire(lieu.arch(root, "etat.json"), {}) or {})
            ctx.evts, ctx.errs, ctx.commit = [], [], os.environ.get("GITHUB_SHA")
        ctx.erreur("%s: %s" % (type(e).__name__, e))
        ctx.erreur(traceback.format_exc()[-1500:])
    try:
        from . import rendu
        rendu.rendre(root)
    except Exception as e:  # noqa
        code = 1
        ctx.erreur("rendu : %s" % e)
    registre(ctx, debut)
    if ctx.errs:
        code = code or (1 if any("GEL" in x or "Error" in x for x in ctx.errs) else 0)
    if ctx.etat.get("seance_en_cours"):
        depot.sauver_bloc(root, "exécution %s (séance en cours)" % debut.strftime("%Y-%m-%d %H:%M"))
    else:
        err = depot.sauver_fin(root, "exécution %s" % debut.strftime("%Y-%m-%d %H:%M"))
        if err:
            print("sauvegarde : " + err, file=sys.stderr)
            code = 1
    for x in ctx.evts:
        print("· " + x)
    for x in ctx.errs:
        print("! " + x, file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
