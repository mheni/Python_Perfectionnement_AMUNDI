# Atelier 3 – Analyse des risques d'un fonds

Cet atelier prolonge les ateliers 1 et 2. À partir de l'historique de prix des actifs, vous calculez les rendements d'un fonds, puis ses indicateurs de risque (volatilité, VaR, expected shortfall, drawdown). Vous les comparez à des limites pour produire des alertes, avec des droits différents selon le rôle de l'utilisateur (analyste, risk manager, auditeur). Les données sont fictives, générées pour l'exercice.

## 1. Objectifs

À l'issue de cet atelier, vous saurez :

- définir un contrat commun avec une classe abstraite `Mesure` et l'appliquer à cinq mesures de risque ;
- construire une hiérarchie à plusieurs niveaux (`Mesure` → `VaR` → `VaRHistorique` → `ExpectedShortfall`) ;
- redéfinir une propriété (`nom`) et réutiliser le code de la classe mère ;
- exploiter le polymorphisme : un analyseur applique des mesures sans connaître leur type ;
- représenter des niveaux d'alerte avec une énumération `IntEnum` et des objets valeur immuables (`dataclass(frozen=True)`) ;
- gérer des rôles et des droits avec un héritage `Utilisateur` → `Analyste` → `RiskManager` ;
- rendre un objet appelable comme une fonction (`__call__`) ;
- valider une mesure de risque par backtesting.

## 2. Prérequis

- Ateliers 1 et 2 terminés ou compris. Leur code est fourni dans `base/`.
- Python 3.10 ou plus récent, modules `csv`, `math`, `statistics`, `enum`, `dataclasses`.
- Classes abstraites, propriétés, héritage et `super()`.
- Notions de rendement et de pourcentage ; les formules de risque sont rappelées dans la partie théorie.

## 3. Organisation du dossier

```text
atelier3_analyse_risques/
├── ENONCE.md                 <- ce document
├── docs/diagramme_classes.png
├── base/                     code des ateliers 1 et 2 (à ne pas modifier)
├── data/
│   ├── catalogue.csv, emetteurs.csv, fonds.csv, positions.csv   (ateliers 1 et 2)
│   ├── historique_prix.csv   261 jours de prix pour 11 actifs (du 2025-12-11 au 2026-12-10)
│   ├── limites.csv           10 limites (fonds, mesure, seuil d'alerte, seuil critique)
│   └── utilisateurs.csv      3 utilisateurs et leur rôle
├── src/                      <- VOS fichiers : vous écrivez le code ici
├── exercices/                exercices à compléter (ex1 à ex4)
├── corrections/              corrections des exercices
└── solution/                 code complet de référence
```

Vous créez dans `src/` les fichiers `series.py`, `mesures.py`, `limites.py`, `utilisateurs.py`, `analyseur.py` et `main.py`.

## 4. Diagramme de classes à réaliser

![Diagramme de classes](docs/diagramme_classes.png)

Version textuelle (Mermaid) :

```mermaid
classDiagram
    class Mesure {
        <<abstract>>
        +LIBELLE
        +nom
        +calculer(serie)*
        +__call__(serie)
    }
    class VaR {
        <<abstract>>
        +niveau
        +nom
    }
    Mesure <|-- Volatilite
    Mesure <|-- MaxDrawdown
    Mesure <|-- VaR
    VaR <|-- VaRHistorique
    VaR <|-- VaRParametrique
    VaRHistorique <|-- ExpectedShortfall
    class Utilisateur {
        <<abstract>>
        +DROITS
        +peut(action)
        +exiger(action)
    }
    Utilisateur <|-- Auditeur
    Utilisateur <|-- Analyste
    Analyste <|-- RiskManager
    class AnalyseurRisque {
        +mesures
        +analyser()
        +evaluer()
    }
    AnalyseurRisque o-- Mesure
    AnalyseurRisque ..> Limite
    Limite ..> NiveauAlerte
    HistoriquePrix ..> SerieRendements
    Fonds ..> HistoriquePrix
```

