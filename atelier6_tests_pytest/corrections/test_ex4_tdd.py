"""Exercice 4 - TDD : emetteurs non investment grade (correction)."""
from datetime import date

import pytest

from actifs import Obligation
from emetteur import Emetteur
from regles import OrdreDemande, verifier_ordre


def verifier_ordre_obligataire(fonds, ordre, catalogue):
    violations = verifier_ordre(fonds, ordre, catalogue)
    actif = catalogue.get(ordre.isin) if isinstance(catalogue, dict) else None
    if ordre.sens == "ACHAT" and isinstance(actif, Obligation) and not actif.emetteur.investment_grade:
        violations.append(
            f"Emetteur non investment grade : {actif.emetteur.nom} ({actif.emetteur.notation})")
    return violations


@pytest.fixture
def catalogue_ig():
    risquee = Obligation("FR0000000200", "Zeta 2030", "EUR", 90.0,
                         Emetteur("Zeta Corp", "FR", "BB"), 6.5, date(2030, 1, 15))
    sure = Obligation("FR0000000218", "Alpha 2030", "EUR", 100.0,
                      Emetteur("Alpha Industries", "FR", "A"), 3.0, date(2030, 1, 15))
    return {risquee.isin: risquee, sure.isin: sure}


def test_achat_obligation_non_investment_grade(tous_les_fonds, catalogue_ig):
    ordre = OrdreDemande("FR-OBL-001", "FR0000000200", "ACHAT", 100)
    violations = verifier_ordre_obligataire(tous_les_fonds["FR-OBL-001"], ordre, catalogue_ig)
    assert len(violations) == 1
    assert "non investment grade" in violations[0]
    assert "BB" in violations[0]


def test_achat_obligation_investment_grade(tous_les_fonds, catalogue_ig):
    ordre = OrdreDemande("FR-OBL-001", "FR0000000218", "ACHAT", 100)
    assert verifier_ordre_obligataire(tous_les_fonds["FR-OBL-001"], ordre, catalogue_ig) == []


def test_la_regle_ne_concerne_pas_les_ventes(tous_les_fonds, catalogue_ig):
    ordre = OrdreDemande("FR-OBL-001", "FR0000000200", "VENTE", 100)
    violations = verifier_ordre_obligataire(tous_les_fonds["FR-OBL-001"], ordre, catalogue_ig)
    assert len(violations) == 1
    assert "investment grade" not in violations[0]
