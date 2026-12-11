"""Exercice 1 - Les bases d'asyncio (correction)."""
import asyncio
import time


async def tache(nom, delai):
    print(f"debut {nom}")
    await asyncio.sleep(delai)
    print(f"fin {nom}")
    return nom, delai


async def main():
    debut = time.perf_counter()
    resultats = await asyncio.gather(tache("A", 0.3), tache("B", 0.1), tache("C", 0.2))
    duree = time.perf_counter() - debut
    print(resultats)
    print("duree inferieure a la somme des delais (0.6 s) :", duree < 0.5)


asyncio.run(main())
