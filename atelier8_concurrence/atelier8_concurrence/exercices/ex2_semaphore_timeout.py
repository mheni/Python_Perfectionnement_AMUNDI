"""Exercice 2 - Limiter la concurrence (Semaphore) et couper les requetes trop lentes (wait_for)."""
import asyncio

actifs = 0
max_actifs = 0


async def requete(isin, delai):
    """Simule une requete reseau ; suit le nombre de requetes simultanees."""
    global actifs, max_actifs
    actifs += 1
    max_actifs = max(max_actifs, actifs)
    try:
        await asyncio.sleep(delai)
        return f"cours {isin}"
    finally:
        actifs -= 1


async def requete_bornee(isin, delai, semaphore, delai_max):
    # TODO 1 : entrer dans "async with semaphore:" (au plus N requetes en meme temps)
    # TODO 2 : dans le bloc : return await asyncio.wait_for(requete(isin, delai), timeout=delai_max)
    # TODO 3 : si asyncio.TimeoutError est levee, retourner None
    pass


async def main():
    semaphore = asyncio.Semaphore(3)
    delais = [0.05] * 6 + [1.0]                 # la derniere requete est beaucoup trop lente
    resultats = await asyncio.gather(*(
        requete_bornee(f"ISIN{i}", d, semaphore, 0.3) for i, d in enumerate(delais)))
    print(resultats)
    print("requetes simultanees au maximum :", max_actifs)


asyncio.run(main())
