# Atelier 4 – Décorateurs : logging, audit et contrôle d'accès

Cet atelier prolonge les ateliers 1 à 3. Vous traitez des ordres sur des fonds (création, validation par le risk manager, exécution sur le marché) et vous ajoutez, sans toucher à la logique métier, les comportements transverses : journalisation, mesure, réessai, contrôle d'accès et piste d'audit. Les données sont fictives.

## 1. Objectifs

À l'issue de cet atelier, vous saurez :

- écrire un décorateur simple avec `functools.wraps` ;
- écrire un décorateur à paramètres (fabrique de décorateurs) ;
- conserver un état dans un décorateur (statistiques d'appels) ;
- contrôler l'accès selon les droits de l'utilisateur ;
- enregistrer une piste d'audit qui trace aussi les refus ;
- empiler plusieurs décorateurs et raisonner sur leur ordre ;
- écrire un décorateur de classe (registre de rôles) et un décorateur sous forme de classe ;
- retrouver les arguments d'une fonction par leur nom avec `inspect.signature`.

## 2. Prérequis

- Ateliers 1 à 3 terminés ou compris. Le code des ateliers 1 et 2 est fourni dans `base/`.
- Python 3.10 ou plus récent.
- Fonctions, `*args` / `**kwargs`, exceptions, `try/except/finally`.
- Classes, propriétés, `Enum`.

## 3. Organisation du dossier

```text
atelier4_decorateurs/
├── ENONCE.md                 <- ce document
├── docs/diagramme_classes.png
├── base/                     code des ateliers 1 et 2 (à ne pas modifier)
├── data/
│   ├── catalogue.csv, emetteurs.csv, fonds.csv, positions.csv   (ateliers 1 et 2)
│   └── utilisateurs.csv      4 utilisateurs : gérant, risk manager, analyste, auditeur
├── src/                      <- VOS fichiers : vous écrivez le code ici
├── exercices/                exercices à compléter (ex1 à ex4)
├── corrections/              corrections des exercices
└── solution/                 code complet de référence
```

Vous créez dans `src/` les fichiers `audit.py`, `decorateurs.py`, `utilisateurs.py`, `ordres.py` et `main.py`.

## 4. Schéma de l'architecture à réaliser

![Architecture de l'atelier](docs/diagramme_classes.png)

Ce schéma montre la pile de décorateurs de `executer_ordre()` et les classes de l'application. Version textuelle :

```mermaid
classDiagram
    class ServiceOrdres {
        +creer_ordre()
        +valider_ordre()
        +executer_ordre()
    }
    class Ordre {
        +id
        +sens
        +quantite
        +statut
    }
    class PisteAudit {
        +enregistrer()
        +filtrer()
    }
    class EntreeAudit {
        <<frozen>>
        +numero
        +login
        +action
        +statut
    }
    class Utilisateur {
        +DROITS
        +peut()
        +exiger()
    }
    Utilisateur <|-- Gerant
    Utilisateur <|-- RiskManager
    Utilisateur <|-- Analyste
    Utilisateur <|-- Auditeur
    ServiceOrdres ..> Ordre : manipule
    ServiceOrdres ..> PisteAudit : via @audite
    ServiceOrdres ..> Utilisateur : via @exige_droit
    PisteAudit o-- EntreeAudit
```

Lecture de la pile (de l'extérieur vers l'intérieur) pour `executer_ordre` :

1. `@audite` : enregistre la tentative dans la piste d'audit, succès ou échec ;
2. `@log_operation` : écrit dans le journal applicatif ;
3. `@exige_droit` : refuse l'appel si le droit manque ;
4. `@retry` : relance en cas d'erreur de connexion ;
5. `@mesurer` : compte les appels et les erreurs ;
6. la fonction métier elle-même.

---

## 5. Notions théoriques

### 5.1 Une fonction est un objet

En Python, une fonction se stocke dans une variable, se passe en argument et se retourne. C'est la base des décorateurs.

```python
def dire_bonjour(nom):
    return f"Bonjour {nom}"

f = dire_bonjour          # on référence la fonction, sans l'appeler
print(f("Alice"))         # Bonjour Alice
```

### 5.2 Fermeture (closure)

Une fonction définie dans une autre fonction se souvient des variables de la fonction englobante.

```python
def multiplicateur(k):
    def multiplier(x):
        return x * k       # k est "capturé"
    return multiplier

fois3 = multiplicateur(3)
print(fois3(10))           # 30
```

### 5.3 Le décorateur : une fonction qui enveloppe une fonction

Un décorateur reçoit une fonction et retourne une nouvelle fonction qui ajoute un comportement avant et/ou après l'appel. La syntaxe `@decorateur` est un raccourci.

```python
def bavard(func):
    def wrapper(*args, **kwargs):
        print("avant")
        resultat = func(*args, **kwargs)
        print("apres")
        return resultat
    return wrapper

@bavard                    # équivaut à : addition = bavard(addition)
def addition(a, b):
    return a + b

print(addition(1, 2))
# avant
# apres
# 3
```

### 5.4 `functools.wraps`

Sans `@functools.wraps(func)`, la fonction décorée perd son nom et sa documentation (`addition.__name__` vaudrait `"wrapper"`). Mettez toujours `wraps` sur le `wrapper`.

### 5.5 Décorateur avec paramètres

Pour écrire `@retry(max_tentatives=3)`, on ajoute un niveau : une fabrique qui retourne le décorateur.

```python
def repeter(n):                      # niveau 1 : reçoit les paramètres
    def decorateur(func):            # niveau 2 : reçoit la fonction
        def wrapper(*args, **kwargs):    # niveau 3 : remplace la fonction
            for _ in range(n):
                resultat = func(*args, **kwargs)
            return resultat
        return wrapper
    return decorateur

@repeter(2)
def salut():
    print("salut")

salut()
# salut
# salut
```

### 5.6 Empiler des décorateurs

```python
@A
@B
def f(): ...
# équivaut à : f = A(B(f))
```

Le décorateur le plus haut est le plus externe : il s'exécute en premier à l'aller et en dernier au retour. C'est essentiel pour l'audit : `@audite` doit être au-dessus de `@exige_droit`, sinon un accès refusé ne serait jamais enregistré.

### 5.7 Retrouver un argument par son nom

`inspect.signature(func).bind(*args, **kwargs).arguments` associe chaque valeur à son nom, que l'appelant ait utilisé la position ou le mot-clé. Cela permet de retrouver `utilisateur` ou `montant` sans supposer sa position.

### 5.8 Décorateur de classe et décorateur sous forme de classe

- Un décorateur de classe reçoit une classe et la retourne (éventuellement modifiée). `@role("Gerant")` enregistre la classe dans un registre.
- Une classe avec `__call__` peut servir de décorateur et porter un état propre (exercice 3).

### 5.9 `try / except / finally` dans un décorateur

Un décorateur de journalisation attrape l'exception, l'enregistre, puis la relance avec `raise` pour que l'appelant puisse la traiter. `finally` sert aux actions à faire dans tous les cas, comme arrêter un chronomètre.

---

## 6. Réalisation pas à pas

Placez-vous dans `atelier4_decorateurs/` et créez les fichiers dans `src/`.

### Étape 1 – La piste d'audit

Créez `src/audit.py`.

```python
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
```

`EntreeAudit` est immuable (`frozen=True`) : une entrée de journal ne doit pas pouvoir être modifiée après coup.

### Étape 2 – La bibliothèque de décorateurs

Créez `src/decorateurs.py`.

```python
"""Bibliotheque de decorateurs : journalisation, mesure, reessai, droits, audit, roles."""
import functools
import inspect
import logging
import sys
import time
from collections import defaultdict
from dataclasses import dataclass

from audit import PISTE

logger = logging.getLogger("atelier4")


def configurer_logs():
    """Journal sur la sortie standard, sans horodatage pour des sorties reproductibles."""
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("%(levelname)-7s %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def _arguments(func, args, kwargs):
    """Associe chaque valeur recue a son nom de parametre (self, utilisateur, ...)."""
    lie = inspect.signature(func).bind(*args, **kwargs)
    lie.apply_defaults()
    return lie.arguments


def _utilisateur(func, args, kwargs):
    return _arguments(func, args, kwargs).get("utilisateur")


# ---------------------------------------------------------------------------
# 1. Decorateur simple : journalisation
# ---------------------------------------------------------------------------
def log_operation(func):
    @functools.wraps(func)                       # conserve __name__ et __doc__
    def wrapper(*args, **kwargs):
        user = _utilisateur(func, args, kwargs)
        qui = user.login if user else "-"
        logger.info("APPEL  %s par %s", func.__name__, qui)
        try:
            resultat = func(*args, **kwargs)
        except Exception as e:
            logger.error("ECHEC  %s : %s: %s", func.__name__, type(e).__name__, e)
            raise                                # on journalise, puis on relaie l'erreur
        logger.info("OK     %s -> %s", func.__name__, resultat)
        return resultat
    return wrapper


# ---------------------------------------------------------------------------
# 2. Decorateur avec etat : statistiques d'appels et de duree
# ---------------------------------------------------------------------------
@dataclass
class Statistiques:
    appels: int = 0
    erreurs: int = 0
    duree_totale: float = 0.0


STATS = defaultdict(Statistiques)


def mesurer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        debut = time.perf_counter()
        STATS[func.__name__].appels += 1
        try:
            return func(*args, **kwargs)
        except Exception:
            STATS[func.__name__].erreurs += 1
            raise
        finally:                                 # s'execute toujours
            STATS[func.__name__].duree_totale += time.perf_counter() - debut
    return wrapper


# ---------------------------------------------------------------------------
# 3. Decorateurs AVEC parametres (fabriques de decorateurs)
# ---------------------------------------------------------------------------
def retry(max_tentatives=3, exceptions=(Exception,), delai=0.0):
    """Relance la fonction si l'une des 'exceptions' est levee."""
    def decorateur(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for tentative in range(1, max_tentatives + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if tentative == max_tentatives:
                        logger.error("RETRY  %s : abandon apres %d tentatives", func.__name__, tentative)
                        raise
                    logger.warning("RETRY  %s : tentative %d/%d echouee (%s)",
                                   func.__name__, tentative, max_tentatives, e)
                    time.sleep(delai)
        return wrapper
    return decorateur


def exige_droit(droit):
    """Controle d'acces : l'utilisateur doit posseder le droit demande."""
    def decorateur(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            user = _utilisateur(func, args, kwargs)
            if user is None:
                raise PermissionError("Utilisateur non identifie")
            user.exiger(droit)                   # PermissionError si refus
            return func(*args, **kwargs)
        return wrapper
    return decorateur


def audite(action):
    """Enregistre dans la piste d'audit chaque tentative, reussie ou non."""
    def decorateur(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            arguments = _arguments(func, args, kwargs)
            user = arguments.get("utilisateur")
            login = user.login if user else "anonyme"
            detail = ", ".join(f"{k}={v}" for k, v in arguments.items()
                               if k not in ("self", "utilisateur"))
            try:
                resultat = func(*args, **kwargs)
            except Exception as e:
                PISTE.enregistrer(login, action, "ECHEC", f"{type(e).__name__}: {e}")
                raise
            PISTE.enregistrer(login, action, "SUCCES", detail)
            return resultat
        return wrapper
    return decorateur


# ---------------------------------------------------------------------------
# 4. Decorateur de classe : enregistrement des roles
# ---------------------------------------------------------------------------
REGISTRE_ROLES = {}


def role(nom):
    def decorateur(classe):
        REGISTRE_ROLES[nom] = classe             # on enregistre la classe, sans la modifier
        classe.NOM_ROLE = nom
        return classe
    return decorateur
```

À retenir :
- `log_operation` et `mesurer` sont des décorateurs simples ; `retry`, `exige_droit` et `audite` ont des paramètres ;
- `_arguments` utilise `inspect.signature` pour retrouver `utilisateur` quelle que soit la façon dont la méthode est appelée ;
- `log_operation` et `audite` relancent l'exception avec `raise` après l'avoir enregistrée.

### Étape 3 – Utilisateurs et rôles

Créez `src/utilisateurs.py`.

```python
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
```

Les classes sont décorées par `@role` : elles s'enregistrent elles-mêmes dans `REGISTRE_ROLES`, ce qui évite de maintenir un dictionnaire à la main.

### Étape 4 – Ordres et service de traitement

Créez `src/ordres.py`.

```python
"""Ordres et service de traitement : les decorateurs s'empilent sur chaque methode."""
from enum import Enum
from itertools import count

from decorateurs import audite, exige_droit, log_operation, mesurer, retry


class Sens(Enum):
    ACHAT = "ACHAT"
    VENTE = "VENTE"


class StatutOrdre(Enum):
    CREE = "CREE"
    VALIDE = "VALIDE"
    EXECUTE = "EXECUTE"
    REJETE = "REJETE"
    ANNULE = "ANNULE"


class Ordre:
    _compteur = count(1)                         # compteur partage par la classe

    def __init__(self, fonds_code, isin, sens, quantite):
        if quantite <= 0:
            raise ValueError("La quantite doit etre strictement positive")
        self.id = f"ORD-{next(Ordre._compteur):03d}"
        self.fonds_code = fonds_code
        self.isin = isin
        self.sens = sens
        self.quantite = quantite
        self.statut = StatutOrdre.CREE

    def __str__(self):
        return self.id

    def __repr__(self):
        return f"Ordre({self.id}, {self.fonds_code}, {self.sens.value} {self.quantite} {self.isin}, {self.statut.value})"


class ServiceOrdres:
    def __init__(self, fonds, catalogue):
        self.fonds = fonds
        self.catalogue = catalogue
        self.echecs_marche_simules = 0           # permet de simuler un marche indisponible

    # Ordre d'empilement : le decorateur le plus haut est le plus externe.
    @audite("CREER_ORDRE")
    @log_operation
    @exige_droit("passer_ordre")
    def creer_ordre(self, utilisateur, fonds_code, isin, sens, quantite):
        if fonds_code not in self.fonds:
            raise ValueError(f"Fonds inconnu : {fonds_code}")
        if isin not in self.catalogue:
            raise ValueError(f"ISIN inconnu : {isin}")
        return Ordre(fonds_code, isin, sens, quantite)

    @audite("VALIDER_ORDRE")
    @log_operation
    @exige_droit("valider_ordre")
    def valider_ordre(self, utilisateur, ordre):
        fonds = self.fonds[ordre.fonds_code]
        actif = self.catalogue[ordre.isin]
        montant = actif.valeur_position(ordre.quantite)
        if ordre.sens is Sens.ACHAT and montant > fonds.liquidites:
            ordre.statut = StatutOrdre.REJETE
            raise ValueError(f"Liquidites insuffisantes ({montant:,.0f} > {fonds.liquidites:,.0f})")
        if ordre.sens is Sens.VENTE:
            detenu = sum(p.quantite for p in fonds.portefeuille if p.actif.isin == ordre.isin)
            if ordre.quantite > detenu:
                ordre.statut = StatutOrdre.REJETE
                raise ValueError(f"Position insuffisante ({ordre.quantite} > {detenu})")
        ordre.statut = StatutOrdre.VALIDE

    @audite("EXECUTER_ORDRE")
    @log_operation
    @exige_droit("executer_ordre")
    @retry(max_tentatives=3, exceptions=(ConnectionError,))
    @mesurer
    def executer_ordre(self, utilisateur, ordre):
        if ordre.statut is not StatutOrdre.VALIDE:
            raise ValueError(f"{ordre.id} n'est pas valide (statut {ordre.statut.value})")
        self._envoyer_au_marche(ordre)
        fonds = self.fonds[ordre.fonds_code]
        actif = self.catalogue[ordre.isin]
        montant = actif.valeur_position(ordre.quantite)
        if ordre.sens is Sens.ACHAT:
            fonds.portefeuille.ajouter(actif, ordre.quantite)
            fonds.liquidites -= montant
        else:
            fonds.portefeuille.retirer(ordre.isin, ordre.quantite)
            fonds.liquidites += montant
        ordre.statut = StatutOrdre.EXECUTE
        return ordre

    def _envoyer_au_marche(self, ordre):
        if self.echecs_marche_simules > 0:
            self.echecs_marche_simules -= 1
            raise ConnectionError("Marche indisponible")
```

Observez la pile de `executer_ordre` :
- `@exige_droit` est avant `@retry` : un utilisateur sans droit n'est jamais relancé ;
- `@retry` ne relance que les `ConnectionError` ; une erreur métier (`ValueError`) remonte immédiatement ;
- `@audite` est tout en haut : refus et échecs sont aussi tracés.

### Étape 5 – Programme principal

Créez `src/main.py`.

```python
"""Programme principal de l'atelier 4 : decorateurs."""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))

from audit import PISTE
from catalogue import Catalogue
from chargement import charger_fonds
from decorateurs import STATS, REGISTRE_ROLES, configurer_logs, exige_droit, log_operation
from ordres import Sens, ServiceOrdres
from utilisateurs import charger_utilisateurs

DATA = RACINE / "data"
configurer_logs()
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)
users = charger_utilisateurs(DATA / "utilisateurs.csv")
service = ServiceOrdres(fonds, cat)
gerant, risk, analyste, auditeur = (users[k] for k in ("gdupont", "mrisk", "aanalyste", "caudit"))
ALPHA, BETA = "FR0000000011", "FR0000000029"

print("--- 1. Roles enregistres par @role ---")
print(sorted(REGISTRE_ROLES))
print(users)

print("\n--- 2. functools.wraps conserve l'identite ---")
print(ServiceOrdres.creer_ordre.__name__)
print(ServiceOrdres.executer_ordre.__name__)

print("\n--- 3. Flux nominal : creer, valider, executer ---")
f = fonds["FR-ACT-001"]
print(f"Liquidites avant : {f.liquidites:,.2f}")
o1 = service.creer_ordre(gerant, "FR-ACT-001", ALPHA, Sens.ACHAT, 200)
service.valider_ordre(risk, o1)
service.executer_ordre(gerant, o1)
print(repr(o1))
print(f"Liquidites apres : {f.liquidites:,.2f}")

print("\n--- 4. Controle d'acces ---")
try:
    service.creer_ordre(analyste, "FR-ACT-001", ALPHA, Sens.ACHAT, 10)
except PermissionError as e:
    print("Refus ->", e)

print("\n--- 5. Reessai automatique (marche indisponible deux fois) ---")
o2 = service.creer_ordre(gerant, "FR-ACT-001", BETA, Sens.ACHAT, 100)
service.valider_ordre(risk, o2)
service.echecs_marche_simules = 2
service.executer_ordre(gerant, o2)
print("Appels mesures par @mesurer :", STATS["executer_ordre"].appels,
      "dont erreurs :", STATS["executer_ordre"].erreurs)

print("\n--- 6. Rejets metier ---")
o3 = service.creer_ordre(gerant, "FR-ACT-001", ALPHA, Sens.ACHAT, 1000)
try:
    service.valider_ordre(risk, o3)
except ValueError as e:
    print("Rejet ->", e, "|", o3.statut.value)
o4 = service.creer_ordre(gerant, "FR-ACT-001", BETA, Sens.VENTE, 99999)
try:
    service.valider_ordre(risk, o4)
except ValueError as e:
    print("Rejet ->", e, "|", o4.statut.value)

print("\n--- 7. Piste d'audit ---")
for entree in PISTE:
    print(entree)
print(f"{len(PISTE)} entrees, dont {len(PISTE.filtrer(statut='ECHEC'))} echec(s)")

print("\n--- 8. Decorateurs sur une fonction simple ---")
@log_operation
@exige_droit("consulter_audit")
def consulter_audit(utilisateur):
    return f"{len(PISTE)} entrees"

for u in (auditeur, gerant):
    try:
        consulter_audit(u)
    except PermissionError:
        pass
```

Lancez :

```bash
cd src
python main.py
```

---

## 7. Résultats attendus et explications

### 7.1 Rôles enregistrés

```text
--- 1. Roles enregistres par @role ---
['Analyste', 'Auditeur', 'Gerant', 'RiskManager']
{'gdupont': Gerant('gdupont'), 'mrisk': RiskManager('mrisk'), 'aanalyste': Analyste('aanalyste'), 'caudit': Auditeur('caudit')}
```

Les quatre classes se sont enregistrées au chargement du module `utilisateurs.py`, sans code d'enregistrement explicite.

### 7.2 Identité conservée

```text
--- 2. functools.wraps conserve l'identite ---
creer_ordre
executer_ordre
```

Grâce à `functools.wraps`, la méthode décorée garde son nom.

### 7.3 Flux nominal

```text
--- 3. Flux nominal : creer, valider, executer ---
Liquidites avant : 50,000.00
INFO    APPEL  creer_ordre par gdupont
INFO    OK     creer_ordre -> ORD-001
INFO    APPEL  valider_ordre par mrisk
INFO    OK     valider_ordre -> None
INFO    APPEL  executer_ordre par gdupont
INFO    OK     executer_ordre -> ORD-001
Ordre(ORD-001, FR-ACT-001, ACHAT 200 FR0000000011, EXECUTE)
Liquidites apres : 25,900.00
```

Chaque appel produit deux lignes de journal : `APPEL` puis `OK`. L'achat de 200 actions à 120,50 EUR retire 24 100 des liquidités (50 000 → 25 900).

### 7.4 Contrôle d'accès

```text
--- 4. Controle d'acces ---
INFO    APPEL  creer_ordre par aanalyste
ERROR   ECHEC  creer_ordre : PermissionError: Alain Moreau (Analyste) n'a pas le droit : passer_ordre
Refus -> Alain Moreau (Analyste) n'a pas le droit : passer_ordre
```

L'analyste n'a pas le droit `passer_ordre`. Le refus est journalisé (`ERROR`) puis relancé à l'appelant.

### 7.5 Réessai automatique

```text
--- 5. Reessai automatique (marche indisponible deux fois) ---
INFO    APPEL  creer_ordre par gdupont
INFO    OK     creer_ordre -> ORD-002
INFO    APPEL  valider_ordre par mrisk
INFO    OK     valider_ordre -> None
INFO    APPEL  executer_ordre par gdupont
WARNING RETRY  executer_ordre : tentative 1/3 echouee (Marche indisponible)
WARNING RETRY  executer_ordre : tentative 2/3 echouee (Marche indisponible)
INFO    OK     executer_ordre -> ORD-002
Appels mesures par @mesurer : 4 dont erreurs : 2
```

Le marché simulé échoue deux fois : `@retry` relance, et la troisième tentative réussit. `@mesurer` compte 4 appels au total : 1 pour `ORD-001` et 3 pour `ORD-002`, dont 2 erreurs.

### 7.6 Rejets métier

```text
--- 6. Rejets metier ---
INFO    APPEL  creer_ordre par gdupont
INFO    OK     creer_ordre -> ORD-003
INFO    APPEL  valider_ordre par mrisk
ERROR   ECHEC  valider_ordre : ValueError: Liquidites insuffisantes (120,500 > 21,380)
Rejet -> Liquidites insuffisantes (120,500 > 21,380) | REJETE
INFO    APPEL  creer_ordre par gdupont
INFO    OK     creer_ordre -> ORD-004
INFO    APPEL  valider_ordre par mrisk
ERROR   ECHEC  valider_ordre : ValueError: Position insuffisante (99999 > 4100)
Rejet -> Position insuffisante (99999 > 4100) | REJETE
```

Ces erreurs ne sont pas des `ConnectionError` : elles ne déclenchent aucun réessai.

### 7.7 Piste d'audit

```text
#01 gdupont    CREER_ORDRE     SUCCES fonds_code=FR-ACT-001, isin=FR0000000011, sens=Sens.ACHAT, quantite=200
#02 mrisk      VALIDER_ORDRE   SUCCES ordre=ORD-001
#03 gdupont    EXECUTER_ORDRE  SUCCES ordre=ORD-001
#04 aanalyste  CREER_ORDRE     ECHEC  PermissionError: Alain Moreau (Analyste) n'a pas le droit : passer_ordre
#05 gdupont    CREER_ORDRE     SUCCES fonds_code=FR-ACT-001, isin=FR0000000029, sens=Sens.ACHAT, quantite=100
#06 mrisk      VALIDER_ORDRE   SUCCES ordre=ORD-002
#07 gdupont    EXECUTER_ORDRE  SUCCES ordre=ORD-002
#08 gdupont    CREER_ORDRE     SUCCES fonds_code=FR-ACT-001, isin=FR0000000011, sens=Sens.ACHAT, quantite=1000
#09 mrisk      VALIDER_ORDRE   ECHEC  ValueError: Liquidites insuffisantes (120,500 > 21,380)
#10 gdupont    CREER_ORDRE     SUCCES fonds_code=FR-ACT-001, isin=FR0000000029, sens=Sens.VENTE, quantite=99999
#11 mrisk      VALIDER_ORDRE   ECHEC  ValueError: Position insuffisante (99999 > 4100)
11 entrees, dont 3 echec(s)
```

L'entrée 4 existe parce que `@audite` est au-dessus de `@exige_droit` : le refus est tracé. La piste n'enregistre qu'une entrée par action, malgré les deux réessais de l'exécution.

### 7.8 Décorateurs sur une fonction simple

```text
--- 8. Decorateurs sur une fonction simple ---
INFO    APPEL  consulter_audit par caudit
INFO    OK     consulter_audit -> 11 entrees
INFO    APPEL  consulter_audit par gdupont
ERROR   ECHEC  consulter_audit : PermissionError: Gilles Dupont (Gerant) n'a pas le droit : consulter_audit
```

Les mêmes décorateurs fonctionnent sur une fonction ordinaire. Seul l'auditeur a le droit `consulter_audit`.

---

## 8. Exercices

Les fichiers de départ sont dans `exercices/` ; ils importent votre code depuis `src/` et `base/`. Les corrections sont dans `corrections/`. Lancez-les depuis la racine : `python exercices/ex1_compter_appels.py`.

### Exercice 1 – `@compter_appels`

Fichier : `exercices/ex1_compter_appels.py`. Écrivez un décorateur simple qui compte les appels dans un attribut `nb_appels` de la fonction, avec `functools.wraps`.

```text
1205.0 180.8
2
valeur_position
Valeur d'une position : prix x quantite.
```

### Exercice 2 – `@limite_montant(maximum)`

Fichier : `exercices/ex2_limite_montant.py`. Écrivez un décorateur à paramètre qui refuse un ordre dont le montant dépasse un plafond. Utilisez `inspect.signature` pour retrouver le paramètre `montant`, passé par position ou par mot-clé.

```text
Ordre de 50,000 passe sur FR-ACT-001
Ordre de 100,000 passe sur FR-ACT-001
Montant 250,000 > limite 100,000
passer_ordre
```

### Exercice 3 – Décorateur sous forme de classe : `Memoriser`

Fichier : `exercices/ex3_memoriser.py`. Une classe avec `__init__` et `__call__` qui mémorise les résultats déjà calculés et compte les succès (`hits`) et les échecs (`misses`) du cache.

```text
calcul en cours...
12074.1
12074.1
  calcul en cours...
4529.04
1 2
cout_total
```

Le deuxième appel avec les mêmes arguments ne réaffiche pas « calcul en cours... » : le résultat vient du cache.

### Exercice 4 – Empiler les décorateurs : `annuler_ordre`

Fichier : `exercices/ex4_annuler_ordre.py`. Ajoutez `annuler_ordre` à `ServiceOrdres` avec la bonne pile de décorateurs. Vérifiez que le refus de l'analyste et l'échec de la seconde annulation apparaissent dans la piste d'audit.

```text
INFO    APPEL  creer_ordre par gdupont
INFO    OK     creer_ordre -> ORD-001
INFO    APPEL  annuler_ordre par aanalyste
ERROR   ECHEC  annuler_ordre : PermissionError: Alain Moreau (Analyste) n'a pas le droit : passer_ordre
INFO    APPEL  annuler_ordre par gdupont
INFO    OK     annuler_ordre -> None
ANNULE
INFO    APPEL  annuler_ordre par gdupont
ERROR   ECHEC  annuler_ordre : ValueError: ORD-001 ne peut plus etre annule
ORD-001 ne peut plus etre annule

#01 gdupont    CREER_ORDRE     SUCCES fonds_code=FR-ACT-001, isin=FR0000000011, sens=Sens.ACHAT, quantite=10
#02 aanalyste  ANNULER_ORDRE   ECHEC  PermissionError: Alain Moreau (Analyste) n'a pas le droit : passer_ordre
#03 gdupont    ANNULER_ORDRE   SUCCES ordre=ORD-001
#04 gdupont    ANNULER_ORDRE   ECHEC  ValueError: ORD-001 ne peut plus etre annule
```

---

## 9. Points de contrôle

- [ ] Chaque méthode décorée garde son `__name__` grâce à `functools.wraps`.
- [ ] Un analyste ne peut pas créer d'ordre, et ce refus figure dans la piste d'audit.
- [ ] `@retry` relance les `ConnectionError` mais pas les `ValueError`.
- [ ] `@audite` est au-dessus de `@exige_droit` dans la pile.
- [ ] Les rôles apparaissent dans `REGISTRE_ROLES` sans enregistrement manuel.
- [ ] Votre schéma d'architecture correspond au code écrit.
- [ ] Les sorties de `main.py` et des exercices correspondent à celles de ce document.
