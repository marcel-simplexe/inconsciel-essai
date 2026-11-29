#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""essai.py — l'essai à blanc simulé : une cure entière, sur plusieurs semaines, avec
une horloge simulée et des modèles imités (aucun appel à l'API, aucun coût).

    python tools/essai.py --semaines 6 [--depart 2027-01-01] [--pannes] [--ecrire]

La simulation tourne dans un dossier temporaire (copie du dépôt) : l'archive réelle
n'est jamais touchée. Elle exécute la machine à chaque heure programmée, injecte des
morts d'exécution et des pannes de l'API si --pannes, puis vérifie les règles : trois
séances par semaine du lundi au samedi entre 9 h et 20 h, pas de coupure avant dix
minutes, arrêt à quarante, une interprétation au plus, reprise des séances
interrompues, absences consignées, mémoire et carnets tenus. Elle rend un rapport ;
avec --ecrire, il est déposé dans essais/."""
from __future__ import annotations
import argparse
import datetime as dt
import glob
import os
import random
import shutil
import sys
import tempfile
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import lieu, machine, agenda as A             # noqa: E402
from src.horloge import HorlogeSimulee, PARIS, hhmm_minutes  # noqa: E402
from src.modeles import ClientSimule, CrashSimule       # noqa: E402
import tools.armer as armer                             # noqa: E402


def copier(src, dst):
    for d in ("src", "prompts", "tools"):
        shutil.copytree(os.path.join(src, d), os.path.join(dst, d))
    shutil.copy(os.path.join(src, "config.yaml"), dst)
    os.makedirs(os.path.join(dst, "archive"))
    os.makedirs(os.path.join(dst, "docs"))


def simuler(root, depart: dt.date, semaines: int, pannes: bool, graine: int = 7, mode="oeuvre"):
    os.environ.pop("INCONSCIEL_GIT", None)
    os.environ["INCONSCIEL_MONDE_SIMULE"] = "1"
    conf = lieu.config(root)
    h = HorlogeSimulee(dt.datetime.combine(depart - dt.timedelta(days=1), dt.time(12, 0), PARIS))
    if mode == "oeuvre":
        conf_o = conf["cadre"]["oeuvre"]
        armer.armer(root, "oeuvre", h, premiere=(depart + dt.timedelta(days=1)).isoformat(), graine=graine)
        etat = lieu.lire(lieu.arch(root, "etat.json"))
        etat["lancement"] = depart.isoformat()
        lieu.ecrire(lieu.arch(root, "etat.json"), etat)
    rng = random.Random(graine)
    client = ClientSimule(graine=graine, horloge=h,
                          panne_passagere=0.03 if pannes else 0.0, refus_api=0.002 if pannes else 0.0)
    morts, executions = 0, 0
    jour = depart
    fin = depart + dt.timedelta(weeks=semaines)
    while jour < fin:
        for heure_utc in range(6, 22):                       # cron « 17 6-21 * * * » (UTC)
            t = dt.datetime(jour.year, jour.month, jour.day, heure_utc, 17, tzinfo=dt.timezone.utc)
            t = t + dt.timedelta(minutes=rng.choice([0, 0, 5, 20, 45, 70]))   # retards de GitHub
            if t.astimezone(PARIS) < h.maintenant():
                continue                                      # une exécution encore en cours : file d'attente
            h.t = t.astimezone(PARIS)
            if pannes and rng.random() < 0.04:
                client.crash_au_appel = client.appels + rng.randint(1, 30)
            ctx = machine.Contexte(root, conf, h, client)
            executions += 1
            try:
                machine.executer(ctx)
            except CrashSimule:
                morts += 1
                client.crash_au_appel = None
                continue
            machine.registre(ctx, t.astimezone(PARIS))
        jour += dt.timedelta(days=1)
    return {"executions": executions, "morts": morts}


def verifier(root):
    conf = lieu.config(root)
    c = conf["cadre"]
    viol = []
    agendas = [lieu.lire(x) for x in sorted(glob.glob(lieu.arch(root, "agenda", "*.json")))]
    for ag in agendas:
        ss = [s for s in ag["seances"] if not s.get("forcee")]
        if not any(s.get("premiere") for s in ss):
            if len(ss) != c["agenda"]["seances_par_semaine"]:
                viol.append("semaine %s : %d séances" % (ag["semaine"], len(ss)))
            if len({s["date"] for s in ss}) != len(ss):
                viol.append("semaine %s : jours non distincts" % ag["semaine"])
        for s in ss:
            if dt.date.fromisoformat(s["date"]).weekday() == 6:
                viol.append("%s : un dimanche" % s["id"])
            if not s["heure"].endswith(":00"):
                viol.append("%s : heure annoncée non ronde" % s["id"])
            deb = A.debut_affichage(s)
            m = deb.hour * 60 + deb.minute
            if not any(a <= m <= b for a, b in A.fenetres(conf)):
                viol.append("%s : démarrage hors fenêtre" % s["id"])
            if s["production"]["date"] != (dt.date.fromisoformat(s["date"]) - dt.timedelta(days=1)).isoformat() \
                    or s["production"]["heure"] != s["heure"]:
                viol.append("%s : production autre que la veille à la même heure" % s["id"])
            if s["statut"] not in ("tenue", "absente", "prevue"):
                viol.append("%s : statut %s" % (s["id"], s["statut"]))
    seances = [lieu.lire(x) for x in sorted(glob.glob(lieu.arch(root, "seances", "*", "*.json")))]
    for S in seances:
        f = S.get("fin") or {}
        d = f.get("temps_min", 0)
        if f.get("type") in ("coupure", "coupure_sur") and d < c["temps"]["minimum_min"]:
            viol.append("%s : coupure à %.1f min" % (S["id"], d))
        if d > c["temps"]["maximum_min"] + 1e-6 and f.get("type") != "interrompue":
            viol.append("%s : durée %.2f > %d" % (S["id"], d, c["temps"]["maximum_min"]))
        if S["interpretations"] > c["seance"]["interpretations_max"]:
            viol.append("%s : %d interprétations" % (S["id"], S["interpretations"]))
        if S["statut"] != "close":
            viol.append("%s : statut %s" % (S["id"], S["statut"]))
        debut = dt.datetime.fromisoformat(S["executions"][0])
        if debut < A.moment(S["production"]["date"], S["production"]["heure"]):
            viol.append("%s : produite avant son heure" % S["id"])
        fin_parole = dt.datetime.fromisoformat((S.get("fin") or {}).get("a", S["executions"][0]))
        if f.get("type") != "interrompue" and fin_parole.timestamp() * 1000 > S["affichage_ms"]:
            viol.append("%s : parole finie après l'heure d'affichage" % S["id"])
        from src import rendu
        ev, fin_ms = rendu.evenements(S, conf)
        t0 = dt.datetime.fromtimestamp(S["affichage_ms"] / 1000, PARIS)
        lim = (A.fin_de_fenetre(conf, S["heure_prevue"]) * 60 - (t0.hour * 3600 + t0.minute * 60 + t0.second)) * 1000
        if fin_ms > lim + 1:
            viol.append("%s : affichage plus long que sa fenêtre (%d ms)" % (S["id"], fin_ms))
        for t in S["tours"]:
            b = t.get("analyste") or {}
            if b.get("action") in ("COUPURE", "COUPURE SUR") and t.get("temps_min", 99) < c["temps"]["minimum_min"] - 1:
                pass
            if not t["analysant"]["integral"].startswith(t["analysant"]["entendu"][:20]):
                viol.append("%s bloc %d : entendu ≠ début de l'intégral" % (S["id"], t["n"]))
    return viol, agendas, seances


def rapport(root, stats, semaines, pannes):
    viol, agendas, seances = verifier(root)
    fins = Counter((S.get("fin") or {}).get("type") for S in seances)
    actions = Counter(t["analyste"]["action"] for S in seances for t in S["tours"] if t.get("analyste"))
    ecarts = Counter(t["analyste"]["ecart"] for S in seances for t in S["tours"]
                     if t.get("analyste") and t["analyste"].get("ecart"))
    durees = [S["fin"]["temps_min"] for S in seances if S.get("fin") and "temps_min" in S["fin"]]
    reprises = sum(max(0, len(S["executions"]) - 1) for S in seances)
    absences = sum(1 for ag in agendas for s in ag["seances"] if s["statut"] == "absente")
    carnets = lieu.lire(glob.glob(lieu.arch(root, "carnets", "*.json"))[0]) if glob.glob(lieu.arch(root, "carnets", "*.json")) else None
    mem = [lieu.lire(x) for x in glob.glob(lieu.arch(root, "memoire", "*.json"))]
    nuits = [lieu.lire(x) for x in sorted(glob.glob(lieu.arch(root, "nuit", "*.json")))]
    rems = [lieu.lire(x) for x in sorted(glob.glob(lieu.arch(root, "reminiscence", "*.json")))]
    mem_tot = sum(m["versions"][-1]["mots"] for m in mem)
    L = ["# Essai à blanc simulé", "",
         "Semaines simulées : %d. Pannes injectées : %s." % (semaines, "oui" if pannes else "non"),
         "Exécutions : %d, dont %d mortes en cours de route (reprises ensuite)." % (stats["executions"], stats["morts"]),
         "", "## Séances", "",
         "Tenues : %d. Absences : %d. Reprises après interruption : %d." % (len(seances), absences, reprises),
         "Durées (min) : %s" % (("min %.1f · moyenne %.1f · max %.1f" % (min(durees), sum(durees) / len(durees), max(durees))) if durees else "—"),
         "Blocs par séance : %s" % (("moyenne %.1f" % (sum(len(S["tours"]) for S in seances) / len(seances))) if seances else "—"),
         "", "Fins : " + ", ".join("%s %d" % (k, v) for k, v in fins.most_common()),
         "", "Actions de l'analyste : " + ", ".join("%s %d" % (k, v) for k, v in actions.most_common()),
         "", "Écarts au contrat : " + (", ".join("%s (%d)" % (k, v) for k, v in ecarts.most_common()) or "aucun"),
         "", "## Mémoire et carnet", "",
         "Souvenirs : %d ; mots rendus à l'analysant à la dernière séance : %d." % (len(mem), mem_tot),
         "Carnets de l'analyste : %s." % (len(carnets["carnets"]) if carnets else 0),
         "Réminiscences : %d sur %d séances." % (sum(1 for r in rems if r.get("remonte")), len(rems)),
         "Nuits passées : %d sur %d séances ; mots glissés (ciel et actualité) : %s." % (
             sum(1 for n in nuits if n.get("passe")), len(nuits),
             ", ".join(m for n in nuits for m in n.get("mots", [])) or "aucun"),
         "", "## Règles vérifiées", ""]
    L += (["- " + v for v in viol] if viol else ["Aucune violation."])
    return "\n".join(L) + "\n", viol


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--semaines", type=int, default=6)
    ap.add_argument("--depart", default="2027-01-01")
    ap.add_argument("--pannes", action="store_true")
    ap.add_argument("--ecrire", action="store_true")
    ap.add_argument("--graine", type=int, default=7)
    a = ap.parse_args()
    reel = lieu.racine()
    with tempfile.TemporaryDirectory() as tmp:
        copier(reel, tmp)
        os.environ["INCONSCIEL_ROOT"] = tmp
        stats = simuler(tmp, dt.date.fromisoformat(a.depart), a.semaines, a.pannes, a.graine)
        txt, viol = rapport(tmp, stats, a.semaines, a.pannes)
        os.environ.pop("INCONSCIEL_ROOT")
    print(txt)
    if a.ecrire:
        os.makedirs(os.path.join(reel, "essais"), exist_ok=True)
        nom = "simulation-%s.md" % dt.date.today().isoformat()
        with open(os.path.join(reel, "essais", nom), "w", encoding="utf-8") as f:
            f.write(txt)
    return 1 if viol else 0


if __name__ == "__main__":
    sys.exit(main())
