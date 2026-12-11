# Atelier 6 – Tests unitaires avec pytest et TDD

Cet atelier prolonge les ateliers 1 à 5. Vous construisez, en TDD (Test-Driven Development), les règles de conformité d'un fonds : calcul du poids d'une ligne, validation d'un ordre, rejet d'un rachat impossible et service qui alerte un destinataire. Chaque règle naît d'un test écrit d'abord, que vous voyez échouer, puis passer. Les données sont fictives.

## 1. Objectifs

À l'issue de cet atelier, vous saurez :

- écrire des tests unitaires lisibles avec `pytest` (`assert`, structure Arrange / Act / Assert) ;
- appliquer le cycle TDD : rouge, vert, refactor ;
- tester les erreurs avec `pytest.raises(..., match=...)` et les nombres décimaux avec `pytest.approx` ;
- factoriser les cas avec `@pytest.mark.parametrize` et des identifiants lisibles ;
- partager des objets de test avec des fixtures (`conftest.py`, scopes, fixture « fabrique ») ;
- isoler une dépendance avec `unittest.mock.Mock` (`assert_called_once`, `call_args`, `side_effect`) ;
- modifier temporairement un paramètre avec `monkeypatch` ;
- vérifier que les règles métier sont couvertes par les tests.

## 2. Prérequis

- Ateliers 1 à 5 terminés ou compris. Le code des ateliers 1 et 2 (actifs, fonds, portefeuilles) est fourni dans `base/` : c'est le code métier sur lequel s'appuient les tests.
- Python 3.10 ou plus récent.
- `pytest` installé : `pip install pytest` (pour la couverture mesurée par pytest : `pip install pytest-cov`).
- Fonctions, classes, exceptions, dataclasses.

## 3. Organisation du dossier

```text
atelier6_tests_pytest/
├── ENONCE.md                 <- ce document
├── pytest.ini                configuration de pytest (dossier de tests par défaut : src/tests)
├── docs/diagramme_classes.png
├── base/                     code des ateliers 1 et 2 (à ne pas modifier)
├── data/                     catalogue.csv, emetteurs.csv, fonds.csv, positions.csv
├── src/
│   ├── regles.py             <- VOTRE code (créé en TDD)
│   └── tests/                <- VOS tests : conftest.py et test_*.py
├── exercices/                tests à compléter (ex1 à ex4) + conftest.py fourni
├── corrections/              corrections des exercices
└── solution/
    ├── regles.py             code de référence
    └── tests/                suite de tests de référence (34 tests)
```

Vous travaillez dans `src/` : le code dans `src/regles.py`, les tests dans `src/tests/`. Les lancements se font depuis la racine du dossier.

## 4. Schéma de l'atelier

![Cycle TDD, code testé et fixtures](docs/diagramme_classes.png)

Le schéma montre le cycle rouge / vert / refactor, les fonctions et classes de `regles.py`, les fichiers de tests, les fixtures de `conftest.py` et les doublures de test (`Mock`, `monkeypatch`). Version textuelle :

```mermaid
flowchart LR
    R[ROUGE : écrire un test qui échoue] --> V[VERT : code minimal qui le fait passer]
    V --> F[REFACTOR : nettoyer sans casser]
    F --> R
    subgraph Fixtures
        C[catalogue - scope session] --> T[tous_les_fonds - par test]
        T --> A[fonds_actions]
        O[ordre_achat - fabrique]
    end
    A --> TS[tests]
    O --> TS
    TS --> RG[regles.py]
```

---

## 5. Notions théoriques

### 5.1 Test unitaire

Un test unitaire vérifie automatiquement un petit morceau de code, isolé du reste. Il est rapide, indépendant des autres tests, répétable et n'a pas besoin d'intervention humaine. Chaque test suit le schéma Arrange (préparer), Act (agir), Assert (vérifier).

```python
def test_addition():
    a, b = 2, 3               # Arrange
    resultat = a + b          # Act
    assert resultat == 5      # Assert
```

### 5.2 pytest : découverte et exécution

`pytest` cherche les fichiers `test_*.py` et exécute les fonctions dont le nom commence par `test_`. Un simple `assert` suffit : en cas d'échec, pytest affiche les valeurs comparées.

