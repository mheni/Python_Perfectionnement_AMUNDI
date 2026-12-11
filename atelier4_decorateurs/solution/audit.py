"""Piste d'audit : journal des actions, y compris les refus."""
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class EntreeAudit:
    numero: int
    login: str
    action: str
    statut: str            # "SUCCES" ou "ECHEC"
    detail: str
    horodatage: datetime

    def __str__(self):
        return f"#{self.numero:02d} {self.login:<10} {self.action:<15} {self.statut:<6} {self.detail}"


class PisteAudit:
    def __init__(self):
        self._entrees = []

    def enregistrer(self, login, action, statut, detail=""):
        entree = EntreeAudit(len(self._entrees) + 1, login, action, statut, detail, datetime.now())
        self._entrees.append(entree)
        return entree

    def filtrer(self, statut=None, login=None):
        return [e for e in self._entrees
                if (statut is None or e.statut == statut) and (login is None or e.login == login)]

    def reinitialiser(self):
        self._entrees.clear()

    def __len__(self):
        return len(self._entrees)

    def __iter__(self):
        return iter(self._entrees)


PISTE = PisteAudit()       # journal partage par toute l'application
