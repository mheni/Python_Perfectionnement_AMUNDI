import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 4 - Transactions imbriquees : un SAVEPOINT par ordre."""
from contextlib import contextmanager
from base_donnees import DbConnection
from fichiers import lecture_positions
from transactions import TransactionOrdre

DATA = RACINE / "data"



@contextmanager
def savepoint(db, nom):
    # TODO 1 : db.executer(f"SAVEPOINT {nom}")
    # TODO 2 : yield dans un try ; si une Exception est levee :
    #          db.executer(f"ROLLBACK TO {nom}"), puis db.executer(f"RELEASE {nom}"),
    #          puis relayer l'exception avec raise
    # TODO 3 : sinon (else) : db.executer(f"RELEASE {nom}")
    pass


def traiter_lot(db, fonds_code, ordres):
    """Execute chaque ordre dans son propre savepoint. Un ordre refuse est ignore,
    les autres sont valides ensemble. Retourne (acceptes, refuses)."""
    acceptes, refuses = [], []
    with TransactionOrdre(db, fonds_code) as tx:
        for i, (isin, sens, quantite) in enumerate(ordres, start=1):
            # TODO 4 : try / except ValueError autour de
            #          with savepoint(db, f"ordre_{i}"): tx.ajouter_ordre(isin, sens, quantite)
            #          ajouter a 'acceptes' ou a 'refuses' selon le cas
            pass
    return acceptes, refuses


with DbConnection() as db:
    with lecture_positions(DATA / "positions.csv") as lignes:
        for l in lignes:
            db.executer("INSERT INTO positions VALUES (?, ?, ?)", (l["fonds_code"], l["isin"], l["quantite"]))
    db.commit()
    lot = [("FR0000000011", "ACHAT", 50), ("FR0000000029", "VENTE", 999999),
           ("DE0000000036", "VENTE", 100), ("ES0000000044", "VENTE", 20000)]
    acceptes, refuses = traiter_lot(db, "FR-ACT-001", lot)
    print("Acceptes :", [o[0] for o in acceptes])
    print("Refuses  :", [o[0] for o in refuses])
    print("Ordres en base :", db.valeur("SELECT COUNT(*) FROM ordres"))
    print("Alpha :", db.valeur("SELECT quantite FROM positions WHERE fonds_code='FR-ACT-001' AND isin='FR0000000011'"))
    print("Gamma :", db.valeur("SELECT quantite FROM positions WHERE fonds_code='FR-ACT-001' AND isin='DE0000000036'"))
