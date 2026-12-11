"""Melanger asyncio (attentes reseau) et processus (calcul) dans un meme programme."""
import asyncio
from concurrent.futures import ProcessPoolExecutor

import marche
from cpu import simuler_var
from io_asyncio import recuperer_cours_async


async def traiter(isins, taches, nb_processus=None):
    marche.reinitialiser()
    boucle = asyncio.get_running_loop()
    with ProcessPoolExecutor(max_workers=nb_processus) as pool:
        calculs = [boucle.run_in_executor(pool, simuler_var, t) for t in taches]   # hors de la boucle
        cours, *simulations = await asyncio.gather(recuperer_cours_async(isins), *calculs)
    return cours, simulations


def executer(isins, taches, nb_processus=None):
    return asyncio.run(traiter(isins, taches, nb_processus))