Lecture du diagramme :
- la flèche à tête creuse est l'héritage : `ExpectedShortfall` est une `VaRHistorique`, qui est une `VaR`, qui est une `Mesure` ;
- `VaR` est abstraite : elle factorise le niveau de confiance mais n'a pas de calcul propre ;
- `RiskManager` hérite d'`Analyste` : il cumule ses droits et en ajoute ;
- `AnalyseurRisque` contient une liste de mesures (le losange) ; il ne dépend que du contrat `Mesure`.

---

## 5. Notions théoriques

### 5.1 Rendement et série de rendements

Le rendement quotidien d'un actif est \( r_t = P_t / P_{t-1} - 1 \). Le rendement d'un fonds est la somme des rendements de ses lignes pondérés par leur poids dans l'actif net ; les liquidités ont un rendement nul. L'indice cumulé \( I_t = I_{t-1} (1 + r_t) \) part de 1.

### 5.2 Les mesures de risque du TP

Convention de l'atelier : toute mesure est un nombre positif, d'autant plus grand que le risque est élevé.

| Mesure | Définition | Calcul |
|---|---|---|
| Volatilité annualisée | Dispersion des rendements | écart-type quotidien × √252 |
| VaR historique à 95 % | Perte quotidienne qui n'est dépassée que 5 % des jours | on trie les rendements ; on prend celui au rang 5 % et on change son signe |
| VaR paramétrique à 99 % | Même idée en supposant une loi normale | −(moyenne + z × écart-type), avec z = quantile à 1 % de la loi normale |
| Expected shortfall | Perte moyenne les jours où la VaR est dépassée | moyenne des pires rendements (queue de distribution) |
| Max drawdown | Pire baisse depuis un sommet | max de (sommet − valeur) / sommet sur l'indice cumulé |

### 5.3 Classe abstraite et contrat

`Mesure` impose une méthode `calculer(serie)`. Tout code qui reçoit une `Mesure` peut l'appeler sans savoir s'il s'agit d'une volatilité ou d'une VaR. C'est le contrat : une interface commune, des implémentations variées.

### 5.4 Polymorphisme

Le polymorphisme consiste à appeler la même méthode sur des objets de types différents, chacun répondant à sa manière.

Exemple minimal, hors atelier :

```python
class Forme:
    def aire(self):
        raise NotImplementedError

class Carre(Forme):
    def __init__(self, c): self.c = c
    def aire(self): return self.c ** 2

class Cercle(Forme):
    def __init__(self, r): self.r = r
    def aire(self): return 3.14159 * self.r ** 2

for f in (Carre(2), Cercle(1)):
    print(type(f).__name__, round(f.aire(), 2))
# Carre 4
# Cercle 3.14
```

Dans l'atelier : `AnalyseurRisque.analyser()` fait `m.calculer(serie)` pour chaque mesure de sa liste. Ajouter une nouvelle mesure ne modifie pas l'analyseur (exercice 1).

### 5.5 Héritage à plusieurs niveaux

`ExpectedShortfall(VaRHistorique)` hérite du constructeur et de la propriété `nom` de `VaR`, et ne redéfinit que `calculer`. Redéfinir une propriété se fait comme une méthode : `VaR.nom` renvoie « VaR historique 95% » en combinant `LIBELLE` et `niveau`.

### 5.6 Objet appelable : `__call__`

Avec `__call__`, une instance s'utilise comme une fonction : `VaRHistorique(0.95)(serie)` équivaut à `.calculer(serie)`. C'est pratique pour passer une mesure là où une fonction est attendue.

### 5.7 Énumération `IntEnum` et objet valeur immuable

`NiveauAlerte(IntEnum)` donne des constantes nommées et comparables (`CRITIQUE > ALERTE > OK`). `Alerte` est une `dataclass(frozen=True)` : une alerte émise ne se modifie plus.

