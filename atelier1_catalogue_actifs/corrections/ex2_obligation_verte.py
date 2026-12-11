import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "solution"))
"""Exercice 2 - Heritage : creer ObligationVerte(Obligation)."""
from datetime import date
from actifs import Obligation
from emetteur import Emetteur


class ObligationVerte(Obligation):
    def __init__(self, isin, nom, devise, prix, emetteur, coupon, maturite,
                 nominal=100.0, label="Green Bond"):
        super().__init__(isin, nom, devise, prix, emetteur, coupon, maturite, nominal)
        self.label = label

    def niveau_risque(self):
        return super().niveau_risque() - 1

    def __repr__(self):
        return super().__repr__() + f" [{self.label}]"


if __name__ == "__main__":
    em = Emetteur("Etat Francais", "FR", "AA")
    ov = ObligationVerte("FR0000000176", "OAT Verte 2039", "EUR", 97.0, em,
                         3.0, date(2039, 6, 25), label="Green Bond")
    print(ov)
    print(ov.niveau_risque())
    print(isinstance(ov, Obligation), ov.classe_actif)
    print(round(ov.rendement_courant(), 2))
