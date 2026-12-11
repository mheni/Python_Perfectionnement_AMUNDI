# Atelier 1 – Modéliser le catalogue d'actifs d'une société de gestion

Programmation Orientée Objet appliquée au domaine des actifs, fonds, émetteurs et opérations de gestion d'actifs. Les données sont fictives (aucun cours réel, aucune donnée confidentielle).

## 1. Objectifs

À l'issue de cet atelier, vous saurez :

- modéliser un domaine métier avec des classes, attributs et méthodes ;
- construire une hiérarchie d'héritage à deux niveaux (`Actif` → `Derive` → `Future` / `Option`) ;
- protéger les données par encapsulation (propriétés, validation, lecture seule) ;
- exploiter le polymorphisme et la surcharge de méthodes (`valeur_position`, `niveau_risque`) ;
- surcharger les méthodes spéciales (`__repr__`, `__eq__`, `__hash__`, `__lt__`, `__len__`, `__iter__`, `__getitem__`, `__contains__`) ;
- combiner composition (`Actif` possède un `Emetteur`) et héritage ;
- charger un catalogue depuis des fichiers CSV avec une fabrique d'objets.

## 2. Prérequis

- Python 3.10 ou plus récent (`python --version`).
- Fonctions, listes, dictionnaires, compréhensions de listes, gestion d'erreurs (`try/except`).
- Lecture de fichiers CSV avec le module `csv`.
- Un éditeur de code et un terminal.

## 3. Organisation du dossier

```text
atelier1_catalogue_actifs/
├── ENONCE.md                 <- ce document
├── docs/diagramme_classes.png
├── data/
│   ├── catalogue.csv         14 actifs (actions, obligations, ETF, monétaire, dérivés)
│   └── emetteurs.csv         8 émetteurs avec pays et notation
├── src/                      <- VOS fichiers : vous écrivez le code ici
├── exercices/                exercices à compléter (ex1 à ex4)
├── corrections/              corrections des exercices
└── solution/                 code complet de référence
```

Vous créez dans `src/` les fichiers `emetteur.py`, `actifs.py`, `catalogue.py` et `main.py`. Le dossier `solution/` sert à comparer votre travail.

## 4. Diagramme de classes à réaliser

![Diagramme de classes](docs/diagramme_classes.png)

Version textuelle (Mermaid) :

```mermaid
classDiagram
    class Actif {
        <<abstract>>
        -_isin
        -_prix
        +nom
        +devise
        +emetteur
        +RISQUE_BASE
        +classe_actif*
        +valeur_position(qte)
        +niveau_risque()
    }
    class Emetteur {
        <<frozen>>
        +nom
        +pays
        +notation
        +investment_grade
    }
    class Derive {
        <<abstract>>
    }
    Actif <|-- Action
    Actif <|-- Obligation
    Actif <|-- ETF
    Actif <|-- Monetaire
    Actif <|-- Derive
    Derive <|-- Future
    Derive <|-- Option
    Actif --> Emetteur : emetteur
    Catalogue o-- Actif : contient
```

Lecture du diagramme :
- une flèche à tête creuse signifie « est un » (héritage) : une `Obligation` est un `Actif` ;
- une flèche simple signifie « a un » (composition) : un `Actif` a un `Emetteur` ;
- « abstraite » indique que la classe ne peut pas être instanciée ;
- les méthodes marquées `*` dans l'image sont redéfinies dans la classe fille ;
- `ObligationVerte` (pointillés) est à créer dans l'exercice 2.

---

## 5. Notions théoriques

### 5.1 Classe, objet, attribut, méthode

Une classe est un modèle ; un objet (instance) est un exemplaire construit à partir de ce modèle. `__init__` initialise l'objet, `self` désigne l'objet courant.

```python
class Fonds:
    def __init__(self, nom, encours):   # attributs d'instance
        self.nom = nom
        self.encours = encours

    def encours_en_millions(self):      # méthode
        return self.encours / 1_000_000

f = Fonds("Fonds Demo", 250_000_000)
print(f.encours_en_millions())          # 250.0
```

### 5.2 Attribut d'instance et attribut de classe

