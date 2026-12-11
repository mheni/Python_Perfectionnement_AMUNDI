"""Profilage du script lent : cProfile, puis profil ligne a ligne."""
import cProfile
import pstats
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "solution"))
sys.path.insert(0, str(RACINE / "outils"))

import v0_lent
from lignes import ProfilLignes

print("--- 1. cProfile : les 8 fonctions les plus couteuses (tri par temps cumule) ---")
profil = cProfile.Profile()
profil.enable()
v0_lent.main()
profil.disable()
stats = pstats.Stats(profil)
stats.strip_dirs().sort_stats("cumulative").print_stats(8)

print("--- 2. Meme profil trie par temps propre (tottime) ---")
stats.sort_stats("tottime").print_stats(5)

print("--- 3. Profil ligne a ligne de analyser() ---")
ligne_a_ligne = ProfilLignes(v0_lent.analyser)
with ligne_a_ligne:
    v0_lent.main()
ligne_a_ligne.rapport(limite=10)
