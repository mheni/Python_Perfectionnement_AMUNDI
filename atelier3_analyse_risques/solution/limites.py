"""Limites de risque, niveaux d'alerte et alertes."""
import csv
from dataclasses import dataclass
from enum import IntEnum


class NiveauAlerte(IntEnum):
    """IntEnum : les niveaux sont comparables (CRITIQUE > ALERTE > OK)."""
    OK = 0
    ALERTE = 1
    CRITIQUE = 2


class Limite:
    def __init__(self, seuil_alerte, seuil_critique):
        if seuil_alerte >= seuil_critique:
            raise ValueError("seuil_alerte doit etre inferieur a seuil_critique")
        self.seuil_alerte = seuil_alerte
        self.seuil_critique = seuil_critique

    def evaluer(self, valeur):
        if valeur >= self.seuil_critique:
            return NiveauAlerte.CRITIQUE
        if valeur >= self.seuil_alerte:
            return NiveauAlerte.ALERTE
        return NiveauAlerte.OK

    def __repr__(self):
        return f"Limite(alerte={self.seuil_alerte:.2%}, critique={self.seuil_critique:.2%})"


@dataclass(frozen=True)
class Alerte:
    fonds_code: str
    mesure: str
    valeur: float
    niveau: NiveauAlerte

    def __str__(self):
        return f"[{self.niveau.name}] {self.fonds_code} - {self.mesure} = {self.valeur:.2%}"


class JeuLimites:
    """Ensemble de limites indexees par (code de fonds, nom de mesure)."""

    def __init__(self):
        self._limites = {}

    def definir(self, fonds_code, mesure, limite):
        self._limites[(fonds_code, mesure)] = limite

    def obtenir(self, fonds_code, mesure):
        return self._limites.get((fonds_code, mesure))

    @classmethod
    def depuis_csv(cls, chemin):
        jeu = cls()
        with open(chemin, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                jeu.definir(r["fonds_code"], r["mesure"],
                            Limite(float(r["seuil_alerte"]), float(r["seuil_critique"])))
        return jeu

    def __len__(self):
        return len(self._limites)
