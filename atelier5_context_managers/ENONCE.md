# Atelier 5 – Context managers : ressources sécurisées

Cet atelier prolonge les ateliers 1 à 4. Vous sécurisez l'accès aux ressources d'une application de gestion : fichiers de positions (CSV et JSON), base de données SQLite simulée et transactions d'ordres avec commit ou rollback. Vous écrivez des context managers de deux façons : avec une classe (`__enter__` / `__exit__`) et avec `contextlib.contextmanager`. Les données sont fictives.

## 1. Objectifs

À l'issue de cet atelier, vous saurez :

- expliquer le protocole `with` : `__enter__`, corps du bloc, `__exit__` ;
- écrire un context manager avec `@contextlib.contextmanager` et avec une classe ;
- lire des fichiers CSV et JSON dont la fermeture est garantie ;
- écrire un fichier de façon sécurisée (fichier temporaire puis remplacement atomique) ;
- encapsuler une connexion SQLite dans un objet utilisable avec `with` ;
- regrouper plusieurs ordres dans une transaction atomique : commit si tout réussit, rollback au premier échec ;
- utiliser `suppress` et `ExitStack` de `contextlib` ;
- imbriquer des transactions avec des `SAVEPOINT`.

## 2. Prérequis

- Ateliers 1 à 4 terminés ou compris. Le code des ateliers 1 et 2 est fourni dans `base/`.
- Python 3.10 ou plus récent (le module `sqlite3` est inclus).
- Lecture et écriture de fichiers avec `open`, modules `csv` et `json`.
- Exceptions, `try/except/finally`, générateurs (`yield`).
- Notions de SQL : `INSERT`, `UPDATE`, `SELECT`.

## 3. Organisation du dossier

```text
atelier5_context_managers/
├── ENONCE.md                 <- ce document
├── docs/diagramme_classes.png
├── base/                     code des ateliers 1 et 2 (à ne pas modifier)
├── data/
│   ├── catalogue.csv, emetteurs.csv, fonds.csv   (ateliers 1 et 2)
│   ├── positions.csv         17 positions de 4 fonds
│   ├── positions_depositaire.json   9 positions au format JSON (fonds diversifié et monétaire)
│   └── par_fonds/            un fichier CSV par fonds (4 fichiers)
├── src/                      <- VOS fichiers : vous écrivez le code ici
├── exercices/                exercices à compléter (ex1 à ex4)
├── corrections/              corrections des exercices
└── solution/                 code complet de référence
```

Vous créez dans `src/` les fichiers `fichiers.py`, `base_donnees.py`, `transactions.py` et `main.py`.

## 4. Schéma de l'architecture à réaliser

