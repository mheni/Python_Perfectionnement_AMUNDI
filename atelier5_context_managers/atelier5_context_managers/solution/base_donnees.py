"""Connexion SQLite simulee, utilisable avec "with"."""
import sqlite3


class DbConnection:
    SCHEMA = """
    CREATE TABLE IF NOT EXISTS positions (
        fonds_code TEXT NOT NULL,
        isin TEXT NOT NULL,
        quantite INTEGER NOT NULL CHECK (quantite >= 0),
        PRIMARY KEY (fonds_code, isin)
    );
    CREATE TABLE IF NOT EXISTS ordres (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fonds_code TEXT NOT NULL,
        isin TEXT NOT NULL,
        sens TEXT NOT NULL,
        quantite INTEGER NOT NULL,
        statut TEXT NOT NULL
    );
    """

    def __init__(self, chemin=":memory:"):
        self.chemin = chemin
        self._conn = None
        self.lecture_seule = False

    def __enter__(self):
        self._conn = sqlite3.connect(self.chemin)
        self._conn.executescript(self.SCHEMA)
        return self

    def __exit__(self, exc_type, exc, traceback):
        if self._conn is not None:
            if exc_type is not None:
                self._conn.rollback()            # rien de non valide ne survit a une erreur
            self._conn.close()
            self._conn = None
        return False

    @property
    def ouverte(self):
        return self._conn is not None

    def executer(self, sql, params=()):
        if self._conn is None:
            raise RuntimeError("Connexion fermee")
        if self.lecture_seule and sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE")):
            raise PermissionError("Base en lecture seule")
        return self._conn.execute(sql, params)

    def requete(self, sql, params=()):
        return self.executer(sql, params).fetchall()

    def valeur(self, sql, params=()):
        return self.executer(sql, params).fetchone()[0]

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()
