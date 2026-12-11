"""Exercice 2 - Semaphore et wait_for (correction)."""
import asyncio

actifs = 0
max_actifs = 0


async def requete(isin, delai):
    global actifs, max_actifs
    actifs += 1
    max_actifs = max(max_actifs, actifs)
    try:
        await asyncio.sleep(delai)
        return f"cours {isin}"
    finally:
        actifs -= 1


async def requete_bornee(isin, delai, semaphore, delai_max):
    async with semaphore:
        try:
            return await asyncio.wait_for(requete(isin, delai), timeout=delai_max)
        except asyncio.TimeoutError:
            return None


async def main():
    semaphore = asyncio.Semaphore(3)
    delais = [0.05] * 6 + [1.0]
    resultats = await asyncio.gather(*(
        requete_bornee(f"ISIN{i}", d, semaphore, 0.3) for i, d in enumerate(delais)))
    print(resultats)
    print("requetes simultanees au maximum :", max_actifs)


asyncio.run(main())