| Commande | Effet |
|---|---|
| `pytest` | exécute `src/tests` (défini dans `pytest.ini`) |
| `pytest solution/tests` | exécute un autre dossier |
| `pytest -q` | sortie courte |
| `pytest -v` | un test par ligne |
| `pytest -x` | s'arrête au premier échec |
| `pytest -k concentration` | seulement les tests dont le nom contient « concentration » |

### 5.3 Cycle TDD

1. **Rouge** : écrire un test pour une règle qui n'existe pas encore, le lancer, constater qu'il échoue pour la bonne raison.
2. **Vert** : écrire le minimum de code qui fait passer le test, même s'il est naïf.
3. **Refactor** : améliorer le code (noms, doublons), sans changer le comportement, avec les tests comme filet de sécurité.

Voir le test échouer d'abord prouve qu'il peut détecter une erreur.

### 5.4 Tester les erreurs et les flottants

```python
import pytest

def diviser(a, b):
    if b == 0:
        raise ValueError("division par zero")
    return a / b

def test_division_par_zero():
    with pytest.raises(ValueError, match="zero"):
        diviser(1, 0)

def test_tiers():
    assert diviser(1, 3) == pytest.approx(0.3333, rel=1e-3)
```

`match` est une expression régulière cherchée dans le message. `pytest.approx` évite les faux échecs dus aux arrondis des nombres décimaux (`0.1 + 0.2 != 0.3`).

### 5.5 Paramétrer

`@pytest.mark.parametrize` exécute le même test avec plusieurs jeux de données ; chaque jeu est un test distinct dans le rapport. L'argument `ids` donne des noms lisibles.

```python
@pytest.mark.parametrize("a, b, attendu", [(1, 1, 2), (2, 3, 5), (0, 0, 0)])
def test_somme(a, b, attendu):
    assert a + b == attendu
```

### 5.6 Fixtures

Une fixture prépare un objet de test. Un test la demande en la nommant dans ses paramètres. On les place dans `conftest.py` pour les partager.

| Scope | Durée de vie | Usage dans l'atelier |
|---|---|---|
| `function` (défaut) | recréée pour chaque test | `tous_les_fonds` : des fonds neufs, car les tests peuvent les modifier |
| `session` | créée une seule fois | `catalogue` : lecture seule, coûteux à relire |

Une fixture « fabrique » retourne une fonction (`ordre_achat`) : le test choisit les paramètres de l'objet à créer.

### 5.7 Mocks : remplacer une dépendance

Un mock est un faux objet qui enregistre la façon dont on l'a appelé. On l'utilise pour tester une classe sans dépendre d'un serveur de messagerie, d'une base ou d'un service externe.

| Outil | Rôle |
|---|---|
| `Mock(spec=["alerter"])` | faux objet qui n'accepte que l'attribut `alerter` |
| `assert_called_once()` / `assert_not_called()` | vérifie le nombre d'appels |
| `call_args.args` | arguments reçus par le dernier appel |
| `side_effect = ConnectionError` | simule une panne |

Le service reçoit son `notifier` en paramètre (injection de dépendance) : c'est ce qui permet de le remplacer en test.

### 5.8 `monkeypatch`

La fixture `monkeypatch` modifie temporairement un attribut (`monkeypatch.setattr(Classe, "ATTRIBUT", valeur)`) et le restaure automatiquement à la fin du test.

### 5.9 Couverture

La couverture mesure la part des lignes du code exécutée par les tests. Elle repère le code jamais testé, mais ne prouve pas que les assertions sont pertinentes. Avec `pytest-cov` : `pytest --cov=regles --cov-report=term-missing` affiche les lignes non couvertes.

---

## 6. Réalisation pas à pas

