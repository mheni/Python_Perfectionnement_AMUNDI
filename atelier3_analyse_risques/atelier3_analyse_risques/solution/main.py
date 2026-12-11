"""Programme principal de l'atelier 3 : analyse des risques."""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))      # ateliers 1 et 2

from analyseur import AnalyseurRisque
from catalogue import Catalogue
from chargement import charger_fonds
from limites import JeuLimites, Limite, NiveauAlerte
from mesures import (ExpectedShortfall, MaxDrawdown, Mesure, VaRHistorique,
                     VaRParametrique, Volatilite)
from series import HistoriquePrix, SerieRendements
from utilisateurs import charger_utilisateurs

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)
historique = HistoriquePrix.depuis_csv(DATA / "historique_prix.csv")
limites = JeuLimites.depuis_csv(DATA / "limites.csv")
users = charger_utilisateurs(DATA / "utilisateurs.csv")

print("--- 1. Donnees chargees ---")
serie = historique.rendements_fonds(fonds["FR-ACT-001"])
print(serie)
print(f"{len(limites)} limites, utilisateurs : {list(users.values())}")

print("\n--- 2. Rendements d'un fonds ---")
print(f"Rendement quotidien moyen : {serie.moyenne():.4%}")
print(f"Ecart-type quotidien      : {serie.ecart_type():.4%}")
print(f"Pire jour : {min(serie):.2%}  Meilleur jour : {max(serie):.2%}")
print(f"Indice cumule final : {serie.indice_cumule()[-1]:.4f}")

print("\n--- 3. Mesures polymorphes ---")
mesures = [Volatilite(), VaRHistorique(0.95), VaRParametrique(0.99),
           ExpectedShortfall(0.95), MaxDrawdown()]
analyseur = AnalyseurRisque(mesures)
resultats = {}
print(f"{'Fonds':<12}" + "".join(f"{m.nom:>24}" for m in mesures))
for code, f in fonds.items():
    s = historique.rendements_fonds(f)
    resultats[code] = analyseur.analyser(code, s)
    print(f"{code:<12}" + "".join(f"{v:>24.2%}" for v in resultats[code].values()))

print("\n--- 4. Comparaison VaR historique / parametrique (99 %) ---")
for code, f in fonds.items():
    s = historique.rendements_fonds(f)
    h, p = VaRHistorique(0.99)(s), VaRParametrique(0.99)(s)
    print(f"{code}  historique {h:.2%}  parametrique {p:.2%}  ecart {p - h:+.2%}")

print("\n--- 5. Limites et alertes ---")
toutes = []
for code in fonds:
    for a in analyseur.evaluer(code, resultats[code], limites):
        toutes.append(a)
        print(a)
print(f"{len(toutes)} alerte(s), dont {sum(a.niveau == NiveauAlerte.CRITIQUE for a in toutes)} critique(s)")

print("\n--- 6. Roles et droits ---")
alice, bruno, claire = users["asmith"], users["brisk"], users["caudit"]
for u in (alice, bruno, claire):
    print(f"{u.nom:<16} {type(u).__name__:<12} droits : {sorted(u.DROITS)}")
res = alice.analyser(analyseur, "FR-DIV-001", historique.rendements_fonds(fonds["FR-DIV-001"]))
print("Analyste -> analyse OK :", len(res), "mesures")
bruno.modifier_limite(limites, "FR-DIV-001", "Max drawdown", Limite(0.12, 0.18))
print("RiskManager -> nouvelle limite :", limites.obtenir("FR-DIV-001", "Max drawdown"))
print(bruno.valider_alerte(toutes[0]))

print("\n--- 7. Controles ---")
essais = [
    lambda: alice.modifier_limite(limites, "FR-ACT-001", "Volatilite", Limite(0.1, 0.2)),
    lambda: claire.analyser(analyseur, "FR-ACT-001", serie),
    lambda: VaRHistorique(1.2),
    lambda: Limite(0.2, 0.1),
    lambda: Mesure(),
    lambda: SerieRendements([serie.dates[0]], [0.01]),
]
for essai in essais:
    try:
        essai()
    except (ValueError, TypeError, PermissionError) as e:
        print(type(e).__name__, "->", e)
