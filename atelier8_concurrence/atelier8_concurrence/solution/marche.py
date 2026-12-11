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
