import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 3 - Decorateur sous forme de classe : Memoriser."""
import functools


class Memoriser:
    # TODO 1 : __init__(self, func) : functools.update_wrapper(self, func),
    #          stocker self.func, self.cache = {}, self.hits = 0, self.misses = 0
    # TODO 2 : __call__(self, *args) : si args est deja dans le cache,
    #          incrementer hits et retourner la valeur ; sinon incrementer misses,
    #          calculer, memoriser et retourner
    pass


@Memoriser
def cout_total(prix, quantite, frais):
    print("  calcul en cours...")
    return round(prix * quantite * (1 + frais), 2)


print(cout_total(120.5, 100, 0.002))
print(cout_total(120.5, 100, 0.002))
print(cout_total(45.2, 100, 0.002))
print(cout_total.hits, cout_total.misses)
print(cout_total.__name__)
