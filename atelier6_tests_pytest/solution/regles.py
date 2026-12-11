"""Regles metier de conformite des ordres, construites en TDD."""
from dataclasses import dataclass


def calculer_poids(valeur_ligne, actif_net):
    """Poids d'une ligne dans l'actif net (0.25 = 25 %)."""
    if actif_net <= 0:
        raise ValueError("L'actif net doit etre strictement positif")
    return valeur_ligne / actif_net


SENS_VALIDES = ("ACHAT", "VENTE")


@dataclass(frozen=True)
class OrdreDemande:
    fonds_code: str
    isin: str
    sens: str
    quantite: int

    def __post_init__(self):
        if self.sens not in SENS_VALIDES:
            raise ValueError(f"Sens invalide : {self.sens}")
        if self.quantite <= 0:
            raise ValueError("La quantite doit etre strictement positive")


def quantite_detenue(fonds, isin):
    return sum(p.quantite for p in fonds.portefeuille if p.actif.isin == isin)


def verifier_ordre(fonds, ordre, catalogue):
    """Retourne la liste des violations (liste vide = ordre conforme)."""
    if ordre.isin not in catalogue:
        return [f"ISIN inconnu : {ordre.isin}"]
    actif = catalogue[ordre.isin]
    if actif.devise != fonds.devise:
        return [f"Devise {actif.devise} incompatible avec le fonds ({fonds.devise})"]

    violations = []
    montant = actif.valeur_position(ordre.quantite)
    if ordre.sens == "VENTE":
        detenu = quantite_detenue(fonds, ordre.isin)
        if ordre.quantite > detenu:
            violations.append(f"Position insuffisante : {ordre.quantite} > {detenu}")
    else:
        if montant > fonds.liquidites:
            violations.append(f"Liquidites insuffisantes : {montant:,.0f} > {fonds.liquidites:,.0f}")
        valeur_apres = actif.valeur_position(quantite_detenue(fonds, ordre.isin) + ordre.quantite)
        poids = calculer_poids(valeur_apres, fonds.calculer_valorisation())
        if poids > fonds.POIDS_MAX_LIGNE:
            violations.append(
                f"Concentration : {actif.nom} atteindrait {poids:.1%} (> {fonds.POIDS_MAX_LIGNE:.0%})")
    return violations


def valider_rachat(fonds, nb_parts):
    """Retourne le montant du rachat, ou leve ValueError s'il est impossible."""
    if nb_parts <= 0:
        raise ValueError("Le nombre de parts doit etre strictement positif")
    if nb_parts > fonds.nb_parts:
        raise ValueError("Parts a racheter superieures aux parts en circulation")
    montant = nb_parts * fonds.valeur_liquidative
    if montant > fonds.liquidites:
        raise ValueError(
            f"Liquidites insuffisantes pour le rachat ({montant:,.0f} > {fonds.liquidites:,.0f})")
    return montant


class ServiceConformite:
    """Controle les ordres et previent un destinataire (notifier) en cas de violation.
    Le notifier est INJECTE : en test, on le remplace par un faux (mock)."""

    def __init__(self, fonds, catalogue, notifier):
        self.fonds = fonds
        self.catalogue = catalogue
        self.notifier = notifier
        self.echecs_notification = 0

    def traiter(self, ordre):
        violations = verifier_ordre(self.fonds, ordre, self.catalogue)
        if not violations:
            return True
        try:
            self.notifier.alerter(self.fonds.code, violations)
        except ConnectionError:
            self.echecs_notification += 1          # l'echec d'envoi ne bloque pas le controle
        return False