Un attribut d'instance appartient à chaque objet. Un attribut de classe (déclaré dans le corps de la classe) est partagé et peut être redéfini par une classe fille. Il sert ici pour `RISQUE_BASE`.

### 5.3 Encapsulation

L'encapsulation protège l'état interne d'un objet : on contrôle comment il est lu et modifié. En Python, la convention `_nom` signale un attribut interne, et `@property` expose une lecture ou une écriture contrôlée.

```python
class Compte:
    def __init__(self, solde):
        self._solde = solde
    @property
    def solde(self):                  # lecture seule
        return self._solde
    @solde.setter
    def solde(self, v):               # écriture validée
        if v < 0:
            raise ValueError("solde negatif")
        self._solde = v
```

Dans l'atelier : `isin` est en lecture seule, `prix` est modifiable mais validé.

### 5.4 Héritage

Une classe fille reprend attributs et méthodes de sa classe mère et peut les enrichir. `super()` appelle la version de la classe mère. Une classe abstraite (`ABC` + `@abstractmethod`) impose un contrat : elle ne peut pas être instanciée et ses filles doivent implémenter les méthodes abstraites.

### 5.5 Polymorphisme

Le polymorphisme permet d'appeler la même méthode sur des objets de types différents, chaque type fournissant son propre comportement. Le code appelant n'a pas besoin de tester le type avec `isinstance`.

Exemple minimal, hors atelier :

```python
class Instrument:
    prix = 50
    def cout(self, qte):
        return self.prix * qte

class Titre(Instrument):
    pass

class Contrat(Instrument):
    def cout(self, qte):               # redéfinition
        return self.prix * 100 * qte   # multiplicateur de contrat

for i in (Titre(), Contrat()):
    print(type(i).__name__, i.cout(2))
# Titre 100
# Contrat 10000
```

Dans l'atelier : `valeur_position(10)` est appelée sur chaque actif. Une action multiplie le prix par la quantité, une obligation tient compte du nominal (prix en % du nominal), un dérivé applique le multiplicateur du contrat.

### 5.6 Surcharge et méthodes spéciales

Python permet de personnaliser le comportement des opérateurs et fonctions natives via des méthodes « dunder » :

| Méthode | Déclenchée par | Rôle dans l'atelier |
|---|---|---|
| `__repr__` | `print(obj)`, débogage | affichage lisible d'un actif |
| `__eq__` | `a == b` | deux actifs sont égaux s'ils ont le même ISIN |
| `__hash__` | `set`, clé de `dict` | cohérent avec `__eq__` |
| `__lt__` | `a < b`, `sorted()` | tri par prix |
| `__len__` | `len(cat)` | nombre d'actifs du catalogue |
| `__iter__` | `for a in cat` | parcours du catalogue |
| `__getitem__` | `cat["ISIN"]` | accès par ISIN |
| `__contains__` | `"ISIN" in cat` | test d'appartenance |

### 5.7 Composition

Quand un objet « possède » un autre objet (un actif a un émetteur), on utilise la composition : l'attribut `emetteur` contient une instance d'`Emetteur`. On préfère la composition à l'héritage quand la relation est « a un » et non « est un ».

### 5.8 Dataclass immuable

`@dataclass(frozen=True)` génère automatiquement `__init__`, `__repr__` et `__eq__`, et interdit la modification après création. C'est adapté à un objet valeur comme `Emetteur`.

### 5.9 Fabrique (Factory)

La fonction `creer_actif(ligne, emetteurs)` choisit la classe à instancier selon la colonne `type` du CSV. Le reste du programme n'a pas besoin de connaître les détails de construction.

---

## 6. Réalisation pas à pas

Placez-vous dans le dossier `atelier1_catalogue_actifs/` et créez les fichiers dans `src/`.

### Étape 1 – L'émetteur (composition, dataclass immuable)

Créez `src/emetteur.py`.

