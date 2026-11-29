# -*- coding: utf-8 -*-
"""Le dépôt git : sauvegarder au fil de l'eau, sans lancer une publication par bloc.

Pendant une séance, chaque bloc est commité puis poussé sur une branche de travail,
`seance-en-cours` (poussée forcée, rapide, sans reconstruire la page). À la fin de la
séance, tout est poussé sur la branche principale et la branche de travail est
effacée. Si une exécution meurt, la suivante récupère la branche de travail avant
toute chose : rien de ce qui a été dit n'est perdu.

Rien ne se passe si INCONSCIEL_GIT n'est pas à 1 (essais locaux, tests)."""
from __future__ import annotations
import os
import subprocess
import sys
import time

BRANCHE_TRAVAIL = "seance-en-cours"
_ATTENTES = [3, 10, 30, 60, 120]


def actif() -> bool:
    return os.environ.get("INCONSCIEL_GIT") == "1"


def _git(root, *args, verif=False) -> subprocess.CompletedProcess:
    r = subprocess.run(("git",) + args, cwd=root, capture_output=True, text=True, timeout=300)
    if verif and r.returncode != 0:
        raise RuntimeError("git %s : %s" % (" ".join(args), (r.stderr or r.stdout).strip()[:400]))
    return r


def _branche(root) -> str:
    r = _git(root, "rev-parse", "--abbrev-ref", "HEAD")
    b = r.stdout.strip()
    return b if b and b != "HEAD" else "main"


def _commit(root, message) -> bool:
    import os
    chemins = [c for c in ("archive", "docs", "essais") if os.path.exists(os.path.join(root, c))]
    if chemins:
        _git(root, "add", "-A", *chemins)   # docs/ comprend la documentation
    if _git(root, "diff", "--cached", "--quiet").returncode == 0:
        return False
    _git(root, "commit", "-q", "-m", message, verif=True)
    return True


def _pousser(root, *ref) -> str | None:
    err = None
    for i, attente in enumerate([0] + _ATTENTES):
        if attente:
            time.sleep(attente)
        r = _git(root, "push", "-q", "origin", *ref)
        if r.returncode == 0:
            return None
        err = (r.stderr or r.stdout).strip()[:300]
        if "--force" not in ref:
            _git(root, "pull", "-q", "--rebase", "--autostash", "origin", _branche(root))
    return err


def sauver_bloc(root, message) -> str | None:
    """Commit, puis poussée forcée sur la branche de travail. Rend l'erreur, ou None."""
    if not actif():
        return None
    try:
        _commit(root, message)
    except Exception as e:  # noqa
        return str(e)
    return _pousser(root, "--force", "HEAD:refs/heads/" + BRANCHE_TRAVAIL)


def sauver_fin(root, message) -> str | None:
    """Commit, poussée sur la branche principale, effacement de la branche de travail."""
    if not actif():
        return None
    try:
        _commit(root, message)
    except Exception as e:  # noqa
        return str(e)
    err = _pousser(root, "HEAD:refs/heads/" + _branche(root))
    if err is None:
        _git(root, "push", "-q", "origin", "--delete", BRANCHE_TRAVAIL)
    return err


def restaurer(root) -> str | None:
    """Au début d'une exécution : si une branche de travail existe, l'intégrer."""
    if not actif():
        return None
    r = _git(root, "fetch", "-q", "origin", BRANCHE_TRAVAIL)
    if r.returncode != 0:
        return None                      # pas de branche de travail : rien à reprendre
    if _git(root, "merge", "-q", "--ff-only", "FETCH_HEAD").returncode == 0:
        return "branche de travail intégrée (avance rapide)"
    if _git(root, "merge", "-q", "--no-edit", "-X", "theirs", "FETCH_HEAD").returncode == 0:
        return "branche de travail intégrée (fusion)"
    _git(root, "merge", "--abort")
    return "ÉCHEC : la branche de travail n'a pas pu être intégrée"


def final(root) -> None:
    """Dernière étape du workflow, toujours exécutée : ne rien laisser derrière soi."""
    if not actif():
        return
    from . import lieu
    etat = lieu.lire(lieu.arch(root, "etat.json"), {}) or {}
    if etat.get("seance_en_cours"):
        sauver_bloc(root, "sauvegarde de fin d'exécution (séance en cours)")
    else:
        sauver_fin(root, "sauvegarde de fin d'exécution")


if __name__ == "__main__":
    from . import lieu
    if len(sys.argv) > 1 and sys.argv[1] == "final":
        final(lieu.racine())
