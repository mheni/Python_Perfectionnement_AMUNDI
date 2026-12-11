"""Exercice 3 - lru_cache et generateurs (correction)."""
from functools import lru_cache

appels_reels = 0

TAUX = {"USD": 0.92, "GBP": 1.17, "CHF": 1.05}


@lru_cache(maxsize=2)
def taux_change(devise):
    global appels_reels
    appels_reels += 1
    return TAUX[devise]


for devise in ["USD", "GBP", "USD", "CHF", "USD", "GBP"]:
    taux_change(devise)
print("Appels reels :", appels_reels)
print(taux_change.cache_info())


calculs = 0


def positions_valorisees(positions, cours):
    global calculs
    for isin, quantite in positions:
        calculs += 1
        yield isin, quantite * cours[isin]


positions = [("AAA", 10), ("BBB", 20), ("CCC", 30), ("DDD", 40)]
cours = {"AAA": 1.0, "BBB": 2.0, "CCC": 3.0, "DDD": 4.0}
flux = positions_valorisees(positions, cours)
print(type(flux).__name__, calculs)
print(next(flux), next(flux))
print(calculs)
print(list(flux))
print(calculs)
