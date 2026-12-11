"""Exercice 4 - Condition de course et verrou (threading.Lock)."""
import threading
import time


class Compteur:
    def __init__(self):
        self.valeur = 0
        # TODO 1 : creer un verrou : self._verrou = threading.Lock()

    def incrementer_sans_verrou(self):
        courant = self.valeur
        time.sleep(0)                  # un autre thread peut s'intercaler ici
        self.valeur = courant + 1

    def incrementer_avec_verrou(self):
        # TODO 2 : reprendre le meme code, mais dans un bloc "with self._verrou:"
        pass


def lancer(methode, nb_threads=4, par_thread=200):
    def travail():
        for _ in range(par_thread):
            methode()
    threads = [threading.Thread(target=travail) for _ in range(nb_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


sans, avec = Compteur(), Compteur()
lancer(sans.incrementer_sans_verrou)
lancer(avec.incrementer_avec_verrou)
print("Attendu : 800")
print("Sans verrou exact :", sans.valeur == 800)
print("Avec verrou :", avec.valeur)
