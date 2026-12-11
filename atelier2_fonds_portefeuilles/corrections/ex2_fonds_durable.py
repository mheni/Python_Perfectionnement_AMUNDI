import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 2 - Heritage et Template Method : FondsActionsDurable (correction)."""
from catalogue import Catalogue
from chargement import charger_fonds

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)

from fonds import FondsActions
from actifs import Action


class FondsActionsDurable(FondsActions):
    TAUX_FRAIS = 0.018

    def _regles_specifiques(self):
        anomalies = super()._regles_specifiques()
        for p in self.portefeuille:
            if isinstance(p.actif, Action) and p.actif.secteur == "Energie":
                anomalies.append(f"{p.actif.nom} : secteur Energie exclu")
        return anomalies


base = fonds["FR-ACT-001"]
durable = FondsActionsDurable("FR-DUR-001", "Fonds Actions Durable", "EUR", base.nb_parts, base.liquidites)
for p in base.portefeuille:
    durable.portefeuille.ajouter(p.actif, p.quantite)

print(durable)
print(durable.controler_conformite())
print(round(durable.frais_annuels(), 2))
