import pytest

from regles import valider_rachat


def test_rachat_accepte(fonds_actions):
    montant = valider_rachat(fonds_actions, 100)
    assert montant == pytest.approx(100 * fonds_actions.valeur_liquidative)
    assert montant < fonds_actions.liquidites


@pytest.mark.parametrize(
    "nb_parts, message",
    [
        (0, "strictement positif"),
        (-5, "strictement positif"),
        (20_000, "superieures aux parts en circulation"),
        (1_000, "Liquidites insuffisantes"),
    ],
    ids=["zero", "negatif", "plus_que_les_parts", "plus_que_les_liquidites"],
)
def test_rachat_refuse(fonds_actions, nb_parts, message):
    with pytest.raises(ValueError, match=message):
        valider_rachat(fonds_actions, nb_parts)
