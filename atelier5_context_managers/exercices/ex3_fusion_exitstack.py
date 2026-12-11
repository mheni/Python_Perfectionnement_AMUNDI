import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 3 - ExitStack : ouvrir un nombre variable de fichiers."""
from contextlib import ExitStack
from fichiers import lecture_positions

DATA = RACINE / "data"


def fusionner(chemins):
    """Retourne {isin: quantite totale} en lisant tous les fichiers de 'chemins'.
    Tous les fichiers doivent etre ouverts en meme temps puis fermes."""
    # TODO 1 : with ExitStack() as pile:
    # TODO 2 : pour chaque chemin, flux = pile.enter_context(lecture_positions(chemin))
    #          et memoriser les flux dans une liste
    # TODO 3 : parcourir tous les flux et cumuler quantite par isin dans un dict
    pass


chemins = sorted((DATA / "par_fonds").glob("*.csv"))
print([c.name for c in chemins])
total = fusionner(chemins)
print(len(total), "ISIN distincts")
print(total["FR0000000011"], total["ES0000000044"])
print(sum(total.values()))
