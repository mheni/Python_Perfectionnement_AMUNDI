import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 1 - Ecrire un context manager avec @contextmanager : capture_erreurs."""
from contextlib import contextmanager


@contextmanager
def capture_erreurs(liste):
    # TODO 1 : ouvrir un bloc try autour de yield
    # TODO 2 : si une Exception est levee dans le bloc "with", l'ajouter a 'liste'
    #          sous la forme f"{type(e).__name__}: {e}" et NE PAS la relayer
    # TODO 3 : afficher "Bloc termine" dans tous les cas (finally)
    pass


erreurs = []
for valeur in ("100", "abc", "250", None):
    with capture_erreurs(erreurs):
        print("quantite =", int(valeur))
print(len(erreurs))
for e in erreurs:
    print(e)
