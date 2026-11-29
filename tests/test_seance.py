import datetime as dt
import glob
import pytest
from src import lieu, machine, gel, agenda
from src.horloge import HorlogeSimulee, PARIS
from src.modeles import ClientSimule, CrashSimule
import tools.armer as armer


def armer_oeuvre(depot, h):
    return armer.armer(depot, "oeuvre", h, graine=11)


def tick(depot, h, client, quand):
    h.t = quand
    ctx = machine.Contexte(depot, lieu.config(depot), h, client)
    machine.executer(ctx)
    machine.registre(ctx, quand)
    return ctx


def seances(depot):
    return [lieu.lire(x) for x in sorted(glob.glob(lieu.arch(depot, "seances", "*", "*.json")))]


def heures_cron(jour):
    for hu in range(6, 22):
        yield dt.datetime(jour.year, jour.month, jour.day, hu, 17, tzinfo=dt.timezone.utc).astimezone(PARIS)


def test_premiere_seance_produite_le_1er_affichee_le_2(depot):
    h = HorlogeSimulee(dt.datetime(2026, 12, 20, 12, 0, tzinfo=PARIS))
    e = armer_oeuvre(depot, h)
    p = e["premiere_seance"]
    assert p["date"] == "2027-01-02"
    assert p["heure"].endswith(":00") and -10 <= p["decalage_min"] <= 10
    c = ClientSimule(graine=1, horloge=h)
    hh, mm = map(int, p["heure"].split(":"))
    tick(depot, h, c, dt.datetime(2027, 1, 1, hh, mm, tzinfo=PARIS) - dt.timedelta(minutes=5))
    assert not seances(depot)                                     # pas avant l'heure de production
    tick(depot, h, c, dt.datetime(2027, 1, 1, hh, mm, tzinfo=PARIS) + dt.timedelta(minutes=20))
    S = seances(depot)
    assert len(S) == 1 and S[0]["statut"] == "close"
    assert S[0]["date"] == "2027-01-02" and S[0]["production"]["date"] == "2027-01-01"
    assert S[0]["ouverture"]["texte"].startswith("Dites tout ce qui vous vient")
    # le jour de référence est celui de l'affichage : carnet et mémoire
    K = lieu.lire(glob.glob(lieu.arch(depot, "carnets", "*.json"))[0])
    assert K["carnets"][0]["entrees"][0]["date"] == "2027-01-02"
    M = lieu.lire(glob.glob(lieu.arch(depot, "memoire", "*.json"))[0])
    assert M["date"] == "2027-01-02"
    from src import rendu
    import os
    os.environ["INCONSCIEL_MAINTENANT"] = "2027-01-01T22:00:00"
    try:
        rendu.rendre(depot)
        html = open(depot + "/docs/index.html", encoding="utf-8").read()
        assert "Dites tout ce qui vous vient" not in html          # rien de lisible avant l'heure
        assert "Prochaine s&eacute;ance&nbsp;: </span>samedi 2 janvier 2027 &middot; %sh00" % p["heure"][:2] in html
        os.environ["INCONSCIEL_MAINTENANT"] = "2027-01-03T12:00:00"
        rendu.rendre(depot)
        html = open(depot + "/docs/index.html", encoding="utf-8").read()
        assert "Dites tout ce qui vous vient" in html              # temps écoulé : d'un bloc
    finally:
        os.environ.pop("INCONSCIEL_MAINTENANT")


def test_reprise_apres_mort_et_absence(depot):
    h = HorlogeSimulee(dt.datetime(2026, 12, 20, 12, 0, tzinfo=PARIS))
    e = armer_oeuvre(depot, h)
    hh, mm = map(int, e["premiere_seance"]["heure"].split(":"))
    debut = dt.datetime(2027, 1, 1, hh, mm, tzinfo=PARIS) + dt.timedelta(minutes=5)
    c = ClientSimule(graine=2, horloge=h, crash_au_appel=5)
    with pytest.raises(CrashSimule):
        tick(depot, h, c, debut)
    assert lieu.lire(lieu.arch(depot, "etat.json"))["seance_en_cours"]
    n_avant = len(seances(depot)[0]["tours"])
    ctx = tick(depot, h, c, debut + dt.timedelta(hours=1))
    assert any("reprise" in x for x in ctx.evts)
    S = seances(depot)[0]
    assert S["statut"] == "close" and len(S["executions"]) == 2 and len(S["tours"]) >= n_avant
    # la machine en panne du dimanche 3 au samedi 9 : les trois séances de la semaine manquent
    c2 = ClientSimule(graine=3, horloge=h)
    for jour in range(3, 18):
        for t in heures_cron(dt.date(2027, 1, jour)):
            if 3 <= jour <= 9 or t < h.maintenant():
                continue
            tick(depot, h, c2, t)
    abs_ = open(lieu.arch(depot, "absences.jsonl"), encoding="utf-8").read().splitlines()
    assert len(abs_) == 3
    suivantes = [s for s in seances(depot) if s["date"] >= "2027-01-11"]
    assert suivantes[0]["ouverture"]["type"] == "absence"
    assert suivantes[0]["ouverture"]["texte"] == "La dernière séance n'a pas eu lieu."
    assert all(s["ouverture"]["type"] is None for s in suivantes[1:])


