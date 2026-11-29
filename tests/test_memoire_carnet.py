import datetime as dt
from src import memoire as M, carnet as K, lieu


def memoire_taille(n, j):
    import math
    return round(n * (0.6 * math.exp(-j / 1.5) + 0.4 * 0.5 ** (j / 30.44)))


def test_erosion_emboitee(depot):
    conf = lieu.config(depot)
    texte = " ".join("m%d" % i for i in range(400))
    s = M.creer(depot, "s1", dt.date(2027, 1, 2), texte, graine=42)
    vues = []
    for j in range(0, 900, 15):
        out = M.eroder(depot, conf, dt.date(2027, 1, 2) + dt.timedelta(days=j))
        vues.append(out[0].split())
    for a, b in zip(vues, vues[1:]):
        assert set(b) <= set(a)                      # chaque version est incluse dans la précédente
        assert b == [w for w in a if w in set(b)]    # dans l'ordre d'origine
    assert len(vues[2]) == memoire_taille(400, 30)
    assert len(vues[-1]) == 1                         # le plancher
    dernier = vues[-1][0]
    assert s["rangs"][s["mots"].index(dernier)] == 399   # celui que le hasard a désigné


def test_carnet_rotation(depot):
    conf = lieu.config(depot)
    conf["cadre"]["carnet"]["mots_par_carnet"] = 100
    evts = []
    for i in range(12):
        e = K.ajouter(depot, conf, "claude-sonnet-5-5", dt.date(2027, 1, 2 + i), "s%d" % i,
                      " ".join("n%d_%d" % (i, k) for k in range(30)))
        evts.append(e["evenement"])
    c = K.charger(depot, "claude-sonnet-5-5")
    assert len(c["carnets"]) >= 3
    premier = c["carnets"][0]
    gardes = [r["garde"] for r in premier["reductions"]]
    assert gardes == sorted(gardes, reverse=True) and gardes[-1] >= 1
    et = lieu.etiquettes(depot)
    txt = K.rendre(depot, "claude-sonnet-5-5", et, lambda d: d)
    assert "Vos anciens carnets" in txt and "Votre carnet en cours" in txt
