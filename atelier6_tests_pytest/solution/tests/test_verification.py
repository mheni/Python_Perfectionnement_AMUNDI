import pytest

from regles import verifier_ordre

ALPHA = "FR0000000011"      # Alpha Industries : 2 000 titres dans le fonds actions, 120,50 EUR
EPSILON = "CH0000000051"    # Epsilon Pharma : cote en CHF


def test_achat_conforme(fonds_actions, catalogue, ordre_achat):
    assert verifier_ordre(fonds_actions, ordre_achat(quantite=100), catalogue) == []


def test_vente_conforme(fonds_actions, catalogue, ordre_achat):
    ordre = ordre_achat(quantite=500, sens="VENTE")
    assert verifier_ordre(fonds_actions, ordre, catalogue) == []


def test_vente_superieure_a_la_position(fonds_actions, catalogue, ordre_achat):
    ordre = ordre_achat(quantite=5000, sens="VENTE")
    assert verifier_ordre(fonds_actions, ordre, catalogue) == ["Position insuffisante : 5000 > 2000"]


def test_achat_depassant_les_liquidites(fonds_actions, catalogue, ordre_achat):
    violations = verifier_ordre(fonds_actions, ordre_achat(quantite=800), catalogue)
    assert len(violations) == 2                         # liquidites ET concentration
    assert violations[0].startswith("Liquidites insuffisantes")


def test_achat_trop_concentre(fonds_actions, catalogue, ordre_achat):
    violations = verifier_ordre(fonds_actions, ordre_achat(quantite=400), catalogue)
    assert len(violations) == 1
    assert "Concentration" in violations[0]
    assert "35.3%" in violations[0]


def test_isin_inconnu(fonds_actions, catalogue, ordre_achat):
    violations = verifier_ordre(fonds_actions, ordre_achat(isin="XX0000000000"), catalogue)
    assert violations == ["ISIN inconnu : XX0000000000"]


def test_devise_incompatible(fonds_actions, catalogue, ordre_achat):
    violations = verifier_ordre(fonds_actions, ordre_achat(isin=EPSILON), catalogue)
    assert violations == ["Devise CHF incompatible avec le fonds (EUR)"]


@pytest.mark.parametrize(
    "sens, quantite, nb_violations_attendu",
    [
        ("ACHAT", 100, 0),
        ("ACHAT", 400, 1),
        ("ACHAT", 800, 2),
        ("VENTE", 2000, 0),
        ("VENTE", 2001, 1),
    ],
)
def test_scenarios_alpha(fonds_actions, catalogue, ordre_achat, sens, quantite, nb_violations_attendu):
    ordre = ordre_achat(quantite=quantite, sens=sens)
    assert len(verifier_ordre(fonds_actions, ordre, catalogue)) == nb_violations_attendu


def test_seuil_de_concentration_modifiable(monkeypatch, fonds_actions, catalogue, ordre_achat):
    """monkeypatch change le seuil le temps du test, puis le restaure automatiquement."""
    monkeypatch.setattr(type(fonds_actions), "POIDS_MAX_LIGNE", 0.10)
    violations = verifier_ordre(fonds_actions, ordre_achat(quantite=100), catalogue)
    assert any("Concentration" in v for v in violations)
