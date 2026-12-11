import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
"""Exercice 1 - Surcharge : une obligation d'un emetteur non investment grade est plus risquee."""
from datetime import date
from actifs import Obligation
from emetteur import Emetteur

# Un emetteur BB n'est pas investment grade
zeta = Emetteur("Zeta Corp", "FR", "BB")
alpha = Emetteur("Alpha Industries", "FR", "A")

o_risquee = Obligation("FR0000000150", "Zeta 2030", "EUR", 90.0, zeta, 6.5, date(2030, 1, 15))
o_sure = Obligation("FR0000000168", "Alpha 2030", "EUR", 100.0, alpha, 3.0, date(2030, 1, 15))

print(o_risquee.niveau_risque())
print(o_sure.niveau_risque())
print(zeta.investment_grade, alpha.investment_grade)
