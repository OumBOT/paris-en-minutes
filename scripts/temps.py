"""Temps de trajet en transport pour une année donnée.

Version de référence en Python du calcul que la page web refait en JavaScript.
Usage : python scripts/temps.py "Saint-Denis Pleyel" 2026
"""
import heapq
import json
import math
import sys
from pathlib import Path

FICHIER = Path(__file__).resolve().parent.parent / "data" / "reseau.json"

# Hypothèses, constantes de 1836 à aujourd'hui pour n'isoler que l'effet du réseau
MARCHE = 4.5      # km/h
DETOUR = 1.25     # la rue est plus longue que le vol d'oiseau
# km/h, arrêts compris, puis minutes pour rejoindre le quai et attendre
ALLURE = {0: (25, 4), 1: (45, 8), 2: (18, 4), 3: (30, 5)}   # métro, rail, tram, navette
ALLURE_LIGNE = {"14": (40, 4), "T4": (30, 6), "T11": (38, 6), "T12": (32, 6), "T13": (34, 6),
                "T14": (30, 8), "ORLYVAL": (50, 6), "FUN": (8, 3), "C1": (15, 2)}
SORTIR = 1        # min
KX, KY = 73.2, 111.2


def lire(chemin=FICHIER):
    return json.loads(Path(chemin).read_text("utf8"))


def marche(p, q):
    return math.hypot((p[0] - q[0]) * KX, (p[1] - q[1]) * KY) * DETOUR / MARCHE * 60


def quai_ouvert(r, station, ligne, annee):
    for s, l, periodes in r["quais"]:
        if s == station and l == ligne:
            return any(a <= annee <= b for a, b in periodes)
    return True


def allure(code, mode):
    if mode == 0:             # le Nord-Sud avait aussi ses lignes A et B
        return ALLURE_LIGNE["14"] if code == "14" else ALLURE[0]
    if code in "ABCDE":
        return 45, 6      # un RER passe plus souvent qu'un train
    return ALLURE_LIGNE.get(code, ALLURE[mode])


def temps(r, depart, annee, modes=(0, 1, 2, 3)):
    """Minutes depuis `depart` (indice) vers toutes les stations, à pied ou en transport."""
    st = [s[1:] for s in r["stations"]]
    n = len(st)
    adj = {i: [] for i in range(n)}
    for a, b, code, ligne, de, a_, d, sens, mode in r["aretes"]:
        if mode not in modes or not de <= annee <= a_:
            continue
        vitesse, entrer = allure(code, mode)
        qa, qb = (a, mode, code), (b, mode, code)
        for s, q in ((a, qa), (b, qb)):
            if q not in adj:
                adj[q] = []
                # Un quai fermé laisse passer les trains, sans montée ni descente
                if quai_ouvert(r, s, ligne, annee):
                    adj[s].append((q, entrer))
                    adj[q].append((s, SORTIR))
        m = d / vitesse * 60
        adj[qa].append((qb, m))
        if not sens:
            adj[qb].append((qa, m))
    best, tas, k = {depart: 0.0}, [(0.0, 0, depart)], 0
    while tas:
        t, _, u = heapq.heappop(tas)
        if t > best[u]:
            continue
        voisins = list(adj[u])
        if isinstance(u, int):
            voisins += [(v, marche(st[u], st[v])) for v in range(n) if v != u]
        for v, w in voisins:
            if t + w < best.get(v, math.inf):
                best[v] = t + w
                k += 1
                heapq.heappush(tas, (t + w, k, v))
    return [best[i] for i in range(n)]


if __name__ == "__main__":
    r = lire()
    noms = [s[0] for s in r["stations"]]
    nom, an = sys.argv[1], int(sys.argv[2])
    t = temps(r, noms.index(nom), an)
    for i in sorted(range(len(t)), key=t.__getitem__)[:15]:
        print(f"{t[i]:5.1f} min  {noms[i]}")
    print(f"Moyenne : {sum(t) / len(t):.1f} min")
