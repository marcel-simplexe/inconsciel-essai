"""La sauvegarde git, en vrai : un dépôt distant, une exécution tuée en pleine séance,
puis une reprise depuis un clone neuf (comme un nouveau runner GitHub)."""
import glob
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(cwd, *a):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, check=True).stdout


def run(cwd, env_extra):
    env = dict(os.environ, INCONSCIEL_GIT="1", INCONSCIEL_SIMULE="1", INCONSCIEL_MONDE_SIMULE="1", **env_extra)
    env.pop("INCONSCIEL_ROOT", None)
    return subprocess.run([sys.executable, "-m", "src.machine"], cwd=cwd, env=env,
                          capture_output=True, text=True)


def clone(remote, dst):
    subprocess.run(["git", "clone", "-q", remote, dst], check=True)
    git(dst, "config", "user.name", "Marcel Simplexe")
    git(dst, "config", "user.email", "marcel.simplexe@inconsciel.invalid")


def test_mort_et_reprise_par_git(tmp_path):
    remote = str(tmp_path / "remote.git")
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", remote], check=True)
    work = str(tmp_path / "w0")
    os.makedirs(work)
    for d in ("src", "prompts", "tools", "docs", "essais"):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(work, d), ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(os.path.join(ROOT, "config.yaml"), work)
    os.makedirs(os.path.join(work, "archive"))
    open(os.path.join(work, "archive", ".gitkeep"), "w").close()
    git(work, "init", "-q", "-b", "main")
    git(work, "config", "user.name", "Marcel Simplexe")
    git(work, "config", "user.email", "marcel.simplexe@inconsciel.invalid")
    env = dict(os.environ, INCONSCIEL_MAINTENANT="2026-12-02T14:03:00", INCONSCIEL_ROOT=work)
    subprocess.run([sys.executable, "tools/armer.py", "--essai", "--confirmation", "J EFFACE L ARCHIVE"],
                   cwd=work, env=env, check=True, capture_output=True)
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "dépôt initial")
    git(work, "remote", "add", "origin", remote)
    git(work, "push", "-q", "origin", "main")

    r1 = str(tmp_path / "r1")
    clone(remote, r1)
    p = run(r1, {"INCONSCIEL_MAINTENANT": "2026-12-02T14:20:00", "INCONSCIEL_CRASH_AU_APPEL": "7"})
    assert p.returncode != 0                                      # le runner meurt
    branches = git(remote, "branch", "--list")
    assert "seance-en-cours" in branches                          # mais les blocs sont sauvés
    etat_main = json.loads(git(remote, "show", "main:archive/etat.json"))
    assert etat_main["seance_en_cours"] is None                   # main n'a pas bougé

    r2 = str(tmp_path / "r2")
    clone(remote, r2)                                             # un runner neuf
    p = run(r2, {"INCONSCIEL_MAINTENANT": "2026-12-02T15:20:00"})
    assert p.returncode == 0, p.stderr
    assert "reprise" in p.stdout
    assert "seance-en-cours" not in git(remote, "branch", "--list")
    git(r2, "pull", "-q")
    S = [json.load(open(x)) for x in glob.glob(os.path.join(r2, "archive", "seances", "*", "*.json"))]
    assert len(S) == 1 and S[0]["statut"] == "close" and len(S[0]["executions"]) == 2
    page = open(os.path.join(r2, "docs", "index.html"), encoding="utf-8").read()
    assert "data-ev=" in page                                     # la séance est là, pour son heure…
    assert "Dites tout ce qui vous vient" not in page             # …mais illisible avant
    reg = glob.glob(os.path.join(r2, "archive", "registre", "*.jsonl"))
    assert reg and len(open(reg[0]).read().splitlines()) >= 1
