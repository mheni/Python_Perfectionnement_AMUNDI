import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 2 - @limite_montant (correction)."""
import functools
import inspect


def limite_montant(maximum):
    def decorateur(func):
        signature = inspect.signature(func)

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            montant = signature.bind(*args, **kwargs).arguments["montant"]
            if montant > maximum:
                raise ValueError(f"Montant {montant:,.0f} > limite {maximum:,.0f}")
            return func(*args, **kwargs)
        return wrapper
    return decorateur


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