```python
"""Emetteur d'un actif (societe, Etat, fournisseur d'ETF...)."""
from dataclasses import dataclass

NOTATIONS = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC"]


@dataclass(frozen=True)
class Emetteur:
    """Objet valeur : immuable (frozen) et comparable automatiquement."""
    nom: str
    pays: str
    notation: str

    def __post_init__(self):
        if self.notation not in NOTATIONS:
            raise ValueError(f"Notation inconnue : {self.notation}")

    @property
    def investment_grade(self):
        # BBB et mieux = "investment grade"
        return NOTATIONS.index(self.notation) <= NOTATIONS.index("BBB")
```

Test rapide dans un terminal Python depuis `src/` :

```python
from emetteur import Emetteur
e = Emetteur("Alpha Industries", "FR", "A")
print(e.investment_grade)      # True
Emetteur("X", "FR", "ZZZ")     # ValueError: Notation inconnue : ZZZ
```

### Étape 2 – La classe de base abstraite `Actif`

Créez `src/actifs.py` avec les imports et la classe `Actif`.

```python
"""Hierarchie des actifs du catalogue."""
from abc import ABC, abstractmethod
from datetime import date

from emetteur import Emetteur


class Actif(ABC):
    """Classe de base abstraite : ce que tout actif doit savoir faire."""

    # Attribut de CLASSE : partage par toutes les instances, redefini par les filles
    RISQUE_BASE = 4          # echelle 1 (faible) a 7 (eleve)
    nb_actifs_crees = 0      # compteur partage

    def __init__(self, isin, nom, devise, prix, emetteur: Emetteur):
        if len(isin) != 12:
            raise ValueError("L'ISIN doit contenir 12 caracteres")
        if prix < 0:
            raise ValueError("Le prix ne peut pas etre negatif")
        self._isin = isin              # "_" : attribut interne (encapsulation)
        self.nom = nom
        self.devise = devise
        self._prix = prix
        self.emetteur = emetteur       # composition : un actif A un emetteur
        Actif.nb_actifs_crees += 1

    # --- Encapsulation : acces controle via des proprietes ---
    @property
    def isin(self):                    # lecture seule (pas de setter)
        return self._isin

    @property
    def prix(self):
        return self._prix

    @prix.setter
    def prix(self, valeur):
        if valeur < 0:
            raise ValueError("Le prix ne peut pas etre negatif")
        self._prix = valeur

    # --- Contrat impose aux classes filles ---
    @property
    @abstractmethod
    def classe_actif(self):
        """Libelle de la classe d'actifs (Actions, Obligations...)."""

    # --- Comportement par defaut, redefinissable (polymorphisme) ---
    def valeur_position(self, quantite):
        return self._prix * quantite

    def niveau_risque(self):
        return self.RISQUE_BASE

    # --- Methodes speciales (surcharge d'operateurs) ---
    def __repr__(self):
        return (f"{type(self).__name__}(isin={self._isin!r}, nom={self.nom!r}, "
                f"prix={self._prix:.2f} {self.devise})")

    def __eq__(self, autre):
        if not isinstance(autre, Actif):
            return NotImplemented
        return self._isin == autre._isin

    def __hash__(self):                # obligatoire des que __eq__ est defini
        return hash(self._isin)

    def __lt__(self, autre):
        if not isinstance(autre, Actif):
            return NotImplemented
        return self._prix < autre._prix
```

Points à retenir :
- `Actif(...)` seul est impossible : la classe est abstraite ;
- `isin` n'a pas de setter : il est en lecture seule ;
- `valeur_position` et `niveau_risque` fournissent un comportement par défaut que les filles pourront redéfinir.

### Étape 3 – Actions, obligations, ETF, monétaire

Ajoutez à la suite dans `src/actifs.py`.

