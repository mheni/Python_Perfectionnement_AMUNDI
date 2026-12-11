import pytest

from regles import calculer_poids


@pytest.mark.parametrize(
    "valeur, actif_net, attendu",
    [
        (250, 1000, 0.25),
        (0, 1000, 0.0),
        (1000, 1000, 1.0),
        (1, 3, 1 / 3),
    ],
    ids=["quart", "ligne_vide", "tout_le_fonds", "arrondi_flottant"],
)
def test_calculer_poids(valeur, actif_net, attendu):
    assert calculer_poids(valeur, actif_net) == pytest.approx(attendu)


@pytest.mark.parametrize("actif_net", [0, -100])
def test_actif_net_invalide(actif_net):
    with pytest.raises(ValueError, match="strictement positif"):
        calculer_poids(10, actif_net)
