# Atelier 8 – Concurrence : asyncio et multiprocessing

Une application d'analyse doit récupérer des cours auprès d'un service de marché (beaucoup d'attente réseau) et lancer des simulations de risque (beaucoup de calcul). Ces deux charges ne s'accélèrent pas avec le même outil. Dans cet atelier vous comparez le séquentiel, les threads, `asyncio` et les processus, vous apprenez à choisir, et vous produisez un tableau avant/après. Le service de marché est simulé (aucune connexion réelle) et les données sont fictives.

## 1. Objectifs

À l'issue de cet atelier, vous saurez :

- distinguer une charge limitée par l'attente (I/O-bound) d'une charge limitée par le calcul (CPU-bound) ;
- expliquer le rôle du GIL et pourquoi les threads n'accélèrent pas le calcul ;
- écrire des coroutines avec `async` / `await` et les lancer en parallèle avec `asyncio.gather` ;
- borner la concurrence (`Semaphore`), couper une requête trop lente (`wait_for`) et réessayer en cas de panne ;
- gérer les erreurs d'un lot avec `gather(return_exceptions=True)` ;
- répartir un calcul sur plusieurs cœurs avec `ProcessPoolExecutor` ;
- combiner `asyncio` et processus avec `run_in_executor` ;
- protéger un état partagé entre threads avec un `Lock` ;
- présenter un tableau comparatif de temps d'exécution.

## 2. Prérequis

- Ateliers 1 à 7 terminés ou compris (surtout les générateurs, les context managers et le profilage).
- Python 3.11 ou plus récent (`python --version`) ; la bibliothèque standard suffit, aucune installation n'est nécessaire.
- Fonctions, exceptions, classes, `with`.

## 3. Organisation du dossier

```text
atelier8_concurrence/
├── ENONCE.md                 <- ce document
├── docs/diagramme_classes.png
├── data/
│   ├── isins.csv             40 ISIN dont il faut récupérer le cours
│   └── fonds_simulation.csv  8 fonds : rendement moyen, volatilité, nombre de scénarios, graine
├── src/                      <- VOS fichiers : vous écrivez le code ici
├── livrables/                tableau_concurrence.md produit par comparer.py
├── exercices/                exercices à compléter (ex1 à ex4)
├── corrections/              corrections des exercices
└── solution/                 code complet de référence
```

Vous créez dans `src/` les fichiers `marche.py`, `io_sequentiel.py`, `io_threads.py`, `io_asyncio.py`, `cpu.py`, `mixte.py`, `partage.py`, `main.py` et `comparer.py`.

## 4. Schéma de l'atelier

![Choisir l'outil de concurrence selon la charge](docs/diagramme_classes.png)

Le schéma donne la règle de décision (attente, calcul, ou les deux) et une chronologie comparant exécution séquentielle, concurrente et parallèle.

---

## 5. Notions théoriques

### 5.1 Concurrence et parallélisme

- **Concurrence** : plusieurs tâches progressent à tour de rôle ; pendant qu'une attend, une autre avance. Un seul cœur suffit.
- **Parallélisme** : plusieurs tâches s'exécutent réellement en même temps sur plusieurs cœurs.

Une requête réseau passe presque tout son temps à attendre : la concurrence suffit. Une simulation Monte Carlo occupe un cœur en permanence : seul le parallélisme accélère.

### 5.2 Le GIL

Dans CPython, le GIL (Global Interpreter Lock) n'autorise qu'un seul thread à exécuter du code Python à la fois. Conséquences :
- pendant une attente (réseau, disque, `time.sleep`), le thread relâche le GIL : les threads sont efficaces pour les I/O ;
- pendant un calcul Python pur, un seul thread avance : les threads n'apportent aucun gain pour le calcul ;
- un processus a son propre interpréteur et son propre GIL : plusieurs processus s'exécutent vraiment en parallèle.

### 5.3 Threads : `ThreadPoolExecutor`

```python
from concurrent.futures import ThreadPoolExecutor
import time

def attendre(n):
    time.sleep(0.1)
    return n * 2

with ThreadPoolExecutor(max_workers=5) as pool:
    print(list(pool.map(attendre, range(5))))     # [0, 2, 4, 6, 8] en ~0,1 s au lieu de 0,5 s
```

Les threads conviennent quand on utilise une bibliothèque bloquante existante. Ils partagent la mémoire, ce qui expose aux conditions de course (étape 8).

### 5.4 `asyncio` : coroutines et boucle d'événements

Une coroutine se déclare avec `async def`. `await` suspend la coroutine jusqu'au résultat et rend la main à la boucle d'événements, qui fait avancer les autres tâches. Tout tient dans un seul thread : pas de verrou nécessaire en général, et des milliers d'attentes simultanées sont possibles.

```python
import asyncio

async def cours(isin):
    await asyncio.sleep(0.1)                 # attente non bloquante
    return isin, 100.0

async def main():
    resultats = await asyncio.gather(cours("AAA"), cours("BBB"), cours("CCC"))
    print(resultats)          # 3 appels en ~0,1 s

asyncio.run(main())
```

Règle d'or : ne jamais bloquer la boucle. Un `time.sleep()` ou un calcul long dans une coroutine fige toutes les autres tâches.

| Outil | Rôle |
|---|---|
| `asyncio.run(coro)` | point d'entrée : démarre la boucle |
| `asyncio.gather(*coros)` | lance en parallèle, retourne les résultats dans l'ordre |
| `gather(..., return_exceptions=True)` | une erreur n'annule pas les autres, elle est retournée comme résultat |
| `asyncio.Semaphore(n)` | au plus n coroutines dans une section |
| `asyncio.wait_for(coro, timeout)` | lève `TimeoutError` si c'est trop long |
| `loop.run_in_executor(pool, f, arg)` | exécute une fonction bloquante ou lourde hors de la boucle |

### 5.5 Processus : `ProcessPoolExecutor`

```python
from concurrent.futures import ProcessPoolExecutor

def carre(n):
    return n * n

if __name__ == "__main__":
    with ProcessPoolExecutor() as pool:
        print(list(pool.map(carre, range(5))))
```

Trois contraintes :
- la fonction exécutée doit être définie au niveau du module (« picklable »), car elle est envoyée à un autre processus ;
- la garde `if __name__ == "__main__":` est obligatoire : sous Windows et macOS (mode `spawn`), chaque processus ré-importe le module ;
- les arguments et résultats sont copiés (sérialisés) : pour de petits calculs, le transfert coûte plus que le gain.

### 5.6 Aléa et reproductibilité

Chaque tâche de simulation reçoit sa propre graine (`random.Random(graine)`) : le résultat est identique quel que soit le processus qui l'exécute, et identique au séquentiel. C'est ce qui permet de vérifier la parallélisation.

### 5.7 Condition de course et `Lock`

Quand deux threads font « lire, calculer, écrire » sur la même variable, l'un peut écraser le travail de l'autre. Un `threading.Lock` garantit qu'un seul thread à la fois exécute la section critique. Alternative préférable quand c'est possible : ne pas partager d'état (chaque tâche renvoie un résultat, que l'appelant agrège).

### 5.8 Choisir

| Charge | Outil | Exemple de l'atelier |
|---|---|---|
| Beaucoup d'attentes, code écrit pour `async` | `asyncio` | récupération de 40 cours |
| Attentes avec une bibliothèque bloquante | threads | idem, avec `time.sleep` |
| Calcul Python intensif | processus | simulations Monte Carlo |
| Les deux | `asyncio` + `run_in_executor` | cours + simulations |

---

## 6. Réalisation pas à pas

Placez-vous dans `atelier8_concurrence/` et créez les fichiers dans `src/`. Les durées affichées ont été mesurées sur une machine de préparation à 2 cœurs ; les vôtres seront différentes, mais les rapports entre approches doivent rester comparables (les gains des processus dépendent de votre nombre de cœurs).

### Étape 1 – Le service de marché simulé

Créez `src/marche.py`.

```python
"""Service de cours de marche SIMULE : chaque appel prend du temps (latence reseau)."""
import asyncio
import time

LATENCE = 0.1                         # secondes par appel
ISINS_INSTABLES = {"FR0000000029"}    # echoue une fois, puis repond (panne transitoire)
_deja_echoue = set()


def reinitialiser():
    _deja_echoue.clear()


def prix_de(isin):
    """Prix deterministe derive de l'ISIN."""
    if isin.startswith("XX"):
        raise ValueError(f"ISIN inconnu : {isin}")
    return round(50 + (sum(ord(c) for c in isin) % 200) + 0.25, 2)


def _verifier_panne(isin):
    if isin in ISINS_INSTABLES and isin not in _deja_echoue:
        _deja_echoue.add(isin)
        raise ConnectionError(f"Service de cours indisponible pour {isin}")


def cours_sync(isin):
    """Version bloquante : time.sleep immobilise tout le thread."""
    time.sleep(LATENCE)
    _verifier_panne(isin)
    return prix_de(isin)


async def cours_async(isin):
    """Version asynchrone : await asyncio.sleep rend la main aux autres taches."""
    await asyncio.sleep(LATENCE)
    _verifier_panne(isin)
    return prix_de(isin)
```

Chaque appel dure 100 ms. Il existe en version bloquante (`time.sleep`) et asynchrone (`await asyncio.sleep`). L'ISIN `FR0000000029` échoue à son premier appel : il servira à tester le réessai.

### Étape 2 – Référence séquentielle

Créez `src/io_sequentiel.py`.

```python
"""Recuperation des cours : version sequentielle (reference)."""
import marche


def cours_fiable(isin, tentatives=3):
    for essai in range(1, tentatives + 1):
        try:
            return marche.cours_sync(isin)
        except ConnectionError:
            if essai == tentatives:
                raise


def recuperer_cours(isins):
    marche.reinitialiser()
    return {isin: cours_fiable(isin) for isin in isins}
```

40 cours × 100 ms : environ 4 secondes, sans possibilité de gagner du temps tant que chaque appel attend le précédent.

### Étape 3 – Threads

Créez `src/io_threads.py`.

```python
"""Recuperation des cours avec des threads : efficace pour les attentes reseau (le GIL est relache)."""
from concurrent.futures import ThreadPoolExecutor

import marche
from io_sequentiel import cours_fiable


def recuperer_cours(isins, max_workers=10):
    marche.reinitialiser()
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return dict(zip(isins, pool.map(cours_fiable, isins)))
```

`pool.map` conserve l'ordre des résultats. Pendant les `time.sleep`, le GIL est relâché : 10 threads attendent en même temps.

### Étape 4 – `asyncio`

Créez `src/io_asyncio.py`.

```python
"""Recuperation des cours avec asyncio : une seule thread, des milliers d'attentes simultanees."""
import asyncio

import marche


async def cours_fiable(isin, semaphore, tentatives=3, delai_max=2.0):
    async with semaphore:                                   # au plus N requetes en meme temps
        for essai in range(1, tentatives + 1):
            try:
                return await asyncio.wait_for(marche.cours_async(isin), timeout=delai_max)
            except ConnectionError:
                if essai == tentatives:
                    raise
                await asyncio.sleep(0.05 * essai)           # attente avant de reessayer (backoff)


async def recuperer_cours_async(isins, limite=10):
    semaphore = asyncio.Semaphore(limite)
    resultats = await asyncio.gather(*(cours_fiable(i, semaphore) for i in isins))
    return dict(zip(isins, resultats))


async def recuperer_tolerant(isins, limite=10):
    """Avec return_exceptions=True, une erreur n'annule pas les autres requetes."""
    semaphore = asyncio.Semaphore(limite)
    brut = await asyncio.gather(*(cours_fiable(i, semaphore) for i in isins), return_exceptions=True)
    cours, erreurs = {}, {}
    for isin, resultat in zip(isins, brut):
        if isinstance(resultat, Exception):
            erreurs[isin] = f"{type(resultat).__name__}: {resultat}"
        else:
            cours[isin] = resultat
    return cours, erreurs


def recuperer_cours(isins, limite=10):
    marche.reinitialiser()
    return asyncio.run(recuperer_cours_async(isins, limite))
```

Points à retenir :
- `Semaphore(limite)` évite de lancer 10 000 requêtes d'un coup contre le service ;
- `wait_for` coupe une requête qui dépasse 2 secondes ;
- en cas de `ConnectionError`, la coroutine attend un peu (backoff croissant) puis réessaie, au plus 3 fois ;
- `asyncio.run` n'est appelé qu'une fois, à la frontière entre le code synchrone et le code asynchrone.

### Étape 5 – Calcul intensif : threads contre processus

Créez `src/cpu.py`.

```python
"""Calcul intensif : simulation Monte Carlo de la VaR 99 % d'un fonds."""
import csv
import random
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def charger_taches(chemin=DATA / "fonds_simulation.csv"):
    with open(chemin, newline="", encoding="utf-8") as f:
        return [(r["fonds_code"], float(r["rendement_moyen"]), float(r["volatilite"]),
                 int(r["nb_scenarios"]), int(r["graine"])) for r in csv.DictReader(f)]


def simuler_var(tache):
    """Fonction de premier niveau (picklable) : indispensable pour le multiprocessing.
    Le generateur aleatoire est cree avec une graine PROPRE a la tache : resultat reproductible,
    quel que soit le processus qui l'execute."""
    code, mu, sigma, n, graine = tache
    rng = random.Random(graine)
    pertes = sorted(-rng.gauss(mu, sigma) for _ in range(n))
    rang = int(0.99 * n)
    var99 = pertes[rang]
    es99 = sum(pertes[rang:]) / (n - rang)
    return code, round(var99, 6), round(es99, 6)


def sequentiel(taches):
    return [simuler_var(t) for t in taches]


def avec_threads(taches, nb=4):
    with ThreadPoolExecutor(max_workers=nb) as pool:
        return list(pool.map(simuler_var, taches))


def avec_processus(taches, nb=None):
    with ProcessPoolExecutor(max_workers=nb) as pool:
        return list(pool.map(simuler_var, taches))
```

`simuler_var` tire 300 000 rendements aléatoires, trie les pertes et en déduit la VaR à 99 % et l'expected shortfall. Les trois versions (`sequentiel`, `avec_threads`, `avec_processus`) appellent la même fonction.

### Étape 6 – Mélanger `asyncio` et processus

Créez `src/mixte.py`.

```python
"""Melanger asyncio (attentes reseau) et processus (calcul) dans un meme programme."""
import asyncio
from concurrent.futures import ProcessPoolExecutor

import marche
from cpu import simuler_var
from io_asyncio import recuperer_cours_async


async def traiter(isins, taches, nb_processus=None):
    marche.reinitialiser()
    boucle = asyncio.get_running_loop()
    with ProcessPoolExecutor(max_workers=nb_processus) as pool:
        calculs = [boucle.run_in_executor(pool, simuler_var, t) for t in taches]   # hors de la boucle
        cours, *simulations = await asyncio.gather(recuperer_cours_async(isins), *calculs)
    return cours, simulations


def executer(isins, taches, nb_processus=None):
    return asyncio.run(traiter(isins, taches, nb_processus))
```

Les simulations partent dans des processus via `run_in_executor` ; pendant ce temps la boucle `asyncio` continue de gérer les requêtes réseau. Les deux phases se chevauchent.

### Étape 7 – État partagé entre threads

Créez `src/partage.py`.

```python
"""Etat partage entre threads : condition de course et verrou."""
import threading
import time


class Compteur:
    def __init__(self):
        self.valeur = 0
        self._verrou = threading.Lock()

    def incrementer_sans_verrou(self):
        courant = self.valeur            # 1. lecture
        time.sleep(0)                    # 2. un autre thread peut passer ici
        self.valeur = courant + 1        # 3. ecriture : ecrase le travail de l'autre thread

    def incrementer_avec_verrou(self):
        with self._verrou:               # une seule thread a la fois dans ce bloc
            courant = self.valeur
            time.sleep(0)
            self.valeur = courant + 1


def lancer(methode, nb_threads=4, par_thread=200):
    def travail():
        for _ in range(par_thread):
            methode()
    threads = [threading.Thread(target=travail) for _ in range(nb_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
```

`time.sleep(0)` force un changement de thread entre la lecture et l'écriture, ce qui rend la condition de course visible de façon fiable.

### Étape 8 – Programme principal

Créez `src/main.py`.

```python
"""Programme principal de l'atelier 8 : concurrence."""
import asyncio
import csv
import os
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

import cpu
import io_asyncio
import io_sequentiel
import io_threads
import mixte
from partage import Compteur, lancer

with open(RACINE / "data" / "isins.csv", newline="", encoding="utf-8") as f:
    ISINS = [ligne["isin"] for ligne in csv.DictReader(f)]
NB_PROCESSUS = os.cpu_count()


def chrono(titre, fonction, *args):
    debut = time.perf_counter()
    resultat = fonction(*args)
    print(f"{titre:<34} {time.perf_counter() - debut:6.2f} s")
    return resultat


if __name__ == "__main__":            # INDISPENSABLE avec multiprocessing (modes spawn)
    print(f"--- 1. Entrees/sorties : {len(ISINS)} cours a recuperer (100 ms de latence chacun) ---")
    seq = chrono("sequentiel", io_sequentiel.recuperer_cours, ISINS)
    thr = chrono("threads (10 workers)", io_threads.recuperer_cours, ISINS)
    asy = chrono("asyncio (10 requetes simultanees)", io_asyncio.recuperer_cours, ISINS)
    print("Resultats identiques :", seq == thr == asy)
    print("Exemple :", ISINS[0], "->", asy[ISINS[0]])

    print("\n--- 2. Gestion des erreurs avec gather(return_exceptions=True) ---")
    melange = ISINS[:3] + ["XX0000000001"] + ISINS[3:5]
    import marche
    marche.reinitialiser()
    cours, erreurs = asyncio.run(io_asyncio.recuperer_tolerant(melange))
    print("Cours obtenus :", len(cours), "| erreurs :", erreurs)

    print("\n--- 3. Calcul intensif : 8 simulations Monte Carlo de 300 000 scenarios ---")
    taches = cpu.charger_taches()
    r_seq = chrono("sequentiel", cpu.sequentiel, taches)
    r_thr = chrono("threads (GIL : pas de gain)", cpu.avec_threads, taches, NB_PROCESSUS)
    r_proc = chrono(f"processus ({NB_PROCESSUS} workers)", cpu.avec_processus, taches, NB_PROCESSUS)
    print("Resultats identiques :", r_seq == r_thr == r_proc)
    print("Premier fonds :", r_seq[0])

    print("\n--- 4. Mixte : asyncio pour le reseau + processus pour le calcul ---")
    debut = time.perf_counter()
    cours, simulations = mixte.executer(ISINS, taches, NB_PROCESSUS)
    duree_mixte = time.perf_counter() - debut
    print(f"{len(cours)} cours et {len(simulations)} simulations en {duree_mixte:.2f} s")
    print("Simulations identiques a la version sequentielle :", simulations == r_seq)

    print("\n--- 5. Etat partage entre threads ---")
    attendu = 4 * 200
    c1, c2 = Compteur(), Compteur()
    lancer(c1.incrementer_sans_verrou)
    lancer(c2.incrementer_avec_verrou)
    print(f"Attendu : {attendu}")
    print(f"Sans verrou : resultat exact ? {c1.valeur == attendu} (valeur < attendu : {c1.valeur < attendu})")
    print(f"Avec verrou : {c2.valeur}")
```

Lancez :

```bash
cd src
python main.py
```

---

## 7. Résultats attendus et explications

Les durées varient d'une machine à l'autre.

### 7.1 Entrées/sorties

```text
--- 1. Entrees/sorties : 40 cours a recuperer (100 ms de latence chacun) ---
sequentiel                           4.11 s
threads (10 workers)                 0.50 s
asyncio (10 requetes simultanees)    0.50 s
Resultats identiques : True
Exemple : FR0000000011 -> 84.25
```

Les trois approches retournent exactement les mêmes cours. Le séquentiel suit la somme des latences (40 × 0,1 s). Les threads et `asyncio` traitent les requêtes par vagues de 10 : 4 vagues de 0,1 s, plus la panne transitoire d'un ISIN qui ajoute une courte attente.

### 7.2 Gestion des erreurs

```text
--- 2. Gestion des erreurs avec gather(return_exceptions=True) ---
Cours obtenus : 5 | erreurs : {'XX0000000001': 'ValueError: ISIN inconnu : XX0000000001'}
```

Un ISIN inconnu lève `ValueError`. Avec `return_exceptions=True`, les 5 autres requêtes ne sont pas annulées et l'erreur est restituée dans le dictionnaire `erreurs`.

### 7.3 Calcul intensif

```text
--- 3. Calcul intensif : 8 simulations Monte Carlo de 300 000 scenarios ---
sequentiel                           1.34 s
threads (GIL : pas de gain)          1.46 s
processus (2 workers)                0.76 s
Resultats identiques : True
Premier fonds : ('FND-001', 0.027516, 0.031621)
```

Les threads ne font pas mieux que le séquentiel : le calcul Python pur garde le GIL. Les processus s'exécutent réellement en parallèle ; avec 2 cœurs, le gain plafonne autour de ×2. Les trois versions donnent des résultats identiques grâce aux graines propres à chaque tâche.

### 7.4 Mixte

```text
--- 4. Mixte : asyncio pour le reseau + processus pour le calcul ---
40 cours et 8 simulations en 0.75 s
Simulations identiques a la version sequentielle : True
```

La durée totale (environ 0,7 s) est proche de la plus longue des deux phases, et non de leur somme : les cours arrivent pendant que les simulations s'exécutent.

### 7.5 État partagé

```text
--- 5. Etat partage entre threads ---
Attendu : 800
Sans verrou : resultat exact ? False (valeur < attendu : True)
Avec verrou : 800
```

Sans verrou, des incrémentations se perdent (le résultat est inférieur à 800). Avec un `Lock`, le total est exact.

### 7.6 Le livrable : tableau avant/après

Créez `src/comparer.py`.

```python
"""Tableau avant/apres : temps et gain de chaque approche de concurrence."""
import csv
import os
import sys
import timeit
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "src"))

import cpu
import io_asyncio
import io_sequentiel
import io_threads
import mixte

NB = os.cpu_count()


def meilleur(fonction, repetitions=2):
    return min(timeit.repeat(fonction, number=1, repeat=repetitions))


if __name__ == "__main__":
    with open(RACINE / "data" / "isins.csv", newline="", encoding="utf-8") as f:
        isins = [ligne["isin"] for ligne in csv.DictReader(f)]
    taches = cpu.charger_taches()

    scenarios = [
        ("I/O", "sequentiel", lambda: io_sequentiel.recuperer_cours(isins)),
        ("I/O", "threads", lambda: io_threads.recuperer_cours(isins)),
        ("I/O", "asyncio", lambda: io_asyncio.recuperer_cours(isins)),
        ("CPU", "sequentiel", lambda: cpu.sequentiel(taches)),
        ("CPU", "threads", lambda: cpu.avec_threads(taches, NB)),
        ("CPU", "processus", lambda: cpu.avec_processus(taches, NB)),
    ]
    mesures = [(type_, nom, meilleur(fn)) for type_, nom, fn in scenarios]
    reference = {"I/O": mesures[0][2], "CPU": mesures[3][2]}

    lignes = ["| Type de charge | Approche | Temps (s) | Gain vs sequentiel |", "|---|---|---:|---:|"]
    for type_, nom, temps in mesures:
        lignes.append(f"| {type_} | {nom} | {temps:.2f} | x{reference[type_] / temps:.1f} |")
    tableau = "\n".join(lignes)
    print(f"Coeurs disponibles : {NB}")
    print(tableau)
    (RACINE / "livrables").mkdir(exist_ok=True)
    (RACINE / "livrables" / "tableau_concurrence.md").write_text(tableau + "\n", encoding="utf-8")
```

```bash
cd src
python comparer.py
```

```text
Coeurs disponibles : 2
| Type de charge | Approche | Temps (s) | Gain vs sequentiel |
|---|---|---:|---:|
| I/O | sequentiel | 4.11 | x1.0 |
| I/O | threads | 0.50 | x8.2 |
| I/O | asyncio | 0.50 | x8.1 |
| CPU | sequentiel | 1.41 | x1.0 |
| CPU | threads | 1.46 | x1.0 |
| CPU | processus | 0.72 | x2.0 |
```

Le tableau est aussi écrit dans `livrables/tableau_concurrence.md`.

Analyse :
- pour l'attente, threads et `asyncio` donnent un gain équivalent (environ ×8 avec 10 requêtes simultanées) ; `asyncio` devient plus avantageux quand le nombre de connexions se compte en milliers ;
- pour le calcul, seuls les processus accélèrent, et le gain est borné par le nombre de cœurs ;
- sur du calcul, les threads coûtent un peu plus que le séquentiel (gestion des threads sans gain).

---

## 8. Exercices

Les fichiers de départ sont dans `exercices/` et se lancent depuis la racine : `python exercices/ex1_asyncio_base.py`. Les corrections sont dans `corrections/`. Les sorties ci-dessous sont celles des corrections ; les comparaisons de durées sont exprimées en vrai/faux pour rester stables d'une machine à l'autre.

### Exercice 1 – Bases d'`asyncio`

Fichier : `exercices/ex1_asyncio_base.py`. Écrivez le `await` de la coroutine et lancez trois tâches avec `gather`. Observez l'ordre des messages : les tâches démarrent ensemble et se terminent par ordre de durée.

```text
debut A
debut B
debut C
fin B
fin C
fin A
[('A', 0.3), ('B', 0.1), ('C', 0.2)]
duree inferieure a la somme des delais (0.6 s) : True
```

### Exercice 2 – `Semaphore` et `wait_for`

Fichier : `exercices/ex2_semaphore_timeout.py`. Limitez à 3 le nombre de requêtes simultanées et coupez celles qui dépassent 0,3 s : la requête trop lente retourne `None`.

```text
['cours ISIN0', 'cours ISIN1', 'cours ISIN2', 'cours ISIN3', 'cours ISIN4', 'cours ISIN5', None]
requetes simultanees au maximum : 3
```

### Exercice 3 – Processus

Fichier : `exercices/ex3_processus.py`. Découpez un calcul en morceaux, répartissez-les sur des processus et vérifiez le résultat avec la formule exacte.

```text
4 [(0, 4), (4, 8), (8, 10)]
Resultat exact : True
```

### Exercice 4 – Verrou

Fichier : `exercices/ex4_verrou.py`. Protégez l'incrémentation avec un `Lock` et constatez la différence.

```text
Attendu : 800
Sans verrou exact : False
Avec verrou : 800
```

---

## 9. Points de contrôle

- [ ] Vous savez dire pour chaque tâche si elle attend ou si elle calcule, et en déduire l'outil.
- [ ] Aucune coroutine ne contient de `time.sleep()` ni de calcul long.
- [ ] La concurrence réseau est bornée (`Semaphore`) et chaque requête a un délai maximal.
- [ ] Les fonctions envoyées à un processus sont de premier niveau et le script contient `if __name__ == "__main__":`.
- [ ] Les versions parallèles produisent exactement les mêmes résultats que la version séquentielle.
- [ ] Les accès à une variable partagée entre threads sont protégés par un verrou, ou supprimés.
- [ ] Le tableau `livrables/tableau_concurrence.md` est produit avec vos propres mesures.
