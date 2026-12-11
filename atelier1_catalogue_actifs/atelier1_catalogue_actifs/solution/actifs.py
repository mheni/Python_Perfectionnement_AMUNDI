"""Hierarchie des actifs du catalogue."""
from abc import ABC, abstractmethod
from datetime import date

from emetteur import Emetteur


class Actif(ABC):
    """Classe de base abstraite : ce que tout actif doit savoir faire."""

    # Attribut de CLASSE : partage par toutes les instances, redefini par les filles
    RISQUE_BASE = 4          # echelle 1 (faible) a 7 (eleve)
    nb_actifs_crees = 0      # compteur partage

    def __init__(self, isin, nom, devise, prix, emetteur: Emetteur):
        if len(isin) != 12:
            raise ValueError("L'ISIN doit contenir 12 caracteres")
        if prix < 0:
            raise ValueError("Le prix ne peut pas etre negatif")
        self._isin = isin              # "_" : attribut interne (encapsulation)
        self.nom = nom
        self.devise = devise
        self._prix = prix
        self.emetteur = emetteur       # composition : un actif A un emetteur
        Actif.nb_actifs_crees += 1

    # --- Encapsulation : acces controle via des proprietes ---
    @property
    def isin(self):                    # lecture seule (pas de setter)
        return self._isin

    @property
    def prix(self):
        return self._prix

    @prix.setter
    def prix(self, valeur):
        if valeur < 0:
            raise ValueError("Le prix ne peut pas etre negatif")
        self._prix = valeur

    # --- Contrat impose aux classes filles ---
    @property
    @abstractmethod
    def classe_actif(self):
        """Libelle de la classe d'actifs (Actions, Obligations...)."""

    # --- Comportement par defaut, redefinissable (polymorphisme) ---
    def valeur_position(self, quantite):
        return self._prix * quantite

    def niveau_risque(self):
        return self.RISQUE_BASE

    # --- Methodes speciales (surcharge d'operateurs) ---
    def __repr__(self):
        return (f"{type(self).__name__}(isin={self._isin!r}, nom={self.nom!r}, "
                f"prix={self._prix:.2f} {self.devise})")

    def __eq__(self, autre):
        if not isinstance(autre, Actif):
            return NotImplemented
        return self._isin == autre._isin

    def __hash__(self):                # obligatoire des que __eq__ est defini
        return hash(self._isin)

    def __lt__(self, autre):
        if not isinstance(autre, Actif):
            return NotImplemented
        return self._prix < autre._prix


class Action(Actif):
    RISQUE_BASE = 6

    def __init__(self, isin, nom, devise, prix, emetteur, secteur, dividende=0.0):
        super().__init__(isin, nom, devise, prix, emetteur)
        self.secteur = secteur
        self.dividende = dividende

    @property
    def classe_actif(self):
        return "Actions"

    def rendement_dividende(self):
        return self.dividende / self._prix if self._prix else 0.0


class Obligation(Actif):
    RISQUE_BASE = 3

    def __init__(self, isin, nom, devise, prix, emetteur, coupon, maturite, nominal=100.0):
        super().__init__(isin, nom, devise, prix, emetteur)
        self.coupon = coupon
        self.maturite = maturite
        self.nominal = nominal

    @property
    def classe_actif(self):
        return "Obligations"

    def rendement_courant(self):
        return self.nominal * self.coupon / self._prix

    def maturite_residuelle(self, aujourdhui):
        return round((self.maturite - aujourdhui).days / 365.25, 2)

    def valeur_position(self, quantite):
        # Prix cote en % du nominal
        return self._prix / 100 * self.nominal * quantite

    def niveau_risque(self):
        # Surcharge : une obligation non "investment grade" est plus risquee
        base = super().niveau_risque()
        return base if self.emetteur.investment_grade else base + 2


class ETF(Actif):
    RISQUE_BASE = 5

    def __init__(self, isin, nom, devise, prix, emetteur, indice, frais):
        super().__init__(isin, nom, devise, prix, emetteur)
        self.indice = indice
        self.frais = frais

    @property
    def classe_actif(self):
        return "ETF"


class Monetaire(Actif):
    RISQUE_BASE = 1

    def __init__(self, isin, nom, devise, prix, emetteur, taux):
        super().__init__(isin, nom, devise, prix, emetteur)
        self.taux = taux

    @property
    def classe_actif(self):
        return "Monetaire"


class Derive(Actif, ABC):
    """Classe intermediaire abstraite : factorise ce qui est commun aux derives."""
    RISQUE_BASE = 7

    def __init__(self, isin, nom, devise, prix, emetteur, sous_jacent, multiplicateur, echeance):
        super().__init__(isin, nom, devise, prix, emetteur)
        self.sous_jacent = sous_jacent
        self.multiplicateur = multiplicateur
        self.echeance = echeance

    @property
    def classe_actif(self):
        return "Derives"

    def jours_avant_echeance(self, aujourdhui):
        return (self.echeance - aujourdhui).days

    def valeur_position(self, quantite):
        return self._prix * self.multiplicateur * quantite


class Future(Derive):
    pass


class Option(Derive):
    def __init__(self, isin, nom, devise, prix, emetteur, sous_jacent,
                 multiplicateur, echeance, strike, option_type):
        super().__init__(isin, nom, devise, prix, emetteur, sous_jacent, multiplicateur, echeance)
        if option_type not in ("CALL", "PUT"):
            raise ValueError("option_type doit etre CALL ou PUT")
        self.strike = strike
        self.option_type = option_type

    def valeur_intrinseque(self, cours_sous_jacent):
        if self.option_type == "CALL":
            return max(cours_sous_jacent - self.strike, 0)
        return max(self.strike - cours_sous_jacent, 0)
