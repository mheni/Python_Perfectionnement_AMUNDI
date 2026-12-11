import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
"""Exercice 4 - Nouvelle sous-classe : Option 'dans la monnaie' et fonds monetaire."""
from datetime import date
from pathlib import Path
from actifs import Option, Monetaire
from catalogue import Catalogue

DATA = Path(__file__).resolve().parent.parent / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
AUJOURDHUI = date(2026, 12, 11)

# TODO 1 : ajouter a Option (dans votre actifs.py) une methode
#          dans_la_monnaie(cours) -> True si valeur_intrinseque(cours) > 0

# TODO 2 : ecrire echeances_proches(catalogue, aujourdhui, jours) qui retourne
#          les derives dont l'echeance est dans moins de 'jours' jours,
#          tries par echeance croissante

# TODO 3 : calculer l'interet annuel d'une position de 100 parts du fonds
#          monetaire : valeur_position(100) * taux / 100

# Affichages attendus (voir l'enonce)