```python
class Action(Actif):
    RISQUE_BASE = 6

    def __init__(self, isin, nom, devise, prix, emetteur, secteur, dividende=0.0):
        super().__init__(isin, nom, devise, prix, emetteur)
        self.secteur = secteur
        self.dividende = dividende

    @property
    def classe_actif(self):
        return "Actions"

    def rendement_dividende(self):
        return self.dividende / self._prix if self._prix else 0.0


class Obligation(Actif):
    RISQUE_BASE = 3

    def __init__(self, isin, nom, devise, prix, emetteur, coupon, maturite, nominal=100.0):
        super().__init__(isin, nom, devise, prix, emetteur)
        self.coupon = coupon
        self.maturite = maturite
        self.nominal = nominal

    @property
    def classe_actif(self):
        return "Obligations"

    def rendement_courant(self):
        return self.nominal * self.coupon / self._prix

    def maturite_residuelle(self, aujourdhui):
        return round((self.maturite - aujourdhui).days / 365.25, 2)

    def valeur_position(self, quantite):
        # Prix cote en % du nominal
        return self._prix / 100 * self.nominal * quantite

    def niveau_risque(self):
        # Surcharge : une obligation non "investment grade" est plus risquee
        base = super().niveau_risque()
        return base if self.emetteur.investment_grade else base + 2


class ETF(Actif):
    RISQUE_BASE = 5

    def __init__(self, isin, nom, devise, prix, emetteur, indice, frais):
        super().__init__(isin, nom, devise, prix, emetteur)
        self.indice = indice
        self.frais = frais

    @property
    def classe_actif(self):
        return "ETF"


class Monetaire(Actif):
    RISQUE_BASE = 1

    def __init__(self, isin, nom, devise, prix, emetteur, taux):
        super().__init__(isin, nom, devise, prix, emetteur)
        self.taux = taux

    @property
    def classe_actif(self):
        return "Monetaire"
```

Observez :
- chaque fille appelle `super().__init__` pour réutiliser la validation de `Actif` ;
- `RISQUE_BASE` est redéfini dans chaque fille (attribut de classe) ;
- `Obligation.valeur_position` redéfinit le calcul (prix en % du nominal) ;
- `Obligation.niveau_risque` s'appuie sur `super()` puis ajoute 2 points si l'émetteur n'est pas investment grade.

### Étape 4 – Hiérarchie à deux niveaux : les dérivés

`Derive` est une classe abstraite intermédiaire qui factorise ce que partagent `Future` et `Option`.

```python
class Derive(Actif, ABC):
    """Classe intermediaire abstraite : factorise ce qui est commun aux derives."""
    RISQUE_BASE = 7

    def __init__(self, isin, nom, devise, prix, emetteur, sous_jacent, multiplicateur, echeance):
        super().__init__(isin, nom, devise, prix, emetteur)
        self.sous_jacent = sous_jacent
        self.multiplicateur = multiplicateur
        self.echeance = echeance

    @property
    def classe_actif(self):
        return "Derives"

    def jours_avant_echeance(self, aujourdhui):
        return (self.echeance - aujourdhui).days

    def valeur_position(self, quantite):
        return self._prix * self.multiplicateur * quantite


class Future(Derive):
    pass


class Option(Derive):
    def __init__(self, isin, nom, devise, prix, emetteur, sous_jacent,
                 multiplicateur, echeance, strike, option_type):
        super().__init__(isin, nom, devise, prix, emetteur, sous_jacent, multiplicateur, echeance)
        if option_type not in ("CALL", "PUT"):
            raise ValueError("option_type doit etre CALL ou PUT")
        self.strike = strike
        self.option_type = option_type

    def valeur_intrinseque(self, cours_sous_jacent):
        if self.option_type == "CALL":
            return max(cours_sous_jacent - self.strike, 0)
        return max(self.strike - cours_sous_jacent, 0)
```

`Future` ne contient que `pass` : il hérite de tout. `Option` ajoute `strike`, `option_type` et `valeur_intrinseque`.

### Étape 5 – Le catalogue (conteneur et fabrique)

Créez `src/catalogue.py`.

