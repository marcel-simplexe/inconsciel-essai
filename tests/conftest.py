import os
import shutil
import sys
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


@pytest.fixture
def depot(tmp_path, monkeypatch):
    for d in ("src", "prompts", "tools"):
        shutil.copytree(os.path.join(ROOT, d), tmp_path / d)
    shutil.copy(os.path.join(ROOT, "config.yaml"), tmp_path)
    (tmp_path / "archive").mkdir()
    (tmp_path / "docs").mkdir()
    monkeypatch.setenv("INCONSCIEL_ROOT", str(tmp_path))
    monkeypatch.delenv("INCONSCIEL_GIT", raising=False)
    monkeypatch.setenv("INCONSCIEL_MONDE_SIMULE", "1")
    return str(tmp_path)
