"""Programme principal de l'atelier 2."""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))      # code de l'atelier 1

from catalogue import Catalogue
from chargement import charger_fonds
from fonds import Fonds

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)

print("--- 1. Chargement ---")
for f in fonds.values():
    print(f"{f.code}  {type(f).__name__:<17} {len(f)} lignes")

print("\n--- 2. Valorisation et VL ---")
for f in fonds.values():
    print(f"{f.nom:<28} actif net {f.calculer_valorisation():>12,.2f}  "
          f"parts {f.nb_parts:>6}  VL {f.valeur_liquidative:>9.2f} {f.devise}")

print("\n--- 3. Polymorphisme : frais de gestion ---")
for f in fonds.values():
    print(f"{type(f).__name__:<17} taux {f.TAUX_FRAIS:.1%}  frais annuels {f.frais_annuels():>10,.2f}")

print("\n--- 4. Repartition du fonds diversifie ---")
div = fonds["FR-DIV-001"]
for classe, p in sorted(div.poids_par_classe().items(), key=lambda kv: -kv[1]):
    print(f"{classe:<11} {p:>6.1%}")
print(f"Risque moyen pondere : {div.risque_moyen():.2f}")

print("\n--- 5. Conformite (Template Method) ---")
for f in fonds.values():
    anomalies = f.controler_conformite()
    statut = "CONFORME" if not anomalies else f"{len(anomalies)} anomalie(s)"
    print(f"{f.code} {statut}")
    for a in anomalies:
        print("   -", a)

print("\n--- 6. Propagation d'un prix (objets partages) ---")
act = fonds["FR-ACT-001"]
alpha = cat["FR0000000011"]
avant = act.valeur_liquidative
alpha.prix = alpha.prix * 1.10
print(f"VL avant {avant:.2f} -> apres +10% sur {alpha.nom} : {act.valeur_liquidative:.2f}")
alpha.prix = alpha.prix / 1.10

print("\n--- 7. Classement par actif net ---")
for f in sorted(fonds.values(), reverse=True):
    print(f"{f.nom:<28} {f.calculer_valorisation():>12,.2f}")

print("\n--- 8. Controles ---")
essais = [
    lambda: act.portefeuille.ajouter(cat["CH0000000051"], 10),
    lambda: setattr(act, "nb_parts", 0),
    lambda: setattr(act, "liquidites", -1),
    lambda: setattr(act, "valeur_liquidative", 100),
    lambda: act.portefeuille.retirer("FR0000000011", 99999),
    lambda: Fonds("X", "x", "EUR", 1),
]
for essai in essais:
    try:
        essai()
    except (ValueError, TypeError, AttributeError) as e:
        print(type(e).__name__, "->", e)
