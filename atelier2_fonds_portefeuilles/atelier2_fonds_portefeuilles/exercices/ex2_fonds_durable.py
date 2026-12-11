import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 2 - Heritage et Template Method : FondsActionsDurable."""
from catalogue import Catalogue
from chargement import charger_fonds

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)

from fonds import FondsActions
from actifs import Action


class FondsActionsDurable(FondsActions):
    # TODO 1 : redefinir _regles_specifiques()
    #          - recuperer d'abord les anomalies de la classe mere avec super()
    #          - ajouter une anomalie "<nom> : secteur Energie exclu" pour chaque
    #            position dont l'actif est une Action du secteur "Energie"
    # TODO 2 : fixer TAUX_FRAIS a 0.018
    pass


# Reconstruction d'un fonds durable a partir du fonds actions existant
base = fonds["FR-ACT-001"]
durable = FondsActionsDurable("FR-DUR-001", "Fonds Actions Durable", "EUR", base.nb_parts, base.liquidites)
for p in base.portefeuille:
    durable.portefeuille.ajouter(p.actif, p.quantite)

print(durable)
print(durable.controler_conformite())
print(round(durable.frais_annuels(), 2))
