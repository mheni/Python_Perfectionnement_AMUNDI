"""Programme principal de l'atelier 8 : concurrence."""
import asyncio
import csv
import os
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "solution"))

import cpu
import io_asyncio
import io_sequentiel
import io_threads
import mixte
from partage import Compteur, lancer

with open(RACINE / "data" / "isins.csv", newline="", encoding="utf-8") as f:
    ISINS = [ligne["isin"] for ligne in csv.DictReader(f)]
NB_PROCESSUS = os.cpu_count()


def chrono(titre, fonction, *args):
    debut = time.perf_counter()
    resultat = fonction(*args)
    print(f"{titre:<34} {time.perf_counter() - debut:6.2f} s")
    return resultat


if __name__ == "__main__":            # INDISPENSABLE avec multiprocessing (modes spawn)
    print(f"--- 1. Entrees/sorties : {len(ISINS)} cours a recuperer (100 ms de latence chacun) ---")
    seq = chrono("sequentiel", io_sequentiel.recuperer_cours, ISINS)
    thr = chrono("threads (10 workers)", io_threads.recuperer_cours, ISINS)
    asy = chrono("asyncio (10 requetes simultanees)", io_asyncio.recuperer_cours, ISINS)
    print("Resultats identiques :", seq == thr == asy)
    print("Exemple :", ISINS[0], "->", asy[ISINS[0]])

    print("\n--- 2. Gestion des erreurs avec gather(return_exceptions=True) ---")
    melange = ISINS[:3] + ["XX0000000001"] + ISINS[3:5]
    import marche
    marche.reinitialiser()
    cours, erreurs = asyncio.run(io_asyncio.recuperer_tolerant(melange))
    print("Cours obtenus :", len(cours), "| erreurs :", erreurs)

    print("\n--- 3. Calcul intensif : 8 simulations Monte Carlo de 300 000 scenarios ---")
    taches = cpu.charger_taches()
    r_seq = chrono("sequentiel", cpu.sequentiel, taches)
    r_thr = chrono("threads (GIL : pas de gain)", cpu.avec_threads, taches, NB_PROCESSUS)
    r_proc = chrono(f"processus ({NB_PROCESSUS} workers)", cpu.avec_processus, taches, NB_PROCESSUS)
    print("Resultats identiques :", r_seq == r_thr == r_proc)
    print("Premier fonds :", r_seq[0])

    print("\n--- 4. Mixte : asyncio pour le reseau + processus pour le calcul ---")
    debut = time.perf_counter()
    cours, simulations = mixte.executer(ISINS, taches, NB_PROCESSUS)
    duree_mixte = time.perf_counter() - debut
    print(f"{len(cours)} cours et {len(simulations)} simulations en {duree_mixte:.2f} s")
    print("Simulations identiques a la version sequentielle :", simulations == r_seq)

    print("\n--- 5. Etat partage entre threads ---")
    attendu = 4 * 200
    c1, c2 = Compteur(), Compteur()
    lancer(c1.incrementer_sans_verrou)
    lancer(c2.incrementer_avec_verrou)
    print(f"Attendu : {attendu}")
    print(f"Sans verrou : resultat exact ? {c1.valeur == attendu} (valeur < attendu : {c1.valeur < attendu})")
    print(f"Avec verrou : {c2.valeur}")
