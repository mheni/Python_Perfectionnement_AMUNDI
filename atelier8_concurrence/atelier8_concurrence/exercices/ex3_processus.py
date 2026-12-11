"""Exercice 3 - Repartir un calcul sur plusieurs processus (ProcessPoolExecutor)."""
import math
from concurrent.futures import ProcessPoolExecutor


def somme_carres(bornes):
    """Fonction de premier niveau (picklable) : somme des carres de debut a fin (exclu)."""
    debut, fin = bornes
    return sum(i * i for i in range(debut, fin))


def decouper(n, nb_morceaux):
    """Decoupe range(n) en morceaux consecutifs de taille ceil(n / nb_morceaux) (le dernier peut
    etre plus petit). Exemple : decouper(10, 3) -> [(0, 4), (4, 8), (8, 10)]"""
    # TODO 1 : calculer la taille (math.ceil) puis construire la liste de couples (debut, fin)
    pass


def somme_carres_parallele(n, nb_processus):
    # TODO 2 : decouper(n, nb_processus), puis
    #          with ProcessPoolExecutor(max_workers=nb_processus) as pool : pool.map(somme_carres, morceaux)
    #          et retourner la somme des resultats partiels
    pass


if __name__ == "__main__":                       # INDISPENSABLE avec multiprocessing
    n = 3_000_000
    attendu = (n - 1) * n * (2 * n - 1) // 6     # formule exacte de la somme des carres
    print(len(decouper(n, 4)), decouper(10, 3))
    print("Resultat exact :", somme_carres_parallele(n, 4) == attendu)
