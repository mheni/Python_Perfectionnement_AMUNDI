"""Lecture et ecriture securisees de fichiers de positions (CSV / JSON)."""
import csv
import json
import os
from contextlib import contextmanager
from pathlib import Path

CHAMPS = ("fonds_code", "isin", "quantite")


def _normaliser(ligne):
    return {"fonds_code": ligne["fonds_code"], "isin": ligne["isin"], "quantite": int(ligne["quantite"])}


# ---------------------------------------------------------------------------
# 1. Context manager ecrit avec @contextmanager (style "generateur")
# ---------------------------------------------------------------------------
@contextmanager
def journal_bloc(nom):
    """Affiche le debut et la fin d'un bloc, meme en cas d'erreur."""
    print(f"DEBUT {nom}")
    try:
        yield                                    # ici s'execute le corps du "with"
    finally:
        print(f"FIN   {nom}")                    # toujours execute


@contextmanager
def lecture_positions(chemin):
    """Ouvre un fichier CSV ou JSON et fournit les positions une a une.
    Le fichier est ferme a la sortie du bloc, quoi qu'il arrive."""
    chemin = Path(chemin)
    suffixe = chemin.suffix.lower()
    if suffixe not in (".csv", ".json"):
        raise ValueError(f"Format non supporte : {suffixe}")
    with open(chemin, newline="", encoding="utf-8") as f:     # context manager imbrique
        if suffixe == ".csv":
            yield (_normaliser(r) for r in csv.DictReader(f))  # lecture paresseuse
        else:
            yield iter([_normaliser(r) for r in json.load(f)["positions"]])


# ---------------------------------------------------------------------------
# 2. Context manager ecrit avec une classe (__enter__ / __exit__)
# ---------------------------------------------------------------------------
class EcritureSecurisee:
    """Ecrit dans un fichier temporaire, puis le renomme SEULEMENT si tout s'est bien passe.
    En cas d'erreur, le fichier d'origine reste intact."""

    def __init__(self, chemin):
        self.chemin = Path(chemin)
        self.temporaire = self.chemin.with_name(self.chemin.name + ".tmp")
        self._fichier = None

    def __enter__(self):
        self._fichier = open(self.temporaire, "w", newline="", encoding="utf-8")
        return self._fichier                     # la valeur apres "as"

    def __exit__(self, exc_type, exc, traceback):
        self._fichier.close()
        if exc_type is None:
            os.replace(self.temporaire, self.chemin)       # remplacement atomique
        else:
            self.temporaire.unlink(missing_ok=True)        # on jette le brouillon
        return False                             # False : l'exception est relayee


def ecrire_positions_csv(lignes, chemin):
    with EcritureSecurisee(chemin) as f:
        ecrivain = csv.DictWriter(f, fieldnames=CHAMPS)
        ecrivain.writeheader()
        for ligne in lignes:
            ecrivain.writerow(ligne)


def ecrire_positions_json(lignes, chemin, date_export):
    with EcritureSecurisee(chemin) as f:
        json.dump({"date": date_export, "positions": list(lignes)}, f, indent=2)


def exporter_positions(fonds):
    """Generateur : une ligne par position de chaque fonds (objets des ateliers 1 et 2)."""
    for code, f in fonds.items():
        for p in f.portefeuille:
            yield {"fonds_code": code, "isin": p.actif.isin, "quantite": p.quantite}
