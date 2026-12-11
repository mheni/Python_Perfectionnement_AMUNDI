"""Mesures de risque : une classe abstraite, un meme contrat, des calculs differents."""
import math
from abc import ABC, abstractmethod
from statistics import NormalDist


class Mesure(ABC):
    """Contrat commun : toute mesure recoit une SerieRendements et retourne un nombre.
    Convention : le resultat est POSITIF et d'autant plus eleve que le risque est grand."""

    LIBELLE = "Mesure"

    @property
    def nom(self):
        return self.LIBELLE

    @abstractmethod
    def calculer(self, serie):
        """Retourne la valeur de la mesure (ex. 0.05 = 5 %)."""

    def __call__(self, serie):                 # permet d'ecrire mesure(serie)
        return self.calculer(serie)

    def __repr__(self):
        return f"{type(self).__name__}({self.nom!r})"


class Volatilite(Mesure):
    LIBELLE = "Volatilite"

    def __init__(self, jours_par_an=252):
        self.jours_par_an = jours_par_an

    def calculer(self, serie):
        return serie.ecart_type() * math.sqrt(self.jours_par_an)    # annualisee


class MaxDrawdown(Mesure):
    LIBELLE = "Max drawdown"

    def calculer(self, serie):
        sommet = 1.0
        pire = 0.0
        for valeur in serie.indice_cumule():
            sommet = max(sommet, valeur)
            pire = max(pire, (sommet - valeur) / sommet)
        return pire


class VaR(Mesure, ABC):
    """Classe intermediaire abstraite : factorise le niveau de confiance."""

    def __init__(self, niveau=0.95):
        if not 0.5 < niveau < 1:
            raise ValueError("Le niveau de confiance doit etre compris entre 0,5 et 1")
        self.niveau = niveau

    @property
    def nom(self):                             # redefinition d'une propriete
        return f"{self.LIBELLE} {self.niveau:.0%}"


class VaRHistorique(VaR):
    LIBELLE = "VaR historique"

    def calculer(self, serie):
        tries = sorted(serie)
        rang = int((1 - self.niveau) * len(tries))
        return -tries[rang]                    # perte (positive) non depassee a ce niveau


class VaRParametrique(VaR):
    LIBELLE = "VaR parametrique"

    def calculer(self, serie):
        z = NormalDist().inv_cdf(1 - self.niveau)       # quantile de la loi normale
        return -(serie.moyenne() + z * serie.ecart_type())


class ExpectedShortfall(VaRHistorique):
    """Perte moyenne dans les cas ou la VaR est depassee (reutilise le rang de la VaR)."""
    LIBELLE = "Expected shortfall"

    def calculer(self, serie):
        tries = sorted(serie)
        rang = max(int((1 - self.niveau) * len(tries)), 1)
        queue = tries[:rang]
        return -sum(queue) / len(queue)