```python
"""Catalogue : collection d'actifs chargee depuis des fichiers CSV."""
import csv
from collections import defaultdict
from datetime import date

from actifs import Action, Obligation, ETF, Monetaire, Future, Option
from emetteur import Emetteur


def _f(valeur):
    return float(valeur) if valeur != "" else None


def _d(valeur):
    return date.fromisoformat(valeur)


def charger_emetteurs(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        return {r["nom"]: Emetteur(r["nom"], r["pays"], r["notation"])
                for r in csv.DictReader(f)}


def creer_actif(ligne, emetteurs):
    """Fabrique : construit le bon objet selon la colonne 'type'."""
    em = emetteurs[ligne["emetteur"]]
    base = (ligne["isin"], ligne["nom"], ligne["devise"], float(ligne["prix"]), em)
    t = ligne["type"]
    if t == "Action":
        return Action(*base, ligne["secteur"])
    if t == "Obligation":
        return Obligation(*base, _f(ligne["coupon"]), _d(ligne["maturite"]))
    if t == "ETF":
        return ETF(*base, ligne["indice"], _f(ligne["frais"]))
    if t == "Monetaire":
        return Monetaire(*base, _f(ligne["taux"]))
    if t == "Future":
        return Future(*base, ligne["sous_jacent"], int(ligne["multiplicateur"]), _d(ligne["echeance"]))
    if t == "Option":
        return Option(*base, ligne["sous_jacent"], int(ligne["multiplicateur"]),
                      _d(ligne["echeance"]), _f(ligne["strike"]), ligne["option_type"])
    raise ValueError(f"Type d'actif inconnu : {t}")


class Catalogue:
    """Conteneur : se comporte comme une collection Python (len, for, in, [])."""

    def __init__(self):
        self._actifs = {}              # isin -> actif

    def ajouter(self, actif):
        if actif.isin in self._actifs:
            raise ValueError(f"ISIN deja present : {actif.isin}")
        self._actifs[actif.isin] = actif

    @classmethod
    def depuis_csv(cls, chemin_catalogue, chemin_emetteurs):
        emetteurs = charger_emetteurs(chemin_emetteurs)
        cat = cls()
        with open(chemin_catalogue, newline="", encoding="utf-8") as f:
            for ligne in csv.DictReader(f):
                cat.ajouter(creer_actif(ligne, emetteurs))
        return cat

    def __len__(self):
        return len(self._actifs)

    def __iter__(self):
        return iter(self._actifs.values())

    def __contains__(self, isin):
        return isin in self._actifs

    def __getitem__(self, isin):
        return self._actifs[isin]

    def filtrer(self, type_actif):
        return [a for a in self if isinstance(a, type_actif)]

    def par_classe(self):
        groupes = defaultdict(list)
        for a in self:
            groupes[a.classe_actif].append(a)
        return dict(groupes)

    def valeur_totale(self, quantite=1):
        return sum(a.valeur_position(quantite) for a in self)
```

`Catalogue` se comporte comme une collection native grâce aux méthodes spéciales. `depuis_csv` est une méthode de classe (`@classmethod`) : elle sert de constructeur alternatif.

### Étape 6 – Programme principal

Créez `src/main.py`.

```python
"""Programme principal de l'atelier 1."""
from datetime import date
from pathlib import Path

from actifs import Actif, Action, Obligation, Derive, Option
from catalogue import Catalogue

DATA = Path(__file__).resolve().parent.parent / "data"
AUJOURDHUI = date(2026, 12, 11)

cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")

print("--- 1. Chargement ---")
print(f"{len(cat)} actifs charges")
for a in list(cat)[:3]:
    print(a)

print("\n--- 2. Egalite, appartenance, tri ---")
print("FR0000000011" in cat, "XX0000000000" in cat)
print(cat["FR0000000011"] == cat["FR0000000011"])
print([a.nom for a in sorted(cat.filtrer(Action))])

print("\n--- 3. Methodes specifiques ---")
alpha = cat["FR0000000011"]
alpha.dividende = 3.0
print(f"Rendement dividende {alpha.nom} : {alpha.rendement_dividende():.2%}")
for o in cat.filtrer(Obligation):
    print(f"{o.nom:<22} rdt courant {o.rendement_courant():.2f}%  maturite {o.maturite_residuelle(AUJOURDHUI)} ans")

print("\n--- 4. Polymorphisme : valeur de 10 unites ---")
for a in cat:
    print(f"{a.classe_actif:<11} {a.nom:<24} {a.valeur_position(10):>12,.2f} {a.devise}")

print("\n--- 5. Niveau de risque (surcharge) ---")
for a in cat:
    print(f"{type(a).__name__:<11} {a.nom:<24} risque {a.niveau_risque()}")

print("\n--- 6. Derives ---")
for d in cat.filtrer(Derive):
    print(f"{d.nom:<24} echeance dans {d.jours_avant_echeance(AUJOURDHUI)} jours")
call = cat["DE0000000135"]
print("Valeur intrinseque du call a 5000 :", call.valeur_intrinseque(5000))

print("\n--- 7. Repartition par classe ---")
for classe, actifs in cat.par_classe().items():
    print(f"{classe:<11} {len(actifs)} actif(s)")

print("\n--- 8. Controles ---")
for essai in (lambda: Action("FR12", "X", "EUR", 10, alpha.emetteur, "Y"),
              lambda: setattr(alpha, "prix", -5),
              lambda: Actif("FR0000000011", "x", "EUR", 1, alpha.emetteur),
              lambda: setattr(alpha, "isin", "AAAAAAAAAAAA"),
              lambda: cat.ajouter(alpha)):
    try:
        essai()
    except (ValueError, TypeError, AttributeError) as e:
        print(type(e).__name__, "->", e)
print("Actifs crees :", Actif.nb_actifs_crees)
```

