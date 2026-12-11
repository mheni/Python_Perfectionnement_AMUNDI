"""Recuperation des cours avec asyncio : une seule thread, des milliers d'attentes simultanees."""
import asyncio

import marche


async def cours_fiable(isin, semaphore, tentatives=3, delai_max=2.0):
    async with semaphore:                                   # au plus N requetes en meme temps
        for essai in range(1, tentatives + 1):
            try:
                return await asyncio.wait_for(marche.cours_async(isin), timeout=delai_max)
            except ConnectionError:
                if essai == tentatives:
                    raise
                await asyncio.sleep(0.05 * essai)           # attente avant de reessayer (backoff)


async def recuperer_cours_async(isins, limite=10):
    semaphore = asyncio.Semaphore(limite)
    resultats = await asyncio.gather(*(cours_fiable(i, semaphore) for i in isins))
    return dict(zip(isins, resultats))


async def recuperer_tolerant(isins, limite=10):
    """Avec return_exceptions=True, une erreur n'annule pas les autres requetes."""
    semaphore = asyncio.Semaphore(limite)
    brut = await asyncio.gather(*(cours_fiable(i, semaphore) for i in isins), return_exceptions=True)
    cours, erreurs = {}, {}
    for isin, resultat in zip(isins, brut):
        if isinstance(resultat, Exception):
            erreurs[isin] = f"{type(resultat).__name__}: {resultat}"
        else:
            cours[isin] = resultat
    return cours, erreurs


def recuperer_cours(isins, limite=10):
    marche.reinitialiser()
    return asyncio.run(recuperer_cours_async(isins, limite))
