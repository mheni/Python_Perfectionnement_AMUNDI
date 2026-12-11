from unittest.mock import Mock

from regles import ServiceConformite


def creer_service(fonds, catalogue, notifier):
    return ServiceConformite(fonds, catalogue, notifier)


def test_ordre_conforme_ne_declenche_aucune_alerte(fonds_actions, catalogue, ordre_achat):
    notifier = Mock(spec=["alerter"])        # spec : seul "alerter" existe sur ce faux objet
    service = creer_service(fonds_actions, catalogue, notifier)

    assert service.traiter(ordre_achat(quantite=100)) is True
    notifier.alerter.assert_not_called()


def test_ordre_non_conforme_declenche_une_alerte(fonds_actions, catalogue, ordre_achat):
    notifier = Mock(spec=["alerter"])
    service = creer_service(fonds_actions, catalogue, notifier)

    assert service.traiter(ordre_achat(quantite=400)) is False

    notifier.alerter.assert_called_once()
    code_fonds, violations = notifier.alerter.call_args.args
    assert code_fonds == "FR-ACT-001"
    assert "Concentration" in violations[0]


def test_panne_de_notification_ne_bloque_pas_le_controle(fonds_actions, catalogue, ordre_achat):
    notifier = Mock(spec=["alerter"])
    notifier.alerter.side_effect = ConnectionError("serveur de messagerie indisponible")
    service = creer_service(fonds_actions, catalogue, notifier)

    assert service.traiter(ordre_achat(quantite=400)) is False
    assert service.echecs_notification == 1
