# -*- coding: utf-8 -*-
"""L'agenda. Chaque semaine, trois jours distincts du lundi au samedi, et pour chacun
une heure d'AFFICHAGE, tirée dans les fenêtres (8 h - 10 h, 17 h - 21 h) de sorte que
toute la séance y tienne. La séance est PRODUITE la veille, à la même heure : le jour
de référence de la séance (archive, page, carnet, mémoire) est toujours celui de
l'affichage.

Le tirage dépend d'une graine maîtresse (fixée à l'armement) et du numéro de la
semaine ; il est écrit dans le dépôt la veille du premier jour possible de production,
c'est-à-dire au premier passage du dimanche qui précède la semaine (une séance du lundi
est produite le dimanche). Toute exécution peut le recalculer à l'identique."""
from __future__ import annotations
import datetime as dt
import hashlib
import random
from . import lieu
from .horloge import hhmm_minutes, PARIS


def lundi(d: dt.date) -> dt.date:
    return d - dt.timedelta(days=d.weekday())


def cle(l: dt.date) -> str:
    y, w, _ = l.isocalendar()
    return "%04d-S%02d" % (y, w)


def graine_semaine(graine: int, l: dt.date) -> int:
    h = hashlib.sha256(("%d:%s" % (graine, cle(l))).encode()).hexdigest()
    return int(h[:16], 16)


def moment(date_iso: str, hhmm: str) -> dt.datetime:
    """Une date et une heure de Paris, changement d'heure compris."""
    d = dt.date.fromisoformat(date_iso)
    h, m = hhmm.split(":")
    return dt.datetime(d.year, d.month, d.day, int(h), int(m), tzinfo=PARIS)


def fenetres(conf: dict) -> list[tuple[int, int]]:
    """Les intervalles (en minutes) où une séance peut COMMENCER à s'afficher, pour
    qu'elle tienne tout entière dans sa fenêtre."""
    ag = conf["cadre"]["agenda"]
    duree = int(conf["cadre"]["temps"]["maximum_min"])
    return [(hhmm_minutes(a), hhmm_minutes(b) - duree) for a, b in ag["fenetres_affichage"]]


