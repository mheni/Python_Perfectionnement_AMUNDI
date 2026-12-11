"""Configuration commune des tests : chemins d'import et fixtures partagees."""
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))

from catalogue import Catalogue          # noqa: E402
from chargement import charger_fonds     # noqa: E402

DATA = RACINE / "data"


@pytest.fixture(scope="session")
def catalogue():
    """Charge le catalogue une seule fois pour toute la session de tests."""
    return Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")


@pytest.fixture
def tous_les_fonds(catalogue):
    """Fonds NEUFS pour chaque test : un test ne peut pas polluer le suivant."""
    return charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", catalogue)


@pytest.fixture
def fonds_actions(tous_les_fonds):
    return tous_les_fonds["FR-ACT-001"]


@pytest.fixture
def ordre_achat():
    """Fixture 'fabrique' : retourne une fonction qui construit des ordres."""
    from regles import OrdreDemande

    def _creer(isin="FR0000000011", quantite=10, fonds_code="FR-ACT-001", sens="ACHAT"):
        return OrdreDemande(fonds_code, isin, sens, quantite)
    return _creer
