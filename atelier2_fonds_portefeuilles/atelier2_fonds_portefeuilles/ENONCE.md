# Atelier 2 – Fonds, portefeuilles et polymorphisme

Cet atelier prolonge l'atelier 1. Vous construisez le modèle objet des fonds d'une société de gestion : un `Fonds` détient un `Portefeuille`, composé de `Position`s, chacune pointant vers un `Actif` du catalogue. Quatre types de fonds (actions, obligataire, diversifié, monétaire) partagent un socle commun mais ont leurs propres règles de conformité et de frais. Les données sont fictives.

## 1. Objectifs

À l'issue de cet atelier, vous saurez :

- modéliser la relation `Fonds` → `Portefeuille` → `Position` → `Actif` par composition ;
- encapsuler un fonds : parts et liquidités validées, valeur liquidative en lecture seule et calculée ;
- spécialiser une classe abstraite en quatre types de fonds ;
- appliquer le polymorphisme à `calculer_valorisation()`, `frais_annuels()` et au contrôle de conformité ;
- utiliser le patron Template Method pour des règles communes et spécifiques ;
- paramétrer le comportement par des attributs de classe (`TAUX_FRAIS`, `POIDS_MAX_LIGNE`) ;
- construire des objets depuis des CSV à l'aide d'une table de correspondance type → classe ;
- comprendre le partage d'objets : un changement de prix d'un actif met à jour tous les fonds qui le détiennent.

## 2. Prérequis

- Atelier 1 terminé (ou compris) : classes `Actif`, `Action`, `Obligation`, `ETF`, `Monetaire`, `Derive`, `Emetteur`, `Catalogue`. Leur code est fourni dans `base/`.
- Python 3.10 ou plus récent.
- Propriétés (`@property`), classes abstraites (`ABC`), héritage et `super()`.
- Dictionnaires, compréhensions, `sorted(key=...)`, lecture de CSV.

## 3. Organisation du dossier

```text
atelier2_fonds_portefeuilles/
├── ENONCE.md                 <- ce document
├── docs/diagramme_classes.png
├── base/                     code de l'atelier 1 (à ne pas modifier)
├── data/
│   ├── catalogue.csv         14 actifs (identique à l'atelier 1)
│   ├── emetteurs.csv         8 émetteurs
│   ├── fonds.csv             4 fonds : type, devise, nombre de parts, liquidités
│   └── positions.csv         17 lignes : fonds, ISIN, quantité
├── src/                      <- VOS fichiers : vous écrivez le code ici
├── exercices/                exercices à compléter (ex1 à ex4)
├── corrections/              corrections des exercices
└── solution/                 code complet de référence
```

Vous créez dans `src/` les fichiers `position.py`, `portefeuille.py`, `fonds.py`, `chargement.py` et `main.py`.

## 4. Diagramme de classes à réaliser

![Diagramme de classes](docs/diagramme_classes.png)

Version textuelle (Mermaid) :

```mermaid
classDiagram
    class Fonds {
        <<abstract>>
        -_nb_parts
        -_liquidites
        +code
        +nom
        +devise
        +portefeuille
        +TAUX_FRAIS
        +POIDS_MAX_LIGNE
        +valeur_liquidative
        +calculer_valorisation()
        +poids_par_classe()
        +frais_annuels()
        +risque_moyen()
        +controler_conformite()
        #_regles_specifiques()*
    }
    class Portefeuille {
        -_positions
        +devise
        +ajouter(actif, qte)
        +retirer(isin, qte)
        +valeur_totale()
        +repartition()
    }
    class Position {
        +actif
        -_quantite
        +valeur()
    }
    class Actif {
        <<atelier 1>>
        +valeur_position(qte)
    }
    Fonds <|-- FondsActions
    Fonds <|-- FondsObligataire
    Fonds <|-- FondsDiversifie
    Fonds <|-- FondsMonetaire
    FondsActions <|-- FondsActionsDurable
    Fonds *-- Portefeuille
    Portefeuille *-- Position
    Position --> Actif
```

