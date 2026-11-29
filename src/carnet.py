# -*- coding: utf-8 -*-
"""Le carnet de l'analyste. Le carnet en cours est relu en entier. Quand il est plein
(environ 11 000 mots), il est fermé, un carnet neuf est ouvert, et tous les carnets
anciens sont réduits d'un coup, d'un facteur fort tiré au hasard (graine archivée), par
la même coupe emboîtée que la mémoire. Archivé, jamais publié, jamais montré à
l'analysant. Chaque analyste a ses propres carnets."""
from __future__ import annotations
import datetime as dt
import random
import re
import secrets
from . import lieu
from . import texte as T
from . import memoire as M


def _slug(modele: str) -> str:
    return re.sub(r"[^a-z0-9.-]+", "-", modele.lower())


def chemin(root, analyste: str) -> str:
    return lieu.arch(root, "carnets", _slug(analyste) + ".json")


def charger(root, analyste: str) -> dict:
    c = lieu.lire(chemin(root, analyste))
    if c is None:
        c = {"analyste": analyste, "carnets": [{"numero": 1, "ouvert": None, "ferme": None,
                                                "entrees": [], "garde": None, "reductions": []}]}
    return c


def _mots_et_rangs(carnet):
    mots, rangs = [], []
    for e in carnet["entrees"]:
        mots += e["mots"]
        rangs += e["rangs"]
    return mots, rangs


def ajouter(root, conf, analyste: str, date: dt.date, sid: str, texte: str) -> dict:
    c = charger(root, analyste)
    cur = c["carnets"][-1]
    if cur["ouvert"] is None:
        cur["ouvert"] = date.isoformat()
    graine = secrets.randbits(63)
    mots = T.mots_bruts(texte)
    rng = random.Random(graine)
    rangs = [rng.random() for _ in mots]
    cur["entrees"].append({"date": date.isoformat(), "seance": sid, "texte": texte,
                           "mots": mots, "rangs": rangs, "graine": graine})
    evt = None
    p = conf["cadre"]["carnet"]
    total = sum(len(e["mots"]) for e in cur["entrees"])
    if total >= int(p["mots_par_carnet"]):
        cur["ferme"] = date.isoformat()
        g = secrets.randbits(63)
        facteur = random.Random(g).uniform(float(p["facteur_min"]), float(p["facteur_max"]))
        for ancien in c["carnets"]:
            ms, rs = _mots_et_rangs(ancien)
            k0 = len(ms) if ancien["garde"] is None else ancien["garde"]
            k = max(min(int(p["plancher_mots"]), len(ms)), int(k0 / facteur))
            ancien["garde"] = k
            ancien["reductions"].append({"date": date.isoformat(), "facteur": round(facteur, 3),
                                         "graine": g, "garde": k, "texte": _garder(ms, rs, k)})
        c["carnets"].append({"numero": cur["numero"] + 1, "ouvert": None, "ferme": None,
                             "entrees": [], "garde": None, "reductions": []})
        evt = "carnet %d plein (%d mots) : carnet %d ouvert ; anciens réduits d'un facteur %.2f" % (
            cur["numero"], total, cur["numero"] + 1, facteur)
    lieu.ecrire(chemin(root, analyste), c)
    return {"evenement": evt}


def _garder(mots, rangs, k):
    if k >= len(mots):
        return " ".join(mots)
    seuil = sorted(rangs, reverse=True)[k - 1] if k > 0 else 2.0
    return " ".join(m for m, r in zip(mots, rangs) if r >= seuil)


def rendre(root, analyste: str, et: dict, fmt_date) -> str:
    """Le texte des carnets, tel que l'analyste le relit."""
    c = charger(root, analyste)
    a = et["analyste"]
    parts = []
    anciens = [x for x in c["carnets"][:-1] if x["reductions"]]
    if anciens:
        parts.append(a["anciens_carnets"])
        for x in anciens:
            parts.append(a["carnet_numero"].format(n=x["numero"]) + "\n" + x["reductions"][-1]["texte"])
    cur = c["carnets"][-1]
    parts.append(a["carnet_en_cours"])
    if cur["entrees"]:
        parts.append("\n\n".join(a["entree_date"].format(date=fmt_date(e["date"])) + "\n" + e["texte"]
                                 for e in cur["entrees"]))
    else:
        parts.append(a["carnet_vide"])
    return "\n\n".join(parts)
