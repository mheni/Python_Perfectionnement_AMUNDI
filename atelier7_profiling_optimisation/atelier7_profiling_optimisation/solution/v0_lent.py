"""Version 0 : le script lent fourni (tout est correct, mais rien n'est optimise)."""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def charger_positions(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        return [dict(ligne) for ligne in csv.DictReader(f)]


def charger_referentiel(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        return [dict(ligne) for ligne in csv.DictReader(f)]


def charger_historique(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        lecteur = csv.reader(f)
        entete = next(lecteur)
        lignes = [ligne for ligne in lecteur]
    return entete, lignes


def prix_isin(entete, lignes, isin):
    """Extrait la serie de prix d'un ISIN (re-lue et re-convertie a chaque appel)."""
    colonne = entete.index(isin)
    return [float(ligne[colonne]) for ligne in lignes]


def trouver_reference(referentiel, isin):
    for ref in referentiel:
        if ref["isin"] == isin:
            return ref
    raise KeyError(isin)


def rendements(prix):
    resultat = []
    for i in range(1, len(prix)):
        resultat.append(prix[i] / prix[i - 1] - 1)
    return resultat


def volatilite(rend):
    n = len(rend)
    moyenne = sum(rend) / n
    somme = 0.0
    for r in rend:
        somme += (r - moyenne) ** 2
    return math.sqrt(somme / (n - 1)) * math.sqrt(252)


def analyser(chemin_positions, chemin_referentiel, chemin_historique):
    positions = charger_positions(chemin_positions)
    referentiel = charger_referentiel(chemin_referentiel)
    entete, lignes = charger_historique(chemin_historique)

    resultats = []
    for p in positions:
        prix = prix_isin(entete, lignes, p["isin"])
        rend = rendements(prix)
        ref = trouver_reference(referentiel, p["isin"])
        resultats.append({
            "fonds": p["fonds_code"],
            "classe": ref["classe"],
            "valeur": int(p["quantite"]) * prix[-1],
            "performance": prix[-1] / prix[0] - 1,
            "volatilite": volatilite(rend),
        })

    # Agregations : on reparcourt la liste pour chaque fonds et chaque classe
    fonds_codes = sorted({r["fonds"] for r in resultats})
    classes = sorted({r["classe"] for r in resultats})
    total = 0.0
    for r in resultats:
        total += r["valeur"]

    valeur_par_fonds, perf_par_fonds, vol_par_fonds = {}, {}, {}
    for code in fonds_codes:
        valeur = sum(r["valeur"] for r in resultats if r["fonds"] == code)
        perf = sum(r["valeur"] * r["performance"] for r in resultats if r["fonds"] == code)
        vol = sum(r["valeur"] * r["volatilite"] for r in resultats if r["fonds"] == code)
        valeur_par_fonds[code] = valeur
        perf_par_fonds[code] = perf / valeur
        vol_par_fonds[code] = vol / valeur

    exposition_par_classe = {}
    for classe in classes:
        exposition_par_classe[classe] = sum(r["valeur"] for r in resultats if r["classe"] == classe) / total

    return {
        "valeur_totale": total,
        "valeur_par_fonds": valeur_par_fonds,
        "performance_par_fonds": perf_par_fonds,
        "volatilite_par_fonds": vol_par_fonds,
        "exposition_par_classe": exposition_par_classe,
    }


def main():
    return analyser(DATA / "positions_10000.csv", DATA / "referentiel.csv", DATA / "historique_prix.csv")


if __name__ == "__main__":
    res = main()
    print(f"Valeur totale : {res['valeur_totale']:,.2f}")