### 5.8 Rôles et droits

Chaque rôle déclare un ensemble `DROITS` (`frozenset`, donc immuable). `exiger(action)` lève `PermissionError` si le droit manque. `RiskManager` écrit `Analyste.DROITS | {...}` : il reprend les droits de son parent et en ajoute.

### 5.9 Backtesting

On vérifie une VaR en comptant les jours où la perte réelle l'a dépassée. Pour une VaR à 95 %, on attend environ 5 % d'exceptions. Un taux très supérieur indique que le modèle sous-estime le risque. Sur l'historique qui a servi au calcul (in-sample), la VaR historique retombe mécaniquement sur ce taux ; un vrai backtest utilise des données postérieures.

---

## 6. Réalisation pas à pas

Placez-vous dans `atelier3_analyse_risques/` et créez les fichiers dans `src/`.

### Étape 1 – Séries de rendements et historique de prix

Créez `src/series.py`.

```python
"""Series de rendements et historique de prix."""
import csv
import math
from datetime import date
from statistics import mean, stdev


class SerieRendements:
    """Suite de rendements quotidiens (ex. 0.012 = +1,2 %)."""

    def __init__(self, dates, rendements):
        if len(dates) != len(rendements):
            raise ValueError("dates et rendements doivent avoir la meme longueur")
        if len(rendements) < 2:
            raise ValueError("Il faut au moins 2 rendements")
        self.dates = list(dates)
        self._rendements = list(rendements)

    @property
    def rendements(self):
        return tuple(self._rendements)         # copie immuable : on protege la serie

    def moyenne(self):
        return mean(self._rendements)

    def ecart_type(self):
        return stdev(self._rendements)

    def indice_cumule(self):
        """Valeur d'un investissement de 1 au fil du temps : [1, 1.01, ...]."""
        indice = [1.0]
        for r in self._rendements:
            indice.append(indice[-1] * (1 + r))
        return indice

    def __len__(self):
        return len(self._rendements)

    def __iter__(self):
        return iter(self._rendements)

    def __getitem__(self, i):
        return self._rendements[i]

    def __repr__(self):
        return f"SerieRendements({len(self)} jours, du {self.dates[0]} au {self.dates[-1]})"


class HistoriquePrix:
    """Prix quotidiens de plusieurs actifs, lus depuis un CSV."""

    def __init__(self, dates, prix):
        self.dates = dates
        self._prix = prix                      # {isin: [prix]}

    @classmethod
    def depuis_csv(cls, chemin):
        with open(chemin, newline="", encoding="utf-8") as f:
            lecteur = csv.DictReader(f)
            isins = [c for c in lecteur.fieldnames if c != "date"]
            dates, prix = [], {i: [] for i in isins}
            for ligne in lecteur:
                dates.append(date.fromisoformat(ligne["date"]))
                for i in isins:
                    prix[i].append(float(ligne[i]))
        return cls(dates, prix)

    def __contains__(self, isin):
        return isin in self._prix

    def rendements_actif(self, isin):
        p = self._prix[isin]
        return SerieRendements(self.dates[1:], [p[t] / p[t - 1] - 1 for t in range(1, len(p))])

    def rendements_fonds(self, fonds):
        """Rendement quotidien d'un fonds : somme des rendements des lignes ponderes
        par leur poids dans l'actif net (les liquidites ont un rendement nul)."""
        actif_net = fonds.calculer_valorisation()
        poids = {p.actif.isin: p.valeur() / actif_net for p in fonds.portefeuille}
        rendements = []
        for t in range(1, len(self.dates)):
            rendements.append(sum(w * (self._prix[isin][t] / self._prix[isin][t - 1] - 1)
                                  for isin, w in poids.items()))
        return SerieRendements(self.dates[1:], rendements)
```

À retenir :
- `rendements` renvoie un `tuple` : on ne laisse pas modifier la série de l'extérieur ;
- `rendements_fonds` réutilise les positions du fonds (atelier 2) et leurs poids.

