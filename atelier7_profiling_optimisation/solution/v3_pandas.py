"""Version 3 : vectorisation avec pandas et numpy (plus aucune boucle Python sur les positions)."""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"


def analyser(chemin_positions, chemin_referentiel, chemin_historique):
    prix = pd.read_csv(chemin_historique, index_col="date")          # 756 jours x 200 ISIN
    rendements = prix.pct_change().iloc[1:]                           # tous les ISIN d'un coup
    stats = pd.DataFrame({
        "dernier": prix.iloc[-1],
        "performance": prix.iloc[-1] / prix.iloc[0] - 1,
        "volatilite": rendements.std() * np.sqrt(252),               # std() : ecart-type echantillon
    })

    positions = pd.read_csv(chemin_positions)
    referentiel = pd.read_csv(chemin_referentiel).set_index("isin")

    df = positions.join(stats, on="isin").join(referentiel["classe"], on="isin")
    df["valeur"] = df["quantite"] * df["dernier"]
    df["val_perf"] = df["valeur"] * df["performance"]
    df["val_vol"] = df["valeur"] * df["volatilite"]

    total = df["valeur"].sum()
    par_fonds = df.groupby("fonds_code")[["valeur", "val_perf", "val_vol"]].sum()
    par_classe = df.groupby("classe")["valeur"].sum()

    return {
        "valeur_totale": float(total),
        "valeur_par_fonds": par_fonds["valeur"].to_dict(),
        "performance_par_fonds": (par_fonds["val_perf"] / par_fonds["valeur"]).to_dict(),
        "volatilite_par_fonds": (par_fonds["val_vol"] / par_fonds["valeur"]).to_dict(),
        "exposition_par_classe": (par_classe / total).sort_index().to_dict(),
    }


def main():
    return analyser(DATA / "positions_10000.csv", DATA / "referentiel.csv", DATA / "historique_prix.csv")


if __name__ == "__main__":
    print(f"Valeur totale : {main()['valeur_totale']:,.2f}")
