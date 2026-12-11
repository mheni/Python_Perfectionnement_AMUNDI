"""Catalogue : collection d'actifs chargee depuis des fichiers CSV."""
import csv
from collections import defaultdict
from datetime import date

from actifs import Action, Obligation, ETF, Monetaire, Future, Option
from emetteur import Emetteur


def _f(valeur):
    return float(valeur) if valeur != "" else None


def _d(valeur):
    return date.fromisoformat(valeur)


def charger_emetteurs(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        return {r["nom"]: Emetteur(r["nom"], r["pays"], r["notation"])
                for r in csv.DictReader(f)}


def creer_actif(ligne, emetteurs):
    """Fabrique : construit le bon objet selon la colonne 'type'."""
    em = emetteurs[ligne["emetteur"]]
    base = (ligne["isin"], ligne["nom"], ligne["devise"], float(ligne["prix"]), em)
    t = ligne["type"]
    if t == "Action":
        return Action(*base, ligne["secteur"])
    if t == "Obligation":
        return Obligation(*base, _f(ligne["coupon"]), _d(ligne["maturite"]))
    if t == "ETF":
        return ETF(*base, ligne["indice"], _f(ligne["frais"]))
    if t == "Monetaire":
        return Monetaire(*base, _f(ligne["taux"]))
    if t == "Future":
        return Future(*base, ligne["sous_jacent"], int(ligne["multiplicateur"]), _d(ligne["echeance"]))
    if t == "Option":
        return Option(*base, ligne["sous_jacent"], int(ligne["multiplicateur"]),
                      _d(ligne["echeance"]), _f(ligne["strike"]), ligne["option_type"])
    raise ValueError(f"Type d'actif inconnu : {t}")


class Catalogue:
    """Conteneur : se comporte comme une collection Python (len, for, in, [])."""

    def __init__(self):
        self._actifs = {}              # isin -> actif

    def ajouter(self, actif):
        if actif.isin in self._actifs:
            raise ValueError(f"ISIN deja present : {actif.isin}")
        self._actifs[actif.isin] = actif

    @classmethod
    def depuis_csv(cls, chemin_catalogue, chemin_emetteurs):
        emetteurs = charger_emetteurs(chemin_emetteurs)
        cat = cls()
        with open(chemin_catalogue, newline="", encoding="utf-8") as f:
            for ligne in csv.DictReader(f):
                cat.ajouter(creer_actif(ligne, emetteurs))
        return cat

    def __len__(self):
        return len(self._actifs)

    def __iter__(self):
        return iter(self._actifs.values())

    def __contains__(self, isin):
        return isin in self._actifs

    def __getitem__(self, isin):
        return self._actifs[isin]

    def filtrer(self, type_actif):
        return [a for a in self if isinstance(a, type_actif)]

    def par_classe(self):
        groupes = defaultdict(list)
        for a in self:
            groupes[a.classe_actif].append(a)
        return dict(groupes)

    def valeur_totale(self, quantite=1):
        return sum(a.valeur_position(quantite) for a in self)
