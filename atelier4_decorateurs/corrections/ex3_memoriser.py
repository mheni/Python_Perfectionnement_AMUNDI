import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 3 - Memoriser (correction)."""
import functools


class Memoriser:
    def __init__(self, func):
        functools.update_wrapper(self, func)
        self.func = func
        self.cache = {}
        self.hits = 0
        self.misses = 0

    def __call__(self, *args):
        if args in self.cache:
            self.hits += 1
            return self.cache[args]
        self.misses += 1
        self.cache[args] = self.func(*args)
        return self.cache[args]


@Memoriser
def cout_total(prix, quantite, frais):
    print("  calcul en cours...")
    return round(prix * quantite * (1 + frais), 2)


print(cout_total(120.5, 100, 0.002))
print(cout_total(120.5, 100, 0.002))
print(cout_total(45.2, 100, 0.002))
print(cout_total.hits, cout_total.misses)
print(cout_total.__name__)
