"""Version 2 : generateurs (flux de donnees, memoire constante) + cache."""
import csv
import math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

_PRIX = {}


def charger_historique(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        lecteur = csv.reader(f)
        entete = next(lecteur)
        colonnes = zip(*lecteur)                       # zip est paresseux : pas de liste de lignes
        return {isin: [float(x) for x in col] for isin, col in zip(entete[1:], list(colonnes)[1:])}


@lru_cache(maxsize=None)
def statistiques_isin(isin):
    prix = _PRIX[isin]
    rend = (prix[i] / prix[i - 1] - 1 for i in range(1, len(prix)))     # generateur
    rend = list(rend)
    n = len(rend)
    moyenne = sum(rend) / n
    variance = sum((r - moyenne) ** 2 for r in rend) / (n - 1)
    return prix[-1], prix[-1] / prix[0] - 1, math.sqrt(variance) * math.sqrt(252)


def lire_positions(chemin):
    """Generateur : une position a la fois, le fichier n'est jamais charge en entier."""
    with open(chemin, newline="", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            yield ligne["fonds_code"], ligne["isin"], int(ligne["quantite"])


def valoriser(positions, classe_de):
    """Generateur : transforme chaque position en (fonds, classe, valeur, perf, vol)."""
    for code, isin, quantite in positions:
        dernier, perf, vol = statistiques_isin(isin)
        yield code, classe_de[isin], quantite * dernier, perf, vol


def analyser(chemin_positions, chemin_referentiel, chemin_historique):
    _PRIX.clear()
    _PRIX.update(charger_historique(chemin_historique))
    statistiques_isin.cache_clear()

    with open(chemin_referentiel, newline="", encoding="utf-8") as f:
        classe_de = {r["isin"]: r["classe"] for r in csv.DictReader(f)}

    valeur_fonds, perf_fonds = defaultdict(float), defaultdict(float)
    vol_fonds, valeur_classe = defaultdict(float), defaultdict(float)
    total = 0.0
    for code, classe, valeur, perf, vol in valoriser(lire_positions(chemin_positions), classe_de):
        total += valeur
        valeur_fonds[code] += valeur
        perf_fonds[code] += valeur * perf
        vol_fonds[code] += valeur * vol
        valeur_classe[classe] += valeur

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
