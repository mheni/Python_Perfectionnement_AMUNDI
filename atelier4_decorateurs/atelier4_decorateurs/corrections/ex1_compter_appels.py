import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 1 - @compter_appels (correction)."""
import functools


def compter_appels(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.nb_appels += 1
        return func(*args, **kwargs)
    wrapper.nb_appels = 0
    return wrapper


@compter_appels
def valeur_position(prix, quantite):
    """Valeur d'une position : prix x quantite."""
    return prix * quantite


print(valeur_position(120.5, 10), valeur_position(45.2, 4))
print(valeur_position.nb_appels)
print(valeur_position.__name__)
print(valeur_position.__doc__)
