#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cout.py — le coût réel des séances archivées, d'après l'usage rendu par l'API, et
sa projection sur un mois (trois séances par semaine). Écrit essais/cout.md."""
from __future__ import annotations
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import lieu   # noqa: E402

SEANCES_PAR_MOIS = 3 * 52.18 / 12


def tarif(conf, modele):
    tab = conf["technique"]["prix_par_million"]
    p = tab.get(modele)
    if p is None:   # modèle inconnu (successeur) : on prend le plus proche par famille
        p = next((v for k, v in tab.items() if "-" in k and k.split("-")[1] in modele), list(tab.values())[0])
    return p


def prix(conf, modele, u):
    p = tarif(conf, modele)
    return (u.get("input_tokens", 0) * p["entree"] + u.get("output_tokens", 0) * p["sortie"]
            + (u.get("cache_creation_input_tokens") or 0) * p["cache_ecriture"]
            + (u.get("cache_read_input_tokens") or 0) * p["cache_lecture"]) / 1e6


def appels(S):
    for t in S["tours"]:
        yield "analysant", t["analysant"]
        if t.get("analyste"):
            yield "analyste", t["analyste"]
    for k in ("memoire", "carnet"):
        if (S.get("apres") or {}).get(k):
            yield k, S["apres"][k]


def main(root=None, ecrire=True):
    root = root or lieu.racine()
    conf = lieu.config(root)
    lignes, total = [], {}
    for ch in sorted(glob.glob(lieu.arch(root, "seances", "*", "*.json"))):
        S = lieu.lire(ch)
        par = {}
        for role, a in appels(S):
            if "usage" in a and a.get("modele"):
                dev = tarif(conf, a["modele"]).get("devise", "USD")
                par.setdefault(role, [0.0, dev])
                par[role][0] += prix(conf, a["modele"], a["usage"])
                total[dev] = total.get(dev, 0.0) + prix(conf, a["modele"], a["usage"])
        lignes.append((S["id"], len(S["tours"]), (S.get("fin") or {}).get("temps_min"), par))
    out = ["# Coût des séances archivées", "",
           "Hors taxes. Chaque voix est payée dans la devise de son fournisseur (USD chez Anthropic, CHF chez Infomaniak).", "",
           "| séance | blocs | durée (min) | analysant | analyste | mémoire | carnet |",
           "|---|---|---|---|---|---|---|"]

    def cel(par, k):
        return ("%.3f %s" % tuple(par[k])) if k in par else "—"
    for sid, n, d, par in lignes:
        out.append("| %s | %d | %s | %s | %s | %s | %s |" % (
            sid, n, ("%.1f" % d) if d is not None else "—", cel(par, "analysant"), cel(par, "analyste"),
            cel(par, "memoire"), cel(par, "carnet")))
    if lignes:
        k = len(lignes)
        tot = " + ".join("%.2f %s" % (v, dev) for dev, v in sorted(total.items()))
        moy = " + ".join("%.2f %s" % (v / k, dev) for dev, v in sorted(total.items()))
        mois = " + ".join("%.2f %s" % (v / k * SEANCES_PAR_MOIS, dev) for dev, v in sorted(total.items()))
        out += ["", "Séances : %d. Total : %s. Moyenne par séance : %s." % (k, tot, moy),
                "Projection mensuelle (%.1f séances) : %s." % (SEANCES_PAR_MOIS, mois)]
    else:
        out += ["", "Aucune séance archivée."]
    txt = "\n".join(out) + "\n"
    print(txt)
    if ecrire:
        os.makedirs(os.path.join(root, "essais"), exist_ok=True)
        with open(os.path.join(root, "essais", "cout.md"), "w", encoding="utf-8") as f:
            f.write(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
