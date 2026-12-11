"""Recuperation des cours : version sequentielle (reference)."""
import marche


def cours_fiable(isin, tentatives=3):
    for essai in range(1, tentatives + 1):
        try:
            return marche.cours_sync(isin)
        except ConnectionError:
            if essai == tentatives:
                raise


def recuperer_cours(isins):
    marche.reinitialiser()
    return {isin: cours_fiable(isin) for isin in isins}
