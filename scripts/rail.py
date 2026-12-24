"""RER, trains, tramways, Orlyval, CDGVAL, funiculaire et câble.

IDFM découpe les voies en morceaux qui ne s'arrêtent pas toujours à une gare de
la ligne. On reconstitue donc un graphe des voies, puis on relie chaque gare à
la suivante.

Le rail existait bien avant le RER. Quand un tronçon porte la date du RER, on
cherche la date de la voie (trains qui l'empruntent, ou PHYSIQUE ci-dessous).
Avant son RER, un tronçon est exploité sous un code « train » (tA, tB, tC, tD, tE).
"""
import json
import math
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
KX, KY = 73.2, 111.2


def km(a, b):
    return math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY)


# Couleurs officielles publiées par IDFM
COULEURS = {"U": "#b6134c", "C": "#ffcc30", "L": "#c4a4cc", "A": "#eb2132", "H": "#84653d", "J": "#cec73d", "P": "#f58f53", "R": "#f49fb3", "D": "#008b5b", "B": "#5091cb", "E": "#b94e9a", "ORLYVAL": "#5ec5ed", "V": "#9f9825", "T2": "#a0006e", "T1": "#0055c8", "T7": "#6e491e", "T6": "#ff0000", "T8": "#6e6e00", "T3a": "#ff5a00", "T3b": "#00643c", "T5": "#640082", "T11": "#ff5a00", "T4": "#dc9600", "K": "#9b9842", "N": "#00b297", "T9": "#3c91dc", "T13": "#8d653d", "T10": "#6e6e00", "T12": "#a50034", "C1": "#3c91dc", "CDGVAL": "#5cc5ed", "T14": "#00a092", "FUN": "#afafaf"}

# Dates de service d'IDFM à ne pas prendre pour des dates de voie
SERVICE = {"A": {1972, 1988, 1989}, "D": {1995}, "E": {1999, 2003}}

# Voies que les trains actuels ne permettent pas de dater : (ligne, gares, année)
PHYSIQUE = [
    ("A", ["Nanterre-Université", "Nanterre-Ville", "Rueil-Malmaison", "Châtou-Croissy",
           "Le Vésinet-Centre", "Le Vésinet-Le Pecq"], 1837),
    ("A", ["Le Vésinet-Le Pecq", "Saint-Germain-en-Laye"], 1847),
    ("B", ["Denfert-Rochereau", "Port Royal", "Luxembourg"], 1895),
    ("D", ["Gare de Lyon", "Maisons-Alfort-Alfortville"], 1849),
    ("D", ["Villeneuve-Saint-Georges", "Vigneux-sur-Seine", "Juvisy"], 1863),
    ("D", ["Juvisy", "Viry-Châtillon", "Ris-Orangis", "Grand-Bourg", "Évry",
           "Corbeil-Essonnes"], 1840),
    ("D", ["Viry-Châtillon", "Grigny-Centre"], 1974),
    ("D", ["Grigny-Centre", "Orangis-Bois de l'Epine", "Évry Courcouronnes", "Le Bras-de-Fer",
           "Corbeil-Essonnes"], 1974),
    ("D", ["Corbeil-Essonnes", "Moulin-Galant", "Mennecy", "Ballancourt", "La Ferté-Alais",
           "Boutigny", "Maisse"], 1865),
    ("D", ["Maisse", "Buno-Gironville", "Boigneville", "Malesherbes (gare)"], 1867),
    ("D", ["Corbeil-Essonnes", "Essonnes-Robinson", "Villabé", "Le Plessis-Chenet",
           "Le Coudray-Montceaux", "Saint-Fargeau (gare)", "Ponthierry-Pringy",
           "Boissise-le-Roi", "Vosves", "Melun"], 1897),
    ("D", ["Gare de Lyon", "Châtelet-Les Halles"], 1995),
    ("E", ["Rosa Parks", "Pantin"], 1999),
]

# Liaisons disparues : (gares, code, mode, début, fin)
DISPARUES = [
    (["Bastille", "Vincennes"], "tA", "rail", 1859, 1968),
    (["Saint-Lazare", "Asnières-sur-Seine", "La Garenne-Colombes", "Nanterre-Université"],
     "tA", "rail", 1837, 1971),
    (["Gare de l'Est", "Pantin"], "tE", "rail", 1849, 1998),
    (["Saint-Lazare", "Pereire-Levallois"], "tC", "rail", 1854, 1984),
    (["Massy-Palaiseau", "Longjumeau", "Gravigny-Balizy", "Petit-Vaux", "Savigny-sur-Orge"],
     "tC", "rail", 1886, 1978),
    (["Massy-Palaiseau", "Longjumeau", "Gravigny-Balizy", "Petit-Vaux", "Savigny-sur-Orge"],
     "C", "rail", 1979, 2022),
]
# Tramways qui ont repris les voies d'un train : ligne -> (code, début, fin)
RECONVERTIES = {"T14": ("P", 1902, 2024), "T4": ("P", 1875, 2003), "T2": ("L", 1889, 1992)}
T2_ANCIEN = 2.266   # longitude d'Issy : le train n'allait pas à Porte de Versailles


