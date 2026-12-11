"""Exercice 4 - Cycle TDD complet : interdire les obligations non investment grade
dans un fonds obligataire.

Cycle a suivre :
  ROUGE   : ecrire d'abord les tests, les lancer, constater l'echec
  VERT    : ecrire le minimum de code pour les faire passer
  REFACTOR: nettoyer sans casser les tests
"""
from datetime import date

import pytest

from actifs import Obligation
from emetteur import Emetteur
from regles import OrdreDemande, verifier_ordre


def verifier_ordre_obligataire(fonds, ordre, catalogue):
    """Comme verifier_ordre, plus : un ACHAT d'obligation dont l'emetteur n'est pas
    investment grade ajoute la violation
    "Emetteur non investment grade : <nom emetteur> (<notation>)"."""
    # TODO 3 (VERT) : implementer apres avoir ecrit les tests ci-dessous
    raise NotImplementedError


@pytest.fixture
def catalogue_ig():
    """Faux catalogue (un simple dictionnaire) avec une obligation BB et une obligation A."""
    risquee = Obligation("FR0000000200", "Zeta 2030", "EUR", 90.0,
                         Emetteur("Zeta Corp", "FR", "BB"), 6.5, date(2030, 1, 15))
    sure = Obligation("FR0000000218", "Alpha 2030", "EUR", 100.0,
                      Emetteur("Alpha Industries", "FR", "A"), 3.0, date(2030, 1, 15))
    return {risquee.isin: risquee, sure.isin: sure}


# TODO 1 (ROUGE) : ecrire 3 tests sur le fonds FR-OBL-001 (fixture tous_les_fonds) :
#   a. achat de 100 "Zeta 2030"  -> exactement 1 violation, contenant "non investment grade" et "BB"
#   b. achat de 100 "Alpha 2030" -> aucune violation
#   c. vente de 100 "Zeta 2030"  -> la regle ne s'applique pas ; la vente est refusee pour
#      position insuffisante (1 violation, qui ne contient PAS "investment grade")
# TODO 2 : lancer pytest et constater que les tests echouent (NotImplementedError)
# TODO 4 (REFACTOR) : relire votre code, le simplifier, relancer les tests
