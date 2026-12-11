import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 3 - fusionner avec ExitStack (correction)."""
from contextlib import ExitStack
from fichiers import lecture_positions

DATA = RACINE / "data"


def fusionner(chemins):
    total = {}
    with ExitStack() as pile:
        flux = [pile.enter_context(lecture_positions(c)) for c in chemins]
        for f in flux:
            for ligne in f:
                total[ligne["isin"]] = total.get(ligne["isin"], 0) + ligne["quantite"]
    return total                                       # tous les fichiers sont fermes


chemins = sorted((DATA / "par_fonds").glob("*.csv"))
print([c.name for c in chemins])
total = fusionner(chemins)
print(len(total), "ISIN distincts")
print(total["FR0000000011"], total["ES0000000044"])
print(sum(total.values()))
