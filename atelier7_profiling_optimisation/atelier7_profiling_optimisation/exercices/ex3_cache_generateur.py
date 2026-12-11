"""Exercice 3 - lru_cache et generateurs."""
from functools import lru_cache

appels_reels = 0

TAUX = {"USD": 0.92, "GBP": 1.17, "CHF": 1.05}


# TODO 1 : decorer taux_change avec lru_cache(maxsize=2)
def taux_change(devise):
    """Simule un appel couteux a un service de cours."""
    global appels_reels
    appels_reels += 1
    return TAUX[devise]


for devise in ["USD", "GBP", "USD", "CHF", "USD", "GBP"]:
    taux_change(devise)
# TODO 2 : afficher appels_reels, puis taux_change.cache_info()


calculs = 0


def positions_valorisees(positions, cours):
    """Generateur : produit (isin, valeur) une position a la fois."""
    global calculs
    # TODO 3 : pour chaque (isin, quantite) de 'positions' : incrementer 'calculs',
    #          puis yield (isin, quantite * cours[isin])


positions = [("AAA", 10), ("BBB", 20), ("CCC", 30), ("DDD", 40)]
cours = {"AAA": 1.0, "BBB": 2.0, "CCC": 3.0, "DDD": 4.0}
flux = positions_valorisees(positions, cours)
# TODO 4 : afficher type(flux).__name__, calculs (avant tout next), puis next(flux), next(flux),
#          puis calculs, puis list(flux) et calculs
