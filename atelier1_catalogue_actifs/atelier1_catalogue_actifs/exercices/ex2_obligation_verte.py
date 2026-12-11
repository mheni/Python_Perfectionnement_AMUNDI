import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
"""Exercice 2 - Heritage : creer ObligationVerte(Obligation)."""
from datetime import date
from actifs import Obligation
from emetteur import Emetteur


class ObligationVerte(Obligation):
    # TODO 1 : __init__ avec un parametre supplementaire 'label' (ex. "Green Bond"),
    #          appeler super().__init__(...) puis stocker self.label
    # TODO 2 : redefinir niveau_risque() pour retourner le risque de la classe
    #          mere moins 1 (utiliser super())
    # TODO 3 : redefinir __repr__ pour ajouter le label a la representation
    #          (reutiliser super().__repr__())
    pass


if __name__ == "__main__":
    em = Emetteur("Etat Francais", "FR", "AA")
    ov = ObligationVerte("FR0000000176", "OAT Verte 2039", "EUR", 97.0, em,
                         3.0, date(2039, 6, 25), label="Green Bond")
    print(ov)
    print(ov.niveau_risque())
    print(isinstance(ov, Obligation), ov.classe_actif)
    print(round(ov.rendement_courant(), 2))
