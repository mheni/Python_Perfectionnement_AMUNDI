import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "solution"))
"""Exercice 3 - Polymorphisme : exposition par devise."""
from collections import defaultdict
from pathlib import Path
from catalogue import Catalogue

DATA = Path(__file__).resolve().parent.parent / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")


def exposition_par_devise(catalogue, quantite):
    totaux = defaultdict(float)
    for a in catalogue:
        totaux[a.devise] += a.valeur_position(quantite)
    return dict(totaux)


def top_risque(catalogue, n):
    return sorted(catalogue, key=lambda a: (a.niveau_risque(), a.prix), reverse=True)[:n]


expo = exposition_par_devise(cat, 10)
print({d: round(v, 2) for d, v in expo.items()})
print([a.nom for a in top_risque(cat, 3)])
