# -*- coding: utf-8 -*-
"""Les mots : compter, normaliser, retrouver, couper. Aucun modèle ici."""
from __future__ import annotations
import re
import unicodedata

_TOK = re.compile(r"\S+")
_BORD = re.compile(r"^[^\w]+|[^\w]+$", re.UNICODE)


def normaliser(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "")
    return s.replace("’", "'").replace("ʼ", "'").lower()


def jetons(texte: str) -> list[tuple[str, int, int]]:
    """Les mots d'un texte : (forme normalisée, début, fin) du cœur de chaque mot,
    ponctuation des bords exclue. Un signe seul (… — « ») n'est pas un mot."""
    out = []
    for m in _TOK.finditer(texte or ""):
        tok = m.group(0)
        coeur = _BORD.sub("", tok)
        if not coeur:
            continue
        a = m.start() + tok.find(coeur)
        out.append((normaliser(coeur), a, a + len(coeur)))
    return out


def nb_mots(texte: str) -> int:
    return len(jetons(texte))


def est_silence(texte: str) -> bool:
    return nb_mots(texte) == 0


def _formes(motif: str) -> list[str]:
    return [j[0] for j in jetons(motif)]


def trouver(motif: str, texte: str) -> int | None:
    """Position (fin du dernier mot) de la PREMIÈRE occurrence de la suite de mots
    `motif` dans `texte`, ou None."""
    f = _formes(motif)
    if not f:
        return None
    js = jetons(texte)
    for i in range(len(js) - len(f) + 1):
        if all(js[i + k][0] == f[k] for k in range(len(f))):
            return js[i + len(f) - 1][2]
    return None


def contient(motif: str, texte: str) -> bool:
    return trouver(motif, texte) is not None


def tronquer_mots(texte: str, k: int) -> str:
    """Le texte arrêté juste après son k-ième mot."""
    js = jetons(texte)
    if k <= 0:
        return ""
    if k >= len(js):
        return texte
    return texte[: js[k - 1][2]]


def mots_bruts(texte: str) -> list[str]:
    """Découpage pour l'érosion : chaque suite non blanche est un mot."""
    return _TOK.findall(texte or "")
