import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 3 - Polymorphisme : rapport consolide de la gamme."""
from catalogue import Catalogue
from chargement import charger_fonds

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)


def exposition_globale(liste_fonds):
    """Retourne {classe: valeur} cumulee sur tous les fonds."""
    # TODO : parcourir les fonds, puis fonds.portefeuille.repartition(),
    #        et cumuler dans un defaultdict(float)
    pass


def classement_frais(liste_fonds):
    """Retourne [(nom, frais_annuels)] tries par frais decroissants."""
    # TODO : utiliser sorted(..., key=..., reverse=True) et f.frais_annuels()
    pass


def fonds_les_plus_risques(liste_fonds, n):
    """Retourne les noms des n fonds avec le risque_moyen() le plus eleve."""
    # TODO
    pass


liste = list(fonds.values())
print({c: round(v, 2) for c, v in exposition_globale(liste).items()})
print([(n, round(fr, 2)) for n, fr in classement_frais(liste)])
print(fonds_les_plus_risques(liste, 2))
