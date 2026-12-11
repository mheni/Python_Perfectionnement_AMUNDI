"""Ordres et service de traitement : les decorateurs s'empilent sur chaque methode."""
from enum import Enum
from itertools import count

from decorateurs import audite, exige_droit, log_operation, mesurer, retry


class Sens(Enum):
    ACHAT = "ACHAT"
    VENTE = "VENTE"


class StatutOrdre(Enum):
    CREE = "CREE"
    VALIDE = "VALIDE"
    EXECUTE = "EXECUTE"
    REJETE = "REJETE"
    ANNULE = "ANNULE"


class Ordre:
    _compteur = count(1)                         # compteur partage par la classe

    def __init__(self, fonds_code, isin, sens, quantite):
        if quantite <= 0:
            raise ValueError("La quantite doit etre strictement positive")
        self.id = f"ORD-{next(Ordre._compteur):03d}"
        self.fonds_code = fonds_code
        self.isin = isin
        self.sens = sens
        self.quantite = quantite
        self.statut = StatutOrdre.CREE

    def __str__(self):
        return self.id

    def __repr__(self):
        return f"Ordre({self.id}, {self.fonds_code}, {self.sens.value} {self.quantite} {self.isin}, {self.statut.value})"


class ServiceOrdres:
    def __init__(self, fonds, catalogue):
        self.fonds = fonds
        self.catalogue = catalogue
        self.echecs_marche_simules = 0           # permet de simuler un marche indisponible

    # Ordre d'empilement : le decorateur le plus haut est le plus externe.
    @audite("CREER_ORDRE")
    @log_operation
    @exige_droit("passer_ordre")
    def creer_ordre(self, utilisateur, fonds_code, isin, sens, quantite):
        if fonds_code not in self.fonds:
            raise ValueError(f"Fonds inconnu : {fonds_code}")
        if isin not in self.catalogue:
            raise ValueError(f"ISIN inconnu : {isin}")
        return Ordre(fonds_code, isin, sens, quantite)

    @audite("VALIDER_ORDRE")
    @log_operation
    @exige_droit("valider_ordre")
    def valider_ordre(self, utilisateur, ordre):
        fonds = self.fonds[ordre.fonds_code]
        actif = self.catalogue[ordre.isin]
        montant = actif.valeur_position(ordre.quantite)
        if ordre.sens is Sens.ACHAT and montant > fonds.liquidites:
            ordre.statut = StatutOrdre.REJETE
            raise ValueError(f"Liquidites insuffisantes ({montant:,.0f} > {fonds.liquidites:,.0f})")
        if ordre.sens is Sens.VENTE:
            detenu = sum(p.quantite for p in fonds.portefeuille if p.actif.isin == ordre.isin)
            if ordre.quantite > detenu:
                ordre.statut = StatutOrdre.REJETE
                raise ValueError(f"Position insuffisante ({ordre.quantite} > {detenu})")
        ordre.statut = StatutOrdre.VALIDE

    @audite("EXECUTER_ORDRE")
    @log_operation
    @exige_droit("executer_ordre")
    @retry(max_tentatives=3, exceptions=(ConnectionError,))
    @mesurer
    def executer_ordre(self, utilisateur, ordre):
        if ordre.statut is not StatutOrdre.VALIDE:
            raise ValueError(f"{ordre.id} n'est pas valide (statut {ordre.statut.value})")
        self._envoyer_au_marche(ordre)
        fonds = self.fonds[ordre.fonds_code]
        actif = self.catalogue[ordre.isin]
        montant = actif.valeur_position(ordre.quantite)
        if ordre.sens is Sens.ACHAT:
            fonds.portefeuille.ajouter(actif, ordre.quantite)
            fonds.liquidites -= montant
        else:
            fonds.portefeuille.retirer(ordre.isin, ordre.quantite)
            fonds.liquidites += montant
        ordre.statut = StatutOrdre.EXECUTE
        return ordre

    def _envoyer_au_marche(self, ordre):
        if self.echecs_marche_simules > 0:
            self.echecs_marche_simules -= 1
            raise ConnectionError("Marche indisponible")
