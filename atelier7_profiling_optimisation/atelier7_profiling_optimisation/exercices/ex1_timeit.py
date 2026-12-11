"""Exercice 1 - timeit : mesurer et comparer."""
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
    """Retourne le temps moyen d'un appel, en secondes (meilleure de 3 series)."""
    # TODO 1 : utiliser timeit.repeat(fonction, number=nombre, repeat=3), prendre min(...),
    #          diviser par 'nombre'
    pass


t_boucle, t_numpy = mesurer(valeur_boucle), mesurer(valeur_numpy)
# TODO 2 : afficher si les deux resultats sont egaux a 1e-6 pres (math.isclose avec rel_tol)
# TODO 3 : afficher "numpy au moins 10 fois plus rapide : True/False"