Lancez :

```bash
cd src
python main.py
```

---

## 7. Résultats attendus et explications

### 7.1 Chargement

```text
--- 1. Chargement ---
14 actifs charges
Action(isin='FR0000000011', nom='Alpha Industries', prix=120.50 EUR)
Action(isin='FR0000000029', nom='Beta Energie', prix=45.20 EUR)
Action(isin='DE0000000036', nom='Gamma Banque', prix=88.10 EUR)
```

Le catalogue contient les 14 lignes de `data/catalogue.csv`, chacune transformée en objet de la bonne classe.

### 7.2 Égalité, appartenance, tri

```text
--- 2. Egalite, appartenance, tri ---
True False
True
['Delta Telecom', 'Beta Energie', 'Gamma Banque', 'Alpha Industries', 'Epsilon Pharma']
```

- `in cat` appelle `__contains__` ; `cat[isin]` appelle `__getitem__`.
- Le tri des actions est croissant sur le prix, via `__lt__`.

### 7.3 Méthodes spécifiques

```text
--- 3. Methodes specifiques ---
Rendement dividende Alpha Industries : 2.49%
Etat 2031              rdt courant 2.54%  maturite 4.45 ans
Alpha Industries 2029  rdt courant 3.71%  maturite 2.76 ans
Gamma Banque 2033      rdt courant 4.30%  maturite 6.22 ans
```

Seules les actions ont `rendement_dividende`, seules les obligations ont `rendement_courant` et `maturite_residuelle`.

### 7.4 Polymorphisme

```text
--- 4. Polymorphisme : valeur de 10 unites ---
Actions     Alpha Industries             1,205.00 EUR
Actions     Beta Energie                   452.00 EUR
Actions     Gamma Banque                   881.00 EUR
Actions     Delta Telecom                  127.50 EUR
Actions     Epsilon Pharma               2,153.00 CHF
Obligations Etat 2031                      985.00 EUR
Obligations Alpha Industries 2029        1,012.00 EUR
Obligations Gamma Banque 2033              954.00 EUR
ETF         ETF Monde                    3,100.00 EUR
ETF         ETF Europe Obligataire         524.00 EUR
Monetaire   Fonds Monetaire Euro        10,523.00 EUR
Derives     Future Indice Europe       480,000.00 EUR
Derives     Call Indice Europe 4900     18,500.00 EUR
Derives     Put Indice Europe 4600       9,250.00 EUR
```

Le même appel `a.valeur_position(10)` produit des calculs différents :
- action ou ETF : prix × quantité ;
- obligation : prix / 100 × nominal × quantité ;
- dérivé : prix × multiplicateur × quantité (le future vaut 4 800 × 10 × 10 = 480 000).

### 7.5 Niveau de risque

```text
--- 5. Niveau de risque (surcharge) ---
Action      Alpha Industries         risque 6
Action      Beta Energie             risque 6
Action      Gamma Banque             risque 6
Action      Delta Telecom            risque 6
Action      Epsilon Pharma           risque 6
Obligation  Etat 2031                risque 3
Obligation  Alpha Industries 2029    risque 3
Obligation  Gamma Banque 2033        risque 3
ETF         ETF Monde                risque 5
ETF         ETF Europe Obligataire   risque 5
Monetaire   Fonds Monetaire Euro     risque 1
Future      Future Indice Europe     risque 7
Option      Call Indice Europe 4900  risque 7
Option      Put Indice Europe 4600   risque 7
```

