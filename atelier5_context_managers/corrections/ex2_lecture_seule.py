import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "solution"))
"""Exercice 2 - lecture_seule (correction)."""
from contextlib import contextmanager
from base_donnees import DbConnection
from fichiers import lecture_positions
from transactions import TransactionOrdre

DATA = RACINE / "data"


@contextmanager
def lecture_seule(db):
    ancien = db.lecture_seule
    db.lecture_seule = True
    try:
        yield db
    finally:
        db.lecture_seule = ancien                     # restaure, meme en cas d'erreur


with DbConnection() as db:
    with lecture_positions(DATA / "positions.csv") as lignes:
        for l in lignes:
            db.executer("INSERT INTO positions VALUES (?, ?, ?)", (l["fonds_code"], l["isin"], l["quantite"]))
    db.commit()
    with lecture_seule(db):
        print("Pendant :", db.lecture_seule)
        print(db.valeur("SELECT COUNT(*) FROM positions"))
        try:
            db.executer("DELETE FROM positions")
        except PermissionError as e:
            print(e)
    print("Apres :", db.lecture_seule)
    try:
        with lecture_seule(db):
            raise RuntimeError("incident")
    except RuntimeError:
        print("Apres incident :", db.lecture_seule)
    db.executer("DELETE FROM positions WHERE fonds_code = 'FR-MON-001'")
    print(db.valeur("SELECT COUNT(*) FROM positions"))