def codes(ligne, debut, date, milieu):
    """Exploitants successifs d'un tronçon : [(code, première année, dernière)]."""
    lon, lat = milieu
    if ligne == "A":
        rer, fin = max(1977, date), None
    elif ligne == "B":
        rer, fin = max(1981 if lat > 48.88 else 1977, date), None
    elif ligne == "C":
        nord = lat > 48.875 or (lat > 48.853 and lon < 2.2895)
        rer, fin = (1988, 1984) if nord else (1979, None)
        if 48.853 < lat < 48.8605 and lon < 2.2895 and debut == 1900:
            fin = 1923   # Boulainvilliers a fermé en 1924, jusqu'au RER
        if nord and lat > 48.93:
            fin = None
    elif ligne == "D":
        rer, fin = (1987 if lat > 48.86 else 1995), None
    elif ligne == "E":
        rer, fin = max(1999, date), None
    elif ligne == "U":
        return [("U", 1995, None)]
    elif ligne == "V":
        return [("tC", debut, 1978), ("C", 1979, 2022), ("V", 2023, None)]
    else:
        return [(ligne, debut, None)]
    if debut >= rer:
        return [(ligne, debut, None)]
    return [("t" + ligne, debut, fin or rer - 1), (ligne, rer, None)]


def graphe(pieces):
    """Sommets = tous les points des voies. Les bouts à moins de 60 m sont raccordés."""
    ids, pts, adj = {}, [], defaultdict(dict)

    def sommet(p):
        k = tuple(p)
        if k not in ids:
            ids[k] = len(pts)
            pts.append(k)
        return ids[k]

    bouts = []
    for d, coords in pieces:
        s = [sommet(p) for p in coords]
        for a, b in zip(s, s[1:]):
            if a != b:
                adj[a][b] = adj[b][a] = (km(pts[a], pts[b]), d)
        bouts += [s[0], s[-1]]
    for i in set(bouts):
        for j in range(len(pts)):
            if i != j and j not in adj[i] and km(pts[i], pts[j]) < 0.06 and j in set(bouts):
                adj[i][j] = adj[j][i] = (km(pts[i], pts[j]), 0)
    return pts, adj


def relier(gares, pieces):
    """{(gare, gare): (km, année)} le long des voies, sans rebroussement."""
    pts, adj = graphe(pieces)
    ancre, pris = {}, set()
    for s, p in gares.items():      # un point de voie par gare, jamais partagé
        ancre[s] = min((i for i in range(len(pts)) if i not in pris), key=lambda i: km(pts[i], p))
        pris.add(ancre[s])
    occupe = {v: s for s, v in ancre.items()}
    sortie = {}
    for s, depart in ancre.items():
        pile = [(depart, None, 0.0, 0)]
        vus = {}
        while pile:
            u, cap, long, an = pile.pop()
            for v, (d, date) in adj[u].items():
                if d > 0.03:
                    n = ((pts[v][0] - pts[u][0]) * KX / d, (pts[v][1] - pts[u][1]) * KY / d)
                    if cap and cap[0] * n[0] + cap[1] * n[1] < -0.3:
                        continue
                else:
                    n = cap
                l2, a2 = long + d, max(an, date)
                if v in occupe:
                    t = occupe[v]
                    if t != s:
                        k = tuple(sorted((s, t)))
                        if k not in sortie or l2 < sortie[k][0]:
                            sortie[k] = (l2, a2)
                elif l2 < vus.get(v, 1e9) - 1e-9 and l2 < 90:
                    vus[v] = l2
                    pile.append((v, n, l2, a2))
    return sortie


