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
