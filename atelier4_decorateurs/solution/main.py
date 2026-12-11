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
