import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 1 - Ecrire un decorateur simple : @compter_appels."""
import functools


def compter_appels(func):
    # TODO 1 : definir wrapper(*args, **kwargs) decore par @functools.wraps(func)
    # TODO 2 : initialiser wrapper.nb_appels = 0 (attribut de la fonction)
    # TODO 3 : dans wrapper, incrementer wrapper.nb_appels puis appeler func(*args, **kwargs)
    # TODO 4 : retourner wrapper
    pass


@compter_appels
def valeur_position(prix, quantite):
    """Valeur d'une position : prix x quantite."""
    return prix * quantite


print(valeur_position(120.5, 10), valeur_position(45.2, 4))
print(valeur_position.nb_appels)
print(valeur_position.__name__)
print(valeur_position.__doc__)
