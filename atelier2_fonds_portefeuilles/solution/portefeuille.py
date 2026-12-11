"""Un portefeuille : un ensemble de positions dans une devise unique."""
from collections import defaultdict

from position import Position


class Portefeuille:
    def __init__(self, devise):
        self.devise = devise
        self._positions = {}               # isin -> Position

    def ajouter(self, actif, quantite):
        if actif.devise != self.devise:
            raise ValueError(
                f"Devise {actif.devise} incompatible avec le portefeuille ({self.devise})")
        if actif.isin in self._positions:
            self._positions[actif.isin].quantite += quantite   # cumul
        else:
            self._positions[actif.isin] = Position(actif, quantite)

    def retirer(self, isin, quantite):
        position = self._positions[isin]
        if quantite > position.quantite:
            raise ValueError("Quantite a retirer superieure a la position")
        position.quantite -= quantite
        if position.quantite == 0:
            del self._positions[isin]

    def valeur_totale(self):
        return sum(p.valeur() for p in self)

    def repartition(self):
        """Valeur par classe d'actifs : {classe: valeur}."""
        valeurs = defaultdict(float)
        for p in self:
            valeurs[p.actif.classe_actif] += p.valeur()
        return dict(valeurs)

    def __len__(self):
        return len(self._positions)

    def __iter__(self):
        return iter(self._positions.values())

    def __contains__(self, isin):
        return isin in self._positions
