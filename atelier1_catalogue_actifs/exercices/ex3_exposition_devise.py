import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
"""Exercice 3 - Polymorphisme : exposition par devise."""
from pathlib import Path
from catalogue import Catalogue

DATA = Path(__file__).resolve().parent.parent / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")


def exposition_par_devise(catalogue, quantite):
    """Retourne {devise: valeur totale} pour une meme quantite de chaque actif."""
    # TODO : parcourir le catalogue et cumuler a.valeur_position(quantite)
    #        dans un dictionnaire (defaultdict(float) conseille)
    pass


def top_risque(catalogue, n):
    """Retourne les n actifs au niveau de risque le plus eleve, a risque egal
    le prix le plus eleve d'abord."""
    # TODO : sorted(..., key=lambda a: (a.niveau_risque(), a.prix), reverse=True)
    pass


expo = exposition_par_devise(cat, 10)
print({d: round(v, 2) for d, v in expo.items()})
print([a.nom for a in top_risque(cat, 3)])
