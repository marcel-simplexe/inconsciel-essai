# -*- coding: utf-8 -*-
"""La mémoire de l'analysant : ce qu'il retient, et son érosion.

Coupe mécanique emboîtée : à la création d'un souvenir, chaque mot reçoit un rang tiré
au hasard une fois pour toutes (graine archivée). À chaque réduction, on garde les mots
de plus haut rang, dans leur ordre d'origine. La longueur diminue de moitié à chaque
demi-vie, jusqu'au plancher. Toutes les versions sont archivées."""
from __future__ import annotations
import datetime as dt
import glob
import math
import random
import secrets
from . import lieu
from . import texte as T


def _chemin(root, sid):
    return lieu.arch(root, "memoire", sid + ".json")


def creer(root, sid: str, date: dt.date, texte: str, graine: int | None = None) -> dict:
    mots = T.mots_bruts(texte)
    graine = secrets.randbits(63) if graine is None else graine
    rng = random.Random(graine)
    rangs = list(range(len(mots)))
    rng.shuffle(rangs)
    s = {"id": sid, "date": date.isoformat(), "texte": texte, "graine": graine,
         "mots": mots, "rangs": rangs,
         "versions": [{"date": date.isoformat(), "mots": len(mots), "texte": " ".join(mots)}]}
    lieu.ecrire(_chemin(root, sid), s)
    return s


def taille(n: int, age_jours: float, demi_vie: float, plancher: int,
           part_rapide: float = 0.0, constante_rapide: float = 1.0) -> int:
    """Le nombre de mots qui restent : une part s'efface vite (exponentielle), le reste
    de moitié à chaque demi-vie ; jamais moins que le plancher."""
    if n == 0:
        return 0
    a = max(age_jours, 0)
    f = part_rapide * math.exp(-a / constante_rapide) + (1 - part_rapide) * 0.5 ** (a / demi_vie)
    return max(min(plancher, n), min(n, round(n * f)))


def garder(mots: list[str], rangs: list[int], k: int) -> str:
    if k >= len(mots):
        return " ".join(mots)
    seuil = sorted(rangs, reverse=True)[k - 1] if k > 0 else len(mots)
    return " ".join(m for m, r in zip(mots, rangs) if r >= seuil)


def tous(root) -> list[dict]:
    out = [lieu.lire(c) for c in glob.glob(lieu.arch(root, "memoire", "*.json"))]
    return sorted(out, key=lambda s: (s["date"], s["id"]))


def eroder(root, conf, date: dt.date, detail: bool = False) -> list:
    """Met à jour chaque souvenir pour la date donnée ; rend les textes (ou, avec detail,
    les couples (souvenir, texte)), du plus ancien au plus récent."""
    m = conf["cadre"]["memoire"]
    out = []
    for s in tous(root):
        age = (date - dt.date.fromisoformat(s["date"])).days
        k = taille(len(s["mots"]), age, float(m["demi_vie_jours"]), int(m["plancher_mots"]),
                   float(m.get("part_rapide", 0.0)), float(m.get("constante_rapide_jours", 1.0)))
        if k != s["versions"][-1]["mots"]:
            s["versions"].append({"date": date.isoformat(), "mots": k,
                                  "texte": garder(s["mots"], s["rangs"], k)})
            lieu.ecrire(_chemin(root, s["id"]), s)
        if s["versions"][-1]["texte"]:
            out.append((s, s["versions"][-1]["texte"]) if detail else s["versions"][-1]["texte"])
    return out


def reminiscence(root, conf, etat, sid: str, date: dt.date, items: list) -> list[str]:
    """Parfois, un souvenir ancien remonte : pour cette séance seulement, il revient dans
    l'une de ses versions passées, moins érodée (une version qui a vraiment existé :
    rien n'est recomposé), puis replonge. Décidé une fois par séance (graine archivée)."""
    import hashlib
    ch = lieu.arch(root, "reminiscence", sid + ".json")
    r = lieu.lire(ch)
    if r is None:
        p = conf["cadre"]["memoire"].get("reminiscence") or {}
        g = int(hashlib.sha256(("%d:reminiscence:%s" % (etat["graine"], sid)).encode()).hexdigest()[:16], 16)
        rng = random.Random(g)
        r = {"seance": sid, "graine": g, "remonte": False, "souvenir": None, "version": None}
        anciens = [(s, t) for s, t in items
                   if (date - dt.date.fromisoformat(s["date"])).days >= int(p.get("age_min_jours", 7))
                   and any(v["mots"] > s["versions"][-1]["mots"] for v in s["versions"])]
        if anciens and rng.random() < float(p.get("probabilite", 0.0)):
            s, _t = rng.choice(anciens)
            plus = [v for v in s["versions"] if v["mots"] > s["versions"][-1]["mots"]]
            v = rng.choice(plus)
            r.update(remonte=True, souvenir=s["id"], version=v["date"], mots=v["mots"],
                     mots_actuels=s["versions"][-1]["mots"], texte=v["texte"])
        lieu.ecrire(ch, r)
    return [r["texte"] if (r["remonte"] and s["id"] == r["souvenir"]) else t for s, t in items]
