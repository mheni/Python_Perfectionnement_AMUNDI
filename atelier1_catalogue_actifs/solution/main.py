"""Programme principal de l'atelier 1."""
from datetime import date
from pathlib import Path

from actifs import Actif, Action, Obligation, Derive, Option
from catalogue import Catalogue

DATA = Path(__file__).resolve().parent.parent / "data"
AUJOURDHUI = date(2026, 12, 11)

cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")

print("--- 1. Chargement ---")
print(f"{len(cat)} actifs charges")
for a in list(cat)[:3]:
    print(a)

print("\n--- 2. Egalite, appartenance, tri ---")
print("FR0000000011" in cat, "XX0000000000" in cat)
print(cat["FR0000000011"] == cat["FR0000000011"])
print([a.nom for a in sorted(cat.filtrer(Action))])

print("\n--- 3. Methodes specifiques ---")
alpha = cat["FR0000000011"]
alpha.dividende = 3.0
print(f"Rendement dividende {alpha.nom} : {alpha.rendement_dividende():.2%}")
for o in cat.filtrer(Obligation):
    print(f"{o.nom:<22} rdt courant {o.rendement_courant():.2f}%  maturite {o.maturite_residuelle(AUJOURDHUI)} ans")

print("\n--- 4. Polymorphisme : valeur de 10 unites ---")
for a in cat:
    print(f"{a.classe_actif:<11} {a.nom:<24} {a.valeur_position(10):>12,.2f} {a.devise}")

print("\n--- 5. Niveau de risque (surcharge) ---")
for a in cat:
    print(f"{type(a).__name__:<11} {a.nom:<24} risque {a.niveau_risque()}")

print("\n--- 6. Derives ---")
for d in cat.filtrer(Derive):
    print(f"{d.nom:<24} echeance dans {d.jours_avant_echeance(AUJOURDHUI)} jours")
call = cat["DE0000000135"]
print("Valeur intrinseque du call a 5000 :", call.valeur_intrinseque(5000))

print("\n--- 7. Repartition par classe ---")
for classe, actifs in cat.par_classe().items():
    print(f"{classe:<11} {len(actifs)} actif(s)")

print("\n--- 8. Controles ---")
for essai in (lambda: Action("FR12", "X", "EUR", 10, alpha.emetteur, "Y"),
              lambda: setattr(alpha, "prix", -5),
              lambda: Actif("FR0000000011", "x", "EUR", 1, alpha.emetteur),
              lambda: setattr(alpha, "isin", "AAAAAAAAAAAA"),
              lambda: cat.ajouter(alpha)):
    try:
        essai()
    except (ValueError, TypeError, AttributeError) as e:
        print(type(e).__name__, "->", e)
print("Actifs crees :", Actif.nb_actifs_crees)
