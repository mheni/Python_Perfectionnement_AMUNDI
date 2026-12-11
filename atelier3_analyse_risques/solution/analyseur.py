"""Analyseur : applique des mesures a une serie et compare aux limites."""
from limites import Alerte, NiveauAlerte


class AnalyseurRisque:
    def __init__(self, mesures):
        self.mesures = list(mesures)           # composition d'objets Mesure

    def analyser(self, fonds_code, serie):
        """Polymorphisme : on appelle mesure.calculer() sans connaitre le type."""
        return {m.nom: m.calculer(serie) for m in self.mesures}

    def evaluer(self, fonds_code, resultats, jeu_limites):
        alertes = []
        for nom, valeur in resultats.items():
            limite = jeu_limites.obtenir(fonds_code, nom)
            if limite is None:
                continue
            niveau = limite.evaluer(valeur)
            if niveau != NiveauAlerte.OK:
                alertes.append(Alerte(fonds_code, nom, valeur, niveau))
        return sorted(alertes, key=lambda a: a.niveau, reverse=True)
