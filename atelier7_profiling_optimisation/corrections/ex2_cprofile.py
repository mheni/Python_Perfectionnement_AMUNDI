"""Exercice 2 - cProfile (correction)."""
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
    profil = cProfile.Profile()
    profil.enable()
    fonction(*args)
    profil.disable()
    candidats = {}
    for (fichier, ligne, nom), (cc, nc, tt, ct, callers) in pstats.Stats(profil).stats.items():
        if nom != fonction.__name__ and fichier != "~":
            candidats[nom] = candidats.get(nom, 0) + tt
    total = sum(candidats.values())
    nom_max = max(candidats, key=candidats.get)
    return nom_max, candidats[nom_max] / total


nom, part = fonction_dominante(traitement, 200_000)
print(nom)
print("part dominante > 50 % :", part > 0.5)