def charger(stations, propre):
    """Complète `stations` et renvoie (tronçons, quais à ouverture tardive)."""
    gares = json.loads((DATA / "source_gares_autres.json").read_text("utf8"))
    voies = json.loads((DATA / "source_traces_autres.json").read_text("utf8"))
    metro = set(stations)
    noms = {s["nom"] for s in stations.values()}
    par_ligne, dates, mode = defaultdict(dict), {}, {}
    for g in gares:
        if g["ligne"] == "TER":
            continue
        z, xy = g["zdc"], (g["lon"], g["lat"])
        if z not in stations:
            n = propre(g["nom"])
            stations[z] = {"nom": n + " (gare)" if n in noms else n, "pts": []}
        stations[z]["pts"].append(xy)
        par_ligne[g["ligne"]][z] = xy
        dates[(z, g["ligne"])] = int(g["date"][:4] or 0)
        mode[g["ligne"]] = g["mode"]
    for s in stations.values():
        s["xy"] = [sum(p[i] for p in s["pts"]) / len(s["pts"]) for i in (0, 1)]
    ids = {s["nom"]: z for z, s in stations.items()}

    # Date de la voie : le plus ancien train passant exactement sur le même morceau
    index = defaultdict(list)
    for v in voies:
        if v["mode"] == "rail":
            index[v["ligne"]].append((int(v["date"][:4]), v["coords"][0], v["coords"][-1]))

    def date_voie(v):
        an = int(v["date"][:4])
        if an not in SERVICE.get(v["ligne"], ()):
            return an
        a, b = v["coords"][0], v["coords"][-1]
        for l, liste in index.items():
            if l != v["ligne"]:
                for d, x, y in liste:
                    if min(max(km(a, x), km(b, y)), max(km(a, y), km(b, x))) < 0.15:
                        an = min(an, d)
        return an

    pieces = defaultdict(list)
    for v in voies:
        if v["ligne"] in par_ligne:
            pieces[v["ligne"]].append((date_voie(v), v["coords"], int(v["date"][:4])))

    manuel = {}
    for l, suite, an in PHYSIQUE:
        for x, y in zip(suite, suite[1:]):
            manuel[(l, tuple(sorted((ids[x], ids[y]))))] = an
    servis = set()
    troncons, quais = [], []
    for l, ps in pieces.items():
        rel = relier(par_ligne[l], [(d, c) for d, c, _ in ps])
        service = relier(par_ligne[l], [(d, c) for _, c, d in ps]) if l in SERVICE else rel
        voisin = defaultdict(lambda: 9999)
        for (a, b), (d, an) in rel.items():
            cle = (l, tuple(sorted((a, b))))
            if cle in manuel:
                an = manuel[cle]
                servis.add(cle)
            for z in (a, b):
                voisin[z] = min(voisin[z], an)
            mil = [(stations[a]["xy"][i] + stations[b]["xy"][i]) / 2 for i in (0, 1)]
            date = service.get((a, b), (0, an))[1]
            if l == "A" and date in (1988, 1989) and an < date:
                an = date      # les lignes J et L racontent déjà l'avant-RER ici
            for c, de, a_ in codes(l, an, date, mil):
                if a_ is None or a_ >= de:
                    troncons.append((a, b, c, l, de, a_, d, mode[l]))
            if l in RECONVERTIES:
                c, de, a_ = RECONVERTIES[l]
                na, nb = stations[a]["nom"], stations[b]["nom"]
                ok = {"T14": True,
                      "T2": (max(stations[z]["xy"][0] for z in (a, b)) < T2_ANCIEN
                             and max(stations[z]["xy"][1] for z in (a, b)) < 48.8925),
                      "T4": all(z in T4_TRAIN for z in (na, nb))}[l]
                if ok:
                    troncons.append((a, b, c, "", de, a_, d, "rail"))
        for z in par_ligne[l]:
            an = dates[(z, l)]
            if an and an not in SERVICE.get(l, ()) and an > voisin[z]:
                quais.append((z, l, an))
        if set(par_ligne[l]) - set(voisin):
            print("  non reliées", l, [stations[z]["nom"] for z in set(par_ligne[l]) - set(voisin)])
    for cle in set(manuel) - servis:
        print("  date manuelle sans voie :", cle[0], [stations[z]["nom"] for z in cle[1]])
    for suite, c, m, de, a_ in DISPARUES:
        for x, y in zip(suite, suite[1:]):
            troncons.append((ids[x], ids[y], c, "", de, a_, km(stations[ids[x]]["xy"], stations[ids[y]]["xy"]) * 1.1, m))
    return troncons, quais, metro


T4_TRAIN = {"Bondy", "Aulnay-sous-Bois", "Gargan", "Les Pavillons-sous-Bois", "Allée de la Tour Rendez-Vous",
            "Les Coquetiers", "La Remise à Jorelle", "Lycée Henri Sellier", "L'Abbaye", "Freinville-Sevran",
            "Rougemont-Chanteloup"}
