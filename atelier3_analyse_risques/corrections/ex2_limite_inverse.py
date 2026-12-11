import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 2 - Polymorphisme : LimiteInverse (correction)."""
from catalogue import Catalogue
from chargement import charger_fonds
from series import HistoriquePrix
from mesures import Mesure, Volatilite, VaRHistorique, VaRParametrique, MaxDrawdown, ExpectedShortfall
from limites import Limite, JeuLimites, NiveauAlerte
from analyseur import AnalyseurRisque

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)
historique = HistoriquePrix.depuis_csv(DATA / "historique_prix.csv")
limites = JeuLimites.depuis_csv(DATA / "limites.csv")
series = {code: historique.rendements_fonds(f) for code, f in fonds.items()}

import math


class RatioSharpe(Mesure):
    LIBELLE = "Ratio de Sharpe"
    def __init__(self, taux_sans_risque=0.02, jours_par_an=252):
        self.taux_sans_risque, self.jours_par_an = taux_sans_risque, jours_par_an
    def calculer(self, serie):
        return (serie.moyenne() * self.jours_par_an - self.taux_sans_risque) / (
            serie.ecart_type() * math.sqrt(self.jours_par_an))


class LimiteInverse(Limite):
    def __init__(self, seuil_alerte, seuil_critique):
        if seuil_alerte <= seuil_critique:
            raise ValueError("seuil_alerte doit etre superieur a seuil_critique")
        self.seuil_alerte = seuil_alerte
        self.seuil_critique = seuil_critique

    def evaluer(self, valeur):
        if valeur <= self.seuil_critique:
            return NiveauAlerte.CRITIQUE
        if valeur <= self.seuil_alerte:
            return NiveauAlerte.ALERTE
        return NiveauAlerte.OK


limite = LimiteInverse(seuil_alerte=0.5, seuil_critique=0.0)
sharpe = RatioSharpe()
for code, s in series.items():
    valeur = sharpe(s)
    print(code, round(valeur, 2), limite.evaluer(valeur).name)
try:
    LimiteInverse(0.0, 0.5)
except ValueError as e:
    print(e)
