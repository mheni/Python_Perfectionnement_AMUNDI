"""Exercice 3 - ProcessPoolExecutor (correction)."""
import math
from concurrent.futures import ProcessPoolExecutor


def somme_carres(bornes):
    debut, fin = bornes
    return sum(i * i for i in range(debut, fin))


def decouper(n, nb_morceaux):
    taille = math.ceil(n / nb_morceaux)
    return [(debut, min(debut + taille, n)) for debut in range(0, n, taille)]


def somme_carres_parallele(n, nb_processus):
    morceaux = decouper(n, nb_processus)
    with ProcessPoolExecutor(max_workers=nb_processus) as pool:
        return sum(pool.map(somme_carres, morceaux))


if __name__ == "__main__":
    n = 3_000_000
    attendu = (n - 1) * n * (2 * n - 1) // 6
    print(len(decouper(n, 4)), decouper(10, 3))
    print("Resultat exact :", somme_carres_parallele(n, 4) == attendu)
