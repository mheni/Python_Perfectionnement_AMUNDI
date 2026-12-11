"""Exercice 1 - Parametrer un test : ordres sur le fonds obligataire FR-OBL-001.

Le fonds detient 2 500 titres de "Etat 2031" (FR0000000069).
Completez la table de cas pour que chaque ligne (code ISIN, sens, quantite, nombre de violations
attendu) soit verifiee par UN SEUL test parametre.
"""
import pytest

from regles import verifier_ordre

CAS = [
    # (isin, sens, quantite, nb_violations_attendu)
    # TODO : ajouter les 5 cas suivants, puis donner un id lisible a chacun (pytest.param(..., id="..."))
    #   1. vente de 2 500 Etat 2031                        -> 0 violation
    #   2. vente de 2 501 Etat 2031                        -> 1 violation (position insuffisante)
    #   3. achat de 100 Etat 2031                          -> 1 violation (concentration > 35 %)
    #   4. achat de 100 "Gamma Banque 2033" (DE0000000085) -> 0 violation
    #   5. achat de 400 "ETF Europe Obligataire" (LU0000000101) -> 0 violation
]


@pytest.mark.parametrize("isin, sens, quantite, attendu", CAS)
def test_ordres_fonds_obligataire(tous_les_fonds, catalogue, ordre_achat, isin, sens, quantite, attendu):
    fonds = tous_les_fonds["FR-OBL-001"]
    ordre = ordre_achat(isin=isin, sens=sens, quantite=quantite, fonds_code="FR-OBL-001")
    # TODO : verifier le nombre de violations retourne par verifier_ordre
    pytest.fail("A completer : TODO")
