"""Programme principal de l'atelier 5 : context managers."""
import sys
import tempfile
from contextlib import suppress
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))

from base_donnees import DbConnection
from catalogue import Catalogue
from chargement import charger_fonds
from fichiers import (journal_bloc, lecture_positions, ecrire_positions_csv,
                      ecrire_positions_json, exporter_positions)
from transactions import TransactionOrdre, transaction

DATA = RACINE / "data"
ALPHA, BETA = "FR0000000011", "FR0000000029"

print("--- 1. Lecture CSV et JSON avec @contextmanager ---")
with lecture_positions(DATA / "positions.csv") as lignes:
    csv_lignes = list(lignes)
print(f"CSV  : {len(csv_lignes)} positions, premiere : {csv_lignes[0]}")
with lecture_positions(DATA / "positions_depositaire.json") as lignes:
    json_lignes = list(lignes)
print(f"JSON : {len(json_lignes)} positions, derniere : {json_lignes[-1]}")

print("\n--- 2. Ordre d'execution d'un context manager ---")
with journal_bloc("traitement"):
    print("  corps du bloc")
try:
    with journal_bloc("traitement en erreur"):
        print("  corps du bloc")
        raise RuntimeError("panne")
except RuntimeError as e:
    print("Erreur relayee :", e)

print("\n--- 3. Ecriture securisee ---")
with tempfile.TemporaryDirectory() as tmp:         # lui aussi est un context manager
    cible = Path(tmp) / "positions_export.csv"
    cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
    fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)
    ecrire_positions_csv(exporter_positions(fonds), cible)
    avant = cible.read_text(encoding="utf-8")
    print(f"Export reussi : {len(avant.splitlines()) - 1} positions ecrites")

    def export_defaillant():
        yield {"fonds_code": "X", "isin": "XX0000000000", "quantite": 1}
        raise RuntimeError("Coupure pendant l'ecriture")

    try:
        ecrire_positions_csv(export_defaillant(), cible)
    except RuntimeError as e:
        print("Echec :", e)
    print("Fichier d'origine intact :", cible.read_text(encoding="utf-8") == avant)
    print("Fichier temporaire restant :", cible.with_name(cible.name + ".tmp").exists())

    cible_json = Path(tmp) / "positions_export.json"
    ecrire_positions_json(exporter_positions(fonds), cible_json, "2026-12-11")
    with lecture_positions(cible_json) as lignes:
        print("Relecture JSON :", sum(1 for _ in lignes), "positions")

print("\n--- 4. DbConnection (SQLite en memoire) ---")
with DbConnection() as db:
    for ligne in csv_lignes:
        db.executer("INSERT INTO positions VALUES (?, ?, ?)",
                    (ligne["fonds_code"], ligne["isin"], ligne["quantite"]))
    db.commit()
    print("Lignes chargees :", db.valeur("SELECT COUNT(*) FROM positions"))
    print("Fonds en base   :", [r[0] for r in db.requete(
        "SELECT DISTINCT fonds_code FROM positions ORDER BY 1")])
    print("Connexion ouverte dans le bloc :", db.ouverte)

    print("\n--- 5. TransactionOrdre : commit ---")
    avant_a = TransactionOrdre(db, "FR-ACT-001").quantite_detenue(ALPHA)
    with TransactionOrdre(db, "FR-ACT-001") as tx:
        tx.ajouter_ordre(ALPHA, "ACHAT", 100)
        tx.ajouter_ordre(BETA, "VENTE", 500)
    print("Statut :", tx.statut, "| ordres :", tx.nb_ordres)
    print(f"Alpha : {avant_a} -> {tx.quantite_detenue(ALPHA)}  Beta : 4000 -> {tx.quantite_detenue(BETA)}")
    print("Ordres en base :", db.valeur("SELECT COUNT(*) FROM ordres"))

    print("\n--- 6. TransactionOrdre : rollback ---")
    try:
        with TransactionOrdre(db, "FR-ACT-001") as tx:
            tx.ajouter_ordre(ALPHA, "ACHAT", 999)
            print("  Alpha dans la transaction :", tx.quantite_detenue(ALPHA))
            tx.ajouter_ordre(BETA, "VENTE", 999999)
    except ValueError as e:
        print("Erreur :", e)
    print("Statut :", tx.statut, "| ordres comptes :", tx.nb_ordres)
    print("Alpha apres rollback :", tx.quantite_detenue(ALPHA))
    print("Ordres en base :", db.valeur("SELECT COUNT(*) FROM ordres"))

    print("\n--- 7. transaction() generique et lecture seule ---")
    with transaction(db):
        db.executer("UPDATE positions SET quantite = quantite + 1 WHERE fonds_code = ? AND isin = ?",
                    ("FR-ACT-001", ALPHA))
    print("Apres commit :", TransactionOrdre(db, "FR-ACT-001").quantite_detenue(ALPHA))
    db.lecture_seule = True
    with suppress(PermissionError):                # ignore l'erreur attendue
        db.executer("DELETE FROM positions")
        print("jamais affiche")
    db.lecture_seule = False
    print("Positions toujours en base :", db.valeur("SELECT COUNT(*) FROM positions"))

print("Connexion ouverte apres le bloc :", db.ouverte)

print("\n--- 8. Controles ---")
essais = [
    lambda: db.executer("SELECT 1"),
    lambda: lecture_positions(DATA / "absent.csv").__enter__(),
    lambda: lecture_positions(DATA / "fonds.txt").__enter__(),
]
for essai in essais:
    try:
        essai()
    except FileNotFoundError as e:
        print("FileNotFoundError ->", Path(e.filename).name, "introuvable")
    except (RuntimeError, ValueError) as e:
        print(type(e).__name__, "->", e)
with lecture_positions(DATA / "positions.csv") as lignes:
    pass
try:
    next(lignes)
except ValueError as e:
    print("Lecture apres la sortie du bloc ->", e)
