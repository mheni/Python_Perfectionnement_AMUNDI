"""Transactions : commit si tout va bien, rollback au moindre probleme."""
from contextlib import contextmanager


@contextmanager
def transaction(db):
    """Version generique ecrite avec @contextmanager."""
    try:
        yield db
    except Exception:
        db.rollback()
        raise                                    # on annule, puis on relaie l'erreur
    else:
        db.commit()                              # execute seulement si aucune erreur


class TransactionOrdre:
    """Version "classe" : regroupe plusieurs ordres en une seule operation atomique."""

    def __init__(self, db, fonds_code):
        self.db = db
        self.fonds_code = fonds_code
        self.nb_ordres = 0
        self.statut = "NON DEMARREE"

    def __enter__(self):
        self.statut = "EN COURS"
        return self

    def __exit__(self, exc_type, exc, traceback):
        if exc_type is None:
            self.db.commit()
            self.statut = "VALIDEE"
        else:
            self.db.rollback()
            self.statut = "ANNULEE"
        return False                             # l'exception continue de remonter

    def quantite_detenue(self, isin):
        return self.db.valeur(
            "SELECT COALESCE(SUM(quantite), 0) FROM positions WHERE fonds_code = ? AND isin = ?",
            (self.fonds_code, isin))

    def ajouter_ordre(self, isin, sens, quantite):
        if quantite <= 0:
            raise ValueError("La quantite doit etre strictement positive")
        detenu = self.quantite_detenue(isin)
        if sens == "VENTE" and quantite > detenu:
            raise ValueError(f"Position insuffisante sur {isin} ({quantite} > {detenu})")
        self.db.executer(
            "INSERT INTO ordres (fonds_code, isin, sens, quantite, statut) VALUES (?, ?, ?, ?, 'EXECUTE')",
            (self.fonds_code, isin, sens, quantite))
        delta = quantite if sens == "ACHAT" else -quantite
        if detenu == 0:
            self.db.executer("INSERT INTO positions VALUES (?, ?, ?)", (self.fonds_code, isin, delta))
        else:
            self.db.executer(
                "UPDATE positions SET quantite = quantite + ? WHERE fonds_code = ? AND isin = ?",
                (delta, self.fonds_code, isin))
        self.nb_ordres += 1
