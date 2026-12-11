"""Exercice 4 - volatilites vectorisees (correction)."""
import math
import timeit
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
prix = pd.read_csv(RACINE / "data" / "historique_prix.csv", index_col="date").to_numpy()


def volatilites_boucle(matrice):
    nb_jours, nb_isin = matrice.shape
    resultats = []
    for j in range(nb_isin):
        rend = [matrice[i, j] / matrice[i - 1, j] - 1 for i in range(1, nb_jours)]
        moyenne = sum(rend) / len(rend)
        variance = sum((r - moyenne) ** 2 for r in rend) / (len(rend) - 1)
        resultats.append(math.sqrt(variance) * math.sqrt(252))
    return np.array(resultats)


def volatilites_numpy(matrice):
    rendements = matrice[1:] / matrice[:-1] - 1
    return np.std(rendements, axis=0, ddof=1) * np.sqrt(252)


v_boucle, v_numpy = volatilites_boucle(prix), volatilites_numpy(prix)
print(v_boucle.shape, v_numpy.shape)
print("Resultats identiques :", np.allclose(v_boucle, v_numpy))
t_boucle = min(timeit.repeat(lambda: volatilites_boucle(prix), number=1, repeat=3))
t_numpy = min(timeit.repeat(lambda: volatilites_numpy(prix), number=5, repeat=3)) / 5
print("Gain d'au moins x20 :", t_boucle > 20 * t_numpy)