def heures_rondes(conf: dict) -> list[int]:
    """Les heures rondes (en minutes) qu'on peut annoncer : même décalée au plus tard,
    la séance doit tenir dans sa fenêtre."""
    ag = conf["cadre"]["agenda"]
    d = int(ag.get("decalage_max_min", 0))
    out = []
    for a, b in fenetres(conf):
        h = -(-a // 60) * 60
        while h + d <= b:
            out.append(h)
            h += 60
    return out


def decalage(rng: random.Random, conf: dict, heure: str) -> int:
    """Le démarrage réel autour de l'heure annoncée : quelques minutes d'avance ou de
    retard, sans sortir de la fenêtre."""
    d = int(conf["cadre"]["agenda"].get("decalage_max_min", 0))
    m = hhmm_minutes(heure)
    k = rng.randint(-d, d)
    for a, b in fenetres(conf):
        if a - d <= m <= b + d:
            k = max(a - m, min(b - m, k))
    return k


def fin_de_fenetre(conf: dict, hhmm: str) -> int:
    m = hhmm_minutes(hhmm)
    for a, b in conf["cadre"]["agenda"]["fenetres_affichage"]:
        if hhmm_minutes(a) <= m <= hhmm_minutes(b):
            return hhmm_minutes(b)
    return m + int(conf["cadre"]["temps"]["maximum_min"])


def heure_tiree(rng: random.Random, conf: dict) -> str:
    """Une heure ronde d'annonce, tirée uniformément parmi celles qui conviennent."""
    m = rng.choice(heures_rondes(conf))
    return "%02d:%02d" % (m // 60, m % 60)


def _entree(date_aff: dt.date, heure: str, decalage_min: int = 0, **extra) -> dict:
    prod = date_aff - dt.timedelta(days=1)
    e = {"date": date_aff.isoformat(), "heure": heure, "decalage_min": decalage_min,
         "production": {"date": prod.isoformat(), "heure": heure}}
    e.update(extra)
    return e


def tirer(etat: dict, conf: dict, l: dt.date) -> list[dict]:
    p = etat["premiere_seance"]
    dp = dt.date.fromisoformat(p["date"])
    if l < lundi(dp):
        return []
    if l == lundi(dp):
        e = _entree(dp, p["heure"], p.get("decalage_min", 0), premiere=True)
        if p.get("production"):
            e["production"] = dict(p["production"])
        return [e]
    ag = conf["cadre"]["agenda"]
    rng = random.Random(graine_semaine(etat["graine"], l))
    jours = sorted(rng.sample(list(ag["jours"]), ag["seances_par_semaine"]))
    out = []
    for j in jours:
        h = heure_tiree(rng, conf)
        out.append(_entree(l + dt.timedelta(days=j), h, decalage(rng, conf, h)))
    return out


def chemin(root, l: dt.date) -> str:
    return lieu.arch(root, "agenda", cle(l) + ".json")


def _assurer_semaine(root, etat, conf, l: dt.date, maintenant: dt.datetime) -> dict:
    ch = chemin(root, l)
    ag = lieu.lire(ch)
    if ag is None:
        seances = tirer(etat, conf, l)
        for s in seances:
            s["id"] = s["date"] + "-" + s["heure"].replace(":", "")
            s["statut"] = "prevue"
        ag = {"semaine": cle(l), "lundi": l.isoformat(),
              "graine": graine_semaine(etat["graine"], l), "graine_maitresse": etat["graine"],
              "tire_le": maintenant.isoformat(timespec="seconds"), "seances": seances}
        lieu.ecrire(ch, ag)
    return ag


def assurer(root, etat, conf, maintenant: dt.datetime) -> dict:
    """L'agenda de la semaine en cours, et celui de la semaine suivante dès le dimanche
    (les séances du lundi se produisent le dimanche)."""
    ag = _assurer_semaine(root, etat, conf, lundi(maintenant.date()), maintenant)
    demain = maintenant.date() + dt.timedelta(days=1)
    if lundi(demain) != lundi(maintenant.date()):
        _assurer_semaine(root, etat, conf, lundi(demain), maintenant)
    return ag


def toutes(root) -> list[tuple[str, dict]]:
    import glob
    out = []
    for ch in sorted(glob.glob(lieu.arch(root, "agenda", "*.json"))):
        out.append((ch, lieu.lire(ch)))
    return out


def marquer(root, id_seance: str, statut: str, **extra) -> None:
    for ch, ag in toutes(root):
        for s in ag["seances"]:
            if s["id"] == id_seance:
                s["statut"] = statut
                s.update(extra)
                lieu.ecrire(ch, ag)
                return


def debut_production(e: dict) -> dt.datetime:
    return moment(e["production"]["date"], e["production"]["heure"])


def debut_affichage(e: dict) -> dt.datetime | None:
    """L'heure d'affichage ; None pour une séance forcée (affichée dès qu'elle est produite)."""
    if e.get("forcee"):
        return None
    return moment(e["date"], e["heure"]) + dt.timedelta(minutes=int(e.get("decalage_min", 0)))


def ajouter_forcee(root, etat, conf, maintenant: dt.datetime) -> dict:
    """Préproduction : une séance produite tout de suite, affichée dès qu'elle est finie."""
    ag = assurer(root, etat, conf, maintenant)
    hm = maintenant.strftime("%H:%M")
    s = {"date": maintenant.date().isoformat(), "heure": hm, "forcee": True,
         "production": {"date": maintenant.date().isoformat(), "heure": hm},
         "id": maintenant.date().isoformat() + "-" + hm.replace(":", "") + "-f", "statut": "prevue"}
    ag["seances"].append(s)
    lieu.ecrire(chemin(root, lundi(maintenant.date())), ag)
    return s
