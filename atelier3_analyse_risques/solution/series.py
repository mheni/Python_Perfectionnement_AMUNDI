"""Series de rendements et historique de prix."""
import csv
import math
from datetime import date
from statistics import mean, stdev


class SerieRendements:
    """Suite de rendements quotidiens (ex. 0.012 = +1,2 %)."""

    def __init__(self, dates, rendements):
        if len(dates) != len(rendements):
            raise ValueError("dates et rendements doivent avoir la meme longueur")
        if len(rendements) < 2:
            raise ValueError("Il faut au moins 2 rendements")
        self.dates = list(dates)
        self._rendements = list(rendements)

    @property
    def rendements(self):
        return tuple(self._rendements)         # copie immuable : on protege la serie

    def moyenne(self):
        return mean(self._rendements)

    def ecart_type(self):
        return stdev(self._rendements)

    def indice_cumule(self):
        """Valeur d'un investissement de 1 au fil du temps : [1, 1.01, ...]."""
        indice = [1.0]
        for r in self._rendements:
            indice.append(indice[-1] * (1 + r))
        return indice

    def __len__(self):
        return len(self._rendements)

    def __iter__(self):
        return iter(self._rendements)

    def __getitem__(self, i):
        return self._rendements[i]

    def __repr__(self):
        return f"SerieRendements({len(self)} jours, du {self.dates[0]} au {self.dates[-1]})"


class HistoriquePrix:
    """Prix quotidiens de plusieurs actifs, lus depuis un CSV."""

    def __init__(self, dates, prix):
        self.dates = dates
        self._prix = prix                      # {isin: [prix]}

    @classmethod
    def depuis_csv(cls, chemin):
        with open(chemin, newline="", encoding="utf-8") as f:
            lecteur = csv.DictReader(f)
            isins = [c for c in lecteur.fieldnames if c != "date"]
            dates, prix = [], {i: [] for i in isins}
            for ligne in lecteur:
                dates.append(date.fromisoformat(ligne["date"]))
                for i in isins:
                    prix[i].append(float(ligne[i]))
        return cls(dates, prix)

    def __contains__(self, isin):
        return isin in self._prix

    def rendements_actif(self, isin):
        p = self._prix[isin]
        return SerieRendements(self.dates[1:], [p[t] / p[t - 1] - 1 for t in range(1, len(p))])

    def rendements_fonds(self, fonds):
        """Rendement quotidien d'un fonds : somme des rendements des lignes ponderes
        par leur poids dans l'actif net (les liquidites ont un rendement nul)."""
        actif_net = fonds.calculer_valorisation()
        poids = {p.actif.isin: p.valeur() / actif_net for p in fonds.portefeuille}
        rendements = []
        for t in range(1, len(self.dates)):
            rendements.append(sum(w * (self._prix[isin][t] / self._prix[isin][t - 1] - 1)
                                  for isin, w in poids.items()))
        return SerieRendements(self.dates[1:], rendements)
