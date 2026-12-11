import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 4 - Backtesting de la VaR : combien de jours depassent la VaR ?"""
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



def backtest_var(serie, mesure):
    """Retourne (nb_exceptions, taux_exceptions).
    Une exception = un jour ou le rendement est inferieur a -VaR."""
    # TODO 1 : var = mesure(serie)
    # TODO 2 : compter les rendements r tels que r < -var
    # TODO 3 : retourner (nb, nb / len(serie))
    pass


for niveau in (0.95, 0.99):
    print(f"--- VaR {niveau:.0%} (taux attendu : {1 - niveau:.1%}) ---")
    for classe in (VaRHistorique, VaRParametrique):
        for code, s in series.items():
            nb, taux = backtest_var(s, classe(niveau))
            if code in ("FR-ACT-001", "FR-DIV-001"):
                print(f"{classe.__name__:<16} {code} {nb:>3} exceptions ({taux:.2%})")
