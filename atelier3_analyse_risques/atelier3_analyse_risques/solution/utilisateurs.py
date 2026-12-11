"""Utilisateurs et droits : qui a le droit de faire quoi."""
import csv
from abc import ABC


class Utilisateur(ABC):
    DROITS = frozenset()                       # ensemble immuable de droits

    def __init__(self, login, nom):
        if not login.strip():
            raise ValueError("Le login ne peut pas etre vide")
        self.login = login
        self.nom = nom

    def peut(self, action):
        return action in self.DROITS

    def exiger(self, action):
        """Leve PermissionError si l'utilisateur n'a pas le droit demande."""
        if not self.peut(action):
            raise PermissionError(f"{self.nom} ({type(self).__name__}) n'a pas le droit : {action}")

    # Les actions sont definies ICI, mais protegees par les droits de chaque role
    def analyser(self, analyseur, fonds_code, serie):
        self.exiger("analyser")
        return analyseur.analyser(fonds_code, serie)

    def modifier_limite(self, jeu, fonds_code, mesure, limite):
        self.exiger("modifier_limites")
        jeu.definir(fonds_code, mesure, limite)

    def valider_alerte(self, alerte):
        self.exiger("valider_alerte")
        return f"Alerte validee par {self.nom} : {alerte}"

    def __repr__(self):
        return f"{type(self).__name__}({self.login!r})"


class Auditeur(Utilisateur):
    DROITS = frozenset({"lire"})


class Analyste(Utilisateur):
    DROITS = frozenset({"lire", "analyser"})


class RiskManager(Analyste):
    DROITS = Analyste.DROITS | {"modifier_limites", "valider_alerte"}


ROLES = {"Analyste": Analyste, "RiskManager": RiskManager, "Auditeur": Auditeur}


def charger_utilisateurs(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        return {r["login"]: ROLES[r["role"]](r["login"], r["nom"]) for r in csv.DictReader(f)}
