"""Genere les jeux de donnees fictifs de l'atelier (resultat deterministe : graine fixe)."""
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
random.seed(7)

NB_ISIN, NB_JOURS, NB_POSITIONS, NB_FONDS = 200, 756, 10_000, 20
CLASSES = [("Actions", 0.60, 0.012), ("Obligations", 0.25, 0.003), ("ETF", 0.10, 0.008), ("Monetaire", 0.05, 0.0002)]
SECTEURS = ["Industrie", "Energie", "Finance", "Sante", "Telecoms", "Consommation"]

# Referentiel
referentiel = []
for i in range(NB_ISIN):
    tirage, cumul = random.random(), 0.0
    for classe, part, vol in CLASSES:
        cumul += part
        if tirage <= cumul:
            break
    referentiel.append({"isin": f"FR{100000 + i:010d}", "classe": classe,
                        "secteur": random.choice(SECTEURS) if classe == "Actions" else "-",
                        "devise": "EUR", "vol": vol})

# Historique de prix (marche aleatoire), format large : une colonne par ISIN
dates, d = [], date(2026, 12, 10)
while len(dates) < NB_JOURS:
    if d.weekday() < 5:
        dates.append(d)
    d -= timedelta(days=1)
dates.reverse()
colonnes = {}
for r in referentiel:
    prix, serie = random.uniform(20, 300), []
    for _ in range(NB_JOURS):
        serie.append(round(prix, 4))
        prix *= 1 + random.gauss(0.0002, r["vol"])
    colonnes[r["isin"]] = serie

with open(DATA / "referentiel.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["isin", "classe", "secteur", "devise"])
    w.writeheader()
    w.writerows({k: r[k] for k in w.fieldnames} for r in referentiel)

with open(DATA / "historique_prix.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["date"] + [r["isin"] for r in referentiel])
    for t in range(NB_JOURS):
        w.writerow([dates[t].isoformat()] + [colonnes[r["isin"]][t] for r in referentiel])

with open(DATA / "positions_10000.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["position_id", "fonds_code", "isin", "quantite"])
    for n in range(NB_POSITIONS):
        w.writerow([n + 1, f"FND-{random.randint(1, NB_FONDS):03d}",
                    random.choice(referentiel)["isin"], random.randint(10, 5000)])

print("Donnees generees :", NB_ISIN, "ISIN,", NB_JOURS, "jours,", NB_POSITIONS, "positions")