### Étape 2 – Les mesures de risque

Créez `src/mesures.py`.

```python
"""Mesures de risque : une classe abstraite, un meme contrat, des calculs differents."""
import math
from abc import ABC, abstractmethod
from statistics import NormalDist


class Mesure(ABC):
    """Contrat commun : toute mesure recoit une SerieRendements et retourne un nombre.
    Convention : le resultat est POSITIF et d'autant plus eleve que le risque est grand."""

    LIBELLE = "Mesure"

    @property
    def nom(self):
        return self.LIBELLE

    @abstractmethod
    def calculer(self, serie):
        """Retourne la valeur de la mesure (ex. 0.05 = 5 %)."""

    def __call__(self, serie):                 # permet d'ecrire mesure(serie)
        return self.calculer(serie)

    def __repr__(self):
        return f"{type(self).__name__}({self.nom!r})"


class Volatilite(Mesure):
    LIBELLE = "Volatilite"

    def __init__(self, jours_par_an=252):
        self.jours_par_an = jours_par_an

    def calculer(self, serie):
        return serie.ecart_type() * math.sqrt(self.jours_par_an)    # annualisee


class MaxDrawdown(Mesure):
    LIBELLE = "Max drawdown"

    def calculer(self, serie):
        sommet = 1.0
        pire = 0.0
        for valeur in serie.indice_cumule():
            sommet = max(sommet, valeur)
            pire = max(pire, (sommet - valeur) / sommet)
        return pire


class VaR(Mesure, ABC):
    """Classe intermediaire abstraite : factorise le niveau de confiance."""

    def __init__(self, niveau=0.95):
        if not 0.5 < niveau < 1:
            raise ValueError("Le niveau de confiance doit etre compris entre 0,5 et 1")
        self.niveau = niveau

    @property
    def nom(self):                             # redefinition d'une propriete
        return f"{self.LIBELLE} {self.niveau:.0%}"


class VaRHistorique(VaR):
    LIBELLE = "VaR historique"

    def calculer(self, serie):
        tries = sorted(serie)
        rang = int((1 - self.niveau) * len(tries))
        return -tries[rang]                    # perte (positive) non depassee a ce niveau


class VaRParametrique(VaR):
    LIBELLE = "VaR parametrique"

    def calculer(self, serie):
        z = NormalDist().inv_cdf(1 - self.niveau)       # quantile de la loi normale
        return -(serie.moyenne() + z * serie.ecart_type())


class ExpectedShortfall(VaRHistorique):
    """Perte moyenne dans les cas ou la VaR est depassee (reutilise le rang de la VaR)."""
    LIBELLE = "Expected shortfall"

    def calculer(self, serie):
        tries = sorted(serie)
        rang = max(int((1 - self.niveau) * len(tries)), 1)
        queue = tries[:rang]
        return -sum(queue) / len(queue)
```

