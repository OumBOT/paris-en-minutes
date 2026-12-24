"""Construit data/reseau.json à partir des données ouvertes d'IDFM.

Usage : python scripts/construire.py
"""
import heapq
import json
import math
import re
from collections import defaultdict
from pathlib import Path

import historique as H
import rail

DATA = Path(__file__).resolve().parent.parent / "data"
FIN = 2026
MODES = ["metro", "rail", "tram", "navette"]
KX, KY = 73.2, 111.2  # km par degré à la latitude de Paris


def km(a, b):
    return math.hypot((a[0] - b[0]) * KX, (a[1] - b[1]) * KY)


def propre(nom):
    nom = re.sub(r"[\u200b\u00a0]", " ", nom).strip().replace("’", "'").replace("–", "-")
    nom = re.sub(r"\s*-\s*", lambda m: " - " if " " in m.group() else "-", nom)
    return "Montparnasse-Bienvenüe" if nom.startswith("Montparnasse") else nom


def charger():
    gares = [g for g in json.loads((DATA / "source_gares.json").read_text("utf8"))]
    traces = json.loads((DATA / "source_traces.json").read_text("utf8"))
    stations, quais = {}, defaultdict(dict)
    for g in gares:
        sid, xy = g["zdc"], (g["lon"], g["lat"])
        s = stations.setdefault(sid, {"nom": propre(g["nom"]), "pts": []})
        s["pts"].append(xy)
        quais[g["ligne"]][sid] = xy
    for s in stations.values():
        s["xy"] = [sum(p[i] for p in s["pts"]) / len(s["pts"]) for i in (0, 1)]
    return stations, quais, traces


def distances_ligne(quais, traces):
    """Distance le long des voies entre deux quais d'une même ligne, en km."""
    noeuds, adj = [], defaultdict(list)

    def noeud(p):
        for i, q in enumerate(noeuds):
            if km(p, q) < 0.012:
                return i
        noeuds.append(p)
        return len(noeuds) - 1

    for coords in traces:
        long = sum(km(a, b) for a, b in zip(coords, coords[1:]))
        a, b = noeud(coords[0]), noeud(coords[-1])
        adj[a].append((b, long))
        adj[b].append((a, long))
    ancre = {s: min(range(len(noeuds)), key=lambda i: km(noeuds[i], p)) for s, p in quais.items()}

    def distance(s, t):
        but, vu, tas = ancre[t], set(), [(0, ancre[s])]
        while tas:
            d, u = heapq.heappop(tas)
            if u == but:
                return max(d, km(quais[s], quais[t]))
            if u in vu:
                continue
            vu.add(u)
            for v, w in adj[u]:
                heapq.heappush(tas, (d + w, v))
        return km(quais[s], quais[t]) * 1.1

    return distance


def construire():
    stations, quais, traces = charger()
    ferres, tardifs, _ = rail.charger(stations, propre)
    ids = {s["nom"]: sid for sid, s in stations.items()}
    par_ligne = defaultdict(list)
    for t in traces:
        par_ligne[t["ligne"]].append(t)
    dist = {l: distances_ligne(quais[l], [t["coords"] for t in ts]) for l, ts in par_ligne.items()}

    aretes = {}  # (ligne, a, b, sens unique) -> (début, fin, exploitants)
    boucles = {(l, sid) for l, noms, *_ in H.BOUCLES for sid in (ids[n] for n in noms)}

    def ajouter(ligne, a, b, sens, debut, fin, expl):
        aretes[(ligne, a, b, sens)] = (debut, fin, expl)

    # 1. Tronçons d'IDFM, avec leur date
    for ligne, ts in par_ligne.items():
        for t in ts:
            a, b = (min(quais[ligne], key=lambda s: km(quais[ligne][s], p))
                    for p in (t["coords"][0], t["coords"][-1]))
            if a == b or ((ligne, a) in boucles and (ligne, b) in boucles):
                continue
            if ligne == "10" and "Boulogne - Jean Jaurès" in (stations[a]["nom"], stations[b]["nom"]) \
                    and "Porte d'Auteuil" in (stations[a]["nom"], stations[b]["nom"]):
                continue
            a, b = sorted((a, b))
            ajouter(ligne, a, b, False, int(t["date"][:4]), None, [(ligne, int(t["date"][:4]))])

    # 2. Corrections historiques
    corriges = set()
    for ligne, noms, debut, expl in H.TRONCONS:
        for x, y in zip(noms, noms[1:]):
            a, b = sorted((ids[x], ids[y]))
            cle = (ligne, a, b, False)
            if cle not in aretes:
                raise SystemExit(f"Tronçon inconnu : {ligne} {x} / {y}")
            corriges.add(cle)
            ajouter(*cle, debut, None, expl)
    for ligne, noms, debut, expl in H.BOUCLES:
        for x, y in zip(noms, noms[1:]):
            ajouter(ligne, ids[x], ids[y], True, debut, None, expl)
    for ligne, x, y, sens, debut, fin, expl in H.SPECIAUX:
        ajouter(ligne, ids[x], ids[y], sens, debut, fin, expl)

    # 3. Périodes d'exploitation, une entrée par changement de ligne
    ordre = sorted(stations, key=lambda s: stations[s]["nom"])
    rang = {s: i for i, s in enumerate(ordre)}
    sortie = []
    for (ligne, a, b, sens), (debut, fin, expl) in aretes.items():
        if a in quais[ligne] and b in quais[ligne]:
            d = dist[ligne](a, b)
        else:
            d = km(stations[a]["xy"], stations[b]["xy"]) * 1.1
        for i, (code, de) in enumerate(expl):
            a_ = expl[i + 1][1] - 1 if i + 1 < len(expl) else (fin or FIN)
            sortie.append([rang[a], rang[b], code, ligne, de, a_, round(d, 3), int(sens), 0])
    for a, b, code, ligne, de, a_, d, m in ferres:
        sortie.append([rang[a], rang[b], code, ligne, de, a_ or FIN, round(d, 3), 0, MODES.index(m)])
    sortie.sort(key=lambda e: (e[4], e[3], e[0], e[1]))

    fermes = []
    for nom, ligne, periodes in H.QUAIS:
        fermes.append([rang[ids[nom]], ligne, [[a, b or FIN] for a, b in periodes]])

    for z, ligne, an in tardifs:
        fermes.append([rang[z], ligne, [[an, FIN]]])

    fond = json.loads((DATA / "source_fond.json").read_text("utf8"))
    res = {
        "fin": FIN,
        "stations": [[stations[s]["nom"], *[round(v, 5) for v in stations[s]["xy"]]] for s in ordre],
        "aretes": sortie,
        "quais": fermes,
        "modes": MODES,
        "couleurs": rail.COULEURS,
        "anciennes": H.ANCIENNES,
        "evenements": dict(sorted({**H.EVENEMENTS, **H.EVENEMENTS_TOUS_MODES}.items())),
        **fond,
    }
    txt = json.dumps(res, ensure_ascii=False, separators=(",", ":"))
    (DATA / "reseau.json").write_text(txt, "utf8")
    # Même contenu en script, pour que la page s'ouvre aussi d'un double-clic
    (DATA / "reseau.js").write_text(f"window.RESEAU={txt};\n", "utf8")
    print(f"{len(ordre)} stations, {len(sortie)} tronçons datés, {len(corriges)} datés à la main")
    return res


if __name__ == "__main__":
    construire()
