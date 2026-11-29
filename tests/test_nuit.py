import datetime as dt
import math
from src import nuit, lieu, memoire


def test_courbe_d_oubli():
    n = 400
    t2 = memoire.taille(n, 2, 30.44, 1, 0.6, 1.5)
    t7 = memoire.taille(n, 7, 30.44, 1, 0.6, 1.5)
    assert 0.48 * n <= t2 <= 0.58 * n and 0.30 * n <= t7 <= 0.38 * n
    tailles = [memoire.taille(n, j, 30.44, 1, 0.6, 1.5) for j in range(0, 2000, 5)]
    assert tailles == sorted(tailles, reverse=True) and tailles[-1] == 1


def test_mots_du_ciel(depot):
    import yaml
    lex = yaml.safe_load(open(depot + "/prompts/nuit-lexique.yaml", encoding="utf-8"))
    m = nuit.candidats({"weather_code": 61, "temperature_2m_min": -2, "temperature_2m_max": 3,
                        "wind_speed_10m_max": 50, "daylight_duration": 8.5 * 3600}, dt.date(2027, 1, 12), lex)
    assert m[:5] == ["pluie", "gel", "froid", "vent", "obscur"]
    assert nuit.candidats(None, dt.date(2027, 1, 12), lex) in ([], ["lune noire"], ["pleine lune"])


def test_nuit_glissee_et_oubliee(depot):
    conf = lieu.config(depot)
    conf["cadre"]["nuit"]["probabilite"] = 1.0
    etat = {"graine": 7}
    S = {"id": "2027-01-12-0812", "date": "2027-01-12", "production": {"date": "2027-01-11", "heure": "08:12"}}
    n = nuit.preparer(depot, conf, etat, S, telecharger=nuit.monde_simule, telecharger_texte=nuit.actualite_simulee)
    assert n["passe"] and n["jour_du_monde"] == "2027-01-10" and 1 <= len(n["mots"]) <= 4
    souv = ["un deux trois quatre cinq", "six sept huit"]
    mele = nuit.meler(depot, conf, dt.date(2027, 1, 12), souv)
    ajoutes = " ".join(mele).split()
    assert len(ajoutes) >= 8 and all(w in ajoutes for w in "un deux six huit".split())
    assert n["actualite"]["mot"] in ajoutes
    assert not any("nuit" in s or "ciel" in s for s in mele)        # aucune étiquette
    plus_tard = nuit.meler(depot, conf, dt.date(2027, 1, 30), souv)
    assert plus_tard == souv                                          # oubliés tout à fait


def test_source_muette(depot):
    conf = lieu.config(depot)
    conf["cadre"]["nuit"]["probabilite"] = 1.0
    def panne(url):
        raise OSError("réseau")
    import src.nuit as N
    N.time.sleep = lambda s: None
    S = {"id": "2027-01-14-1700", "date": "2027-01-14", "production": {"date": "2027-01-13", "heure": "17:00"}}
    n = nuit.preparer(depot, conf, {"graine": 1}, S, telecharger=panne)
    assert n["meteo"] is None and "indisponible" in n["source"]


def test_mot_de_l_actualite():
    import random
    from src import lieu as L
    conf = {"cadre": {"nuit": {"actualite": {"sources": ["x"]}}}}
    r = nuit.mot_du_jour(conf, random.Random(1), telecharger_texte=nuit.actualite_simulee)
    assert r["parmi"][0] == "grève" and "Paris" not in r["parmi"] and "paris" not in r["parmi"]
    r2 = nuit.mot_du_jour(conf, random.Random(1), telecharger_texte=nuit.actualite_simulee, deja=r["parmi"][:-1])
    assert r2["mot"] not in r["parmi"][:-1]          # un mot différent des dernières nuits


def test_reminiscence(depot):
    conf = lieu.config(depot)
    conf["cadre"]["memoire"]["reminiscence"]["probabilite"] = 1.0
    memoire.creer(depot, "s1", dt.date(2027, 1, 2), " ".join("m%d" % i for i in range(200)), graine=1)
    memoire.creer(depot, "s2", dt.date(2027, 1, 20), "un souvenir récent", graine=2)
    for j in (3, 10, 20, 30):
        memoire.eroder(depot, conf, dt.date(2027, 1, 2) + dt.timedelta(days=j))
    d = dt.date(2027, 2, 1)
    items = memoire.eroder(depot, conf, d, detail=True)
    normal = [t for _s, t in items]
    remonte = memoire.reminiscence(depot, conf, {"graine": 3}, "s3", d, items)
    assert len(remonte[0].split()) > len(normal[0].split())       # l'ancien remonte, moins érodé
    assert remonte[1] == normal[1]                                # le récent n'est pas touché
    assert set(normal[0].split()) <= set(remonte[0].split())      # une version qui a existé
    again = memoire.reminiscence(depot, conf, {"graine": 3}, "s3", d, items)
    assert again == remonte                                       # décidé une fois par séance


def test_flux_trouve_depuis_la_page_d_accueil():
    import random
    pages = {"https://journal.example/": '<html><head><link rel="alternate" type="application/rss+xml" href="/rss.xml"></head></html>',
             "https://journal.example/rss.xml": nuit.actualite_simulee("x")}
    conf = {"cadre": {"nuit": {"actualite": {"sources": ["https://mort.example/", "https://journal.example/"]}}}}

    def tel(url):
        if url not in pages:
            raise OSError("ne répond pas")
        return pages[url]
    r = nuit.mot_du_jour(conf, random.Random(1), telecharger_texte=tel)
    assert r["source"] == "https://journal.example/rss.xml" and r["mot"] in r["parmi"]