Créez `src/regles.py` (avec seulement l'en-tête ci-dessous) et le dossier `src/tests/`.

```python
"""Regles metier de conformite des ordres, construites en TDD."""
from dataclasses import dataclass
```

### Étape 1 – Cycle TDD n°1 : le calcul du poids

**Rouge.** Écrivez d'abord `src/tests/test_poids.py`.

```python
import pytest

from regles import calculer_poids


@pytest.mark.parametrize(
    "valeur, actif_net, attendu",
    [
        (250, 1000, 0.25),
        (0, 1000, 0.0),
        (1000, 1000, 1.0),
        (1, 3, 1 / 3),
    ],
    ids=["quart", "ligne_vide", "tout_le_fonds", "arrondi_flottant"],
)
def test_calculer_poids(valeur, actif_net, attendu):
    assert calculer_poids(valeur, actif_net) == pytest.approx(attendu)


@pytest.mark.parametrize("actif_net", [0, -100])
def test_actif_net_invalide(actif_net):
    with pytest.raises(ValueError, match="strictement positif"):
        calculer_poids(10, actif_net)
```

Lancez `pytest -q` : le code n'existe pas encore, le test échoue.

```text
==================================== ERRORS ====================================
___________________ ERROR collecting src/tests/test_poids.py ___________________
ImportError while importing test module './src/tests/test_poids.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
src/tests/test_poids.py:3: in <module>
    from regles import calculer_poids
E   ImportError: cannot import name 'calculer_poids' from 'regles' (./src/regles.py)
=========================== short test summary info ============================
ERROR src/tests/test_poids.py
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.05s
```

**Vert.** Ajoutez à `src/regles.py` le minimum nécessaire.

```python
def calculer_poids(valeur_ligne, actif_net):
    """Poids d'une ligne dans l'actif net (0.25 = 25 %)."""
    if actif_net <= 0:
        raise ValueError("L'actif net doit etre strictement positif")
    return valeur_ligne / actif_net
```

```text
......                                                                   [100%]
6 passed in 0.05s
```

**Refactor.** Le code est déjà court. Vérifiez seulement que les noms sont clairs. Observez dans le test : `ids` nomme chaque cas, `pytest.approx` protège du flottant (1/3), `match` cible le message d'erreur.

### Étape 2 – Cycle TDD n°2 : l'ordre de demande

Écrivez `src/tests/test_ordre.py`.

```python
import dataclasses

import pytest

from regles import OrdreDemande


def test_ordre_valide():
    ordre = OrdreDemande("FR-ACT-001", "FR0000000011", "ACHAT", 10)
    assert ordre.quantite == 10
    assert ordre.sens == "ACHAT"


@pytest.mark.parametrize("sens", ["achat", "ECHANGE", ""])
def test_sens_invalide(sens):
    with pytest.raises(ValueError, match="Sens invalide"):
        OrdreDemande("FR-ACT-001", "FR0000000011", sens, 10)


@pytest.mark.parametrize("quantite", [0, -5])
def test_quantite_invalide(quantite):
    with pytest.raises(ValueError, match="strictement positive"):
        OrdreDemande("FR-ACT-001", "FR0000000011", "VENTE", quantite)


def test_ordre_immuable():
    ordre = OrdreDemande("FR-ACT-001", "FR0000000011", "ACHAT", 10)
    with pytest.raises(dataclasses.FrozenInstanceError):
        ordre.quantite = 99
```

Ajoutez à `src/regles.py` :

```python
SENS_VALIDES = ("ACHAT", "VENTE")


@dataclass(frozen=True)
class OrdreDemande:
    fonds_code: str
    isin: str
    sens: str
    quantite: int

    def __post_init__(self):
        if self.sens not in SENS_VALIDES:
            raise ValueError(f"Sens invalide : {self.sens}")
        if self.quantite <= 0:
            raise ValueError("La quantite doit etre strictement positive")
```

Lancez `pytest -q` :

```text
.............                                                            [100%]
13 passed in 0.05s
```

`frozen=True` rend l'ordre immuable : le dernier test vérifie qu'on ne peut pas le modifier.

### Étape 3 – Fixtures partagées

Créez `src/tests/conftest.py`. Le chemin vers `src` remplace `solution` dans votre version.

```python
"""Configuration commune des tests : chemins d'import et fixtures partagees."""
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))

from catalogue import Catalogue          # noqa: E402
from chargement import charger_fonds     # noqa: E402

DATA = RACINE / "data"


@pytest.fixture(scope="session")
def catalogue():
    """Charge le catalogue une seule fois pour toute la session de tests."""
    return Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")


@pytest.fixture
def tous_les_fonds(catalogue):
    """Fonds NEUFS pour chaque test : un test ne peut pas polluer le suivant."""
    return charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", catalogue)


@pytest.fixture
def fonds_actions(tous_les_fonds):
    return tous_les_fonds["FR-ACT-001"]


@pytest.fixture
def ordre_achat():
    """Fixture 'fabrique' : retourne une fonction qui construit des ordres."""
    from regles import OrdreDemande

    def _creer(isin="FR0000000011", quantite=10, fonds_code="FR-ACT-001", sens="ACHAT"):
        return OrdreDemande(fonds_code, isin, sens, quantite)
    return _creer
```

Dans ce fichier :
- `catalogue` est créé une fois pour la session ;
- `tous_les_fonds` recharge des fonds neufs pour chaque test ;
- `fonds_actions` en extrait le fonds `FR-ACT-001` : 2 000 titres d'Alpha Industries (120,50 EUR), 50 000 EUR de liquidités, 819 550 EUR d'actif net, seuil de concentration de 35 % ;
- `ordre_achat` est une fixture « fabrique ».

### Étape 4 – Cycle TDD n°3 : valider un ordre

**Rouge.** Écrivez d'abord `src/tests/test_verification.py`.

```python
import pytest

from regles import verifier_ordre

ALPHA = "FR0000000011"      # Alpha Industries : 2 000 titres dans le fonds actions, 120,50 EUR
EPSILON = "CH0000000051"    # Epsilon Pharma : cote en CHF


def test_achat_conforme(fonds_actions, catalogue, ordre_achat):
    assert verifier_ordre(fonds_actions, ordre_achat(quantite=100), catalogue) == []


def test_vente_conforme(fonds_actions, catalogue, ordre_achat):
    ordre = ordre_achat(quantite=500, sens="VENTE")
    assert verifier_ordre(fonds_actions, ordre, catalogue) == []


def test_vente_superieure_a_la_position(fonds_actions, catalogue, ordre_achat):
    ordre = ordre_achat(quantite=5000, sens="VENTE")
    assert verifier_ordre(fonds_actions, ordre, catalogue) == ["Position insuffisante : 5000 > 2000"]


def test_achat_depassant_les_liquidites(fonds_actions, catalogue, ordre_achat):
    violations = verifier_ordre(fonds_actions, ordre_achat(quantite=800), catalogue)
    assert len(violations) == 2                         # liquidites ET concentration
    assert violations[0].startswith("Liquidites insuffisantes")


def test_achat_trop_concentre(fonds_actions, catalogue, ordre_achat):
    violations = verifier_ordre(fonds_actions, ordre_achat(quantite=400), catalogue)
    assert len(violations) == 1
    assert "Concentration" in violations[0]
    assert "35.3%" in violations[0]


def test_isin_inconnu(fonds_actions, catalogue, ordre_achat):
    violations = verifier_ordre(fonds_actions, ordre_achat(isin="XX0000000000"), catalogue)
    assert violations == ["ISIN inconnu : XX0000000000"]


def test_devise_incompatible(fonds_actions, catalogue, ordre_achat):
    violations = verifier_ordre(fonds_actions, ordre_achat(isin=EPSILON), catalogue)
    assert violations == ["Devise CHF incompatible avec le fonds (EUR)"]


@pytest.mark.parametrize(
    "sens, quantite, nb_violations_attendu",
    [
        ("ACHAT", 100, 0),
        ("ACHAT", 400, 1),
        ("ACHAT", 800, 2),
        ("VENTE", 2000, 0),
        ("VENTE", 2001, 1),
    ],
)
def test_scenarios_alpha(fonds_actions, catalogue, ordre_achat, sens, quantite, nb_violations_attendu):
    ordre = ordre_achat(quantite=quantite, sens=sens)
    assert len(verifier_ordre(fonds_actions, ordre, catalogue)) == nb_violations_attendu


def test_seuil_de_concentration_modifiable(monkeypatch, fonds_actions, catalogue, ordre_achat):
    """monkeypatch change le seuil le temps du test, puis le restaure automatiquement."""
    monkeypatch.setattr(type(fonds_actions), "POIDS_MAX_LIGNE", 0.10)
    violations = verifier_ordre(fonds_actions, ordre_achat(quantite=100), catalogue)
    assert any("Concentration" in v for v in violations)
```

Pour voir un échec « pour la bonne raison », commencez par une version minimale qui ne contrôle rien :

```python
def verifier_ordre(fonds, ordre, catalogue):
    return []        # version minimale : fait echouer le test pour la bonne raison
```

Avec seulement le test `test_vente_superieure_a_la_position`, pytest affiche :

```text
F
=================================== FAILURES ===================================
_____________________ test_vente_superieure_a_la_position ______________________

fonds_actions = FondsActions('FR-ACT-001', 'Fonds Actions Europe', VL=81.95 EUR)
catalogue = <catalogue.Catalogue object at 0x7f...>
ordre_achat = <function ordre_achat.<locals>._creer at 0x7f...>

    def test_vente_superieure_a_la_position(fonds_actions, catalogue, ordre_achat):
        ordre = ordre_achat(quantite=5000, sens="VENTE")
>       assert verifier_ordre(fonds_actions, ordre, catalogue) == ["Position insuffisante : 5000 > 2000"]
E       AssertionError: assert [] == ['Position in... 5000 > 2000']
E         
E         Right contains one more item: 'Position insuffisante : 5000 > 2000'
E         Use -v to get more diff

src/tests/test_verification.py:6: AssertionError
=========================== short test summary info ============================
FAILED src/tests/test_verification.py::test_vente_superieure_a_la_position - ...
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
1 failed in 0.05s
```

L'échec dit exactement ce qui manque : la liste est vide au lieu de contenir la violation.

**Vert.** Remplacez le stub par la vraie règle dans `src/regles.py`.

```python
def quantite_detenue(fonds, isin):
    return sum(p.quantite for p in fonds.portefeuille if p.actif.isin == isin)


def verifier_ordre(fonds, ordre, catalogue):
    """Retourne la liste des violations (liste vide = ordre conforme)."""
    if ordre.isin not in catalogue:
        return [f"ISIN inconnu : {ordre.isin}"]
    actif = catalogue[ordre.isin]
    if actif.devise != fonds.devise:
        return [f"Devise {actif.devise} incompatible avec le fonds ({fonds.devise})"]

    violations = []
    montant = actif.valeur_position(ordre.quantite)
    if ordre.sens == "VENTE":
        detenu = quantite_detenue(fonds, ordre.isin)
        if ordre.quantite > detenu:
            violations.append(f"Position insuffisante : {ordre.quantite} > {detenu}")
    else:
        if montant > fonds.liquidites:
            violations.append(f"Liquidites insuffisantes : {montant:,.0f} > {fonds.liquidites:,.0f}")
        valeur_apres = actif.valeur_position(quantite_detenue(fonds, ordre.isin) + ordre.quantite)
        poids = calculer_poids(valeur_apres, fonds.calculer_valorisation())
        if poids > fonds.POIDS_MAX_LIGNE:
            violations.append(
                f"Concentration : {actif.nom} atteindrait {poids:.1%} (> {fonds.POIDS_MAX_LIGNE:.0%})")
    return violations
```

Lancez `pytest -q` avec la suite complète de ce fichier :

```text
.............                                                            [100%]
13 passed in 0.05s
```

Avec `pytest -v src/tests/test_verification.py`, vous voyez chaque cas, y compris les cas paramétrés :

```text
============================= test session starts ==============================
collected 13 items

test_verification.py::test_achat_conforme PASSED          [  7%]
test_verification.py::test_vente_conforme PASSED          [ 15%]
test_verification.py::test_vente_superieure_a_la_position PASSED [ 23%]
test_verification.py::test_achat_depassant_les_liquidites PASSED [ 30%]
test_verification.py::test_achat_trop_concentre PASSED    [ 38%]
test_verification.py::test_isin_inconnu PASSED            [ 46%]
test_verification.py::test_devise_incompatible PASSED     [ 53%]
test_verification.py::test_scenarios_alpha[ACHAT-100-0] PASSED [ 61%]
test_verification.py::test_scenarios_alpha[ACHAT-400-1] PASSED [ 69%]
test_verification.py::test_scenarios_alpha[ACHAT-800-2] PASSED [ 76%]
test_verification.py::test_scenarios_alpha[VENTE-2000-0] PASSED [ 84%]
test_verification.py::test_scenarios_alpha[VENTE-2001-1] PASSED [ 92%]
test_verification.py::test_seuil_de_concentration_modifiable PASSED [100%]

============================== 13 passed in 0.05s ==============================
```

Points à observer :
- l'achat de 400 titres Alpha coûte 48 200 EUR (assez de liquidités) mais porterait la ligne à 289 200 EUR, soit 35,3 % de l'actif net : seule la règle de concentration est violée ;
- l'achat de 800 titres viole deux règles à la fois (liquidités et concentration) ;
- `monkeypatch.setattr` abaisse le seuil à 10 % pour un seul test, puis le restaure.

**Refactor.** Relisez `verifier_ordre` : `quantite_detenue` est déjà extraite en fonction. Les tests protègent toute modification.

### Étape 5 – Cycle TDD n°4 : valider un rachat

Écrivez `src/tests/test_rachat.py`.

```python
import pytest

from regles import valider_rachat


def test_rachat_accepte(fonds_actions):
    montant = valider_rachat(fonds_actions, 100)
    assert montant == pytest.approx(100 * fonds_actions.valeur_liquidative)
    assert montant < fonds_actions.liquidites


@pytest.mark.parametrize(
    "nb_parts, message",
    [
        (0, "strictement positif"),
        (-5, "strictement positif"),
        (20_000, "superieures aux parts en circulation"),
        (1_000, "Liquidites insuffisantes"),
    ],
    ids=["zero", "negatif", "plus_que_les_parts", "plus_que_les_liquidites"],
)
def test_rachat_refuse(fonds_actions, nb_parts, message):
    with pytest.raises(ValueError, match=message):
        valider_rachat(fonds_actions, nb_parts)
```

Ajoutez à `src/regles.py` :

```python
def valider_rachat(fonds, nb_parts):
    """Retourne le montant du rachat, ou leve ValueError s'il est impossible."""
    if nb_parts <= 0:
        raise ValueError("Le nombre de parts doit etre strictement positif")
    if nb_parts > fonds.nb_parts:
        raise ValueError("Parts a racheter superieures aux parts en circulation")
    montant = nb_parts * fonds.valeur_liquidative
    if montant > fonds.liquidites:
        raise ValueError(
            f"Liquidites insuffisantes pour le rachat ({montant:,.0f} > {fonds.liquidites:,.0f})")
    return montant
```

```text
.....                                                                    [100%]
5 passed in 0.05s
```

Un rachat de 1 000 parts vaut environ 81 955 EUR pour 50 000 EUR de liquidités : il est refusé. Un rachat de 100 parts (environ 8 196 EUR) est accepté.

### Étape 6 – Cycle TDD n°5 : le service avec un mock

Écrivez `src/tests/test_service.py`.

```python
from unittest.mock import Mock

from regles import ServiceConformite


def creer_service(fonds, catalogue, notifier):
    return ServiceConformite(fonds, catalogue, notifier)


def test_ordre_conforme_ne_declenche_aucune_alerte(fonds_actions, catalogue, ordre_achat):
    notifier = Mock(spec=["alerter"])        # spec : seul "alerter" existe sur ce faux objet
    service = creer_service(fonds_actions, catalogue, notifier)

    assert service.traiter(ordre_achat(quantite=100)) is True
    notifier.alerter.assert_not_called()


def test_ordre_non_conforme_declenche_une_alerte(fonds_actions, catalogue, ordre_achat):
    notifier = Mock(spec=["alerter"])
    service = creer_service(fonds_actions, catalogue, notifier)

    assert service.traiter(ordre_achat(quantite=400)) is False

    notifier.alerter.assert_called_once()
    code_fonds, violations = notifier.alerter.call_args.args
    assert code_fonds == "FR-ACT-001"
    assert "Concentration" in violations[0]


def test_panne_de_notification_ne_bloque_pas_le_controle(fonds_actions, catalogue, ordre_achat):
    notifier = Mock(spec=["alerter"])
    notifier.alerter.side_effect = ConnectionError("serveur de messagerie indisponible")
    service = creer_service(fonds_actions, catalogue, notifier)

    assert service.traiter(ordre_achat(quantite=400)) is False
    assert service.echecs_notification == 1
```

Ajoutez à `src/regles.py` :

```python
class ServiceConformite:
    """Controle les ordres et previent un destinataire (notifier) en cas de violation.
    Le notifier est INJECTE : en test, on le remplace par un faux (mock)."""

    def __init__(self, fonds, catalogue, notifier):
        self.fonds = fonds
        self.catalogue = catalogue
        self.notifier = notifier
        self.echecs_notification = 0

    def traiter(self, ordre):
        violations = verifier_ordre(self.fonds, ordre, self.catalogue)
        if not violations:
            return True
        try:
            self.notifier.alerter(self.fonds.code, violations)
        except ConnectionError:
            self.echecs_notification += 1          # l'echec d'envoi ne bloque pas le controle
        return False
```

```text
...                                                                      [100%]
3 passed in 0.05s
```

Le test n'envoie aucun message réel : `Mock(spec=["alerter"])` remplace le destinataire et enregistre les appels. `side_effect` simule une panne de messagerie : le service doit alors compter l'échec sans bloquer le contrôle.

### Étape 7 – Suite complète et couverture

Lancez tous les tests de votre dossier, puis ceux de la solution de référence :

```bash
pytest -q
pytest -q solution/tests
```

```text
..................................                                       [100%]
34 passed in 0.05s
```

Pour mesurer la couverture avec `pytest-cov` :

```bash
pytest solution/tests --cov=regles --cov-report=term-missing
```

La suite de référence exécute toutes les lignes de `regles.py` (65 lignes exécutables). Si une ligne de votre version n'apparaît pas comme couverte, il manque un test.

---

## 7. Résultats attendus

| Étape | Fichier de tests | Résultat attendu |
|---|---|---|
| 1 | `test_poids.py` | 6 tests passent |
| 2 | `test_ordre.py` | 7 tests passent (13 avec l'étape 1) |
| 4 | `test_verification.py` | 13 tests passent |
| 5 | `test_rachat.py` | 5 tests passent |
| 6 | `test_service.py` | 3 tests passent |
| 7 | suite complète | 34 tests passent |

Les durées affichées par pytest varient d'une exécution à l'autre.

---

## 8. Exercices

Les fichiers de départ sont dans `exercices/` : ce sont des tests à compléter, qui échouent tant que vous ne les avez pas écrits (`pytest.fail("A completer")`). Un `conftest.py` fourni donne les fixtures de l'étape 3. Ils testent le code de votre `src/regles.py`. Les corrections sont dans `corrections/` et testent `solution/regles.py`. Lancez-les depuis la racine : `pytest -q exercices/test_ex1_parametrize.py`.

### Exercice 1 – Paramétrer des ordres sur le fonds obligataire

Fichier : `exercices/test_ex1_parametrize.py`. Complétez la table de 5 cas (vente totale, vente excessive, achat concentré, deux achats conformes) et donnez un identifiant à chaque cas.

```text
.....                                                                    [100%]
5 passed in 0.05s
```

### Exercice 2 – Vos propres fixtures

Fichier : `exercices/test_ex2_fixtures.py`. Écrivez les fixtures `fonds_monetaire` et `ordre_mon`, puis deux tests sur le fonds monétaire.

```text
..                                                                       [100%]
2 passed in 0.05s
```

### Exercice 3 – Mocks sur un lot d'ordres

Fichier : `exercices/test_ex3_mock.py`. Traitez trois ordres et vérifiez les résultats, le nombre d'appels du notifier et les arguments de l'un d'eux avec `assert_any_call`.

```text
.                                                                        [100%]
1 passed in 0.05s
```

### Exercice 4 – Un cycle TDD complet

Fichier : `exercices/test_ex4_tdd.py`. Les obligations dont l'émetteur n'est pas investment grade sont interdites à l'achat. Écrivez les trois tests d'abord (rouge), implémentez `verifier_ordre_obligataire` (vert), puis nettoyez (refactor). Le « catalogue » du test est un simple dictionnaire : `verifier_ordre` n'utilise que `in` et `[]`.

```text
...                                                                      [100%]
3 passed in 0.05s
```

---

## 9. Points de contrôle

- [ ] Chaque règle a d'abord été vue en échec avant d'être implémentée.
- [ ] Chaque test vérifie un seul comportement et porte un nom qui le décrit.
- [ ] Les erreurs attendues sont testées avec `pytest.raises(..., match=...)`.
- [ ] Les cas répétitifs sont paramétrés avec des identifiants lisibles.
- [ ] Les fonds utilisés par les tests sont recréés à chaque test (fixture sans scope `session`).
- [ ] Aucun test n'envoie de vrai message : le notifier est un `Mock`.
- [ ] Les sorties de `pytest -q` correspondent à celles de ce document.