Lecture du diagramme :
- le losange plein (`*--`) signifie « est composé de » : un fonds possède son portefeuille, un portefeuille possède ses positions ;
- la flèche simple de `Position` vers `Actif` est une association : l'actif existe indépendamment (il est partagé dans le catalogue) ;
- `FondsActionsDurable` (pointillés dans l'image) est à créer dans l'exercice 2.

---

## 5. Notions théoriques

### 5.1 Composition en chaîne

Un objet peut en contenir d'autres, qui en contiennent eux-mêmes d'autres. Ici : `Fonds` → `Portefeuille` → `Position` → `Actif`. Chaque niveau a une responsabilité unique : le fonds gère parts et conformité, le portefeuille gère les lignes, la position gère une quantité, l'actif sait se valoriser. On l'appelle aussi « principe de responsabilité unique ».

### 5.2 Association et partage d'objets

Les `Position` ne copient pas l'actif, elles gardent une référence vers le même objet du catalogue. Conséquence : si `alpha.prix` change, tous les fonds qui détiennent `alpha` voient leur valorisation changer sans aucune mise à jour manuelle.

```python
a = [1, 2]
b = a            # b pointe vers le même objet
b.append(3)
print(a)         # [1, 2, 3]
```

### 5.3 Propriété calculée en lecture seule

Une valeur dérivée (la valeur liquidative = actif net / nombre de parts) ne doit jamais être stockée ni modifiée à la main : elle est recalculée à chaque lecture. On expose donc une `@property` sans setter.

```python
class Compte:
    def __init__(self, a, b):
        self.a, self.b = a, b
    @property
    def total(self):         # pas de setter : lecture seule
        return self.a + self.b

c = Compte(1, 2)
print(c.total)   # 3
c.total = 10     # AttributeError
```

### 5.4 Validation dans les setters

Dans `__init__`, on affecte via la propriété (`self.nb_parts = nb_parts`) et non directement `self._nb_parts`. La validation s'applique alors dès la construction, pas seulement lors des modifications ultérieures.

### 5.5 Polymorphisme

Le polymorphisme permet d'appeler la même méthode sur des objets de types différents : chacun répond à sa manière. Le code appelant ne teste jamais le type.

Exemple minimal, hors atelier :

```python
class Compte:
    TAUX = 0.01
    def frais(self, montant):
        return montant * self.TAUX

class CompteEntreprise(Compte):
    TAUX = 0.02

class CompteJeune(Compte):
    def frais(self, montant):         # redéfinition de la méthode
        return 0.0

for c in (Compte(), CompteEntreprise(), CompteJeune()):
    print(type(c).__name__, c.frais(1000))
# Compte 10.0
# CompteEntreprise 20.0
# CompteJeune 0.0
```

Dans l'atelier, il y a trois niveaux de polymorphisme :
1. `Position.valeur()` délègue à `actif.valeur_position()` : chaque type d'actif se valorise à sa façon (atelier 1) ;
2. `frais_annuels()` utilise `self.TAUX_FRAIS` : chaque type de fonds fournit son taux, sans redéfinir la méthode ;
3. `_regles_specifiques()` est redéfinie dans chaque fonds : règles de conformité différentes.

### 5.6 Attributs de classe comme paramètres

Un attribut de classe (`TAUX_FRAIS = 0.015`) se redéfinit dans la classe fille en une seule ligne. C'est la façon la plus simple de faire varier un paramètre sans réécrire de méthode. `self.TAUX_FRAIS` retrouve automatiquement la valeur de la classe réelle de l'objet.

### 5.7 Classe abstraite et Template Method

Le patron Template Method fixe le squelette d'un algorithme dans la classe mère et délègue certaines étapes aux classes filles. `controler_conformite()` (le squelette) applique la règle commune « une ligne ne dépasse pas X % », puis appelle `_regles_specifiques()`, méthode abstraite que chaque fonds implémente.

```python
class Rapport:
    def generer(self):                 # squelette (ne change pas)
        return self.entete() + self.corps()
    def entete(self):
        return "== Rapport ==\n"
    def corps(self):                   # étape variable
        raise NotImplementedError

class RapportRisque(Rapport):
    def corps(self):
        return "risque: ok"

print(RapportRisque().generer())
```

### 5.8 Table de correspondance (registre)

Au lieu d'une longue suite de `if type == ...`, un dictionnaire associe le nom du type lu dans le CSV à la classe à instancier : `TYPES_FONDS["FondsActions"]` donne la classe `FondsActions`. Ajouter un nouveau type de fonds revient à ajouter une ligne.

### 5.9 `try / finally`

Le bloc `finally` s'exécute toujours, même en cas d'erreur. Il sert à restaurer un état modifié temporairement (exercice 4 : on applique un choc de prix puis on remet les prix d'origine).

---

## 6. Réalisation pas à pas

Placez-vous dans `atelier2_fonds_portefeuilles/` et créez les fichiers dans `src/`. Le code de `base/` (atelier 1) est importé par `main.py`.

### Étape 1 – La position

Créez `src/position.py`.

```python
"""Une ligne d'un portefeuille : un actif et une quantite detenue."""


class Position:
    def __init__(self, actif, quantite):
        self.actif = actif                 # composition : une position A un actif
        self._quantite = 0
        self.quantite = quantite           # passe par le setter -> validation

    @property
    def quantite(self):
        return self._quantite

    @quantite.setter
    def quantite(self, valeur):
        if valeur < 0:
            raise ValueError("La quantite ne peut pas etre negative")
        self._quantite = valeur

    def valeur(self):
        # Delegation polymorphe : chaque type d'actif sait se valoriser
        return self.actif.valeur_position(self._quantite)

    def __repr__(self):
        return f"Position({self.actif.nom!r}, quantite={self._quantite})"
```

Notez l'affectation `self.quantite = quantite` dans `__init__` : elle passe par le setter, donc par la validation.

### Étape 2 – Le portefeuille

Créez `src/portefeuille.py`.

```python
"""Un portefeuille : un ensemble de positions dans une devise unique."""
from collections import defaultdict

from position import Position


class Portefeuille:
    def __init__(self, devise):
        self.devise = devise
        self._positions = {}               # isin -> Position

    def ajouter(self, actif, quantite):
        if actif.devise != self.devise:
            raise ValueError(
                f"Devise {actif.devise} incompatible avec le portefeuille ({self.devise})")
        if actif.isin in self._positions:
            self._positions[actif.isin].quantite += quantite   # cumul
        else:
            self._positions[actif.isin] = Position(actif, quantite)

    def retirer(self, isin, quantite):
        position = self._positions[isin]
        if quantite > position.quantite:
            raise ValueError("Quantite a retirer superieure a la position")
        position.quantite -= quantite
        if position.quantite == 0:
            del self._positions[isin]

    def valeur_totale(self):
        return sum(p.valeur() for p in self)

    def repartition(self):
        """Valeur par classe d'actifs : {classe: valeur}."""
        valeurs = defaultdict(float)
        for p in self:
            valeurs[p.actif.classe_actif] += p.valeur()
        return dict(valeurs)

    def __len__(self):
        return len(self._positions)

    def __iter__(self):
        return iter(self._positions.values())

    def __contains__(self, isin):
        return isin in self._positions
```

Points à retenir :
- le portefeuille refuse un actif dont la devise est différente de la sienne ;
- si l'ISIN est déjà présent, les quantités se cumulent ;
- `repartition()` agrège les valeurs par classe d'actifs grâce à `classe_actif` (atelier 1).

### Étape 3 – La classe abstraite `Fonds`

Créez `src/fonds.py`, avec les imports puis la classe `Fonds`.

```python
"""Hierarchie des fonds : classe abstraite + 4 specialisations."""
from abc import ABC, abstractmethod

from portefeuille import Portefeuille


class Fonds(ABC):
    # Attributs de classe : parametres propres a chaque type de fonds
    TAUX_FRAIS = 0.010          # frais de gestion annuels (1,0 %)
    POIDS_MAX_LIGNE = 0.35      # une ligne ne depasse pas 35 % de l'actif net

    def __init__(self, code, nom, devise, nb_parts, liquidites=0.0):
        self.code = code
        self.nom = nom
        self.devise = devise
        self._nb_parts = None
        self._liquidites = None
        self.nb_parts = nb_parts           # setters -> validation
        self.liquidites = liquidites
        self.portefeuille = Portefeuille(devise)   # composition

    # --- Encapsulation ---
    @property
    def nb_parts(self):
        return self._nb_parts

    @nb_parts.setter
    def nb_parts(self, valeur):
        if valeur <= 0:
            raise ValueError("Le nombre de parts doit etre strictement positif")
        self._nb_parts = valeur

    @property
    def liquidites(self):
        return self._liquidites

    @liquidites.setter
    def liquidites(self, valeur):
        if valeur < 0:
            raise ValueError("Les liquidites ne peuvent pas etre negatives")
        self._liquidites = valeur

    @property
    def valeur_liquidative(self):          # PAS de setter : la VL se calcule
        return self.calculer_valorisation() / self._nb_parts

    # --- Valorisation et indicateurs ---
    def calculer_valorisation(self):
        """Actif net = valeur du portefeuille + liquidites."""
        return self.portefeuille.valeur_totale() + self._liquidites

    def poids_par_classe(self):
        actif_net = self.calculer_valorisation()
        poids = {c: v / actif_net for c, v in self.portefeuille.repartition().items()}
        poids["Liquidites"] = self._liquidites / actif_net
        return poids

    def poids(self, *classes):
        repartition = self.poids_par_classe()
        return sum(repartition.get(c, 0.0) for c in classes)

    def frais_annuels(self):
        return self.calculer_valorisation() * self.TAUX_FRAIS

    def risque_moyen(self):
        """Niveau de risque pondere par la valeur (polymorphisme des actifs)."""
        total = self.portefeuille.valeur_totale()
        return sum(p.actif.niveau_risque() * p.valeur() for p in self.portefeuille) / total

    # --- Conformite : patron "Template Method" ---
    def controler_conformite(self):
        anomalies = []
        actif_net = self.calculer_valorisation()
        for p in self.portefeuille:                     # regle commune
            poids_ligne = p.valeur() / actif_net
            if poids_ligne > self.POIDS_MAX_LIGNE:
                anomalies.append(
                    f"{p.actif.nom} : {poids_ligne:.1%} > maximum {self.POIDS_MAX_LIGNE:.0%} par ligne")
        anomalies.extend(self._regles_specifiques())    # regles propres au type
        return anomalies

    @abstractmethod
    def _regles_specifiques(self):
        """Retourne la liste des anomalies propres a ce type de fonds."""

    # --- Methodes speciales ---
    def __len__(self):
        return len(self.portefeuille)

    def __lt__(self, autre):
        return self.calculer_valorisation() < autre.calculer_valorisation()

    def __repr__(self):
        return (f"{type(self).__name__}({self.code!r}, {self.nom!r}, "
                f"VL={self.valeur_liquidative:.2f} {self.devise})")
```

À observer :
- `nb_parts` et `liquidites` sont validés ; `valeur_liquidative` n'a pas de setter ;
- `controler_conformite()` est le squelette ; `_regles_specifiques()` est abstraite ;
- `poids("Actions", "ETF")` additionne le poids de plusieurs classes.

### Étape 4 – Les quatre types de fonds

Ajoutez à la suite dans `src/fonds.py`.

```python
class FondsActions(Fonds):
    TAUX_FRAIS = 0.015

    def _regles_specifiques(self):
        anomalies = []
        if self.poids("Actions") < 0.90:
            anomalies.append(f"Actions {self.poids('Actions'):.1%} < minimum 90%")
        if self.poids("Derives") > 0:
            anomalies.append("Derives interdits dans un fonds actions")
        return anomalies


class FondsObligataire(Fonds):
    TAUX_FRAIS = 0.008

    def _regles_specifiques(self):
        anomalies = []
        if self.poids("Obligations") < 0.80:
            anomalies.append(f"Obligations {self.poids('Obligations'):.1%} < minimum 80%")
        for p in self.portefeuille:
            if p.actif.classe_actif == "Obligations" and not p.actif.emetteur.investment_grade:
                anomalies.append(f"{p.actif.nom} : emetteur non investment grade")
        return anomalies


class FondsDiversifie(Fonds):
    TAUX_FRAIS = 0.012

    def _regles_specifiques(self):
        anomalies = []
        if self.poids("Actions", "ETF") > 0.60:
            anomalies.append(f"Actions + ETF {self.poids('Actions', 'ETF'):.1%} > maximum 60%")
        if self.poids("Obligations") < 0.20:
            anomalies.append(f"Obligations {self.poids('Obligations'):.1%} < minimum 20%")
        if self.poids("Derives") > 0.05:
            anomalies.append(f"Derives {self.poids('Derives'):.1%} > maximum 5%")
        return anomalies


class FondsMonetaire(Fonds):
    TAUX_FRAIS = 0.002
    POIDS_MAX_LIGNE = 1.0       # un fonds monetaire peut etre mono-ligne

    def _regles_specifiques(self):
        anomalies = []
        if self.poids("Monetaire") < 0.95:
            anomalies.append(f"Monetaire {self.poids('Monetaire'):.1%} < minimum 95%")
        return anomalies
```

Chaque fonds ne redéfinit que ce qui change : son taux et ses règles. `FondsMonetaire` redéfinit aussi `POIDS_MAX_LIGNE` à 100 % car un fonds monétaire peut être concentré sur une seule ligne.

### Étape 5 – Le chargement depuis les CSV

Créez `src/chargement.py`.

```python
"""Construction des fonds a partir des fichiers CSV."""
import csv

from fonds import FondsActions, FondsObligataire, FondsDiversifie, FondsMonetaire

# Table de correspondance : nom du type (CSV) -> classe a instancier
TYPES_FONDS = {
    "FondsActions": FondsActions,
    "FondsObligataire": FondsObligataire,
    "FondsDiversifie": FondsDiversifie,
    "FondsMonetaire": FondsMonetaire,
}


def charger_fonds(chemin_fonds, chemin_positions, catalogue):
    fonds = {}
    with open(chemin_fonds, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            classe = TYPES_FONDS[r["type"]]
            fonds[r["code"]] = classe(r["code"], r["nom"], r["devise"],
                                      int(r["nb_parts"]), float(r["liquidites"]))
    with open(chemin_positions, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            actif = catalogue[r["isin"]]
            fonds[r["fonds_code"]].portefeuille.ajouter(actif, int(r["quantite"]))
    return fonds
```

### Étape 6 – Programme principal

Créez `src/main.py`.

```python
"""Programme principal de l'atelier 2."""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))      # code de l'atelier 1

from catalogue import Catalogue
from chargement import charger_fonds
from fonds import Fonds

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)

print("--- 1. Chargement ---")
for f in fonds.values():
    print(f"{f.code}  {type(f).__name__:<17} {len(f)} lignes")

print("\n--- 2. Valorisation et VL ---")
for f in fonds.values():
    print(f"{f.nom:<28} actif net {f.calculer_valorisation():>12,.2f}  "
          f"parts {f.nb_parts:>6}  VL {f.valeur_liquidative:>9.2f} {f.devise}")

print("\n--- 3. Polymorphisme : frais de gestion ---")
for f in fonds.values():
    print(f"{type(f).__name__:<17} taux {f.TAUX_FRAIS:.1%}  frais annuels {f.frais_annuels():>10,.2f}")

print("\n--- 4. Repartition du fonds diversifie ---")
div = fonds["FR-DIV-001"]
for classe, p in sorted(div.poids_par_classe().items(), key=lambda kv: -kv[1]):
    print(f"{classe:<11} {p:>6.1%}")
print(f"Risque moyen pondere : {div.risque_moyen():.2f}")

print("\n--- 5. Conformite (Template Method) ---")
for f in fonds.values():
    anomalies = f.controler_conformite()
    statut = "CONFORME" if not anomalies else f"{len(anomalies)} anomalie(s)"
    print(f"{f.code} {statut}")
    for a in anomalies:
        print("   -", a)

print("\n--- 6. Propagation d'un prix (objets partages) ---")
act = fonds["FR-ACT-001"]
alpha = cat["FR0000000011"]
avant = act.valeur_liquidative
alpha.prix = alpha.prix * 1.10
print(f"VL avant {avant:.2f} -> apres +10% sur {alpha.nom} : {act.valeur_liquidative:.2f}")
alpha.prix = alpha.prix / 1.10

print("\n--- 7. Classement par actif net ---")
for f in sorted(fonds.values(), reverse=True):
    print(f"{f.nom:<28} {f.calculer_valorisation():>12,.2f}")

print("\n--- 8. Controles ---")
essais = [
    lambda: act.portefeuille.ajouter(cat["CH0000000051"], 10),
    lambda: setattr(act, "nb_parts", 0),
    lambda: setattr(act, "liquidites", -1),
    lambda: setattr(act, "valeur_liquidative", 100),
    lambda: act.portefeuille.retirer("FR0000000011", 99999),
    lambda: Fonds("X", "x", "EUR", 1),
]
for essai in essais:
    try:
        essai()
    except (ValueError, TypeError, AttributeError) as e:
        print(type(e).__name__, "->", e)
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
FR-ACT-001  FondsActions      4 lignes
FR-OBL-001  FondsObligataire  4 lignes
FR-DIV-001  FondsDiversifie   7 lignes
FR-MON-001  FondsMonetaire    2 lignes
```

Les quatre fonds sont instanciés avec la bonne classe, et le nombre de lignes correspond à `positions.csv`.

### 7.2 Valorisation et valeur liquidative

```text
--- 2. Valorisation et VL ---
Fonds Actions Europe         actif net   819,550.00  parts  10000  VL     81.95 EUR
Fonds Obligataire Euro       actif net   726,550.00  parts   7000  VL    103.79 EUR
Fonds Diversifie Equilibre   actif net 1,051,730.00  parts   9000  VL    116.86 EUR
Fonds Monetaire Court Terme  actif net 1,199,800.00  parts   1100  VL   1090.73 EUR
```

Actif net = valeur des positions + liquidités ; VL = actif net / nombre de parts. Par exemple pour le fonds actions : 769 550 de positions + 50 000 de liquidités = 819 550, divisé par 10 000 parts.

### 7.3 Polymorphisme sur les frais

```text
--- 3. Polymorphisme : frais de gestion ---
FondsActions      taux 1.5%  frais annuels  12,293.25
FondsObligataire  taux 0.8%  frais annuels   5,812.40
FondsDiversifie   taux 1.2%  frais annuels  12,620.76
FondsMonetaire    taux 0.2%  frais annuels   2,399.60
```

La méthode `frais_annuels()` est écrite une seule fois dans `Fonds`. Elle donne des résultats différents parce que `self.TAUX_FRAIS` est lu dans la classe réelle de l'objet.

### 7.4 Répartition et risque

```text
--- 4. Repartition du fonds diversifie ---
ETF          29.5%
Obligations  27.8%
Actions      24.4%
Monetaire    10.0%
Derives       4.6%
Liquidites    3.8%
Risque moyen pondere : 4.35
```

Le risque moyen est la moyenne des `niveau_risque()` des actifs pondérée par leur valeur. Il réutilise le polymorphisme de l'atelier 1.

### 7.5 Conformité

```text
--- 5. Conformite (Template Method) ---
FR-ACT-001 CONFORME
FR-OBL-001 CONFORME
FR-DIV-001 CONFORME
FR-MON-001 1 anomalie(s)
   - Monetaire 87.7% < minimum 95%
```

Les trois premiers fonds respectent leurs règles. Le fonds monétaire contient une action (Delta Telecom) : la part monétaire tombe à 87,7 %, sous le minimum de 95 %.

### 7.6 Propagation d'un prix

```text
--- 6. Propagation d'un prix (objets partages) ---
VL avant 81.95 -> apres +10% sur Alpha Industries : 84.36
```

Un seul changement de prix sur l'objet `Alpha Industries` modifie la VL du fonds sans autre instruction : les positions partagent la même instance d'actif.

### 7.7 Classement

```text
--- 7. Classement par actif net ---
Fonds Monetaire Court Terme  1,199,800.00
Fonds Diversifie Equilibre   1,051,730.00
Fonds Actions Europe           819,550.00
Fonds Obligataire Euro         726,550.00
```

Le tri utilise `__lt__` défini dans `Fonds` (comparaison des actifs nets) ; `reverse=True` donne l'ordre décroissant.

### 7.8 Contrôles et protections

```text
--- 8. Controles ---
ValueError -> Devise CHF incompatible avec le portefeuille (EUR)
ValueError -> Le nombre de parts doit etre strictement positif
ValueError -> Les liquidites ne peuvent pas etre negatives
AttributeError -> property 'valeur_liquidative' of 'FondsActions' object has no setter
ValueError -> Quantite a retirer superieure a la position
TypeError -> Can't instantiate abstract class Fonds without an implementation for abstract method '_regles_specifiques'
```

- actif en devise différente : `ValueError` ;
- parts nulles ou liquidités négatives : `ValueError` ;
- modification de la VL : `AttributeError` ;
- retrait supérieur à la position : `ValueError` ;
- instanciation de la classe abstraite `Fonds` : `TypeError`.

---

## 8. Exercices

Les fichiers de départ sont dans `exercices/` ; ils importent votre code depuis `src/` (et `base/`). Les corrections sont dans `corrections/` et s'appuient sur `solution/`. Lancez-les depuis la racine : `python exercices/ex1_souscription_rachat.py`.

### Exercice 1 – Souscriptions et rachats

Fichier : `exercices/ex1_souscription_rachat.py`. Ajoutez à la classe `Fonds` de votre `src/fonds.py` les méthodes `souscrire(montant)` et `racheter(montant)`. La VL ne doit pas changer, et un rachat supérieur aux liquidités doit être refusé.

```text
1220.18 11220.18 150000.0
True
10976.15 130000.0
Liquidites insuffisantes
```

### Exercice 2 – Héritage : `FondsActionsDurable`

Fichier : `exercices/ex2_fonds_durable.py`. Créez une sous-classe de `FondsActions` qui exclut le secteur Énergie et applique un taux de frais de 1,8 %. Réutilisez `super()._regles_specifiques()`.

```text
FondsActionsDurable('FR-DUR-001', 'Fonds Actions Durable', VL=81.95 EUR)
['Beta Energie : secteur Energie exclu']
14751.9
```

### Exercice 3 – Rapport consolidé de la gamme

Fichier : `exercices/ex3_rapport_consolide.py`. Écrivez `exposition_globale`, `classement_frais` et `fonds_les_plus_risques`.

```text
{'Actions': 1153150.0, 'Obligations': 884150.0, 'ETF': 414800.0, 'Monetaire': 1157530.0, 'Derives': 48000.0}
[('Fonds Diversifie Equilibre', 12620.76), ('Fonds Actions Europe', 12293.25), ('Fonds Obligataire Euro', 5812.4), ('Fonds Monetaire Court Terme', 2399.6)]
['Fonds Actions Europe', 'Fonds Diversifie Equilibre']
```

### Exercice 4 – Stress test

Fichier : `exercices/ex4_stress_test.py`. Appliquez un choc de −10 % sur toutes les actions du catalogue, calculez la variation de VL de chaque fonds, puis restaurez les prix avec `try/finally`.

```text
FR-ACT-001 -9.39%
FR-OBL-001 +0.00%
FR-DIV-001 -2.44%
FR-MON-001 -1.06%
81.95
```

Le fonds obligataire ne varie pas (il ne détient aucune action) et la VL du fonds actions retrouve sa valeur initiale grâce à la restauration des prix.

---

## 9. Points de contrôle

- [ ] `Fonds` ne peut pas être instancié directement.
- [ ] `fonds.valeur_liquidative = 100` lève une `AttributeError`.
- [ ] `nb_parts = 0` et `liquidites = -1` sont refusés.
- [ ] Chaque type de fonds applique ses propres règles via `_regles_specifiques()`.
- [ ] Un changement de `prix` sur un actif modifie la VL des fonds concernés.
- [ ] Votre diagramme de classes correspond au code écrit.
- [ ] Les sorties de `main.py` et des exercices correspondent à celles de ce document.
