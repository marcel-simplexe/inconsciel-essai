# -*- coding: utf-8 -*-
"""Le lieu : la racine du dépôt, la configuration, les fichiers de l'archive.
Toute écriture est atomique (fichier temporaire, puis remplacement)."""
from __future__ import annotations
import json
import os
import tempfile
import yaml

ROOT_DEFAUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def racine() -> str:
    return os.environ.get("INCONSCIEL_ROOT") or ROOT_DEFAUT


def config(root: str) -> dict:
    with open(os.path.join(root, "config.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def prompt(root: str, nom: str) -> str:
    with open(os.path.join(root, "prompts", nom), encoding="utf-8") as f:
        return f.read().strip()


def etiquettes(root: str) -> dict:
    with open(os.path.join(root, "prompts", "etiquettes.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def arch(root: str, *parts: str) -> str:
    return os.path.join(root, "archive", *parts)


def lire(chemin: str, defaut=None):
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return defaut


def ecrire(chemin: str, obj) -> None:
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(chemin), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, chemin)


def ajouter_ligne(chemin: str, obj) -> None:
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
