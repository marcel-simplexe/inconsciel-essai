# -*- coding: utf-8 -*-
"""La nuit. Avant chaque production (sauf la première), il se peut qu'une nuit passe :
une fois sur trois environ, tirée au hasard (graine archivée). Quelques mots du ciel
d'un lieu (cinq au plus), tirés d'une table fixe d'après la météo de la veille de la
production, se glissent alors, sans étiquette, parmi les restes de souvenirs de
l'analysant. Ils s'effacent vite et peuvent disparaître tout à fait : un rêve
s'oublie. Aucun modèle ici : la mesure du monde (Open-Meteo, licence CC BY 4.0) et
une table de mots.

Si la source ne répond pas, la nuit passe sans le monde, et c'est archivé."""
from __future__ import annotations
import datetime as dt
import glob
import hashlib
import json
import math
import os
import random
import time
import urllib.request

import yaml

from . import lieu

URL = ("https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
       "&daily=weather_code,temperature_2m_max,temperature_2m_min,wind_speed_10m_max,daylight_duration"
       "&timezone=Europe%2FParis&past_days=3&forecast_days=1")
LUNE_REF = dt.datetime(2000, 1, 6, 18, 14, tzinfo=dt.timezone.utc)   # une nouvelle lune
LUNAISON = 29.530588853


