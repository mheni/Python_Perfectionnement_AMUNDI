import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 3 - Synthese : classement des fonds et filtrage des alertes."""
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


analyseur = AnalyseurRisque([Volatilite(), VaRHistorique(0.95), VaRParametrique(0.99), MaxDrawdown()])
resultats = {code: analyseur.analyser(code, s) for code, s in series.items()}
alertes = [a for code in fonds for a in analyseur.evaluer(code, resultats[code], limites)]


def classement(resultats, nom_mesure):
    """Retourne [(code_fonds, valeur)] trie du plus risque au moins risque."""
    # TODO : sorted(..., key=..., reverse=True)
    pass


def fonds_en_alerte(alertes, niveau_min):
    """Retourne l'ensemble (set) des codes de fonds ayant au moins une alerte
    de niveau >= niveau_min (NiveauAlerte est un IntEnum : comparaison directe)."""
    # TODO : compréhension d'ensemble
    pass


print([(c, round(v, 4)) for c, v in classement(resultats, "Volatilite")])
print(sorted(fonds_en_alerte(alertes, NiveauAlerte.ALERTE)))
print(sorted(fonds_en_alerte(alertes, NiveauAlerte.CRITIQUE)))
