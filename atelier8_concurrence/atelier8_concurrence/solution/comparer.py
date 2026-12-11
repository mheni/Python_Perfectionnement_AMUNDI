"""Tableau avant/apres : temps et gain de chaque approche de concurrence."""
import csv
import os
import sys
import timeit
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "solution"))

import cpu
import io_asyncio
import io_sequentiel
import io_threads
import mixte

NB = os.cpu_count()


def meilleur(fonction, repetitions=2):
    return min(timeit.repeat(fonction, number=1, repeat=repetitions))


if __name__ == "__main__":
    with open(RACINE / "data" / "isins.csv", newline="", encoding="utf-8") as f:
        isins = [ligne["isin"] for ligne in csv.DictReader(f)]
    taches = cpu.charger_taches()

    scenarios = [
        ("I/O", "sequentiel", lambda: io_sequentiel.recuperer_cours(isins)),
        ("I/O", "threads", lambda: io_threads.recuperer_cours(isins)),
        ("I/O", "asyncio", lambda: io_asyncio.recuperer_cours(isins)),
        ("CPU", "sequentiel", lambda: cpu.sequentiel(taches)),
        ("CPU", "threads", lambda: cpu.avec_threads(taches, NB)),
        ("CPU", "processus", lambda: cpu.avec_processus(taches, NB)),
    ]
    mesures = [(type_, nom, meilleur(fn)) for type_, nom, fn in scenarios]
    reference = {"I/O": mesures[0][2], "CPU": mesures[3][2]}

    lignes = ["| Type de charge | Approche | Temps (s) | Gain vs sequentiel |", "|---|---|---:|---:|"]
    for type_, nom, temps in mesures:
        lignes.append(f"| {type_} | {nom} | {temps:.2f} | x{reference[type_] / temps:.1f} |")
    tableau = "\n".join(lignes)
    print(f"Coeurs disponibles : {NB}")
    print(tableau)
    (RACINE / "livrables").mkdir(exist_ok=True)
    (RACINE / "livrables" / "tableau_concurrence.md").write_text(tableau + "\n", encoding="utf-8")
