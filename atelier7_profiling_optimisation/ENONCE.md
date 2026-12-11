# Atelier 7 – Profiling et optimisation d'un outil d'analyse

Un script lent calcule la performance, la volatilité et l'exposition de 10 000 positions réparties sur 20 fonds. Vous le mesurez, vous identifiez ce qui le ralentit avec `cProfile`, `timeit` et un profil ligne à ligne, puis vous l'optimisez en trois étapes : structures de données et `lru_cache`, générateurs, vectorisation avec pandas et numpy. Le livrable est un tableau avant/après des temps d'exécution. Les données sont fictives (générées avec une graine fixe).

## 1. Objectifs

À l'issue de cet atelier, vous saurez :

- mesurer le temps d'exécution de façon fiable avec `timeit` ;
- trouver le goulot d'étranglement avec `cProfile` et `pstats` ;
- lire un profil ligne à ligne (`line_profiler`) pour localiser la ligne coupable ;
- remplacer des recherches dans une liste par des dictionnaires ;
- éviter de recalculer deux fois la même chose avec `functools.lru_cache` ;
- utiliser des générateurs pour traiter un flux de données sans tout charger en mémoire ;
- vectoriser un calcul avec pandas et numpy ;
- vérifier que les résultats restent identiques et présenter un tableau avant/après.

## 2. Prérequis

- Ateliers 1 à 6 terminés ou compris (surtout les générateurs et les décorateurs).
- Python 3.10 ou plus récent.
- `pip install numpy pandas` ; pour l'outil officiel de profil ligne à ligne : `pip install line_profiler` (optionnel, un équivalent est fourni dans `outils/`).
- Lecture de CSV avec le module `csv`, notions de listes, dictionnaires et compréhensions.

## 3. Organisation du dossier

```text
atelier7_profiling_optimisation/
├── ENONCE.md                 <- ce document
├── docs/diagramme_classes.png
├── data/
│   ├── positions_10000.csv   10 000 positions : id, fonds, ISIN, quantité
│   ├── referentiel.csv       200 ISIN : classe d'actifs, secteur, devise
│   └── historique_prix.csv   756 jours de prix (3 ans) pour 200 ISIN
├── outils/
│   ├── generer_donnees.py    régénère les 3 fichiers de données (graine fixe)
│   └── lignes.py             mini profileur ligne à ligne (équivalent pédagogique de line_profiler)
├── src/
│   └── v0_lent.py            <- script lent FOURNI ; vous écrivez ici v1, v2, v3 et les outils de mesure
├── livrables/                tableau avant/après produit par comparer.py
├── exercices/                exercices à compléter (ex1 à ex4)
├── corrections/              corrections des exercices
└── solution/                 code complet de référence
```

## 4. Schéma de la démarche