`VaR` est abstraite (elle n'implémente pas `calculer`) : on ne peut pas l'instancier, mais ses filles réutilisent son constructeur validé et sa propriété `nom`.

### Étape 3 – Limites, niveaux d'alerte et alertes

Créez `src/limites.py`.

```python
"""Limites de risque, niveaux d'alerte et alertes."""
import csv
from dataclasses import dataclass
from enum import IntEnum


class NiveauAlerte(IntEnum):
    """IntEnum : les niveaux sont comparables (CRITIQUE > ALERTE > OK)."""
    OK = 0
    ALERTE = 1
    CRITIQUE = 2


class Limite:
    def __init__(self, seuil_alerte, seuil_critique):
        if seuil_alerte >= seuil_critique:
            raise ValueError("seuil_alerte doit etre inferieur a seuil_critique")
        self.seuil_alerte = seuil_alerte
        self.seuil_critique = seuil_critique

    def evaluer(self, valeur):
        if valeur >= self.seuil_critique:
            return NiveauAlerte.CRITIQUE
        if valeur >= self.seuil_alerte:
            return NiveauAlerte.ALERTE
        return NiveauAlerte.OK

    def __repr__(self):
        return f"Limite(alerte={self.seuil_alerte:.2%}, critique={self.seuil_critique:.2%})"


@dataclass(frozen=True)
class Alerte:
    fonds_code: str
    mesure: str
    valeur: float
    niveau: NiveauAlerte

    def __str__(self):
        return f"[{self.niveau.name}] {self.fonds_code} - {self.mesure} = {self.valeur:.2%}"


class JeuLimites:
    """Ensemble de limites indexees par (code de fonds, nom de mesure)."""

    def __init__(self):
        self._limites = {}

    def definir(self, fonds_code, mesure, limite):
        self._limites[(fonds_code, mesure)] = limite

    def obtenir(self, fonds_code, mesure):
        return self._limites.get((fonds_code, mesure))

    @classmethod
    def depuis_csv(cls, chemin):
        jeu = cls()
        with open(chemin, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                jeu.definir(r["fonds_code"], r["mesure"],
                            Limite(float(r["seuil_alerte"]), float(r["seuil_critique"])))
        return jeu

    def __len__(self):
        return len(self._limites)
```

### Étape 4 – Utilisateurs et droits

Créez `src/utilisateurs.py`.

```python
"""Utilisateurs et droits : qui a le droit de faire quoi."""
import csv
from abc import ABC


class Utilisateur(ABC):
    DROITS = frozenset()                       # ensemble immuable de droits

    def __init__(self, login, nom):
        if not login.strip():
            raise ValueError("Le login ne peut pas etre vide")
        self.login = login
        self.nom = nom

    def peut(self, action):
        return action in self.DROITS

    def exiger(self, action):
        """Leve PermissionError si l'utilisateur n'a pas le droit demande."""
        if not self.peut(action):
            raise PermissionError(f"{self.nom} ({type(self).__name__}) n'a pas le droit : {action}")

    # Les actions sont definies ICI, mais protegees par les droits de chaque role
    def analyser(self, analyseur, fonds_code, serie):
        self.exiger("analyser")
        return analyseur.analyser(fonds_code, serie)

    def modifier_limite(self, jeu, fonds_code, mesure, limite):
        self.exiger("modifier_limites")
        jeu.definir(fonds_code, mesure, limite)

    def valider_alerte(self, alerte):
        self.exiger("valider_alerte")
        return f"Alerte validee par {self.nom} : {alerte}"

    def __repr__(self):
        return f"{type(self).__name__}({self.login!r})"


class Auditeur(Utilisateur):
    DROITS = frozenset({"lire"})


class Analyste(Utilisateur):
    DROITS = frozenset({"lire", "analyser"})


class RiskManager(Analyste):
    DROITS = Analyste.DROITS | {"modifier_limites", "valider_alerte"}


ROLES = {"Analyste": Analyste, "RiskManager": RiskManager, "Auditeur": Auditeur}


def charger_utilisateurs(chemin):
    with open(chemin, newline="", encoding="utf-8") as f:
        return {r["login"]: ROLES[r["role"]](r["login"], r["nom"]) for r in csv.DictReader(f)}
```

Les trois actions (`analyser`, `modifier_limite`, `valider_alerte`) sont écrites une fois dans `Utilisateur`. Ce sont les `DROITS` de chaque rôle qui les autorisent ou non.

### Étape 5 – L'analyseur

Créez `src/analyseur.py`.

```python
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
```

### Étape 6 – Programme principal

Créez `src/main.py`.

```python
"""Programme principal de l'atelier 3 : analyse des risques."""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))      # ateliers 1 et 2

from analyseur import AnalyseurRisque
from catalogue import Catalogue
from chargement import charger_fonds
from limites import JeuLimites, Limite, NiveauAlerte
from mesures import (ExpectedShortfall, MaxDrawdown, Mesure, VaRHistorique,
                     VaRParametrique, Volatilite)
from series import HistoriquePrix, SerieRendements
from utilisateurs import charger_utilisateurs

DATA = RACINE / "data"
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)
historique = HistoriquePrix.depuis_csv(DATA / "historique_prix.csv")
limites = JeuLimites.depuis_csv(DATA / "limites.csv")
users = charger_utilisateurs(DATA / "utilisateurs.csv")

print("--- 1. Donnees chargees ---")
serie = historique.rendements_fonds(fonds["FR-ACT-001"])
print(serie)
print(f"{len(limites)} limites, utilisateurs : {list(users.values())}")

print("\n--- 2. Rendements d'un fonds ---")
print(f"Rendement quotidien moyen : {serie.moyenne():.4%}")
print(f"Ecart-type quotidien      : {serie.ecart_type():.4%}")
print(f"Pire jour : {min(serie):.2%}  Meilleur jour : {max(serie):.2%}")
print(f"Indice cumule final : {serie.indice_cumule()[-1]:.4f}")

print("\n--- 3. Mesures polymorphes ---")
mesures = [Volatilite(), VaRHistorique(0.95), VaRParametrique(0.99),
           ExpectedShortfall(0.95), MaxDrawdown()]
analyseur = AnalyseurRisque(mesures)
resultats = {}
print(f"{'Fonds':<12}" + "".join(f"{m.nom:>24}" for m in mesures))
for code, f in fonds.items():
    s = historique.rendements_fonds(f)
    resultats[code] = analyseur.analyser(code, s)
    print(f"{code:<12}" + "".join(f"{v:>24.2%}" for v in resultats[code].values()))

print("\n--- 4. Comparaison VaR historique / parametrique (99 %) ---")
for code, f in fonds.items():
    s = historique.rendements_fonds(f)
    h, p = VaRHistorique(0.99)(s), VaRParametrique(0.99)(s)
    print(f"{code}  historique {h:.2%}  parametrique {p:.2%}  ecart {p - h:+.2%}")

print("\n--- 5. Limites et alertes ---")
toutes = []
for code in fonds:
    for a in analyseur.evaluer(code, resultats[code], limites):
        toutes.append(a)
        print(a)
print(f"{len(toutes)} alerte(s), dont {sum(a.niveau == NiveauAlerte.CRITIQUE for a in toutes)} critique(s)")

print("\n--- 6. Roles et droits ---")
alice, bruno, claire = users["asmith"], users["brisk"], users["caudit"]
for u in (alice, bruno, claire):
    print(f"{u.nom:<16} {type(u).__name__:<12} droits : {sorted(u.DROITS)}")
res = alice.analyser(analyseur, "FR-DIV-001", historique.rendements_fonds(fonds["FR-DIV-001"]))
print("Analyste -> analyse OK :", len(res), "mesures")
bruno.modifier_limite(limites, "FR-DIV-001", "Max drawdown", Limite(0.12, 0.18))
print("RiskManager -> nouvelle limite :", limites.obtenir("FR-DIV-001", "Max drawdown"))
print(bruno.valider_alerte(toutes[0]))

print("\n--- 7. Controles ---")
essais = [
    lambda: alice.modifier_limite(limites, "FR-ACT-001", "Volatilite", Limite(0.1, 0.2)),
    lambda: claire.analyser(analyseur, "FR-ACT-001", serie),
    lambda: VaRHistorique(1.2),
    lambda: Limite(0.2, 0.1),
    lambda: Mesure(),
    lambda: SerieRendements([serie.dates[0]], [0.01]),
]
for essai in essais:
    try:
        essai()
    except (ValueError, TypeError, PermissionError) as e:
        print(type(e).__name__, "->", e)
```

Lancez :

```bash
cd src
python main.py
```

---

## 7. Résultats attendus et explications

### 7.1 Données chargées

```text
--- 1. Donnees chargees ---
SerieRendements(260 jours, du 2025-12-12 au 2026-12-10)
10 limites, utilisateurs : [Analyste('asmith'), RiskManager('brisk'), Auditeur('caudit')]
```

Il y a 261 prix par actif, donc 260 rendements quotidiens.

### 7.2 Rendements d'un fonds

```text
--- 2. Rendements d'un fonds ---
Rendement quotidien moyen : -0.0435%
Ecart-type quotidien      : 1.0211%
Pire jour : -2.67%  Meilleur jour : 2.79%
Indice cumule final : 0.8810
```

Le fonds actions a perdu environ 12 % sur la période (indice cumulé de 0,881).

### 7.3 Mesures polymorphes

```text
--- 3. Mesures polymorphes ---
Fonds                     Volatilite      VaR historique 95%    VaR parametrique 99%  Expected shortfall 95%            Max drawdown
FR-ACT-001                    16.21%                   1.76%                   2.42%                   2.08%                  19.73%
FR-OBL-001                     1.85%                   0.19%                   0.26%                   0.24%                   1.66%
FR-DIV-001                     8.58%                   0.89%                   1.28%                   1.12%                  11.38%
FR-MON-001                     2.30%                   0.20%                   0.33%                   0.24%                   1.32%
```

Le même appel `analyseur.analyser()` produit cinq colonnes. Les fonds actions et diversifié sont les plus risqués ; le fonds obligataire a la plus faible volatilité. Le drawdown du fonds actions (19,73 %) vient du choc de plusieurs jours inclus dans les données.

### 7.4 VaR historique et paramétrique

```text
--- 4. Comparaison VaR historique / parametrique (99 %) ---
FR-ACT-001  historique 2.20%  parametrique 2.42%  ecart +0.22%
FR-OBL-001  historique 0.25%  parametrique 0.26%  ecart +0.01%
FR-DIV-001  historique 1.30%  parametrique 1.28%  ecart -0.02%
FR-MON-001  historique 0.26%  parametrique 0.33%  ecart +0.07%
```

Les deux méthodes donnent des valeurs proches. La VaR paramétrique suppose une loi normale ; l'écart avec la VaR historique mesure l'écart entre les rendements réels et cette hypothèse.

### 7.5 Limites et alertes

```text
--- 5. Limites et alertes ---
[CRITIQUE] FR-ACT-001 - Max drawdown = 19.73%
[ALERTE] FR-ACT-001 - Volatilite = 16.21%
[ALERTE] FR-ACT-001 - VaR historique 95% = 1.76%
[ALERTE] FR-OBL-001 - Volatilite = 1.85%
[ALERTE] FR-DIV-001 - Max drawdown = 11.38%
[ALERTE] FR-MON-001 - Max drawdown = 1.32%
6 alerte(s), dont 1 critique(s)
```

Les alertes sont triées du niveau le plus grave au moins grave. Le drawdown du fonds actions dépasse son seuil critique (19 %).

### 7.6 Rôles et droits

```text
--- 6. Roles et droits ---
Alice Martin     Analyste     droits : ['analyser', 'lire']
Bruno Lefevre    RiskManager  droits : ['analyser', 'lire', 'modifier_limites', 'valider_alerte']
Claire Dupont    Auditeur     droits : ['lire']
Analyste -> analyse OK : 5 mesures
RiskManager -> nouvelle limite : Limite(alerte=12.00%, critique=18.00%)
Alerte validee par Bruno Lefevre : [CRITIQUE] FR-ACT-001 - Max drawdown = 19.73%
```

### 7.7 Contrôles

```text
--- 7. Controles ---
PermissionError -> Alice Martin (Analyste) n'a pas le droit : modifier_limites
PermissionError -> Claire Dupont (Auditeur) n'a pas le droit : analyser
ValueError -> Le niveau de confiance doit etre compris entre 0,5 et 1
ValueError -> seuil_alerte doit etre inferieur a seuil_critique
TypeError -> Can't instantiate abstract class Mesure without an implementation for abstract method 'calculer'
ValueError -> Il faut au moins 2 rendements
```

- l'analyste ne peut pas modifier une limite et l'auditeur ne peut pas lancer d'analyse : `PermissionError` ;
- niveau de confiance hors de l'intervalle, limites dans le mauvais ordre, série trop courte : `ValueError` ;
- instanciation d'une classe abstraite : `TypeError`.

---

## 8. Exercices

Les fichiers de départ sont dans `exercices/` (ils importent votre code depuis `src/` et `base/`). Les corrections sont dans `corrections/`. Lancez-les depuis la racine : `python exercices/ex1_ratio_sharpe.py`.

### Exercice 1 – Nouvelle mesure : `RatioSharpe`

Fichier : `exercices/ex1_ratio_sharpe.py`. Créez la mesure sans modifier l'analyseur. Contrairement aux autres, un Sharpe élevé est favorable.

```text
Ratio de Sharpe
FR-ACT-001 -0.8
FR-OBL-001 -0.04
FR-DIV-001 -0.84
FR-MON-001 0.35
```

### Exercice 2 – `LimiteInverse`

Fichier : `exercices/ex2_limite_inverse.py`. Une limite pour les mesures où « plus bas = plus risqué » : l'alerte se déclenche sous le seuil. Redéfinissez `evaluer`.

```text
FR-ACT-001 -0.8 CRITIQUE
FR-OBL-001 -0.04 CRITIQUE
FR-DIV-001 -0.84 CRITIQUE
FR-MON-001 0.35 ALERTE
seuil_alerte doit etre superieur a seuil_critique
```

### Exercice 3 – Classement et synthèse des alertes

Fichier : `exercices/ex3_synthese_alertes.py`. Classez les fonds par volatilité et filtrez ceux dont les alertes atteignent un niveau minimal, grâce à la comparaison des `IntEnum`.

```text
[('FR-ACT-001', 0.1621), ('FR-DIV-001', 0.0858), ('FR-MON-001', 0.023), ('FR-OBL-001', 0.0185)]
['FR-ACT-001', 'FR-DIV-001', 'FR-MON-001', 'FR-OBL-001']
['FR-ACT-001']
```

### Exercice 4 – Backtesting de la VaR

Fichier : `exercices/ex4_backtest_var.py`. Comptez les jours où la perte dépasse la VaR et comparez au taux attendu.

```text
--- VaR 95% (taux attendu : 5.0%) ---
VaRHistorique    FR-ACT-001  13 exceptions (5.00%)
VaRHistorique    FR-DIV-001  13 exceptions (5.00%)
VaRParametrique  FR-ACT-001  14 exceptions (5.38%)
VaRParametrique  FR-DIV-001  13 exceptions (5.00%)
--- VaR 99% (taux attendu : 1.0%) ---
VaRHistorique    FR-ACT-001   2 exceptions (0.77%)
VaRHistorique    FR-DIV-001   2 exceptions (0.77%)
VaRParametrique  FR-ACT-001   2 exceptions (0.77%)
VaRParametrique  FR-DIV-001   3 exceptions (1.15%)
```

---

## 9. Points de contrôle

- [ ] `Mesure` et `VaR` ne peuvent pas être instanciées.
- [ ] `VaRHistorique(0.95).nom` vaut `"VaR historique 95%"`.
- [ ] Ajouter une mesure ne demande aucune modification de `AnalyseurRisque`.
- [ ] `NiveauAlerte.CRITIQUE > NiveauAlerte.ALERTE` est vrai.
- [ ] Un `Analyste` ne peut pas modifier une limite ; un `RiskManager` le peut.
- [ ] Votre diagramme de classes correspond au code écrit.
- [ ] Les sorties de `main.py` et des exercices correspondent à celles de ce document.