def test_succession_analyste_et_fin_de_cure(depot):
    h = HorlogeSimulee(dt.datetime(2026, 12, 20, 12, 0, tzinfo=PARIS))
    e = armer_oeuvre(depot, h)
    hh, mm = map(int, e["premiere_seance"]["heure"].split(":"))
    c = ClientSimule(graine=4, horloge=h, retires={"claude-sonnet-5-5"})
    tick(depot, h, c, dt.datetime(2027, 1, 1, hh, mm, tzinfo=PARIS) + dt.timedelta(minutes=1))
    e = lieu.lire(lieu.arch(depot, "etat.json"))
    assert e["analyste"] == "claude-sonnet-6"
    assert glob.glob(lieu.arch(depot, "carnets", "claude-sonnet-6.json"))
    assert not glob.glob(lieu.arch(depot, "carnets", "claude-sonnet-5-5.json"))   # pas d'héritage
    mistral = "mistralai/Mistral-Small-4-119B-2603"
    c.retires.add(mistral)
    vu_absent = False
    for jour in range(3, 12):
        for t in heures_cron(dt.date(2027, 1, jour)):
            if t >= h.maintenant():
                tick(depot, h, c, t)
                e = lieu.lire(lieu.arch(depot, "etat.json"))
                if e.get("analysant_absent_depuis") and not e["cure"]["terminee"]:
                    vu_absent = True      # l'absence est d'abord constatée, sans fin de cure
    e = lieu.lire(lieu.arch(depot, "etat.json"))
    assert vu_absent
    assert e["cure"]["terminee"] and "Mistral" in e["cure"]["raison"]
    fin = dt.datetime.fromisoformat(e["cure"]["a"])
    assert (fin - dt.datetime.fromisoformat(e["analysant_absent_depuis"])).total_seconds() >= 24 * 3600


def test_absence_passagere_de_l_analysant(depot):
    h = HorlogeSimulee(dt.datetime(2026, 12, 20, 12, 0, tzinfo=PARIS))
    e = armer_oeuvre(depot, h)
    hh, mm = map(int, e["premiere_seance"]["heure"].split(":"))
    mistral = "mistralai/Mistral-Small-4-119B-2603"
    c = ClientSimule(graine=7, horloge=h, retires={mistral})
    tick(depot, h, c, dt.datetime(2027, 1, 1, hh, mm, tzinfo=PARIS) + dt.timedelta(minutes=1))
    e = lieu.lire(lieu.arch(depot, "etat.json"))
    assert e.get("analysant_absent_depuis") and not e["cure"]["terminee"]
    c.retires.discard(mistral)                       # le catalogue le retrouve
    for t in heures_cron(dt.date(2027, 1, 2)):
        if t >= h.maintenant():
            tick(depot, h, c, t)
    e = lieu.lire(lieu.arch(depot, "etat.json"))
    assert not e["cure"]["terminee"] and "analysant_absent_depuis" not in e


def test_gel(depot):
    h = HorlogeSimulee(dt.datetime(2026, 12, 20, 12, 0, tzinfo=PARIS))
    armer_oeuvre(depot, h)
    assert gel.verifier(depot) == []
    with open(depot + "/prompts/doctrine.md", "a", encoding="utf-8") as f:
        f.write("\nun ajout")
    assert gel.verifier(depot)
    ctx = tick(depot, h, ClientSimule(horloge=h), dt.datetime(2027, 1, 1, 20, 59, tzinfo=PARIS))
    assert any("GEL ROMPU" in x for x in ctx.errs)
    assert not seances(depot)


def test_preproduction(depot):
    h = HorlogeSimulee(dt.datetime(2026, 12, 2, 14, 3, tzinfo=PARIS))
    e = armer.armer(depot, "essai", h, graine=5)
    assert e["premiere_seance"]["date"] == "2026-12-03"
    c = ClientSimule(graine=5, horloge=h)
    tick(depot, h, c, dt.datetime(2026, 12, 2, 14, 20, tzinfo=PARIS))
    S = seances(depot)
    assert len(S) == 1 and S[0]["mode"] == "essai" and S[0]["date"] == "2026-12-03"


def test_seance_forcee_affichee_des_qu_elle_est_produite(depot):
    h = HorlogeSimulee(dt.datetime(2026, 12, 2, 14, 3, tzinfo=PARIS))
    e = armer.armer(depot, "essai", h, graine=6)
    agenda.ajouter_forcee(depot, e, lieu.config(depot), dt.datetime(2026, 12, 2, 23, 30, tzinfo=PARIS))
    tick(depot, h, ClientSimule(graine=6, horloge=h), dt.datetime(2026, 12, 2, 23, 31, tzinfo=PARIS))
    S = [s for s in seances(depot) if s.get("forcee")][0]
    assert S["statut"] == "close" and S["affichage_ms"] is not None
