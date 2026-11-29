#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""previol.py — le pré-vol. N'écrit rien dans l'archive.

Vérifie : les secrets de chaque fournisseur (sans jamais les afficher), leurs
catalogues et la présence des deux modèles de la cure, un appel minuscule à chacun
(sauf --sans-appel) et, pour l'analysant, que la pensée brute est bien rendue, les textes, la
configuration, le gel, le rendu de la page, l'heure de Paris."""
from __future__ import annotations
import argparse
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import lieu, gel                    # noqa: E402
from src.horloge import Horloge              # noqa: E402

OK, KO = "[ ok ]", "[FAIL]"
echecs = []


def dire(bon, msg):
    print(("  %s " % (OK if bon else KO)) + msg)
    if not bon:
        echecs.append(msg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sans-appel", action="store_true")
    a = ap.parse_args()
    root = lieu.racine()
    print("Inconsciel — pré-vol")
    conf = lieu.config(root)
    dire(True, "config.yaml lisible")
    for f in ["doctrine.md", "conduite.md", "contrat.md", "carnet.md", "ouverture-premiere.md",
              "ouverture-absence.md", "analysant-cadre.md", "analysant-souvenirs.md",
              "analysant-memoire.md", "etiquettes.yaml"]:
        dire(os.path.exists(os.path.join(root, "prompts", f)), "texte présent : prompts/" + f)
    dire("{minutes}" in lieu.prompt(root, "contrat.md"), "le contrat porte {minutes}")
    print("  heure de Paris : %s" % Horloge().maintenant().strftime("%Y-%m-%d %H:%M %Z"))

    etat = lieu.lire(lieu.arch(root, "etat.json"), {}) or {}
    if etat.get("arme"):
        print("  armée en mode %s ; lancement %s ; première séance %s à %s" % (
            etat["mode"], etat["lancement"], etat["premiere_seance"]["date"], etat["premiere_seance"]["heure"]))
        r = gel.verifier(root)
        dire(not r or etat["mode"] == "essai", "gel : " + ("intact" if not r else "; ".join(r)))
    else:
        print("  la machine n'est pas encore armée")
        restes = [os.path.relpath(os.path.join(d, f), root) for d, _s, fs in os.walk(os.path.join(root, "archive"))
                  for f in fs if f != ".gitkeep" and not os.path.relpath(os.path.join(d, f), root).startswith("archive/registre")]
        dire(not restes, "archive vide avant l'armement" + ("" if not restes else
             " — elle contient déjà %d fichier(s), sans doute des restes d'essai (ex. %s)" % (len(restes), restes[0])))

    try:
        from src import rendu
        with tempfile.TemporaryDirectory():
            rendu.page(root, "fr", conf.get("page") or {})
        dire(True, "la page se compose")
    except Exception as e:  # noqa
        dire(False, "la page ne se compose pas : %s" % e)

    # la nuit : le ciel et l'actualité (le pré-vol dit quelle source répond vraiment)
    import datetime as _dt
    import random as _r
    from src import nuit
    hier = _dt.date.today() - _dt.timedelta(days=1)
    meteo = nuit.recueillir(conf, hier)
    dire(meteo is not None, "le ciel de %s (Open-Meteo) : %s" % (
        conf["cadre"]["nuit"]["lieu"]["nom"], ("code %s, %s °C / %s °C" % (meteo.get("weather_code"),
        meteo.get("temperature_2m_min"), meteo.get("temperature_2m_max"))) if meteo else "ne répond pas"))
    act = nuit.mot_du_jour(conf, _r.Random(0))
    if act:
        dire(True, "actualité : %s répond (%d titres) ; mot du moment : « %s »" % (act["source"], act["titres_lus"], act["mot"]))
        premiere = conf["cadre"]["nuit"]["actualite"]["sources"][0]
        if not act["source"].startswith(premiere.rstrip("/")):
            print("  (la première source, %s, n'a pas répondu : c'est un repli)" % premiere)
    else:
        dire(False, "actualité : aucune source ne répond")

    modeles = conf["cadre"]["modeles"]
    fourn = {v: modeles[v].get("fournisseur", "anthropic") for v in ("analysant", "analyste")}
    clients = {}
    if "anthropic" in fourn.values():
        cle = os.environ.get("ANTHROPIC_API_KEY", "")
        dire(bool(cle), "secret ANTHROPIC_API_KEY présent" + ("" if cle else " — ajoutez-le dans Settings → Secrets"))
        if cle:
            from src.modeles import ClientAnthropic
            clients["anthropic"] = ClientAnthropic(conf)
    if "infomaniak" in fourn.values():
        jeton = os.environ.get("INFOMANIAK_API_TOKEN", "")
        produit = os.environ.get("INFOMANIAK_PRODUCT_ID", "")
        dire(bool(jeton), "secret INFOMANIAK_API_TOKEN présent" + ("" if jeton else " — ajoutez-le dans Settings → Secrets"))
        dire(bool(produit), "secret INFOMANIAK_PRODUCT_ID présent" + ("" if produit else " — ajoutez-le dans Settings → Secrets"))
        if jeton and produit:
            from src.modeles import ClientInfomaniak
            clients["infomaniak"] = ClientInfomaniak(conf)
    for f, c in clients.items():
        try:
            liste = c.lister()
            dire(True, "%s : catalogue lu (%d modèles)" % (f, len(liste)))
            ids = {m["id"]: m for m in liste}
            for role in [v for v in fourn if fourn[v] == f]:
                mid = (etat.get(role) if etat.get("arme") else None) or modeles[role]["id"]
                m = ids.get(mid)
                dire(m is not None, "%s : %s %s" % (role, mid, ("— état : %s" % m.get("lifecycle")) if m else "— ABSENT du catalogue"))
            if f == "anthropic":
                sonnets = [m for m in liste if (m.get("line") == "sonnet") and m.get("lifecycle") == "active"]
                if sonnets:
                    s_ = max(sonnets, key=lambda m: m.get("created_at") or "")
                    print("  successeur actuel de l'analyste, s'il était retiré aujourd'hui : %s" % s_["id"])
        except Exception as e:  # noqa
            dire(False, "%s : catalogue illisible : %s" % (f, e))
    if not a.sans_appel:
        for role in ("analysant", "analyste"):
            c = clients.get(fourn[role])
            if c is None:
                continue
            p = modeles[role]
            try:
                r = c.appeler(role=role, modele=p["id"], effort=p["effort"], max_tokens=2000,
                              system=[{"type": "text", "text": "Répondez par une courte phrase."}],
                              messages=[{"role": "user", "content": "Bonjour."}], cache_auto=False)
                dire(bool((r.texte or "").strip()), "appel %s : répond (%s, %s jetons en sortie)"
                     % (role, r.modele, r.usage.get("output_tokens")))
                if fourn[role] == "infomaniak":
                    dire(bool(r.rumination), "rumination de l'%s : %s" % (
                        role, ("rendue (%d caractères de pensée brute)" % len(r.rumination)) if r.rumination
                        else "ABSENTE — Infomaniak ne rend pas la pensée avec reasoning_effort=%s" % p["effort"]))
                    deb = (r.flux or {}).get("debut_texte_s")
                    print("  premier mot après %s s ; %d fragments en flux" % (deb, len((r.flux or {}).get("fragments") or [])))
            except Exception as e:  # noqa
                dire(False, "appel %s : %s" % (role, e))
    print()
    if echecs:
        print("%d point(s) à corriger." % len(echecs))
        return 1
    print("Prêt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
