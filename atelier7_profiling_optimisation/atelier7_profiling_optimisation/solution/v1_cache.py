"""Version 1 : bonnes structures de donnees + lru_cache + agregation en une seule passe."""
import csv
import math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

_PRIX = {}          # {isin: [prix]} : charge une seule fois


def charger_historique(chemin):
    """Une seule lecture : on convertit chaque colonne en liste de floats."""
    with open(chemin, newline="", encoding="utf-8") as f:
        lecteur = csv.reader(f)
        entete = next(lecteur)
        colonnes = list(zip(*lecteur))                 # transposition : une colonne par ISIN
    return {isin: [float(x) for x in col] for isin, col in zip(entete[1:], colonnes[1:])}


@lru_cache(maxsize=None)
def statistiques_isin(isin):
    """Calcule UNE fois par ISIN : (dernier prix, performance, volatilite annualisee)."""
    prix = _PRIX[isin]
    rend = [prix[i] / prix[i - 1] - 1 for i in range(1, len(prix))]
    n = len(rend)
    moyenne = sum(rend) / n
    variance = sum((r - moyenne) ** 2 for r in rend) / (n - 1)
    return prix[-1], prix[-1] / prix[0] - 1, math.sqrt(variance) * math.sqrt(252)


def analyser(chemin_positions, chemin_referentiel, chemin_historique):
    _PRIX.clear()
    _PRIX.update(charger_historique(chemin_historique))
    statistiques_isin.cache_clear()                    # mesures honnetes : cache vide au depart

    with open(chemin_referentiel, newline="", encoding="utf-8") as f:
        classe_de = {r["isin"]: r["classe"] for r in csv.DictReader(f)}     # dict : acces en O(1)

    total = 0.0
    valeur_fonds = defaultdict(float)
    perf_fonds = defaultdict(float)
    vol_fonds = defaultdict(float)
    valeur_classe = defaultdict(float)

    with open(chemin_positions, newline="", encoding="utf-8") as f:
        for p in csv.DictReader(f):
            dernier, perf, vol = statistiques_isin(p["isin"])        # cache apres le 1er appel
            valeur = int(p["quantite"]) * dernier
            total += valeur
            code = p["fonds_code"]
            valeur_fonds[code] += valeur
            perf_fonds[code] += valeur * perf
            vol_fonds[code] += valeur * vol
            valeur_classe[classe_de[p["isin"]]] += valeur

    codes = sorted(valeur_fonds)
    return {
        "valeur_totale": total,
        "valeur_par_fonds": {c: valeur_fonds[c] for c in codes},
        "performance_par_fonds": {c: perf_fonds[c] / valeur_fonds[c] for c in codes},
        "volatilite_par_fonds": {c: vol_fonds[c] / valeur_fonds[c] for c in codes},
        "exposition_par_classe": {k: valeur_classe[k] / total for k in sorted(valeur_classe)},
    }


def main():
    return analyser(DATA / "positions_10000.csv", DATA / "referentiel.csv", DATA / "historique_prix.csv")


if __name__ == "__main__":
    print(f"Valeur totale : {main()['valeur_totale']:,.2f}")
