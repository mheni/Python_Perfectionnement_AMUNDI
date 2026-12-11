"""Calcul intensif : simulation Monte Carlo de la VaR 99 % d'un fonds."""
import csv
import random
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def charger_taches(chemin=DATA / "fonds_simulation.csv"):
    with open(chemin, newline="", encoding="utf-8") as f:
        return [(r["fonds_code"], float(r["rendement_moyen"]), float(r["volatilite"]),
                 int(r["nb_scenarios"]), int(r["graine"])) for r in csv.DictReader(f)]


def simuler_var(tache):
    """Fonction de premier niveau (picklable) : indispensable pour le multiprocessing.
    Le generateur aleatoire est cree avec une graine PROPRE a la tache : resultat reproductible,
    quel que soit le processus qui l'execute."""
    code, mu, sigma, n, graine = tache
    rng = random.Random(graine)
    pertes = sorted(-rng.gauss(mu, sigma) for _ in range(n))
    rang = int(0.99 * n)
    var99 = pertes[rang]
    es99 = sum(pertes[rang:]) / (n - rang)
    return code, round(var99, 6), round(es99, 6)


def sequentiel(taches):
    return [simuler_var(t) for t in taches]


def avec_threads(taches, nb=4):
    with ThreadPoolExecutor(max_workers=nb) as pool:
        return list(pool.map(simuler_var, taches))


def avec_processus(taches, nb=None):
    with ProcessPoolExecutor(max_workers=nb) as pool:
        return list(pool.map(simuler_var, taches))
