"""Mini profileur ligne a ligne (equivalent pedagogique de line_profiler, bibliotheque standard seule).

Usage :
    profil = ProfilLignes(ma_fonction)
    with profil:
        ma_fonction(...)
    profil.rapport()
"""
import linecache
import sys
from collections import defaultdict
from time import perf_counter


class ProfilLignes:
    def __init__(self, *fonctions):
        self.codes = {f.__code__: f for f in fonctions}
        self.passages = defaultdict(int)        # {(code, ligne): nombre d'executions}
        self.temps = defaultdict(float)         # {(code, ligne): secondes}
        self._precedent = {}                    # {frame: (code, ligne, instant)}

    def _global(self, frame, event, arg):
        if event == "call" and frame.f_code in self.codes:
            self._precedent[frame] = None
            return self._local
        return None

    def _local(self, frame, event, arg):
        maintenant = perf_counter()
        precedent = self._precedent.get(frame)
        if precedent is not None:                             # temps passe sur la ligne precedente
            code, ligne, debut = precedent
            self.temps[(code, ligne)] += maintenant - debut
        if event == "line":
            cle = (frame.f_code, frame.f_lineno)
            self.passages[cle] += 1
            self._precedent[frame] = (frame.f_code, frame.f_lineno, perf_counter())
        elif event == "return":
            self._precedent.pop(frame, None)
        return self._local

    def __enter__(self):
        sys.settrace(self._global)
        return self

    def __exit__(self, *exc):
        sys.settrace(None)
        return False

    def rapport(self, limite=12):
        total = sum(self.temps.values()) or 1.0
        lignes = sorted(self.temps.items(), key=lambda kv: kv[1], reverse=True)[:limite]
        print(f"{'Ligne':>5} {'Passages':>9} {'Temps (s)':>10} {'% total':>8}  Code")
        for (code, ligne), duree in sorted(lignes, key=lambda kv: kv[0][1]):
            source = linecache.getline(code.co_filename, ligne).strip()
            print(f"{ligne:>5} {self.passages[(code, ligne)]:>9} {duree:>10.3f} {100 * duree / total:>7.1f}%  {source[:70]}")