def _telecharger(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "Inconsciel (cadastre.neocities.org)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def recueillir(conf: dict, jour: dt.date, telecharger=None) -> dict | None:
    """La météo d'un jour passé, au lieu choisi ; None si la source ne répond pas."""
    n = conf["cadre"]["nuit"]["lieu"]
    url = URL.format(lat=n["latitude"], lon=n["longitude"])
    telecharger = telecharger or _telecharger
    for attente in (0, 5, 20):
        if attente:
            time.sleep(attente)
        try:
            d = telecharger(url)["daily"]
            i = d["time"].index(jour.isoformat())
            return {k: d[k][i] for k in d}
        except Exception:  # noqa
            continue
    return None


def phase_lune(jour: dt.date) -> float:
    t = dt.datetime(jour.year, jour.month, jour.day, 12, tzinfo=dt.timezone.utc)
    return ((t - LUNE_REF).total_seconds() / 86400.0 / LUNAISON) % 1.0


def candidats(meteo: dict | None, jour: dt.date, lex: dict) -> list[str]:
    out = []
    if meteo:
        out += lex["temps"].get(str(meteo.get("weather_code")), [])
        tmin, tmax = meteo.get("temperature_2m_min"), meteo.get("temperature_2m_max")
        vent, jourd = meteo.get("wind_speed_10m_max"), meteo.get("daylight_duration")
        if tmin is not None and tmin < 0:
            out += lex["gel"]
        if tmax is not None and tmax < 5:
            out += lex["froid"]
        if tmax is not None and tmax > 28:
            out += lex["chaleur"]
        if vent is not None and vent > 70:
            out += lex["bourrasque"]
        elif vent is not None and vent > 40:
            out += lex["vent"]
        if jourd is not None and jourd < 9.5 * 3600:
            out += lex["jour_court"]
        if jourd is not None and jourd > 15 * 3600:
            out += lex["jour_long"]
    ph = phase_lune(jour)
    if ph < 0.034 or ph > 0.966:
        out += lex["lune"]["nouvelle"]
    elif abs(ph - 0.5) < 0.034:
        out += lex["lune"]["pleine"]
    vus = []
    for m in out:
        if m not in vus:
            vus.append(m)
    return vus


# L'actualité : un seul mot commun (jamais un nom propre), le plus fréquent dans les
# titres du moment d'une source publique. On n'archive ni les titres ni les articles :
# seulement le mot, la source et l'heure.
_VIDES = set("""
avoir être faire dire aller voir savoir pouvoir vouloir venir devoir prendre trouver donner
falloir parler mettre passer croire comme comment pourquoi quand alors aussi encore toujours
jamais selon après avant depuis pendant contre entre parmi chez sans sous vers dans pour avec
leur leurs notre nôtre votre cette celui celle ceux celles ainsi autre autres même mêmes tous
toute toutes plus moins très trop peu beaucoup bien mieux tout rien personne chaque quelque
quelques plusieurs aucun aucune elle elles nous vous ils sont était étaient sera seront fait
faut peut doit veut font vont ont avait aurait serait être déjà enfin voici voilà ensemble
hier demain aujourd'hui année années mois semaine semaines jour jours fois deux trois quatre
cinq heures minutes premier première dernier dernière nouveau nouvelle nouveaux nouvelles
grand grande grands grandes petit petite selon direct vidéo photos infos info questions
""".split())


def _telecharger_texte(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Inconsciel (cadastre.neocities.org)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def mot_du_jour(conf: dict, rng: random.Random, telecharger_texte=None, deja=()) -> dict | None:
    """Un mot commun de l'actualité du moment : tiré au hasard parmi les plus fréquents
    des titres, en écartant ceux des dernières nuits (un mot différent chaque nuit, de la
    même source : une rumination)."""
    import re
    import xml.etree.ElementTree as ET
    from urllib.parse import urljoin
    a = conf["cadre"]["nuit"].get("actualite") or {}
    telecharger_texte = telecharger_texte or _telecharger_texte

    def flux(url, profondeur=0):
        """Le flux de titres d'une adresse : un flux RSS ou Atom, ou une page d'accueil
        dont on suit le lien vers son flux."""
        texte = telecharger_texte(url)
        try:
            racine = ET.fromstring(texte)
            titres = [e.text or "" for e in racine.iter() if str(e.tag).endswith("title")]
            if len(titres) > 1:
                return url, titres[1:]                  # le premier est le nom du flux
        except ET.ParseError:
            pass
        if profondeur == 0:
            m = re.search(r'<link[^>]+type="application/(?:rss|atom)\+xml"[^>]*>', texte, re.I)
            if m:
                h = re.search(r'href="([^"]+)"', m.group(0))
                if h:
                    return flux(urljoin(url, h.group(1)), 1)
        raise ValueError("aucun flux")

    for adresse in a.get("sources", []):
        try:
            url, titres = flux(adresse)
        except Exception:  # noqa
            continue
        compte = {}
        for titre in titres:
            mots = re.findall(r"[\w'’-]+", titre)
            for i, m in enumerate(mots):
                if i == 0 or not m[:1].islower():                 # ni début de titre, ni nom propre
                    continue
                m = m.replace("’", "'").split("'")[-1]
                if len(m) >= 5 and m.isalpha() and m not in _VIDES:
                    compte[m] = compte.get(m, 0) + 1
        if compte:
            n = int(a.get("parmi_les_plus_frequents", 10))
            rangs = sorted(compte, key=lambda m: (-compte[m], m))
            frais = [m for m in rangs if m not in set(deja)]
            pool = (frais or rangs)[:n]
            mot = rng.choice(pool)
            return {"source": url, "mot": mot, "titres_lus": len(titres), "parmi": pool}
    return None


def _chemin(root, sid):
    return lieu.arch(root, "nuit", sid + ".json")


def preparer(root: str, conf: dict, etat: dict, S: dict, telecharger=None, telecharger_texte=None) -> dict:
    """La nuit qui précède une séance (sauf la première). Écrite une fois pour toutes."""
    ch = _chemin(root, S["id"])
    n = lieu.lire(ch)
    if n is not None:
        return n
    p = conf["cadre"]["nuit"]
    g = int(hashlib.sha256(("%d:nuit:%s" % (etat["graine"], S["id"])).encode()).hexdigest()[:16], 16)
    rng = random.Random(g)
    prod = dt.date.fromisoformat((S.get("production") or {}).get("date") or S["date"])
    jour_monde = prod - dt.timedelta(days=1)
    n = {"seance": S["id"], "date": S["date"], "jour_du_monde": jour_monde.isoformat(),
         "lieu": p["lieu"], "graine": g, "passe": rng.random() < float(p["probabilite"]),
         "meteo": None, "candidats": [], "mots": [], "rangs": [], "cibles": [], "positions": [],
         "versions": []}
    if n["passe"]:
        with open(os.path.join(root, "prompts", "nuit-lexique.yaml"), encoding="utf-8") as f:
            lex = yaml.safe_load(f)
        n["meteo"] = recueillir(conf, jour_monde, telecharger)
        n["source"] = "Open-Meteo (CC BY 4.0)" if n["meteo"] else "indisponible : la nuit passe sans le monde"
        n["candidats"] = candidats(n["meteo"], jour_monde, lex)
        k = min(len(n["candidats"]), rng.randint(1, int(p["mots_max"]))) if n["candidats"] else 0
        n["mots"] = rng.sample(n["candidats"], k)
        if p.get("actualite"):
            k_ev = int(p["actualite"].get("eviter_derniers", 7))
            passees = sorted((lieu.lire(c) or {} for c in glob.glob(lieu.arch(root, "nuit", "*.json"))),
                             key=lambda x: x.get("date", ""))
            deja = [x["actualite"]["mot"] for x in passees if x.get("actualite")][-k_ev:]
            n["actualite"] = mot_du_jour(conf, rng, telecharger_texte, deja)
            n["actualite_lue_le"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
            if n["actualite"]:
                n["mots"].append(n["actualite"]["mot"])
        n["rangs"] = [rng.random() for _ in n["mots"]]
        n["cibles"] = [rng.random() for _ in n["mots"]]
        n["positions"] = [rng.random() for _ in n["mots"]]
    lieu.ecrire(ch, n)
    return n


def meler(root: str, conf: dict, date: dt.date, souvenirs: list[str]) -> list[str]:
    """Glisse les traces des nuits passées parmi les souvenirs, telles qu'il en reste à
    cette date (oubli exponentiel, sans plancher). Chaque version est archivée."""
    tau = float(conf["cadre"]["nuit"]["constante_oubli_jours"])
    out = [s.split() for s in souvenirs]
    for ch in sorted(glob.glob(lieu.arch(root, "nuit", "*.json"))):
        n = lieu.lire(ch)
        if not n or not n.get("mots"):
            continue
        age = (date - dt.date.fromisoformat(n["date"])).days
        if age < 0:
            continue
        k = int(round(len(n["mots"]) * math.exp(-age / tau)))
        if not n["versions"] or n["versions"][-1]["mots"] != k:
            n["versions"].append({"date": date.isoformat(), "mots": k})
            lieu.ecrire(ch, n)
        if k <= 0:
            continue
        seuil = sorted(n["rangs"], reverse=True)[k - 1]
        for m, r, c, pos in zip(n["mots"], n["rangs"], n["cibles"], n["positions"]):
            if r < seuil:
                continue
            if not out:
                out.append([])
            cible = out[min(len(out) - 1, int(c * len(out)))]
            cible.insert(int(pos * (len(cible) + 1)), m)
    return [" ".join(x) for x in out if x]


def actualite_simulee(url: str) -> str:
    """Pour l'essai simulé et les tests : un flux de titres imité."""
    titres = ["L'Écho", "La réforme des retraites en débat", "Le froid gagne la région",
              "Une grève dans les transports", "La grève continue à Lyon", "Paris accueille un sommet",
              "Les foires du canton reprennent", "Un orage sur les étangs de la Brenne"]
    return "<rss><channel>" + "".join("<item><title>%s</title></item>" % t for t in titres) + "</channel></rss>"


def monde_simule(url: str) -> dict:
    """Pour l'essai simulé et les tests : une météo imitée, déterministe, sans réseau."""
    d0 = dt.date(2026, 1, 1)
    jours = [d0 + dt.timedelta(days=i) for i in range(365 * 3)]
    codes = [0, 1, 2, 3, 45, 51, 61, 63, 71, 80, 95]
    out = {"time": [], "weather_code": [], "temperature_2m_max": [], "temperature_2m_min": [],
           "wind_speed_10m_max": [], "daylight_duration": []}
    for j in jours:
        r = random.Random(j.toordinal())
        hiver = math.cos((j.timetuple().tm_yday - 15) / 365.25 * 2 * math.pi)
        out["time"].append(j.isoformat())
        out["weather_code"].append(r.choice(codes))
        tmax = 15 - 10 * hiver + r.uniform(-5, 5)
        out["temperature_2m_max"].append(round(tmax, 1))
        out["temperature_2m_min"].append(round(tmax - r.uniform(4, 10), 1))
        out["wind_speed_10m_max"].append(round(r.uniform(5, 80), 1))
        out["daylight_duration"].append(round((12.2 - 3.8 * hiver) * 3600))
    return {"daily": out}
