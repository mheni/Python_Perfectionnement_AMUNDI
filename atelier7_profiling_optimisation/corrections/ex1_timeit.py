"""Exercice 1 - timeit (correction)."""
import math
import timeit

import numpy as np

quantites = list(range(1, 100_001))
cours = [100.0 + (i % 50) for i in range(100_000)]
q_np, c_np = np.array(quantites, dtype=float), np.array(cours)


def valeur_boucle():
    total = 0.0
    for i in range(len(quantites)):
        total += quantites[i] * cours[i]
    return total


def valeur_numpy():
    return float(np.dot(q_np, c_np))


def mesurer(fonction, nombre=20):
    return min(timeit.repeat(fonction, number=nombre, repeat=3)) / nombre


t_boucle, t_numpy = mesurer(valeur_boucle), mesurer(valeur_numpy)
print("Resultats egaux :", math.isclose(valeur_boucle(), valeur_numpy(), rel_tol=1e-6))
print("numpy au moins 10 fois plus rapide :", t_boucle > 10 * t_numpy)
