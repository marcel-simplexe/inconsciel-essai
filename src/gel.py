# -*- coding: utf-8 -*-
"""Le gel : à l'armement, l'empreinte des textes et du cadre est écrite. À chaque
exécution de l'œuvre, elle est vérifiée ; si elle a changé, la machine ne tient pas
séance, et le registre le dit."""
from __future__ import annotations
import glob
import hashlib
import json
import os
from . import lieu


def empreintes(root: str) -> dict:
    out = {}
    for ch in sorted(glob.glob(os.path.join(root, "prompts", "*"))):
        with open(ch, "rb") as f:
            out["prompts/" + os.path.basename(ch)] = hashlib.sha256(f.read()).hexdigest()
    cadre = json.dumps(lieu.config(root)["cadre"], sort_keys=True, ensure_ascii=False)
    out["config.yaml#cadre"] = hashlib.sha256(cadre.encode()).hexdigest()
    return out


def verifier(root: str) -> list[str]:
    m = lieu.lire(lieu.arch(root, "manifeste.json"))
    if not m:
        return ["manifeste absent"]
    now = empreintes(root)
    diff = [k for k in sorted(set(now) | set(m["empreintes"])) if now.get(k) != m["empreintes"].get(k)]
    return ["empreinte changée : " + k for k in diff]