Chaque classe fournit son `RISQUE_BASE`. Les obligations du catalogue sont toutes émises par des émetteurs investment grade ; l'exercice 1 montre le cas inverse.

### 7.6 Dérivés

```text
--- 6. Derives ---
Future Indice Europe     echeance dans 98 jours
Call Indice Europe 4900  echeance dans 189 jours
Put Indice Europe 4600   echeance dans 189 jours
Valeur intrinseque du call a 5000 : 100.0
```

Le call a un strike de 4 900 : pour un cours de 5 000, sa valeur intrinsèque est 5 000 − 4 900 = 100.

### 7.7 Répartition par classe

```text
--- 7. Repartition par classe ---
Actions     5 actif(s)
Obligations 3 actif(s)
ETF         2 actif(s)
Monetaire   1 actif(s)
Derives     3 actif(s)
```

### 7.8 Contrôles et protections

```text
--- 8. Controles ---
ValueError -> L'ISIN doit contenir 12 caracteres
ValueError -> Le prix ne peut pas etre negatif
TypeError -> Can't instantiate abstract class Actif without an implementation for abstract method 'classe_actif'
AttributeError -> property 'isin' of 'Action' object has no setter
ValueError -> ISIN deja present : FR0000000011
Actifs crees : 14
```

- ISIN invalide, prix négatif, ISIN en double : `ValueError` ;
- instanciation de la classe abstraite : `TypeError` ;
- modification de `isin` : `AttributeError` (lecture seule).

---

## 8. Exercices

Les fichiers de départ sont dans `exercices/` (ils importent votre code depuis `src/`). Les corrections sont dans `corrections/` (elles s'appuient sur `solution/`). Lancez-les depuis le dossier racine, par exemple `python exercices/ex1_obligation_risquee.py`.

### Exercice 1 – Surcharge avec un émetteur non investment grade

Fichier : `exercices/ex1_obligation_risquee.py`. Exécutez-le avec votre code : il vérifie que `niveau_risque()` ajoute 2 points pour un émetteur noté BB.

```text
5
3
False True
```

### Exercice 2 – Héritage : `ObligationVerte`

Fichier : `exercices/ex2_obligation_verte.py`. Complétez les trois TODO : constructeur avec `label`, `niveau_risque` diminué de 1, `__repr__` enrichi.

```text
ObligationVerte(isin='FR0000000176', nom='OAT Verte 2039', prix=97.00 EUR) [Green Bond]
2
True Obligations
3.09
```

### Exercice 3 – Polymorphisme : exposition par devise et top risque

Fichier : `exercices/ex3_exposition_devise.py`. Écrivez `exposition_par_devise` et `top_risque`.

```text
{'EUR': 527513.5, 'CHF': 2153.0}
['Future Indice Europe', 'Call Indice Europe 4900', 'Put Indice Europe 4600']
```

### Exercice 4 – Options dans la monnaie, échéances, intérêts monétaires

Fichier : `exercices/ex4_option_et_monetaire.py`. Ajoutez `dans_la_monnaie` à `Option`, écrivez `echeances_proches` et calculez l'intérêt annuel de 100 parts du fonds monétaire.

```text
True False
['Future Indice Europe']
3262.13
```

---

## 9. Points de contrôle

- [ ] `Actif` et `Derive` ne peuvent pas être instanciés directement.
- [ ] `a.isin = "X"` lève une `AttributeError`.
- [ ] Chaque classe fille appelle `super().__init__`.
- [ ] `valeur_position` donne des résultats différents selon le type d'actif.
- [ ] `len(cat)`, `for a in cat`, `isin in cat` et `cat[isin]` fonctionnent.
- [ ] Votre diagramme de classes correspond au code écrit.
- [ ] Les sorties de `main.py` et des exercices correspondent à celles de ce document.
