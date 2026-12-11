"""Exercice 3 - Mocks : suivre les appels du notifier sur un lot d'ordres."""
from unittest.mock import Mock

import pytest

from regles import ServiceConformite


def test_lot_de_trois_ordres(fonds_actions, catalogue, ordre_achat):
    notifier = Mock(spec=["alerter"])
    service = ServiceConformite(fonds_actions, catalogue, notifier)
    lot = [
        ordre_achat(quantite=100),                    # conforme
        ordre_achat(quantite=400),                    # concentration
        ordre_achat(quantite=5000, sens="VENTE"),     # position insuffisante
    ]
    # TODO 1 : traiter chaque ordre du lot et recuperer la liste des resultats
    # TODO 2 : verifier que les resultats valent [True, False, False]
    # TODO 3 : verifier que notifier.alerter a ete appele 2 fois (call_count)
    # TODO 4 : verifier avec assert_any_call que l'un des appels a recu
    #          ("FR-ACT-001", ["Position insuffisante : 5000 > 2000"])
    pytest.fail("A completer : TODO 1 a 4")
