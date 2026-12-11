"""Compare les 4 versions : exactitude des resultats, temps d'execution, memoire."""
import math
import sys
import timeit
import tracemalloc
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "solution"))

import v0_lent, v1_cache, v2_generateurs, v3_pandas

VERSIONS = [
    ("v0 - script lent", v0_lent),
    ("v1 - dict + lru_cache", v1_cache),
    ("v2 - generateurs", v2_generateurs),
    ("v3 - pandas / numpy", v3_pandas),
]


def memes_resultats(a, b, tolerance=1e-9):
    """Compare recursivement deux dictionnaires de resultats."""
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(memes_resultats(a[k], b[k], tolerance) for k in a)
    return math.isclose(a, b, rel_tol=tolerance)


def mesurer_temps(module, repetitions=3):
    return min(timeit.repeat(module.main, number=1, repeat=repetitions))


def mesurer_memoire(module):
    tracemalloc.start()
    module.main()
    _, pic = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return pic / 1_000_000


if __name__ == "__main__":
    reference = v0_lent.main()

    print("--- Verification des resultats (identiques a la reference v0) ---")
    for nom, module in VERSIONS[1:]:
        print(f"{nom:<24} {'OK' if memes_resultats(reference, module.main()) else 'DIFFERENT'}")

    print("\n--- Temps d'execution (meilleur de 3 mesures) et memoire ---")
    mesures = [(nom, mesurer_temps(m), mesurer_memoire(m)) for nom, m in VERSIONS]
    base = mesures[0][1]
    lignes = ["| Version | Temps (s) | Gain vs v0 | Pic memoire Python (Mo) |", "|---|---:|---:|---:|"]
    for nom, temps, memoire in mesures:
        lignes.append(f"| {nom} | {temps:.3f} | x{base / temps:.1f} | {memoire:.1f} |")
    tableau = "\n".join(lignes)
    print(tableau)

    (RACINE / "livrables").mkdir(exist_ok=True)
    (RACINE / "livrables" / "tableau_avant_apres.md").write_text(tableau + "\n", encoding="utf-8")
