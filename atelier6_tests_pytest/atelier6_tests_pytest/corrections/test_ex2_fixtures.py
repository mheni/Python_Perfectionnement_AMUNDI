"""Exercice 2 - fixtures du fonds monetaire (correction)."""
import pytest

from regles import OrdreDemande, verifier_ordre

MONETAIRE = "FR0000000119"


@pytest.fixture
def fonds_monetaire(tous_les_fonds):
    return tous_les_fonds["FR-MON-001"]


@pytest.fixture
def ordre_mon():
    def _creer(sens, quantite):
        return OrdreDemande("FR-MON-001", MONETAIRE, sens, quantite)
    return _creer


def test_vente_totale_est_conforme(fonds_monetaire, catalogue, ordre_mon):
    assert verifier_ordre(fonds_monetaire, ordre_mon("VENTE", 1000), catalogue) == []


def test_achat_sans_liquidites(fonds_monetaire, catalogue, ordre_mon):
    violations = verifier_ordre(fonds_monetaire, ordre_mon("ACHAT", 100), catalogue)
    assert len(violations) == 1
    assert violations[0].startswith("Liquidites insuffisantes")
