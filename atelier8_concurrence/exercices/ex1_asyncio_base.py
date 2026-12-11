"""Exercice 1 - Les bases d'asyncio : coroutines, await, gather."""
import asyncio
import time


async def tache(nom, delai):
    print(f"debut {nom}")
    # TODO 1 : attendre 'delai' secondes SANS bloquer les autres taches (await asyncio.sleep)
    print(f"fin {nom}")
    return nom, delai


async def main():
    debut = time.perf_counter()
    # TODO 2 : lancer tache("A", 0.3), tache("B", 0.1) et tache("C", 0.2) EN MEME TEMPS
    #          avec asyncio.gather et stocker la liste des resultats dans 'resultats'
    resultats = []
    duree = time.perf_counter() - debut
    print(resultats)
    print("duree inferieure a la somme des delais (0.6 s) :", duree < 0.5)


asyncio.run(main())
