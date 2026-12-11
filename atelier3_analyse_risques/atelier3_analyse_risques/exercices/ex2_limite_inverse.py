import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 2 - Polymorphisme : LimiteInverse pour les mesures "plus c'est haut, mieux c'est"."""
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
    # TODO 1 : __init__(seuil_alerte, seuil_critique) : ici seuil_alerte DOIT etre
    #          superieur a seuil_critique, sinon ValueError
    #          (ne pas appeler super().__init__, qui impose l'ordre inverse)
    # TODO 2 : redefinir evaluer(valeur) : CRITIQUE si valeur <= seuil_critique,
    #          ALERTE si valeur <= seuil_alerte, sinon OK
    pass


limite = LimiteInverse(seuil_alerte=0.5, seuil_critique=0.0)
sharpe = RatioSharpe()
for code, s in series.items():
    valeur = sharpe(s)
    print(code, round(valeur, 2), limite.evaluer(valeur).name)
try:
    LimiteInverse(0.0, 0.5)
except ValueError as e:
    print(e)
