#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""armer.py — arme la machine. EFFACE L'ARCHIVE.

    python tools/armer.py --essai  --confirmation "J EFFACE L ARCHIVE"
    python tools/armer.py --oeuvre --confirmation "J EFFACE L ARCHIVE"

--essai   préproduction : la première séance est produite à la prochaine exécution et
          affichée le lendemain à la même heure ; ensuite, trois séances par semaine.
          Le gel n'est pas vérifié : on peut régler le barème et réarmer.
--oeuvre  l'œuvre : première séance affichée le 2 janvier 2027 à une heure tirée dans
          les fenêtres, produite le 1er janvier à la même heure. Le cadre est gelé.
"""
from __future__ import annotations
import argparse
import datetime as dt
import os
import random
import secrets
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import lieu, gel, agenda, HARNAIS          # noqa: E402
from src.horloge import depuis_env                 # noqa: E402

PHRASE = "J EFFACE L ARCHIVE"


def effacer(root):
    a = os.path.join(root, "archive")
    if os.path.isdir(a):
        shutil.rmtree(a)
    os.makedirs(a)
    open(os.path.join(a, ".gitkeep"), "w").close()


def armer(root, mode, horloge, premiere=None, graine=None):
    conf = lieu.config(root)
    now = horloge.maintenant()
    graine = secrets.randbits(63) if graine is None else graine
    if mode == "essai":
        # préproduction : la première séance est produite dès la prochaine exécution,
        # et affichée le lendemain à la même heure (hors des fenêtres s'il le faut).
        lancement = now.date().isoformat()
        hm = now.strftime("%H:%M")
        d = dt.date.fromisoformat(premiere) if premiere else now.date() + dt.timedelta(days=1)
        p = {"date": d.isoformat(), "heure": hm,
             "production": {"date": (d - dt.timedelta(days=1)).isoformat(), "heure": hm}}
    else:
        o = conf["cadre"]["oeuvre"]
        lancement = o["lancement"]
        d = premiere or o["premiere_seance"]
        rp = random.Random("%d:premiere" % graine)
        h = agenda.heure_tiree(rp, conf)
        p = {"date": d, "heure": h, "decalage_min": agenda.decalage(rp, conf, h)}
        if dt.date.fromisoformat(d) < now.date():
            raise SystemExit("La date de la première séance (%s) est passée." % d)
    effacer(root)
    m = conf["cadre"]["modeles"]
    etat = {"arme": True, "mode": mode, "arme_le": now.isoformat(timespec="seconds"),
            "harnais": HARNAIS, "lancement": lancement, "premiere_seance": p, "graine": graine,
            "analysant": m["analysant"]["id"], "analyste": m["analyste"]["id"],
            "analystes": [{"id": m["analyste"]["id"], "depuis": now.isoformat(timespec="seconds"), "remplace": None}],
            "absence_a_dire": False, "seance_en_cours": None, "derniere_seance": None,
            "cure": {"terminee": False}}
    lieu.ecrire(lieu.arch(root, "etat.json"), etat)
    lieu.ecrire(lieu.arch(root, "manifeste.json"),
                {"mode": mode, "arme_le": etat["arme_le"], "harnais": HARNAIS,
                 "commit": os.environ.get("GITHUB_SHA"), "graine_maitresse": graine,
                 "empreintes": gel.empreintes(root)})
    from src import rendu
    rendu.rendre(root)
    return etat


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--essai", action="store_true")
    g.add_argument("--oeuvre", action="store_true")
    ap.add_argument("--confirmation", default="")
    ap.add_argument("--premiere", default=None, help="AAAA-MM-JJ (facultatif)")
    a = ap.parse_args()
    if a.confirmation.strip() != PHRASE:
        print("Refusé : pour armer, recopiez exactement : %s" % PHRASE)
        return 2
    root = lieu.racine()
    etat = armer(root, "essai" if a.essai else "oeuvre", depuis_env(), premiere=a.premiere or None)
    print("Armé en mode %s. Lancement : %s. Première séance : %s à %s." % (
        etat["mode"], etat["lancement"], etat["premiere_seance"]["date"], etat["premiere_seance"]["heure"]))
    print("Graine maîtresse : %d (écrite dans archive/etat.json et archive/manifeste.json)." % etat["graine"])
    from src import depot
    err = depot.sauver_fin(root, "armement (%s)" % etat["mode"])
    if err:
        print("sauvegarde : " + err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
