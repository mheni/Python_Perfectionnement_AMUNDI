import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 1 - Encapsulation : souscriptions et rachats (correction)."""
from catalogue import Catalogue
from chargement import charger_fonds

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)

from fonds import Fonds


def souscrire(self, montant):
    parts = montant / self.valeur_liquidative      # calcule avant modification
    self.nb_parts += parts
    self.liquidites += montant
    return parts


def racheter(self, montant):
    if montant > self.liquidites:
        raise ValueError("Liquidites insuffisantes")
    parts = montant / self.valeur_liquidative
    self.nb_parts -= parts
    self.liquidites -= montant
    return parts


# Dans votre fonds.py, ces deux fonctions sont des methodes de la classe Fonds.
Fonds.souscrire = souscrire
Fonds.racheter = racheter

f = fonds["FR-ACT-001"]
vl0 = f.valeur_liquidative
parts = f.souscrire(100_000)
print(round(parts, 2), round(f.nb_parts, 2), round(f.liquidites, 2))
print(round(f.valeur_liquidative, 4) == round(vl0, 4))
f.racheter(20_000)
print(round(f.nb_parts, 2), round(f.liquidites, 2))
try:
    f.racheter(10_000_000)
except ValueError as e:
    print(e)
