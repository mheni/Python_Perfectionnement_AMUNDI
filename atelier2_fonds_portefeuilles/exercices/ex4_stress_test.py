import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 4 - Stress test : choc sur les actions."""
from catalogue import Catalogue
from chargement import charger_fonds

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)

from actifs import Action


def stress_actions(catalogue, liste_fonds, choc):
    """Applique 'choc' (ex. -0.10) au prix de toutes les actions du catalogue et
    retourne {code_fonds: variation_relative_de_la_VL}. Les prix d'origine
    doivent etre restaures meme en cas d'erreur (try/finally)."""
    # TODO 1 : memoriser les prix d'origine {isin: prix} des actions
    # TODO 2 : memoriser les VL avant choc
    # TODO 3 : dans un try, appliquer a.prix = a.prix * (1 + choc)
    #          et calculer la variation (VL_apres / VL_avant - 1)
    # TODO 4 : dans le finally, restaurer les prix d'origine
    pass


resultat = stress_actions(cat, list(fonds.values()), -0.10)
for code, var in resultat.items():
    print(f"{code} {var:+.2%}")
print(round(fonds["FR-ACT-001"].valeur_liquidative, 2))
