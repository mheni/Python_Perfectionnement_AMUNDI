"""Exercice 3 - mocks sur un lot d'ordres (correction)."""
from unittest.mock import Mock

from regles import ServiceConformite


def test_lot_de_trois_ordres(fonds_actions, catalogue, ordre_achat):
    notifier = Mock(spec=["alerter"])
    service = ServiceConformite(fonds_actions, catalogue, notifier)
    lot = [
        ordre_achat(quantite=100),
        ordre_achat(quantite=400),
        ordre_achat(quantite=5000, sens="VENTE"),
    ]
    resultats = [service.traiter(o) for o in lot]

    assert resultats == [True, False, False]
    assert notifier.alerter.call_count == 2
    notifier.alerter.assert_any_call("FR-ACT-001", ["Position insuffisante : 5000 > 2000"])
