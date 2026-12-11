"""Exercice 2 - cProfile : trouver la fonction qui coute le plus."""
import cProfile
import pstats


def petit_calcul(n):
    return sum(i * i for i in range(n))


def gros_calcul(n):
    total = 0
    for i in range(n * 10):
        total += i % 7
    return total


def traitement(n):
    petit_calcul(n)
    gros_calcul(n)


def fonction_dominante(fonction, *args):
    """Profile fonction(*args) et retourne (nom, part) de la fonction du programme
    (hors fonction profilee elle-meme et hors builtins) qui a le plus grand temps propre (tottime),
    avec sa part du temps propre total de ces fonctions (entre 0 et 1)."""
    # TODO 1 : creer un cProfile.Profile(), l'activer, appeler fonction(*args), le desactiver
    # TODO 2 : stats = pstats.Stats(profil) ; parcourir stats.stats.items()
    #          cle = (fichier, ligne, nom) ; valeur = (cc, nc, tt, ct, callers) ; tt = temps propre
    # TODO 3 : ne garder que les fonctions dont le nom n'est pas "traitement" et dont le fichier
    #          n'est pas "~" (les builtins sont notes "~"), et genexpr incluses
    # TODO 4 : retourner (nom de la plus couteuse, sa part du total)
    pass


nom, part = fonction_dominante(traitement, 200_000)
print(nom)
print("part dominante > 50 % :", part > 0.5)
