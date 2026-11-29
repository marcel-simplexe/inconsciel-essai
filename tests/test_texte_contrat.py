from src import texte as T
from src import contrat as C

BLOC = "Je ne sais pas… la maison, enfin la mère, revient toujours. La maison ?"


def v(brut, t=12.0, **kw):
    base = dict(temps_min=t, minimum_min=10, dernier_bloc=BLOC, parole_seance=BLOC,
                parole_archive=BLOC + " le ciel était blanc", interpretations=0, interpretations_max=1)
    base.update(kw)
    return C.valider(brut, **base)


def test_mots():
    assert T.nb_mots("… — « »") == 0
    assert T.est_silence("…")
    assert T.nb_mots("L’enfant, dit-il.") == 2
    assert T.trouver("la maison", BLOC) == BLOC.index("maison") + len("maison")
    assert T.tronquer_mots("un deux trois quatre", 2) == "un deux"


def test_formes():
    assert v("SILENCE")["action"] == "SILENCE"
    assert v("`SILENCE`")["action"] == "SILENCE"
    assert v("RELANCE : Et ?")["action"] == "RELANCE"
    assert v("RELANCE : trois mots ici")["action"] == "SILENCE"
    assert v("RENVOI : « la mère »")["mots"] == "la mère"
    r = v("RENVOI : le père")
    assert r["action"] == "RELANCE" and r["ecart"]
    assert v("ENIGME : Une porte.")["action"] == "ÉNIGME"
    assert v("CITATION : le ciel était blanc")["action"] == "CITATION"
    assert v("CITATION : jamais dit ceci")["action"] == "SILENCE"
    assert v("ÉNIGME : x", interpretations=1)["action"] == "SILENCE"
    assert v("Je vous écoute.")["ecart"] == "réponse hors contrat"
    assert v("SILENCE\nRELANCE : oui")["action"] == "SILENCE"
    assert v("REFUS", t=1)["action"] == "REFUS"


def test_coupures():
    assert v("COUPURE : Bien.", t=9.9)["action"] == "SILENCE"
    assert v("COUPURE : Bien.")["action"] == "COUPURE"
    r = v("COUPURE SUR « maison » : Nous en restons là.")
    assert r["action"] == "COUPURE SUR" and r["cible"] == "maison"
    assert T.trouver(r["cible"], BLOC) == BLOC.index("maison") + 6      # première occurrence
    assert v('COUPURE SUR "la mère" : Bien.')["action"] == "COUPURE SUR"
    assert v("COUPURE SUR « jardin » : Bien.")["action"] == "SILENCE"
