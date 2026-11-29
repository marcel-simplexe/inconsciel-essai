import base64
import datetime as dt
import json
from src import rendu, lieu, agenda
from src.horloge import PARIS

AFF = int(dt.datetime(2027, 1, 2, 17, 7, tzinfo=PARIS).timestamp() * 1000)    # annoncée 17:00, décalée de 7 min
P = AFF - 86_400_000                  # produite la veille, même heure


def seance(statut="close", analyste=True):
    a = {"integral": "un deux trois\n\nquatre cinq six", "entendu": "un deux trois\n\nquatre",
         "silence": False, "t_texte_ms": P + 30_000, "fin_appel_ms": P + 32_000,
         "flux": {"debut_texte_s": 3.5, "fragments": [[0, "un d"], [100, "eux trois\n"], [900, "\nquatre ci"],
                                                     [100, "nq six"]]}}
    t = {"n": 1, "analysant": a}
    if analyste:
        t["analyste"] = {"action": "COUPURE SUR", "mots": "Bien.", "fin_appel_ms": P + 50_000}
    return {"id": "2027-01-02-1700", "date": "2027-01-02", "heure_prevue": "17:00", "statut": statut,
            "ouvert_ms": P, "affichage_ms": AFF, "ouverture": {"texte": "Dites tout."}, "tours": [t]}


def test_evenements_au_rythme_de_la_production(depot):
    conf = lieu.config(depot)
    ev, fin = rendu.evenements(seance(), conf)
    textes = "".join(x[2] for x in ev if x[1] == "t")
    assert "quatre" in textes and "cinq" not in textes          # rien de ce qui n'a pas été entendu
    assert ev[0][0] == 0 and ev[0][1] == "i"                      # l'ouverture, à l'heure d'affichage
    p = [x for x in ev if x[1] == "p"][0][0]
    fin_ouv = [x for x in ev if x[1] == "t"][1][0]
    assert p - fin_ouv >= 25_000                                  # l'écart réel avant le bloc (30 s, moins la lecture)
    assert fin <= (21 * 60 - (17 * 60 + 7)) * 60_000              # tout tient dans la fenêtre


def test_fenetre_resserre_les_ecarts(depot):
    conf = lieu.config(depot)
    S = seance()
    S["heure_prevue"] = "20:00"
    S["affichage_ms"] = int(dt.datetime(2027, 1, 2, 20, 10, tzinfo=PARIS).timestamp() * 1000)
    # 60 blocs séparés de 45 s : plus long que les 40 minutes qui restent avant 21 h
    tours = []
    for k in range(60):
        tours.append({"n": k, "analysant": {"integral": "mot " * 60, "entendu": "mot " * 60, "silence": False,
                                            "t_texte_ms": P + k * 120_000, "fin_appel_ms": P + k * 120_000 + 1000},
                      "analyste": {"action": "SILENCE", "mots": "", "fin_appel_ms": P + k * 120_000 + 2000}})
    S["tours"] = tours
    ev, fin = rendu.evenements(S, conf)
    assert fin <= 50 * 60_000 + 1                                 # de 20:10 à 21:00


def test_bloc_en_attente_cache(depot):
    S = seance(statut="parole", analyste=False)
    assert rendu.tours_visibles(S) == []
    assert "quatre" not in rendu._corps_seance(S)


def test_avant_pendant_apres(depot):
    conf = lieu.config(depot)
    S = seance()
    avant = rendu._seance_html(S, "fr", conf, AFF - 1000)
    assert "quatre" not in avant and "samedi 2 janvier 2027 &middot; 17h00" in avant
    code = avant.split('data-ev="')[1].split('"')[0]
    assert "quatre" in "".join(x[2] for x in json.loads(base64.b64decode(code)))
    apres = rendu._seance_html(S, "fr", conf, AFF + 3_600_000)
    assert "quatre" in apres and "data-ev" not in apres


def test_annonce_avec_heure_et_noir(depot):
    import tools.armer as armer
    from src.horloge import HorlogeSimulee
    h = HorlogeSimulee(dt.datetime(2026, 12, 20, 12, 0, tzinfo=PARIS))
    e = armer.armer(depot, "oeuvre", h, graine=3)
    agenda.assurer(depot, e, lieu.config(depot), dt.datetime(2027, 1, 1, 10, 0, tzinfo=PARIS))
    aff, p = rendu.prochaine(depot, dt.datetime(2027, 1, 1, 10, 0, tzinfo=PARIS))
    assert p["date"] == "2027-01-02"
    page = rendu.page(depot, "fr", lieu.config(depot)["page"])
    hh = e["premiere_seance"]["heure"]
    assert "Prochaine s&eacute;ance&nbsp;: </span>samedi 2 janvier 2027 &middot; %sh00" % hh[:2] in page
    assert "#666699" not in page and 'link="#000000"' in page


def test_page_ligne_et_documentation(depot):
    import os
    import zipfile
    conf = lieu.config(depot)
    h = rendu._shell_ligne("fr", "", conf["page"])
    assert '(FR/<a href="en.html">EN</a>)' in h and 'align="right"' in h
    assert "documentation" in h and ".zip" not in h                # pas de lien tant qu'il n'y a pas de PDF
    d = os.path.join(depot, "docs", "documentation")
    os.makedirs(d, exist_ok=True)
    for nom in ("I-principes-et-conception.pdf", "IV-note-de-fabrication.pdf"):
        open(os.path.join(d, nom), "wb").write(b"%PDF-1.4 " + nom.encode())
    rendu.rendre(depot)
    page = open(os.path.join(depot, "docs", "index.html"), encoding="utf-8").read()
    assert '<a href="documentation/inconsciel-documentation.zip">documentation</a>' in page
    z = os.path.join(d, "inconsciel-documentation.zip")
    noms = zipfile.ZipFile(z).namelist()
    assert noms == ["inconsciel-documentation/I-principes-et-conception.pdf",
                    "inconsciel-documentation/IV-note-de-fabrication.pdf"]
    avant = open(z, "rb").read()
    rendu.rendre(depot)
    assert open(z, "rb").read() == avant                          # déterministe : pas de commit inutile