![Architecture de l'atelier](docs/diagramme_classes.png)

Le schéma de gauche détaille le protocole du `with` ; celui de droite montre les classes et fonctions à écrire. Version textuelle :

```mermaid
classDiagram
    class DbConnection {
        -_conn
        +lecture_seule
        +__enter__()
        +__exit__()
        +executer()
        +requete()
        +valeur()
        +commit()
        +rollback()
    }
    class TransactionOrdre {
        +db
        +fonds_code
        +nb_ordres
        +statut
        +__enter__()
        +__exit__()
        +ajouter_ordre()
    }
    class EcritureSecurisee {
        +chemin
        +temporaire
        +__enter__()
        +__exit__()
    }
    TransactionOrdre ..> DbConnection : utilise
    class fichiers {
        <<module>>
        journal_bloc()
        lecture_positions()
        ecrire_positions_csv()
        ecrire_positions_json()
    }
    class transactions {
        <<module>>
        transaction()
    }
    fichiers ..> EcritureSecurisee
```

Lecture du schéma :
- les classes `DbConnection`, `TransactionOrdre` et `EcritureSecurisee` implémentent le protocole à la main ;
- `journal_bloc`, `lecture_positions` et `transaction` sont des fonctions décorées par `@contextmanager` ;
- `TransactionOrdre` s'appuie sur `DbConnection` : le rollback annule aussi bien les ordres que les positions.

---

## 5. Notions théoriques

### 5.1 Pourquoi un context manager

Une ressource (fichier, connexion, verrou, transaction) doit être libérée même si une erreur se produit. Sans `with`, il faut un `try/finally` à chaque utilisation :

```python
f = open("positions.csv")
try:
    contenu = f.read()
finally:
    f.close()          # à ne jamais oublier
```

Avec `with`, la libération est automatique :

```python
with open("positions.csv") as f:
    contenu = f.read()
# f est fermé ici, même en cas d'erreur
```

### 5.2 Le protocole `with`

`with X as v:` appelle `X.__enter__()`, dont le résultat est affecté à `v`. À la sortie du bloc, Python appelle `X.__exit__(exc_type, exc, traceback)`. Si le bloc s'est bien passé, les trois arguments valent `None`. Si une exception a été levée, ils la décrivent.

La valeur retournée par `__exit__` décide du sort de l'exception : `False` (ou `None`) la relaie, `True` l'absorbe. Dans l'atelier, on retourne toujours `False` : on libère la ressource mais on ne cache jamais une erreur.

```python
class Chrono:
    def __enter__(self):
        print("debut")
        return self
    def __exit__(self, exc_type, exc, tb):
        print("fin", "(erreur)" if exc_type else "(ok)")
        return False

with Chrono():
    print("travail")
# debut
# travail
# fin (ok)
```

### 5.3 `@contextlib.contextmanager`

Ce décorateur transforme un générateur en context manager. Le code avant `yield` joue le rôle de `__enter__`, la valeur du `yield` est le `as`, et le code après `yield` joue le rôle de `__exit__`.

```python
from contextlib import contextmanager

@contextmanager
def balise(nom):
    print(f"<{nom}>")
    try:
        yield
    finally:
        print(f"</{nom}>")

with balise("p"):
    print("texte")
# <p>
# texte
# </p>
```

Si le bloc `with` lève une exception, elle est relancée au niveau du `yield`. Il faut donc un `try/finally` autour du `yield` pour que le nettoyage s'exécute toujours, et un `except` pour la traiter.

### 5.4 Classe ou générateur ?

| Critère | Classe (`__enter__`/`__exit__`) | `@contextmanager` |
|---|---|---|
| Longueur | plus verbeuse | plus courte |
| État conservé (compteurs, statut) | naturel | plus délicat |
| Réutilisable plusieurs fois | oui | non (un générateur ne s'épuise qu'une fois par appel de la fonction) |
| Usage typique | `DbConnection`, `TransactionOrdre`, `EcritureSecurisee` | `journal_bloc`, `lecture_positions`, `transaction` |

### 5.5 Écriture atomique

Écrire directement dans le fichier cible est risqué : une panne en cours d'écriture laisse un fichier tronqué. On écrit donc dans un fichier temporaire, puis `os.replace` le substitue au fichier cible en une seule opération. En cas d'erreur, on supprime le brouillon et l'original reste intact.

### 5.6 Transaction : commit ou rollback

Une transaction regroupe plusieurs opérations qui doivent réussir toutes ensemble ou échouer toutes ensemble (atomicité). `commit()` rend les modifications définitives ; `rollback()` les annule toutes. Un lot d'ordres où le deuxième échoue ne doit pas laisser le premier appliqué.

### 5.7 `suppress` et `ExitStack`

- `contextlib.suppress(Erreur)` ignore l'erreur indiquée dans le bloc ;
- `contextlib.ExitStack` empile un nombre variable de context managers et les ferme tous à la sortie, dans l'ordre inverse (exercice 3).

### 5.8 Piège : la lecture paresseuse

`lecture_positions` fournit un générateur qui lit le fichier au fur et à mesure. Il faut donc consommer les lignes à l'intérieur du bloc `with`. Après la sortie, le fichier est fermé et la lecture lève `ValueError: I/O operation on closed file`.

### 5.9 `SAVEPOINT`

Un `SAVEPOINT` est un point de retour à l'intérieur d'une transaction. `ROLLBACK TO nom` annule seulement ce qui suit ce point, sans annuler toute la transaction (exercice 4).

---

## 6. Réalisation pas à pas

Placez-vous dans `atelier5_context_managers/` et créez les fichiers dans `src/`.

### Étape 1 – Lecture et écriture de fichiers

Créez `src/fichiers.py`.

```python
"""Lecture et ecriture securisees de fichiers de positions (CSV / JSON)."""
import csv
import json
import os
from contextlib import contextmanager
from pathlib import Path

CHAMPS = ("fonds_code", "isin", "quantite")


def _normaliser(ligne):
    return {"fonds_code": ligne["fonds_code"], "isin": ligne["isin"], "quantite": int(ligne["quantite"])}


# ---------------------------------------------------------------------------
# 1. Context manager ecrit avec @contextmanager (style "generateur")
# ---------------------------------------------------------------------------
@contextmanager
def journal_bloc(nom):
    """Affiche le debut et la fin d'un bloc, meme en cas d'erreur."""
    print(f"DEBUT {nom}")
    try:
        yield                                    # ici s'execute le corps du "with"
    finally:
        print(f"FIN   {nom}")                    # toujours execute


@contextmanager
def lecture_positions(chemin):
    """Ouvre un fichier CSV ou JSON et fournit les positions une a une.
    Le fichier est ferme a la sortie du bloc, quoi qu'il arrive."""
    chemin = Path(chemin)
    suffixe = chemin.suffix.lower()
    if suffixe not in (".csv", ".json"):
        raise ValueError(f"Format non supporte : {suffixe}")
    with open(chemin, newline="", encoding="utf-8") as f:     # context manager imbrique
        if suffixe == ".csv":
            yield (_normaliser(r) for r in csv.DictReader(f))  # lecture paresseuse
        else:
            yield iter([_normaliser(r) for r in json.load(f)["positions"]])


# ---------------------------------------------------------------------------
# 2. Context manager ecrit avec une classe (__enter__ / __exit__)
# ---------------------------------------------------------------------------
class EcritureSecurisee:
    """Ecrit dans un fichier temporaire, puis le renomme SEULEMENT si tout s'est bien passe.
    En cas d'erreur, le fichier d'origine reste intact."""

    def __init__(self, chemin):
        self.chemin = Path(chemin)
        self.temporaire = self.chemin.with_name(self.chemin.name + ".tmp")
        self._fichier = None

    def __enter__(self):
        self._fichier = open(self.temporaire, "w", newline="", encoding="utf-8")
        return self._fichier                     # la valeur apres "as"

    def __exit__(self, exc_type, exc, traceback):
        self._fichier.close()
        if exc_type is None:
            os.replace(self.temporaire, self.chemin)       # remplacement atomique
        else:
            self.temporaire.unlink(missing_ok=True)        # on jette le brouillon
        return False                             # False : l'exception est relayee


def ecrire_positions_csv(lignes, chemin):
    with EcritureSecurisee(chemin) as f:
        ecrivain = csv.DictWriter(f, fieldnames=CHAMPS)
        ecrivain.writeheader()
        for ligne in lignes:
            ecrivain.writerow(ligne)


def ecrire_positions_json(lignes, chemin, date_export):
    with EcritureSecurisee(chemin) as f:
        json.dump({"date": date_export, "positions": list(lignes)}, f, indent=2)


def exporter_positions(fonds):
    """Generateur : une ligne par position de chaque fonds (objets des ateliers 1 et 2)."""
    for code, f in fonds.items():
        for p in f.portefeuille:
            yield {"fonds_code": code, "isin": p.actif.isin, "quantite": p.quantite}
```

À retenir :
- `journal_bloc` montre l'ordre d'exécution : `finally` s'exécute même si le bloc échoue ;
- `lecture_positions` imbrique un `with open(...)` dans un `@contextmanager` : le fichier est fermé quand on sort du bloc ;
- `EcritureSecurisee.__exit__` choisit entre `os.replace` et la suppression du `.tmp` selon la présence d'une erreur.

### Étape 2 – La connexion SQLite

Créez `src/base_donnees.py`.

```python
"""Connexion SQLite simulee, utilisable avec "with"."""
import sqlite3


class DbConnection:
    SCHEMA = """
    CREATE TABLE IF NOT EXISTS positions (
        fonds_code TEXT NOT NULL,
        isin TEXT NOT NULL,
        quantite INTEGER NOT NULL CHECK (quantite >= 0),
        PRIMARY KEY (fonds_code, isin)
    );
    CREATE TABLE IF NOT EXISTS ordres (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fonds_code TEXT NOT NULL,
        isin TEXT NOT NULL,
        sens TEXT NOT NULL,
        quantite INTEGER NOT NULL,
        statut TEXT NOT NULL
    );
    """

    def __init__(self, chemin=":memory:"):
        self.chemin = chemin
        self._conn = None
        self.lecture_seule = False

    def __enter__(self):
        self._conn = sqlite3.connect(self.chemin)
        self._conn.executescript(self.SCHEMA)
        return self

    def __exit__(self, exc_type, exc, traceback):
        if self._conn is not None:
            if exc_type is not None:
                self._conn.rollback()            # rien de non valide ne survit a une erreur
            self._conn.close()
            self._conn = None
        return False

    @property
    def ouverte(self):
        return self._conn is not None

    def executer(self, sql, params=()):
        if self._conn is None:
            raise RuntimeError("Connexion fermee")
        if self.lecture_seule and sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE")):
            raise PermissionError("Base en lecture seule")
        return self._conn.execute(sql, params)

    def requete(self, sql, params=()):
        return self.executer(sql, params).fetchall()

    def valeur(self, sql, params=()):
        return self.executer(sql, params).fetchone()[0]

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()
```

`__enter__` ouvre la connexion et crée le schéma ; `__exit__` annule toute transaction non validée si une erreur s'est produite, puis ferme toujours la connexion.

### Étape 3 – Les transactions

Créez `src/transactions.py`.

```python
"""Transactions : commit si tout va bien, rollback au moindre probleme."""
from contextlib import contextmanager


@contextmanager
def transaction(db):
    """Version generique ecrite avec @contextmanager."""
    try:
        yield db
    except Exception:
        db.rollback()
        raise                                    # on annule, puis on relaie l'erreur
    else:
        db.commit()                              # execute seulement si aucune erreur


class TransactionOrdre:
    """Version "classe" : regroupe plusieurs ordres en une seule operation atomique."""

    def __init__(self, db, fonds_code):
        self.db = db
        self.fonds_code = fonds_code
        self.nb_ordres = 0
        self.statut = "NON DEMARREE"

    def __enter__(self):
        self.statut = "EN COURS"
        return self

    def __exit__(self, exc_type, exc, traceback):
        if exc_type is None:
            self.db.commit()
            self.statut = "VALIDEE"
        else:
            self.db.rollback()
            self.statut = "ANNULEE"
        return False                             # l'exception continue de remonter

    def quantite_detenue(self, isin):
        return self.db.valeur(
            "SELECT COALESCE(SUM(quantite), 0) FROM positions WHERE fonds_code = ? AND isin = ?",
            (self.fonds_code, isin))

    def ajouter_ordre(self, isin, sens, quantite):
        if quantite <= 0:
            raise ValueError("La quantite doit etre strictement positive")
        detenu = self.quantite_detenue(isin)
        if sens == "VENTE" and quantite > detenu:
            raise ValueError(f"Position insuffisante sur {isin} ({quantite} > {detenu})")
        self.db.executer(
            "INSERT INTO ordres (fonds_code, isin, sens, quantite, statut) VALUES (?, ?, ?, ?, 'EXECUTE')",
            (self.fonds_code, isin, sens, quantite))
        delta = quantite if sens == "ACHAT" else -quantite
        if detenu == 0:
            self.db.executer("INSERT INTO positions VALUES (?, ?, ?)", (self.fonds_code, isin, delta))
        else:
            self.db.executer(
                "UPDATE positions SET quantite = quantite + ? WHERE fonds_code = ? AND isin = ?",
                (delta, self.fonds_code, isin))
        self.nb_ordres += 1
```

`transaction(db)` est la version générique : le `else` du `try` ne s'exécute que si aucune exception n'a eu lieu, c'est là qu'on fait le `commit`. `TransactionOrdre` ajoute à la logique commit/rollback la vérification métier (position suffisante avant une vente) et un `statut` consultable après le bloc.

### Étape 4 – Programme principal

Créez `src/main.py`.

```python
"""Programme principal de l'atelier 5 : context managers."""
import sys
import tempfile
from contextlib import suppress
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))

from base_donnees import DbConnection
from catalogue import Catalogue
from chargement import charger_fonds
from fichiers import (journal_bloc, lecture_positions, ecrire_positions_csv,
                      ecrire_positions_json, exporter_positions)
from transactions import TransactionOrdre, transaction

DATA = RACINE / "data"
ALPHA, BETA = "FR0000000011", "FR0000000029"

print("--- 1. Lecture CSV et JSON avec @contextmanager ---")
with lecture_positions(DATA / "positions.csv") as lignes:
    csv_lignes = list(lignes)
print(f"CSV  : {len(csv_lignes)} positions, premiere : {csv_lignes[0]}")
with lecture_positions(DATA / "positions_depositaire.json") as lignes:
    json_lignes = list(lignes)
print(f"JSON : {len(json_lignes)} positions, derniere : {json_lignes[-1]}")

print("\n--- 2. Ordre d'execution d'un context manager ---")
with journal_bloc("traitement"):
    print("  corps du bloc")
try:
    with journal_bloc("traitement en erreur"):
        print("  corps du bloc")
        raise RuntimeError("panne")
except RuntimeError as e:
    print("Erreur relayee :", e)

print("\n--- 3. Ecriture securisee ---")
with tempfile.TemporaryDirectory() as tmp:         # lui aussi est un context manager
    cible = Path(tmp) / "positions_export.csv"
    cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
    fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)
    ecrire_positions_csv(exporter_positions(fonds), cible)
    avant = cible.read_text(encoding="utf-8")
    print(f"Export reussi : {len(avant.splitlines()) - 1} positions ecrites")

    def export_defaillant():
        yield {"fonds_code": "X", "isin": "XX0000000000", "quantite": 1}
        raise RuntimeError("Coupure pendant l'ecriture")

    try:
        ecrire_positions_csv(export_defaillant(), cible)
    except RuntimeError as e:
        print("Echec :", e)
    print("Fichier d'origine intact :", cible.read_text(encoding="utf-8") == avant)
    print("Fichier temporaire restant :", cible.with_name(cible.name + ".tmp").exists())

    cible_json = Path(tmp) / "positions_export.json"
    ecrire_positions_json(exporter_positions(fonds), cible_json, "2026-12-11")
    with lecture_positions(cible_json) as lignes:
        print("Relecture JSON :", sum(1 for _ in lignes), "positions")

print("\n--- 4. DbConnection (SQLite en memoire) ---")
with DbConnection() as db:
    for ligne in csv_lignes:
        db.executer("INSERT INTO positions VALUES (?, ?, ?)",
                    (ligne["fonds_code"], ligne["isin"], ligne["quantite"]))
    db.commit()
    print("Lignes chargees :", db.valeur("SELECT COUNT(*) FROM positions"))
    print("Fonds en base   :", [r[0] for r in db.requete(
        "SELECT DISTINCT fonds_code FROM positions ORDER BY 1")])
    print("Connexion ouverte dans le bloc :", db.ouverte)

    print("\n--- 5. TransactionOrdre : commit ---")
    avant_a = TransactionOrdre(db, "FR-ACT-001").quantite_detenue(ALPHA)
    with TransactionOrdre(db, "FR-ACT-001") as tx:
        tx.ajouter_ordre(ALPHA, "ACHAT", 100)
        tx.ajouter_ordre(BETA, "VENTE", 500)
    print("Statut :", tx.statut, "| ordres :", tx.nb_ordres)
    print(f"Alpha : {avant_a} -> {tx.quantite_detenue(ALPHA)}  Beta : 4000 -> {tx.quantite_detenue(BETA)}")
    print("Ordres en base :", db.valeur("SELECT COUNT(*) FROM ordres"))

    print("\n--- 6. TransactionOrdre : rollback ---")
    try:
        with TransactionOrdre(db, "FR-ACT-001") as tx:
            tx.ajouter_ordre(ALPHA, "ACHAT", 999)
            print("  Alpha dans la transaction :", tx.quantite_detenue(ALPHA))
            tx.ajouter_ordre(BETA, "VENTE", 999999)
    except ValueError as e:
        print("Erreur :", e)
    print("Statut :", tx.statut, "| ordres comptes :", tx.nb_ordres)
    print("Alpha apres rollback :", tx.quantite_detenue(ALPHA))
    print("Ordres en base :", db.valeur("SELECT COUNT(*) FROM ordres"))

    print("\n--- 7. transaction() generique et lecture seule ---")
    with transaction(db):
        db.executer("UPDATE positions SET quantite = quantite + 1 WHERE fonds_code = ? AND isin = ?",
                    ("FR-ACT-001", ALPHA))
    print("Apres commit :", TransactionOrdre(db, "FR-ACT-001").quantite_detenue(ALPHA))
    db.lecture_seule = True
    with suppress(PermissionError):                # ignore l'erreur attendue
        db.executer("DELETE FROM positions")
        print("jamais affiche")
    db.lecture_seule = False
    print("Positions toujours en base :", db.valeur("SELECT COUNT(*) FROM positions"))

print("Connexion ouverte apres le bloc :", db.ouverte)

print("\n--- 8. Controles ---")
essais = [
    lambda: db.executer("SELECT 1"),
    lambda: lecture_positions(DATA / "absent.csv").__enter__(),
    lambda: lecture_positions(DATA / "fonds.txt").__enter__(),
]
for essai in essais:
    try:
        essai()
    except FileNotFoundError as e:
        print("FileNotFoundError ->", Path(e.filename).name, "introuvable")
    except (RuntimeError, ValueError) as e:
        print(type(e).__name__, "->", e)
with lecture_positions(DATA / "positions.csv") as lignes:
    pass
try:
    next(lignes)
except ValueError as e:
    print("Lecture apres la sortie du bloc ->", e)
```

Lancez :

```bash
cd src
python main.py
```

---

## 7. Résultats attendus et explications

### 7.1 Lecture CSV et JSON

```text
--- 1. Lecture CSV et JSON avec @contextmanager ---
CSV  : 17 positions, premiere : {'fonds_code': 'FR-ACT-001', 'isin': 'FR0000000011', 'quantite': 2000}
JSON : 9 positions, derniere : {'fonds_code': 'FR-MON-001', 'isin': 'ES0000000044', 'quantite': 10000}
```

Le même `with lecture_positions(...)` lit les deux formats : la fonction choisit le lecteur d'après l'extension.

### 7.2 Ordre d'exécution

```text
--- 2. Ordre d'execution d'un context manager ---
DEBUT traitement
  corps du bloc
FIN   traitement
DEBUT traitement en erreur
  corps du bloc
FIN   traitement en erreur
Erreur relayee : panne
```

`FIN` s'affiche même quand le bloc lève une erreur, et l'erreur est relayée ensuite.

### 7.3 Écriture sécurisée

```text
--- 3. Ecriture securisee ---
Export reussi : 17 positions ecrites
Echec : Coupure pendant l'ecriture
Fichier d'origine intact : True
Fichier temporaire restant : False
Relecture JSON : 17 positions
```

L'export en panne n'a pas détruit le fichier d'origine et n'a laissé aucun `.tmp`. Le `TemporaryDirectory` est lui aussi un context manager : le dossier est supprimé à la sortie.

### 7.4 DbConnection

```text
--- 4. DbConnection (SQLite en memoire) ---
Lignes chargees : 17
Fonds en base   : ['FR-ACT-001', 'FR-DIV-001', 'FR-MON-001', 'FR-OBL-001']
Connexion ouverte dans le bloc : True
```

### 7.5 Transaction validée

```text
--- 5. TransactionOrdre : commit ---
Statut : VALIDEE | ordres : 2
Alpha : 2000 -> 2100  Beta : 4000 -> 3500
Ordres en base : 2
```

Les deux ordres sont validés ensemble : Alpha passe de 2 000 à 2 100 et Beta de 4 000 à 3 500.

### 7.6 Transaction annulée

```text
--- 6. TransactionOrdre : rollback ---
  Alpha dans la transaction : 3099
Erreur : Position insuffisante sur FR0000000029 (999999 > 3500)
Statut : ANNULEE | ordres comptes : 1
Alpha apres rollback : 2100
Ordres en base : 2
```

Dans la transaction, Alpha atteint 3 099 ; le second ordre échoue, `__exit__` appelle `rollback()` et tout retombe à 2 100. Le compteur d'ordres de la transaction vaut 1, mais la base n'a toujours que 2 ordres.

### 7.7 `transaction()` et lecture seule

```text
--- 7. transaction() generique et lecture seule ---
Apres commit : 2101
Positions toujours en base : 17
Connexion ouverte apres le bloc : False
```

`suppress(PermissionError)` ignore le refus de `DELETE` : aucune position n'a été supprimée. La dernière ligne montre que la connexion est fermée après le bloc `with DbConnection()`.

### 7.8 Contrôles

```text
--- 8. Controles ---
RuntimeError -> Connexion fermee
FileNotFoundError -> absent.csv introuvable
ValueError -> Format non supporte : .txt
Lecture apres la sortie du bloc -> I/O operation on closed file.
```

- appel après fermeture de la connexion : `RuntimeError` ;
- fichier absent : `FileNotFoundError` ;
- format non supporté : `ValueError` ;
- lecture après la sortie du bloc : `ValueError`, car le fichier est fermé.

---

## 8. Exercices

Les fichiers de départ sont dans `exercices/` ; ils importent votre code depuis `src/` et `base/`. Les corrections sont dans `corrections/`. Lancez-les depuis la racine : `python exercices/ex1_capture_erreurs.py`.

### Exercice 1 – `capture_erreurs` avec `@contextmanager`

Fichier : `exercices/ex1_capture_erreurs.py`. Écrivez un context manager qui absorbe les erreurs du bloc et les range dans une liste, pour traiter un lot de valeurs sans s'arrêter.

```text
quantite = 100
Bloc termine
Bloc termine
quantite = 250
Bloc termine
Bloc termine
2
ValueError: invalid literal for int() with base 10: 'abc'
TypeError: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'
```

### Exercice 2 – `lecture_seule`

Fichier : `exercices/ex2_lecture_seule.py`. Passez temporairement la base en lecture seule, puis restaurez l'état d'origine, même en cas d'incident.

```text
Pendant : True
17
Base en lecture seule
Apres : False
Apres incident : False
15
```

### Exercice 3 – `ExitStack`

Fichier : `exercices/ex3_fusion_exitstack.py`. Ouvrez tous les fichiers de `par_fonds/` en même temps avec `ExitStack`, fusionnez les quantités par ISIN, puis vérifiez la fermeture.

```text
['FR-ACT-001.csv', 'FR-DIV-001.csv', 'FR-MON-001.csv', 'FR-OBL-001.csv']
11 ISIN distincts
3000 20000
45601
```

### Exercice 4 – `SAVEPOINT` par ordre

Fichier : `exercices/ex4_savepoint.py`. Dans une même transaction, un ordre refusé ne doit annuler que lui-même ; les ordres valides sont validés ensemble.

```text
Acceptes : ['FR0000000011', 'DE0000000036']
Refuses  : ['FR0000000029', 'ES0000000044']
Ordres en base : 2
Alpha : 2050
Gamma : 2400
```

---

## 9. Points de contrôle

- [ ] Chaque ressource (fichier, connexion) est utilisée avec `with`.
- [ ] `__exit__` retourne `False` : aucune erreur n'est masquée.
- [ ] Après un échec d'écriture, le fichier d'origine est intact et aucun `.tmp` ne subsiste.
- [ ] Un lot d'ordres dont un échoue laisse la base inchangée (rollback).
- [ ] Les lignes d'un fichier sont lues à l'intérieur du bloc `with`.
- [ ] Votre schéma d'architecture correspond au code écrit.
- [ ] Les sorties de `main.py` et des exercices correspondent à celles de ce document.
