"""Une ligne d'un portefeuille : un actif et une quantite detenue."""


class Position:
    def __init__(self, actif, quantite):
        self.actif = actif                 # composition : une position A un actif
        self._quantite = 0
        self.quantite = quantite           # passe par le setter -> validation

    @property
    def quantite(self):
        return self._quantite

    @quantite.setter
    def quantite(self, valeur):
        if valeur < 0:
            raise ValueError("La quantite ne peut pas etre negative")
        self._quantite = valeur

    def valeur(self):
        # Delegation polymorphe : chaque type d'actif sait se valoriser
        return self.actif.valeur_position(self._quantite)

    def __repr__(self):
        return f"Position({self.actif.nom!r}, quantite={self._quantite})"
