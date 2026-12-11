import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 1 - Nouvelle mesure : RatioSharpe (correction)."""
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
        self.taux_sans_risque = taux_sans_risque
        self.jours_par_an = jours_par_an

    def calculer(self, serie):
        rendement_annuel = serie.moyenne() * self.jours_par_an
        volatilite = serie.ecart_type() * math.sqrt(self.jours_par_an)
        return (rendement_annuel - self.taux_sans_risque) / volatilite


sharpe = RatioSharpe(taux_sans_risque=0.02)
print(sharpe.nom)
for code, s in series.items():
    print(code, round(sharpe(s), 2))
