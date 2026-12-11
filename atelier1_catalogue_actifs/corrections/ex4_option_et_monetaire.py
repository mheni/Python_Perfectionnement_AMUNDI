import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "solution"))
"""Exercice 4 - Nouvelle sous-classe : Option 'dans la monnaie' et fonds monetaire."""
from datetime import date
from pathlib import Path
from actifs import Option, Derive, Monetaire
from catalogue import Catalogue

DATA = Path(__file__).resolve().parent.parent / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
AUJOURDHUI = date(2026, 12, 11)


# En correction, la methode est ajoutee par extension ; dans votre actifs.py,
# placez-la directement dans la classe Option.
def dans_la_monnaie(self, cours):
    return self.valeur_intrinseque(cours) > 0


Option.dans_la_monnaie = dans_la_monnaie


def echeances_proches(catalogue, aujourdhui, jours):
    proches = [d for d in catalogue.filtrer(Derive)
               if d.jours_avant_echeance(aujourdhui) < jours]
    return sorted(proches, key=lambda d: d.echeance)


call, put = cat["DE0000000135"], cat["DE0000000143"]
print(call.dans_la_monnaie(5000), put.dans_la_monnaie(5000))
print([d.nom for d in echeances_proches(cat, AUJOURDHUI, 150)])
mm = cat["FR0000000119"]
print(round(mm.valeur_position(100) * mm.taux / 100, 2))
