"""Construction des fonds a partir des fichiers CSV."""
import csv

from fonds import FondsActions, FondsObligataire, FondsDiversifie, FondsMonetaire

# Table de correspondance : nom du type (CSV) -> classe a instancier
TYPES_FONDS = {
    "FondsActions": FondsActions,
    "FondsObligataire": FondsObligataire,
    "FondsDiversifie": FondsDiversifie,
    "FondsMonetaire": FondsMonetaire,
}


def charger_fonds(chemin_fonds, chemin_positions, catalogue):
    fonds = {}
    with open(chemin_fonds, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            classe = TYPES_FONDS[r["type"]]
            fonds[r["code"]] = classe(r["code"], r["nom"], r["devise"],
                                      int(r["nb_parts"]), float(r["liquidites"]))
    with open(chemin_positions, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            actif = catalogue[r["isin"]]
            fonds[r["fonds_code"]].portefeuille.ajouter(actif, int(r["quantite"]))
    return fonds
