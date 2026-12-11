import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 1 - Encapsulation : souscriptions et rachats.

A faire dans VOTRE src/fonds.py, dans la classe Fonds :

    def souscrire(self, montant):
        # TODO 1 : calculer les parts emises = montant / valeur_liquidative
        #          (a calculer AVANT de modifier quoi que ce soit)
        # TODO 2 : augmenter nb_parts et liquidites, retourner les parts emises

    def racheter(self, montant):
        # TODO 3 : lever ValueError("Liquidites insuffisantes") si montant > liquidites
        # TODO 4 : calculer les parts annulees, diminuer nb_parts et liquidites
        # La VL ne doit pas changer.
"""
from catalogue import Catalogue
from chargement import charger_fonds

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)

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
