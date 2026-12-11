"""Etat partage entre threads : condition de course et verrou."""
import threading
import time


class Compteur:
    def __init__(self):
        self.valeur = 0
        self._verrou = threading.Lock()

    def incrementer_sans_verrou(self):
        courant = self.valeur            # 1. lecture
        time.sleep(0)                    # 2. un autre thread peut passer ici
        self.valeur = courant + 1        # 3. ecriture : ecrase le travail de l'autre thread

    def incrementer_avec_verrou(self):
        with self._verrou:               # une seule thread a la fois dans ce bloc
            courant = self.valeur
            time.sleep(0)
            self.valeur = courant + 1


def lancer(methode, nb_threads=4, par_thread=200):
    def travail():
        for _ in range(par_thread):
            methode()
    threads = [threading.Thread(target=travail) for _ in range(nb_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
