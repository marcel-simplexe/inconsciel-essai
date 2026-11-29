#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""forcer.py — en préproduction seulement : ajoute une séance à l'agenda, maintenant,
et la tient tout de suite avec les vrais modèles. Sert à l'essai et au calibrage."""
from __future__ import annotations
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import lieu, agenda, machine   # noqa: E402
from src.horloge import depuis_env      # noqa: E402


def main():
    root = lieu.racine()
    etat = lieu.lire(lieu.arch(root, "etat.json"), {}) or {}
    if etat.get("mode") != "essai":
        print("Refusé : une séance forcée n'est possible qu'en préproduction (armer-l-essai).")
        return 2
    if etat.get("seance_en_cours"):
        print("Une séance est déjà en cours ; elle sera reprise par l'exécution normale.")
        return 0
    conf = lieu.config(root)
    s = agenda.ajouter_forcee(root, etat, conf, depuis_env().maintenant())
    print("Séance forcée ajoutée : %s" % s["id"])
    return machine.main()


if __name__ == "__main__":
    sys.exit(main())
