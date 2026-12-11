"""Exercice 2 - Ecrire ses propres fixtures : le fonds monetaire FR-MON-001.

Le fonds monetaire detient 1 000 parts de "Fonds Monetaire Euro" (FR0000000119, 1 052,30 EUR)
et 20 000 EUR de liquidites. Son seuil de concentration est de 100 %.
"""
import pytest

from regles import verifier_ordre

MONETAIRE = "FR0000000119"


# TODO 1 : ecrire la fixture fonds_monetaire(tous_les_fonds) qui retourne tous_les_fonds["FR-MON-001"]

# TODO 2 : ecrire la fixture 'ordre_mon' (fabrique) qui retourne une fonction
#          _creer(sens, quantite) construisant un OrdreDemande sur FR-MON-001 / MONETAIRE.
#          (importer OrdreDemande dans la fixture)


def test_vente_totale_est_conforme():
    # TODO 3 : vendre 1 000 parts -> aucune violation
    pytest.fail("A completer : TODO 3")


def test_achat_sans_liquidites():
    # TODO 4 : acheter 100 parts (105 230 EUR) -> exactement 1 violation commencant par
    #          "Liquidites insuffisantes" (le seuil de concentration de 100 % n'est pas atteint)
    pytest.fail("A completer : TODO 4")
