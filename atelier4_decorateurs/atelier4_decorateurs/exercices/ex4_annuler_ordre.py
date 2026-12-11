import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "base"))
sys.path.insert(0, str(RACINE / "src"))
"""Exercice 4 - Empiler les decorateurs : annuler_ordre.

A faire dans VOTRE src/ordres.py, dans la classe ServiceOrdres :

    # TODO 1 : empiler dans le bon ordre, du plus externe au plus interne :
    #          @audite("ANNULER_ORDRE")   <- externe : enregistre aussi les refus
    #          @log_operation
    #          @exige_droit("passer_ordre")
    def annuler_ordre(self, utilisateur, ordre):
        # TODO 2 : lever ValueError(f"{ordre.id} ne peut plus etre annule") si le statut
        #          n'est ni CREE ni VALIDE
        # TODO 3 : passer le statut a StatutOrdre.ANNULE
"""
from audit import PISTE
from catalogue import Catalogue
from chargement import charger_fonds
from decorateurs import audite, configurer_logs, exige_droit, log_operation
from ordres import Sens, ServiceOrdres, StatutOrdre
from utilisateurs import charger_utilisateurs

DATA = RACINE / "data"
configurer_logs()
cat = Catalogue.depuis_csv(DATA / "catalogue.csv", DATA / "emetteurs.csv")
fonds = charger_fonds(DATA / "fonds.csv", DATA / "positions.csv", cat)
users = charger_utilisateurs(DATA / "utilisateurs.csv")
service = ServiceOrdres(fonds, cat)
gerant, analyste = users["gdupont"], users["aanalyste"]


o = service.creer_ordre(gerant, "FR-ACT-001", "FR0000000011", Sens.ACHAT, 10)
try:
    service.annuler_ordre(analyste, o)
except PermissionError:
    pass
service.annuler_ordre(gerant, o)
print(o.statut.value)
try:
    service.annuler_ordre(gerant, o)
except ValueError as e:
    print(e)
print()
for e in PISTE:
    print(e)
