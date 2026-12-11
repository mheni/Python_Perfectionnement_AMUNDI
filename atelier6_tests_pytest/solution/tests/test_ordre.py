import dataclasses

import pytest

from regles import OrdreDemande


def test_ordre_valide():
    ordre = OrdreDemande("FR-ACT-001", "FR0000000011", "ACHAT", 10)
    assert ordre.quantite == 10
    assert ordre.sens == "ACHAT"


@pytest.mark.parametrize("sens", ["achat", "ECHANGE", ""])
def test_sens_invalide(sens):
    with pytest.raises(ValueError, match="Sens invalide"):
        OrdreDemande("FR-ACT-001", "FR0000000011", sens, 10)


@pytest.mark.parametrize("quantite", [0, -5])
def test_quantite_invalide(quantite):
    with pytest.raises(ValueError, match="strictement positive"):
        OrdreDemande("FR-ACT-001", "FR0000000011", "VENTE", quantite)


def test_ordre_immuable():
    ordre = OrdreDemande("FR-ACT-001", "FR0000000011", "ACHAT", 10)
    with pytest.raises(dataclasses.FrozenInstanceError):
        ordre.quantite = 99
