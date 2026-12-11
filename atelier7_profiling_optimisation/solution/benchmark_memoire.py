"""Memoire : liste complete ou generateur ? (mesure avec tracemalloc)"""
import sys
import tracemalloc
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "solution"))

import v0_lent
import v2_generateurs

CHEMIN = RACINE / "data" / "positions_10000.csv"


def pic_memoire(fonction):
    tracemalloc.start()
    resultat = fonction()
    _, pic = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return resultat, pic / 1_000_000


def avec_liste():
    positions = v0_lent.charger_positions(CHEMIN)              # 10 000 dictionnaires en memoire
    return sum(int(p["quantite"]) for p in positions)


def avec_generateur():
    return sum(q for _, _, q in v2_generateurs.lire_positions(CHEMIN))   # une ligne a la fois


if __name__ == "__main__":
    total_liste, pic_liste = pic_memoire(avec_liste)
    total_gen, pic_gen = pic_memoire(avec_generateur)
    print(f"Somme des quantites (liste)       : {total_liste:,}  pic memoire {pic_liste:.2f} Mo")
    print(f"Somme des quantites (generateur)  : {total_gen:,}  pic memoire {pic_gen:.3f} Mo")
    print(f"Memes resultats : {total_liste == total_gen}")
