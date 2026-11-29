import datetime as dt
from src import agenda, lieu
from src.horloge import PARIS


def etat():
    return {"graine": 123, "premiere_seance": {"date": "2027-01-02", "heure": "17:12"}}


def test_premiere_semaine_et_suivantes(depot):
    conf = lieu.config(depot)
    [p] = agenda.tirer(etat(), conf, dt.date(2026, 12, 28))
    assert p["date"] == "2027-01-02" and p["production"] == {"date": "2027-01-01", "heure": "17:12"}
    for k in range(1, 60):
        l = dt.date(2027, 1, 4) + dt.timedelta(weeks=k)
        ss = agenda.tirer(etat(), conf, l)
        assert len(ss) == 3 and len({s["date"] for s in ss}) == 3
        for s in ss:
            d = dt.date.fromisoformat(s["date"])
            assert d.weekday() <= 5 and agenda.lundi(d) == l
            assert s["heure"] in ("08:00", "09:00", "17:00", "18:00", "19:00", "20:00")   # heure ronde
            debut = agenda.debut_affichage(s)
            m = debut.hour * 60 + debut.minute
            assert -10 <= s["decalage_min"] <= 10
            assert 8 * 60 <= m <= 9 * 60 + 20 or 17 * 60 <= m <= 20 * 60 + 20         # tient dans la fenêtre
            assert s["production"]["heure"] == s["heure"]
            assert s["production"]["date"] == (d - dt.timedelta(days=1)).isoformat()
    assert agenda.tirer(etat(), conf, dt.date(2027, 3, 1)) == agenda.tirer(etat(), conf, dt.date(2027, 3, 1))


def test_tirage_le_dimanche_pour_le_lundi(depot):
    conf = lieu.config(depot)
    e = etat()
    agenda.assurer(depot, e, conf, dt.datetime(2027, 1, 10, 7, 17, tzinfo=PARIS))   # dimanche
    assert len(agenda.toutes(depot)) == 2       # la semaine en cours et la suivante


def test_changement_d_heure():
    # 28 mars 2027 : passage à l'heure d'été. Le cron 17 6-21 (UTC) couvre 8 h - 21 h à Paris.
    for jour in (dt.date(2027, 1, 15), dt.date(2027, 7, 15)):
        heures = [dt.datetime(jour.year, jour.month, jour.day, h, 17, tzinfo=dt.timezone.utc).astimezone(PARIS).hour
                  for h in range(6, 22)]
        assert min(heures) <= 8 and max(heures) >= 21
