"""Recuperation des cours avec des threads : efficace pour les attentes reseau (le GIL est relache)."""
from concurrent.futures import ThreadPoolExecutor

import marche
from io_sequentiel import cours_fiable


def recuperer_cours(isins, max_workers=10):
    marche.reinitialiser()
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return dict(zip(isins, pool.map(cours_fiable, isins)))
