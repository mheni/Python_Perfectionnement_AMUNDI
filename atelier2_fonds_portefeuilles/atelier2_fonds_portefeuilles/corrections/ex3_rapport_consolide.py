import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 3 - Polymorphisme : rapport consolide de la gamme (correction)."""
from collections import defaultdict
from catalogue import Catalogue
from chargement import charger_fonds

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)


def exposition_globale(liste_fonds):
    total = defaultdict(float)
    for f in liste_fonds:
        for classe, valeur in f.portefeuille.repartition().items():
            total[classe] += valeur
    return dict(total)


def classement_frais(liste_fonds):
    return sorted(((f.nom, f.frais_annuels()) for f in liste_fonds),
                  key=lambda t: t[1], reverse=True)


def fonds_les_plus_risques(liste_fonds, n):
    return [f.nom for f in sorted(liste_fonds, key=lambda f: f.risque_moyen(), reverse=True)[:n]]


liste = list(fonds.values())
print({c: round(v, 2) for c, v in exposition_globale(liste).items()})
print([(n, round(fr, 2)) for n, fr in classement_frais(liste)])
print(fonds_les_plus_risques(liste, 2))
