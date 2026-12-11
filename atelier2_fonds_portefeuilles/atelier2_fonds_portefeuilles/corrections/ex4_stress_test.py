import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 4 - Stress test : choc sur les actions (correction)."""
from catalogue import Catalogue
from chargement import charger_fonds

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)

from actifs import Action


def stress_actions(catalogue, liste_fonds, choc):
    actions = catalogue.filtrer(Action)
    origine = {a.isin: a.prix for a in actions}
    avant = {f.code: f.valeur_liquidative for f in liste_fonds}
    try:
        for a in actions:
            a.prix = a.prix * (1 + choc)
        return {f.code: f.valeur_liquidative / avant[f.code] - 1 for f in liste_fonds}
    finally:
        for a in actions:
            a.prix = origine[a.isin]


resultat = stress_actions(cat, list(fonds.values()), -0.10)
for code, var in resultat.items():
    print(f"{code} {var:+.2%}")
print(round(fonds["FR-ACT-001"].valeur_liquidative, 2))
