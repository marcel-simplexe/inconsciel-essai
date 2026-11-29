# -*- coding: utf-8 -*-
"""Le contrat d'action : lire la ligne de l'analyste, puis la valider selon les notes
pour le harnais. Ce qui ne respecte pas le contrat vaut SILENCE, et l'écart est archivé."""
from __future__ import annotations
import re
from . import texte as T

SILENCE, RELANCE, RENVOI, CITATION, ENIGME = "SILENCE", "RELANCE", "RENVOI", "CITATION", "ÉNIGME"
COUPURE, COUPURE_SUR, REFUS = "COUPURE", "COUPURE SUR", "REFUS"
FINS = {COUPURE, COUPURE_SUR, REFUS}
INTERPRETATIONS = {CITATION, ENIGME}

_G_OUV = "«\"“„‹'`"
_G_FER = "»\"”‹›'`"
_RX = [
    (SILENCE, re.compile(r"^SILENCE\.?$", re.I)),
    (REFUS, re.compile(r"^REFUS\.?$", re.I)),
    (COUPURE_SUR, re.compile(r"^COUPURE\s+SUR\s*[«\"“]\s*(.+?)\s*[»\"”]\s*:?\s*(.*)$", re.I | re.S)),
    (COUPURE, re.compile(r"^COUPURE\s*:\s*(.*)$", re.I | re.S)),
    (COUPURE, re.compile(r"^COUPURE\.?$", re.I)),
    (RELANCE, re.compile(r"^RELANCE\s*:\s*(.+)$", re.I | re.S)),
    (RENVOI, re.compile(r"^RENVOI\s*:\s*(.+)$", re.I | re.S)),
    (CITATION, re.compile(r"^CITATION\s*:\s*(.+)$", re.I | re.S)),
    (ENIGME, re.compile(r"^[ÉE]NIGME\s*:\s*(.+)$", re.I | re.S)),
]


def _nettoyer(s: str) -> str:
    s = (s or "").strip()
    while len(s) >= 2 and s[0] in _G_OUV and s[-1] in _G_FER:
        s = s[1:-1].strip()
    return s


def lire(brut: str) -> dict | None:
    """{'forme', 'mots', 'cible'} ou None si la réponse ne suit aucune forme."""
    lignes = [l.strip() for l in (brut or "").strip().splitlines() if l.strip()]
    if len(lignes) != 1:
        return None
    ligne = lignes[0].strip().strip("`").strip()
    for forme, rx in _RX:
        m = rx.match(ligne)
        if not m:
            continue
        if forme == COUPURE_SUR:
            return {"forme": forme, "cible": _nettoyer(m.group(1)), "mots": _nettoyer(m.group(2))}
        if forme in (SILENCE, REFUS) or not m.groups():
            return {"forme": forme, "mots": ""}
        return {"forme": forme, "mots": _nettoyer(m.group(1))}
    return None


def valider(brut: str, *, temps_min: float, minimum_min: float, dernier_bloc: str,
            parole_seance: str, parole_archive: str, interpretations: int,
            interpretations_max: int) -> dict:
    """Rend {'forme' (lue), 'action' (retenue), 'mots' (dits), 'cible', 'ecart'}."""
    lu = lire(brut)
    if lu is None:
        return {"forme": None, "action": SILENCE, "mots": "", "cible": None,
                "ecart": "réponse hors contrat"}
    f, mots, cible = lu["forme"], lu.get("mots", ""), lu.get("cible")
    r = {"forme": f, "action": f, "mots": mots, "cible": cible, "ecart": None}

    def silence(raison):
        r.update(action=SILENCE, mots="", ecart=raison)
        return r

    if f == SILENCE or f == REFUS:
        r["mots"] = ""
        return r
    if f == RELANCE:
        n = T.nb_mots(mots)
        if n < 1 or n > 2:
            return silence("relance de %d mots" % n)
        return r
    if f == RENVOI:
        if not T.contient(mots, parole_seance):
            r.update(action=RELANCE, ecart="renvoi : mots absents de la séance")
        return r
    if f in INTERPRETATIONS:
        if interpretations >= interpretations_max:
            return silence("interprétation au-delà de %d par séance" % interpretations_max)
        if f == CITATION and not T.contient(mots, parole_archive):
            return silence("citation : mots jamais dits par l'analysant")
        return r
    if f in (COUPURE, COUPURE_SUR):
        if temps_min < minimum_min:
            return silence("coupure avant %d minutes" % minimum_min)
        if f == COUPURE_SUR and T.trouver(cible or "", dernier_bloc) is None:
            return silence("coupure sur des mots absents du dernier bloc")
        return r
    return silence("forme inconnue")
