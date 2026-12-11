import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 1 - capture_erreurs (correction)."""
from contextlib import contextmanager


@contextmanager
def capture_erreurs(liste):
    try:
        yield
    except Exception as e:
        liste.append(f"{type(e).__name__}: {e}")      # l'erreur est absorbee
    finally:
        print("Bloc termine")


erreurs = []
for valeur in ("100", "abc", "250", None):
    with capture_erreurs(erreurs):
        print("quantite =", int(valeur))
print(len(erreurs))
for e in erreurs:
    print(e)
