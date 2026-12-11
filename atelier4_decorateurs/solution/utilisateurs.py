"""Utilisateurs et droits ; les roles sont enregistres par le decorateur @role."""
import csv

from decorateurs import REGISTRE_ROLES, role


class Utilisateur:
    DROITS = frozenset()

    def __init__(self, login, nom):
        self.login = login
        self.nom = nom

    def peut(self, action):
        return action in self.DROITS

    def exiger(self, action):
        if not self.peut(action):
            raise PermissionError(f"{self.nom} ({type(self).__name__}) n'a pas le droit : {action}")

    def __repr__(self):
        return f"{type(self).__name__}({self.login!r})"


@role("Gerant")
class Gerant(Utilisateur):
    DROITS = frozenset({"lire", "passer_ordre", "executer_ordre"})


@role("RiskManager")
class RiskManager(Utilisateur):
    DROITS = frozenset({"lire", "valider_ordre"})


@role("Analyste")
class Analyste(Utilisateur):
    DROITS = frozenset({"lire"})


@role("Auditeur")
class Auditeur(Utilisateur):
    DROITS = frozenset({"lire", "consulter_audit"})


def charger_utilisateurs(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        return {r["login"]: REGISTRE_ROLES[r["role"]](r["login"], r["nom"])
                for r in csv.DictReader(f)}
