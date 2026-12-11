"""Hierarchie des fonds : classe abstraite + 4 specialisations."""
from abc import ABC, abstractmethod

from portefeuille import Portefeuille


class Fonds(ABC):
    # Attributs de classe : parametres propres a chaque type de fonds
    TAUX_FRAIS = 0.010          # frais de gestion annuels (1,0 %)
    POIDS_MAX_LIGNE = 0.35      # une ligne ne depasse pas 35 % de l'actif net

    def __init__(self, code, nom, devise, nb_parts, liquidites=0.0):
        self.code = code
        self.nom = nom
        self.devise = devise
        self._nb_parts = None
        self._liquidites = None
        self.nb_parts = nb_parts           # setters -> validation
        self.liquidites = liquidites
        self.portefeuille = Portefeuille(devise)   # composition

    # --- Encapsulation ---
    @property
    def nb_parts(self):
        return self._nb_parts

    @nb_parts.setter
    def nb_parts(self, valeur):
        if valeur <= 0:
            raise ValueError("Le nombre de parts doit etre strictement positif")
        self._nb_parts = valeur

    @property
    def liquidites(self):
        return self._liquidites

    @liquidites.setter
    def liquidites(self, valeur):
        if valeur < 0:
            raise ValueError("Les liquidites ne peuvent pas etre negatives")
        self._liquidites = valeur

    @property
    def valeur_liquidative(self):          # PAS de setter : la VL se calcule
        return self.calculer_valorisation() / self._nb_parts

    # --- Valorisation et indicateurs ---
    def calculer_valorisation(self):
        """Actif net = valeur du portefeuille + liquidites."""
        return self.portefeuille.valeur_totale() + self._liquidites

    def poids_par_classe(self):
        actif_net = self.calculer_valorisation()
        poids = {c: v / actif_net for c, v in self.portefeuille.repartition().items()}
        poids["Liquidites"] = self._liquidites / actif_net
        return poids

    def poids(self, *classes):
        repartition = self.poids_par_classe()
        return sum(repartition.get(c, 0.0) for c in classes)

    def frais_annuels(self):
        return self.calculer_valorisation() * self.TAUX_FRAIS

    def risque_moyen(self):
        """Niveau de risque pondere par la valeur (polymorphisme des actifs)."""
        total = self.portefeuille.valeur_totale()
        return sum(p.actif.niveau_risque() * p.valeur() for p in self.portefeuille) / total

    # --- Conformite : patron "Template Method" ---
    def controler_conformite(self):
        anomalies = []
        actif_net = self.calculer_valorisation()
        for p in self.portefeuille:                     # regle commune
            poids_ligne = p.valeur() / actif_net
            if poids_ligne > self.POIDS_MAX_LIGNE:
                anomalies.append(
                    f"{p.actif.nom} : {poids_ligne:.1%} > maximum {self.POIDS_MAX_LIGNE:.0%} par ligne")
        anomalies.extend(self._regles_specifiques())    # regles propres au type
        return anomalies

    @abstractmethod
    def _regles_specifiques(self):
        """Retourne la liste des anomalies propres a ce type de fonds."""

    # --- Methodes speciales ---
    def __len__(self):
        return len(self.portefeuille)

    def __lt__(self, autre):
        return self.calculer_valorisation() < autre.calculer_valorisation()

    def __repr__(self):
        return (f"{type(self).__name__}({self.code!r}, {self.nom!r}, "
                f"VL={self.valeur_liquidative:.2f} {self.devise})")


class FondsActions(Fonds):
    TAUX_FRAIS = 0.015

    def _regles_specifiques(self):
        anomalies = []
        if self.poids("Actions") < 0.90:
            anomalies.append(f"Actions {self.poids('Actions'):.1%} < minimum 90%")
        if self.poids("Derives") > 0:
            anomalies.append("Derives interdits dans un fonds actions")
        return anomalies


class FondsObligataire(Fonds):
    TAUX_FRAIS = 0.008

    def _regles_specifiques(self):
        anomalies = []
        if self.poids("Obligations") < 0.80:
            anomalies.append(f"Obligations {self.poids('Obligations'):.1%} < minimum 80%")
        for p in self.portefeuille:
            if p.actif.classe_actif == "Obligations" and not p.actif.emetteur.investment_grade:
                anomalies.append(f"{p.actif.nom} : emetteur non investment grade")
        return anomalies


class FondsDiversifie(Fonds):
    TAUX_FRAIS = 0.012

    def _regles_specifiques(self):
        anomalies = []
        if self.poids("Actions", "ETF") > 0.60:
            anomalies.append(f"Actions + ETF {self.poids('Actions', 'ETF'):.1%} > maximum 60%")
        if self.poids("Obligations") < 0.20:
            anomalies.append(f"Obligations {self.poids('Obligations'):.1%} < minimum 20%")
        if self.poids("Derives") > 0.05:
            anomalies.append(f"Derives {self.poids('Derives'):.1%} > maximum 5%")
        return anomalies


class FondsMonetaire(Fonds):
    TAUX_FRAIS = 0.002
    POIDS_MAX_LIGNE = 1.0       # un fonds monetaire peut etre mono-ligne

    def _regles_specifiques(self):
        anomalies = []
        if self.poids("Monetaire") < 0.95:
            anomalies.append(f"Monetaire {self.poids('Monetaire'):.1%} < minimum 95%")
        return anomalies
