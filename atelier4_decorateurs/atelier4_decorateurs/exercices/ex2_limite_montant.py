import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 2 - Decorateur parametre : @limite_montant(maximum)."""
import functools
import inspect


def limite_montant(maximum):
    # TODO 1 : retourner un decorateur qui recoit func
    # TODO 2 : dans le wrapper, recuperer la valeur du parametre "montant" avec
    #          inspect.signature(func).bind(*args, **kwargs).arguments["montant"]
    # TODO 3 : si montant > maximum, lever
    #          ValueError(f"Montant {montant:,.0f} > limite {maximum:,.0f}")
    # TODO 4 : sinon appeler func(*args, **kwargs)
    pass


@limite_montant(100_000)
def passer_ordre(fonds_code, montant, urgent=False):
    return f"Ordre de {montant:,.0f} passe sur {fonds_code}"


print(passer_ordre("FR-ACT-001", 50_000))
print(passer_ordre("FR-ACT-001", montant=100_000))
try:
    passer_ordre("FR-ACT-001", 250_000)
except ValueError as e:
    print(e)
print(passer_ordre.__name__)
