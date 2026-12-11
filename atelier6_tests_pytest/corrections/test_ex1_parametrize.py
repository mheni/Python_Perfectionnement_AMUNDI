"""Exercice 1 - ordres sur le fonds obligataire (correction)."""
import pytest

from regles import verifier_ordre

CAS = [
    pytest.param("FR0000000069", "VENTE", 2500, 0, id="vente_totale_etat_2031"),
    pytest.param("FR0000000069", "VENTE", 2501, 1, id="vente_au_dela_de_la_position"),
    pytest.param("FR0000000069", "ACHAT", 100, 1, id="achat_trop_concentre"),
    pytest.param("DE0000000085", "ACHAT", 100, 0, id="achat_gamma_2033"),
    pytest.param("LU0000000101", "ACHAT", 400, 0, id="achat_etf_europe_obligataire"),
]


@pytest.mark.parametrize("isin, sens, quantite, attendu", CAS)
def test_ordres_fonds_obligataire(tous_les_fonds, catalogue, ordre_achat, isin, sens, quantite, attendu):
    fonds = tous_les_fonds["FR-OBL-001"]
    ordre = ordre_achat(isin=isin, sens=sens, quantite=quantite, fonds_code="FR-OBL-001")
    assert len(verifier_ordre(fonds, ordre, catalogue)) == attendu
