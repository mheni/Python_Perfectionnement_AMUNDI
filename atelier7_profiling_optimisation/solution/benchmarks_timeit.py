"""Micro-benchmarks avec timeit : comparer plusieurs ecritures d'un meme calcul."""
import math
import random
import statistics
import timeit

import numpy as np

random.seed(1)
prix = [100.0]
for _ in range(755):
    prix.append(prix[-1] * (1 + random.gauss(0, 0.01)))
prix_np = np.array(prix)
isins = [f"FR{100000 + i:010d}" for i in range(200)]
isins_dict = {isin: i for i, isin in enumerate(isins)}
cherche = isins[-1]


def rendements_boucle(p):
    r = []
    for i in range(1, len(p)):
        r.append(p[i] / p[i - 1] - 1)
    return r


def rendements_comprehension(p):
    return [p[i] / p[i - 1] - 1 for i in range(1, len(p))]


def rendements_numpy(p):
    return p[1:] / p[:-1] - 1


def vol_boucle(r):
    n = len(r)
    m = sum(r) / n
    s = 0.0
    for x in r:
        s += (x - m) ** 2
    return math.sqrt(s / (n - 1))


def mesurer(nom, fonction, nombre):
    total = min(timeit.repeat(fonction, number=nombre, repeat=3))
    return nom, total / nombre * 1e6      # microsecondes par appel


def afficher(titre, resultats):
    print(titre)
    base = max(t for _, t in resultats)
    for nom, t in resultats:
        print(f"  {nom:<34} {t:>10.2f} us   x{base / t:>6.1f} par rapport au plus lent")
    print()


if __name__ == "__main__":
    afficher("Recherche d'un ISIN parmi 200", [
        mesurer("liste : isin in liste", lambda: cherche in isins, 20000),
        mesurer("dict  : isin in dict", lambda: cherche in isins_dict, 20000),
    ])
    r_np = rendements_numpy(prix_np)
    afficher("Rendements sur 756 prix", [
        mesurer("boucle + append", lambda: rendements_boucle(prix), 500),
        mesurer("comprehension de liste", lambda: rendements_comprehension(prix), 500),
        mesurer("numpy vectorise", lambda: rendements_numpy(prix_np), 500),
    ])
    r_liste = rendements_comprehension(prix)
    afficher("Ecart-type de 755 rendements", [
        mesurer("boucle Python", lambda: vol_boucle(r_liste), 500),
        mesurer("statistics.stdev", lambda: statistics.stdev(r_liste), 500),
        mesurer("numpy.std(ddof=1)", lambda: np.std(r_np, ddof=1), 500),
    ])