![Démarche d'optimisation et versions du script](docs/diagramme_classes.png)

La démarche est un cycle : mesurer, identifier, optimiser, vérifier. Le schéma montre aussi les quatre versions du script et leurs leviers.

---

## 5. Notions théoriques

### 5.1 Mesurer avant d'optimiser

On n'optimise pas à l'intuition : le point lent est rarement celui qu'on croit. La démarche est : mesurer la situation de départ, localiser le goulot d'étranglement, corriger un seul point à la fois, vérifier que le résultat est inchangé, puis remesurer. Optimiser une fonction qui prend 2 % du temps total ne peut pas apporter plus de 2 % de gain.

### 5.2 `timeit` : mesurer une durée

`timeit.repeat(fonction, number=N, repeat=3)` exécute la fonction N fois, trois séries de suite. On retient le minimum : c'est la mesure la moins perturbée par le reste de la machine.

```python
import timeit

def somme():
    return sum(range(1000))

duree = min(timeit.repeat(somme, number=1000, repeat=3)) / 1000
print(f"{duree * 1e6:.1f} microsecondes par appel")
```

### 5.3 `cProfile` : où passe le temps

`cProfile` enregistre chaque appel de fonction. Les colonnes du rapport :

| Colonne | Signification |
|---|---|
| `ncalls` | nombre d'appels |
| `tottime` | temps passé dans la fonction elle-même, sous-appels exclus |
| `cumtime` | temps total, sous-appels inclus |
| `percall` | temps par appel |

On trie par `tottime` pour trouver où le temps est réellement dépensé, et par `cumtime` pour comprendre la structure des appels.

```python
import cProfile, pstats
profil = cProfile.Profile()
profil.enable()
mon_programme()
profil.disable()
pstats.Stats(profil).strip_dirs().sort_stats("tottime").print_stats(5)
```

Le profilage ralentit l'exécution : lisez les proportions, pas les secondes.

### 5.4 Profil ligne à ligne : `line_profiler`

`cProfile` désigne une fonction ; `line_profiler` désigne la ligne. On décore la fonction avec `@profile`, puis on lance le script avec `kernprof` :

```bash
pip install line_profiler
kernprof -l -v mon_script.py
```

Le rapport affiche, pour chaque ligne : `Hits` (nombre d'exécutions), `Time`, `Per Hit`, `% Time` et le code. Les lignes à fort `% Time` sont les cibles. L'atelier fournit `outils/lignes.py`, qui produit un rapport du même type avec la seule bibliothèque standard (étape 4).

### 5.5 Complexité : liste ou dictionnaire

Chercher un élément dans une liste parcourt la liste : coût proportionnel à sa taille. Dans un dictionnaire ou un `set`, la recherche a un coût quasi constant (table de hachage). Un `for` imbriqué sur 10 000 positions × 200 références fait 2 millions de comparaisons ; un dictionnaire n'en fait que 10 000.

### 5.6 `functools.lru_cache`

Ce décorateur mémorise le résultat d'une fonction pour des arguments donnés. Utile quand la même fonction est appelée très souvent avec les mêmes arguments (ici, 10 000 positions pour 200 ISIN seulement).

```python
from functools import lru_cache

@lru_cache(maxsize=None)
def carre_couteux(n):
    print("calcul de", n)
    return n * n

carre_couteux(4); carre_couteux(4)      # un seul "calcul de 4"
print(carre_couteux.cache_info())       # CacheInfo(hits=1, misses=1, maxsize=None, currsize=1)
```

Conditions : la fonction doit être pure (même argument, même résultat) et ses arguments hachables. Piège : si les données sous-jacentes changent, il faut vider le cache avec `cache_clear()`. Les versions de l'atelier le font au début de chaque analyse.

### 5.7 Générateurs

Un générateur (`yield`, ou expression `(x for x in ...)`) produit les valeurs à la demande. Une liste de 10 000 dictionnaires est entièrement construite en mémoire ; un générateur ne garde qu'une ligne à la fois. Le gain porte sur la mémoire et sur le démarrage, pas toujours sur la vitesse.

### 5.8 Vectorisation avec numpy et pandas

Une boucle Python traite un élément à la fois avec le surcoût de l'interpréteur. numpy applique l'opération à tout un tableau dans du code compilé. pandas ajoute les tableaux étiquetés : `pct_change()` calcule tous les rendements de toutes les colonnes, `groupby().sum()` agrège sans boucle.

```python
import numpy as np
prix = np.array([100.0, 101.0, 99.0, 102.0])
rendements = prix[1:] / prix[:-1] - 1       # 3 rendements, sans boucle
```

### 5.9 `tracemalloc` : la mémoire

`tracemalloc.start()` puis `tracemalloc.get_traced_memory()` donnent le pic de mémoire alloué par Python. Il sert à comparer une liste complète et un générateur.

---

## 6. Réalisation pas à pas

Les temps affichés ci-dessous ont été mesurés lors de la préparation de l'atelier. Vos valeurs absolues seront différentes ; les ordres de grandeur et les proportions doivent être comparables.

### Étape 1 – Le script lent

`src/v0_lent.py` est fourni. Lisez-le : il charge les trois fichiers, puis, pour chaque position, relit la série de prix de l'ISIN, recalcule les rendements et la volatilité, cherche la référence dans une liste, et agrège avec des boucles imbriquées.

```python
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
```

Lancez-le :

```bash
python src/v0_lent.py
```

```text
Valeur totale : 4,796,454,027.55
```

Cette valeur et les autres résultats du dictionnaire retourné par `analyser()` servent de référence : toutes les versions optimisées doivent les reproduire.

### Étape 2 – Micro-benchmarks avec `timeit`

Créez `src/benchmarks_timeit.py` pour comparer plusieurs écritures d'un même calcul.

```python
"""Micro-benchmarks avec timeit : comparer plusieurs ecritures d'un meme calcul."""
import math
import random
import statistics
import timeit

import numpy as np

random.seed(1)
prix = [100.0]
for _ in range(755):
    prix.append(prix[-1] * (1 + random.gauss(0, 0.01)))
prix_np = np.array(prix)
isins = [f"FR{100000 + i:010d}" for i in range(200)]
isins_dict = {isin: i for i, isin in enumerate(isins)}
cherche = isins[-1]


def rendements_boucle(p):
    r = []
    for i in range(1, len(p)):
        r.append(p[i] / p[i - 1] - 1)
    return r


def rendements_comprehension(p):
    return [p[i] / p[i - 1] - 1 for i in range(1, len(p))]


def rendements_numpy(p):
    return p[1:] / p[:-1] - 1


def vol_boucle(r):
    n = len(r)
    m = sum(r) / n
    s = 0.0
    for x in r:
        s += (x - m) ** 2
    return math.sqrt(s / (n - 1))


def mesurer(nom, fonction, nombre):
    total = min(timeit.repeat(fonction, number=nombre, repeat=3))
    return nom, total / nombre * 1e6      # microsecondes par appel


def afficher(titre, resultats):
    print(titre)
    base = max(t for _, t in resultats)
    for nom, t in resultats:
        print(f"  {nom:<34} {t:>10.2f} us   x{base / t:>6.1f} par rapport au plus lent")
    print()


if __name__ == "__main__":
    afficher("Recherche d'un ISIN parmi 200", [
        mesurer("liste : isin in liste", lambda: cherche in isins, 20000),
        mesurer("dict  : isin in dict", lambda: cherche in isins_dict, 20000),
    ])
    r_np = rendements_numpy(prix_np)
    afficher("Rendements sur 756 prix", [
        mesurer("boucle + append", lambda: rendements_boucle(prix), 500),
        mesurer("comprehension de liste", lambda: rendements_comprehension(prix), 500),
        mesurer("numpy vectorise", lambda: rendements_numpy(prix_np), 500),
    ])
    r_liste = rendements_comprehension(prix)
    afficher("Ecart-type de 755 rendements", [
        mesurer("boucle Python", lambda: vol_boucle(r_liste), 500),
        mesurer("statistics.stdev", lambda: statistics.stdev(r_liste), 500),
        mesurer("numpy.std(ddof=1)", lambda: np.std(r_np, ddof=1), 500),
    ])
```

```bash
python src/benchmarks_timeit.py
```

```text
Recherche d'un ISIN parmi 200
  liste : isin in liste                    1.76 us   x   1.0 par rapport au plus lent
  dict  : isin in dict                     0.03 us   x  52.7 par rapport au plus lent

Rendements sur 756 prix
  boucle + append                         55.69 us   x   1.0 par rapport au plus lent
  comprehension de liste                  52.41 us   x   1.1 par rapport au plus lent
  numpy vectorise                          4.98 us   x  11.2 par rapport au plus lent

Ecart-type de 755 rendements
  boucle Python                           57.51 us   x   8.0 par rapport au plus lent
  statistics.stdev                       457.70 us   x   1.0 par rapport au plus lent
  numpy.std(ddof=1)                       13.71 us   x  33.4 par rapport au plus lent
```

Ce que cela apprend :
- chercher dans un dictionnaire est environ 70 fois plus rapide que dans une liste de 200 éléments ;
- sur 756 prix, numpy calcule les rendements environ 25 fois plus vite qu'une boucle ;
- une compréhension de liste n'est pas plus rapide qu'une boucle `append` ici : changer d'écriture sans changer d'approche ne suffit pas ;
- `statistics.stdev` est le plus lent des trois : pratique et précis, mais pas fait pour les gros volumes.

### Étape 3 – Profil avec `cProfile`

Créez `src/profilage.py`.

```python
"""Profilage du script lent : cProfile, puis profil ligne a ligne."""
import cProfile
import pstats
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "outils"))

import v0_lent
from lignes import ProfilLignes

print("--- 1. cProfile : les 8 fonctions les plus couteuses (tri par temps cumule) ---")
profil = cProfile.Profile()
profil.enable()
v0_lent.main()
profil.disable()
stats = pstats.Stats(profil)
stats.strip_dirs().sort_stats("cumulative").print_stats(8)

print("--- 2. Meme profil trie par temps propre (tottime) ---")
stats.sort_stats("tottime").print_stats(5)

print("--- 3. Profil ligne a ligne de analyser() ---")
ligne_a_ligne = ProfilLignes(v0_lent.analyser)
with ligne_a_ligne:
    v0_lent.main()
ligne_a_ligne.rapport(limite=10)
```

```bash
python src/profilage.py
```

Tri par temps cumulé :

```text
         7761897 function calls in 5.912 seconds

   Ordered by: cumulative time
   List reduced from 58 to 8 due to restriction <8>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.003    0.003    5.912    5.912 v0_lent.py:103(main)
        1    0.110    0.110    5.909    5.909 v0_lent.py:56(analyser)
    10000    2.789    0.000    2.802    0.000 v0_lent.py:27(prix_isin)
    10000    1.479    0.000    2.254    0.000 v0_lent.py:40(rendements)
  7560003    0.776    0.000    0.776    0.000 {method 'append' of 'list' objects}
    10000    0.559    0.000    0.625    0.000 v0_lent.py:47(volatilite)
    10064    0.066    0.000    0.088    0.000 {built-in method builtins.sum}
    10000    0.035    0.000    0.035    0.000 v0_lent.py:33(trouver_reference)
```

Tri par temps propre :

```text
         7761897 function calls in 5.912 seconds

   Ordered by: internal time
   List reduced from 58 to 5 due to restriction <5>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
    10000    2.789    0.000    2.802    0.000 v0_lent.py:27(prix_isin)
    10000    1.479    0.000    2.254    0.000 v0_lent.py:40(rendements)
  7560003    0.776    0.000    0.776    0.000 {method 'append' of 'list' objects}
    10000    0.559    0.000    0.625    0.000 v0_lent.py:47(volatilite)
        1    0.110    0.110    5.909    5.909 v0_lent.py:56(analyser)
```

Lecture :
- `prix_isin` est appelée 10 000 fois et pèse environ 45 % du temps : elle relit et convertit 756 chaînes en nombres à chaque position, alors qu'il n'y a que 200 ISIN ;
- `rendements` et ses 7,5 millions d'`append` pèsent environ 40 % : on recalcule les rendements d'un même ISIN des dizaines de fois ;
- `volatilite` pèse environ 10 % ; `trouver_reference` est négligeable (moins de 1 %) malgré sa recherche dans une liste : optimiser ce point en premier aurait été une erreur.

### Étape 4 – Profil ligne à ligne

Avec `line_profiler`, on décore `analyser` avec `@profile` et on lance `kernprof -l -v src/v0_lent.py`. Avec l'outil de l'atelier, la fin de `profilage.py` produit un rapport équivalent. Le traçage ralentit l'exécution et ajoute son propre coût : les pourcentages sont indicatifs.

```text
Ligne  Passages  Temps (s)  % total  Code
   57         1      0.100     2.1%  positions = charger_positions(chemin_positions)
   59         1      0.023     0.5%  entete, lignes = charger_historique(chemin_historique)
   63     10000      2.492    53.3%  prix = prix_isin(entete, lignes, p["isin"])
   64     10000      0.920    19.7%  rend = rendements(prix)
   65     10000      0.092     2.0%  ref = trouver_reference(referentiel, p["isin"])
   66     20000      0.009     0.2%  resultats.append({
   71     10000      0.913    19.5%  "volatilite": volatilite(rend),
   83        20      0.024     0.5%  valeur = sum(r["valeur"] for r in resultats if r["fonds"] == code)
   84        20      0.024     0.5%  perf = sum(r["valeur"] * r["performance"] for r in resultats if r["fon
   85        20      0.024     0.5%  vol = sum(r["valeur"] * r["volatilite"] for r in resultats if r["fonds
```

Les lignes 63, 64 et 71 concentrent plus de 90 % du temps, et elles s'exécutent 10 000 fois : c'est le calcul par position qui est coûteux, pas l'agrégation (lignes 83 à 92, 20 passages seulement). Le gain viendra donc du fait de calculer les statistiques une fois par ISIN, pas une fois par position.

### Étape 5 – Version 1 : dictionnaires et `lru_cache`

Créez `src/v1_cache.py`.

```python
"""Version 1 : bonnes structures de donnees + lru_cache + agregation en une seule passe."""
import csv
import math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

_PRIX = {}          # {isin: [prix]} : charge une seule fois


def charger_historique(chemin):
    """Une seule lecture : on convertit chaque colonne en liste de floats."""
    with open(chemin, newline="", encoding="utf-8") as f:
        lecteur = csv.reader(f)
        entete = next(lecteur)
        colonnes = list(zip(*lecteur))                 # transposition : une colonne par ISIN
    return {isin: [float(x) for x in col] for isin, col in zip(entete[1:], colonnes[1:])}


@lru_cache(maxsize=None)
def statistiques_isin(isin):
    """Calcule UNE fois par ISIN : (dernier prix, performance, volatilite annualisee)."""
    prix = _PRIX[isin]
    rend = [prix[i] / prix[i - 1] - 1 for i in range(1, len(prix))]
    n = len(rend)
    moyenne = sum(rend) / n
    variance = sum((r - moyenne) ** 2 for r in rend) / (n - 1)
    return prix[-1], prix[-1] / prix[0] - 1, math.sqrt(variance) * math.sqrt(252)


def analyser(chemin_positions, chemin_referentiel, chemin_historique):
    _PRIX.clear()
    _PRIX.update(charger_historique(chemin_historique))
    statistiques_isin.cache_clear()                    # mesures honnetes : cache vide au depart

    with open(chemin_referentiel, newline="", encoding="utf-8") as f:
        classe_de = {r["isin"]: r["classe"] for r in csv.DictReader(f)}     # dict : acces en O(1)

    total = 0.0
    valeur_fonds = defaultdict(float)
    perf_fonds = defaultdict(float)
    vol_fonds = defaultdict(float)
    valeur_classe = defaultdict(float)

    with open(chemin_positions, newline="", encoding="utf-8") as f:
        for p in csv.DictReader(f):
            dernier, perf, vol = statistiques_isin(p["isin"])        # cache apres le 1er appel
            valeur = int(p["quantite"]) * dernier
            total += valeur
            code = p["fonds_code"]
            valeur_fonds[code] += valeur
            perf_fonds[code] += valeur * perf
            vol_fonds[code] += valeur * vol
            valeur_classe[classe_de[p["isin"]]] += valeur

    codes = sorted(valeur_fonds)
    return {
        "valeur_totale": total,
        "valeur_par_fonds": {c: valeur_fonds[c] for c in codes},
        "performance_par_fonds": {c: perf_fonds[c] / valeur_fonds[c] for c in codes},
        "volatilite_par_fonds": {c: vol_fonds[c] / valeur_fonds[c] for c in codes},
        "exposition_par_classe": {k: valeur_classe[k] / total for k in sorted(valeur_classe)},
    }


def main():
    return analyser(DATA / "positions_10000.csv", DATA / "referentiel.csv", DATA / "historique_prix.csv")


if __name__ == "__main__":
    print(f"Valeur totale : {main()['valeur_totale']:,.2f}")
```

Trois changements :
1. le référentiel devient un dictionnaire (`classe_de`) : recherche en temps constant ;
2. l'historique est lu et converti une seule fois, par colonne ;
3. `statistiques_isin` est décorée par `@lru_cache` : le calcul des rendements et de la volatilité n'est fait que 200 fois au lieu de 10 000.

L'agrégation se fait en une seule passe avec des `defaultdict`, au lieu de reparcourir la liste pour chaque fonds et chaque classe.

### Étape 6 – Version 2 : générateurs

Créez `src/v2_generateurs.py`.

```python
"""Version 2 : generateurs (flux de donnees, memoire constante) + cache."""
import csv
import math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

_PRIX = {}


def charger_historique(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        lecteur = csv.reader(f)
        entete = next(lecteur)
        colonnes = zip(*lecteur)                       # zip est paresseux : pas de liste de lignes
        return {isin: [float(x) for x in col] for isin, col in zip(entete[1:], list(colonnes)[1:])}


@lru_cache(maxsize=None)
def statistiques_isin(isin):
    prix = _PRIX[isin]
    rend = (prix[i] / prix[i - 1] - 1 for i in range(1, len(prix)))     # generateur
    rend = list(rend)
    n = len(rend)
    moyenne = sum(rend) / n
    variance = sum((r - moyenne) ** 2 for r in rend) / (n - 1)
    return prix[-1], prix[-1] / prix[0] - 1, math.sqrt(variance) * math.sqrt(252)


def lire_positions(chemin):
    """Generateur : une position a la fois, le fichier n'est jamais charge en entier."""
    with open(chemin, newline="", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            yield ligne["fonds_code"], ligne["isin"], int(ligne["quantite"])


def valoriser(positions, classe_de):
    """Generateur : transforme chaque position en (fonds, classe, valeur, perf, vol)."""
    for code, isin, quantite in positions:
        dernier, perf, vol = statistiques_isin(isin)
        yield code, classe_de[isin], quantite * dernier, perf, vol


def analyser(chemin_positions, chemin_referentiel, chemin_historique):
    _PRIX.clear()
    _PRIX.update(charger_historique(chemin_historique))
    statistiques_isin.cache_clear()

    with open(chemin_referentiel, newline="", encoding="utf-8") as f:
        classe_de = {r["isin"]: r["classe"] for r in csv.DictReader(f)}

    valeur_fonds, perf_fonds = defaultdict(float), defaultdict(float)
    vol_fonds, valeur_classe = defaultdict(float), defaultdict(float)
    total = 0.0
    for code, classe, valeur, perf, vol in valoriser(lire_positions(chemin_positions), classe_de):
        total += valeur
        valeur_fonds[code] += valeur
        perf_fonds[code] += valeur * perf
        vol_fonds[code] += valeur * vol
        valeur_classe[classe] += valeur

    codes = sorted(valeur_fonds)
    return {
        "valeur_totale": total,
        "valeur_par_fonds": {c: valeur_fonds[c] for c in codes},
        "performance_par_fonds": {c: perf_fonds[c] / valeur_fonds[c] for c in codes},
        "volatilite_par_fonds": {c: vol_fonds[c] / valeur_fonds[c] for c in codes},
        "exposition_par_classe": {k: valeur_classe[k] / total for k in sorted(valeur_classe)},
    }


def main():
    return analyser(DATA / "positions_10000.csv", DATA / "referentiel.csv", DATA / "historique_prix.csv")


if __name__ == "__main__":
    print(f"Valeur totale : {main()['valeur_totale']:,.2f}")
```

`lire_positions` et `valoriser` sont des générateurs : les positions sont lues, valorisées et agrégées une par une. Pour mesurer l'effet sur la mémoire, créez `src/benchmark_memoire.py`.

```python
"""Memoire : liste complete ou generateur ? (mesure avec tracemalloc)"""
import sys
import tracemalloc
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

import v0_lent
import v2_generateurs

CHEMIN = RACINE / "data" / "positions_10000.csv"


def pic_memoire(fonction):
    tracemalloc.start()
    resultat = fonction()
    _, pic = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return resultat, pic / 1_000_000


def avec_liste():
    positions = v0_lent.charger_positions(CHEMIN)              # 10 000 dictionnaires en memoire
    return sum(int(p["quantite"]) for p in positions)


def avec_generateur():
    return sum(q for _, _, q in v2_generateurs.lire_positions(CHEMIN))   # une ligne a la fois


if __name__ == "__main__":
    total_liste, pic_liste = pic_memoire(avec_liste)
    total_gen, pic_gen = pic_memoire(avec_generateur)
    print(f"Somme des quantites (liste)       : {total_liste:,}  pic memoire {pic_liste:.2f} Mo")
    print(f"Somme des quantites (generateur)  : {total_gen:,}  pic memoire {pic_gen:.3f} Mo")
    print(f"Memes resultats : {total_liste == total_gen}")
```

```text
Somme des quantites (liste)       : 25,311,555  pic memoire 3.87 Mo
Somme des quantites (generateur)  : 25,311,555  pic memoire 0.040 Mo
Memes resultats : True
```

Le flux de positions utilise environ 100 fois moins de mémoire que la liste de dictionnaires. En revanche, la durée totale de `v2` est proche de celle de `v1` : le temps est dominé par le calcul des statistiques, déjà optimisé par le cache. Les générateurs servent ici à tenir la charge si les positions passent de 10 000 à plusieurs millions.

### Étape 7 – Version 3 : pandas et numpy

Créez `src/v3_pandas.py`.

```python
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
```

Plus aucune boucle Python sur les positions :
- `pct_change()` et `std()` calculent les rendements et les volatilités des 200 ISIN en une seule opération ;
- `join` associe les statistiques et la classe d'actifs à chaque position ;
- `groupby(...).sum()` fait les agrégations.

`std()` de pandas utilise par défaut l'écart-type d'échantillon (`ddof=1`), comme les versions précédentes : les résultats restent identiques.

### Étape 8 – Le livrable : tableau avant/après

Créez `src/comparer.py`. Il vérifie d'abord que chaque version produit les mêmes résultats que `v0`, puis mesure le temps (meilleur de 3 exécutions) et le pic de mémoire.

```python
"""Compare les 4 versions : exactitude des resultats, temps d'execution, memoire."""
import math
import sys
import timeit
import tracemalloc
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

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
```

```bash
python src/comparer.py
```

```text
--- Verification des resultats (identiques a la reference v0) ---
v1 - dict + lru_cache    OK
v2 - generateurs         OK
v3 - pandas / numpy      OK

--- Temps d'execution (meilleur de 3 mesures) et memoire ---
| Version | Temps (s) | Gain vs v0 | Pic memoire Python (Mo) |
|---|---:|---:|---:|
| v0 - script lent | 2.448 | x1.0 | 15.5 |
| v1 - dict + lru_cache | 0.076 | x32.3 | 13.5 |
| v2 - generateurs | 0.079 | x30.9 | 15.0 |
| v3 - pandas / numpy | 0.035 | x69.0 | 6.4 |
```

Le tableau est aussi écrit dans `livrables/tableau_avant_apres.md`.

---

## 7. Résultats attendus et analyse

| Étape | Résultat attendu |
|---|---|
| 1 | `Valeur totale : 4,796,454,027.55` |
| 2 | dictionnaire et numpy nettement plus rapides que liste et boucle |
| 3 | `prix_isin` et `rendements` concentrent la majorité du temps |
| 4 | trois lignes de la boucle principale concentrent plus de 90 % du temps |
| 5 | gain d'un ordre de grandeur (environ x30 dans la mesure de préparation) |
| 6 | mémoire du flux de positions divisée par 100 ; temps proche de v1 |
| 7 | gain d'environ x70 par rapport à v0, avec les mêmes résultats |
| 8 | tableau avant/après avec « OK » pour les trois versions |

Points d'analyse :
- l'essentiel du gain (v0 → v1) vient de la suppression des calculs répétés, pas d'une écriture « plus rapide » : le profil l'avait montré ;
- v3 est la plus rapide, mais v1 reste lisible sans dépendance externe : le choix dépend du contexte ;
- le pic mémoire de v2 ne baisse pas dans le tableau, car l'historique de prix (200 colonnes) est chargé en entier dans les deux versions.

---

## 8. Exercices

Les fichiers de départ sont dans `exercices/` et se lancent depuis la racine : `python exercices/ex1_timeit.py`. Les corrections sont dans `corrections/`. Les sorties ci-dessous sont celles des corrections ; les comparaisons de temps sont exprimées sous forme de vrai/faux pour rester stables d'une machine à l'autre.

### Exercice 1 – `timeit`

Fichier : `exercices/ex1_timeit.py`. Écrivez la fonction de mesure, puis comparez une boucle et `np.dot` sur 100 000 valeurs.

```text
Resultats egaux : True
numpy au moins 10 fois plus rapide : True
```

### Exercice 2 – `cProfile`

Fichier : `exercices/ex2_cprofile.py`. Écrivez `fonction_dominante`, qui profile une fonction et retourne la fonction interne la plus coûteuse avec sa part de temps.

```text
gros_calcul
part dominante > 50 % : True
```

### Exercice 3 – `lru_cache` et générateurs

Fichier : `exercices/ex3_cache_generateur.py`. Décorez une fonction avec un cache de taille 2 et observez `cache_info()` ; puis écrivez un générateur et vérifiez qu'il calcule à la demande.

```text
Appels reels : 4
CacheInfo(hits=2, misses=4, maxsize=2, currsize=2)
generator 0
('AAA', 10.0) ('BBB', 40.0)
2
[('CCC', 90.0), ('DDD', 160.0)]
4
```

Avec `maxsize=2`, le cache oublie l'entrée la moins récemment utilisée : l'appel final à `GBP` redevient un « miss », d'où 4 appels réels pour 6 demandes.

### Exercice 4 – Vectoriser avec numpy

Fichier : `exercices/ex4_numpy.py`. Réécrivez le calcul des 200 volatilités sans boucle Python et vérifiez le résultat et le gain.

```text
(200,) (200,)
Resultats identiques : True
Gain d'au moins x20 : True
```

---

## 9. Points de contrôle

- [ ] Les trois versions optimisées produisent les mêmes résultats que `v0` (vérifié par `comparer.py`).
- [ ] Chaque optimisation a été motivée par une mesure (`cProfile` ou profil ligne à ligne).
- [ ] Le cache de `lru_cache` est vidé au début de chaque analyse.
- [ ] Les temps sont des minimums de plusieurs exécutions (`timeit.repeat`).
- [ ] Le tableau `livrables/tableau_avant_apres.md` est produit avec vos propres mesures.
- [ ] Vous savez expliquer pourquoi `trouver_reference` n'était pas le bon premier point à optimiser.
