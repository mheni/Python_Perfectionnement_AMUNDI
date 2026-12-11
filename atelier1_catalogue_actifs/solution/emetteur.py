"""Emetteur d'un actif (societe, Etat, fournisseur d'ETF...)."""
from dataclasses import dataclass

NOTATIONS = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC"]


@dataclass(frozen=True)
class Emetteur:
    """Objet valeur : immuable (frozen) et comparable automatiquement."""
    nom: str
    pays: str
    notation: str

    def __post_init__(self):
        if self.notation not in NOTATIONS:
            raise ValueError(f"Notation inconnue : {self.notation}")

    @property
    def investment_grade(self):
        # BBB et mieux = "investment grade"
        return NOTATIONS.index(self.notation) <= NOTATIONS.index("BBB")
