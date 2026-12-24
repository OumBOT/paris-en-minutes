"""Réduit les exports bruts d'IDFM aux seuls champs utiles (étape déjà faite, gardée pour mémoire).

Attend data/_idfm_raw.json et data/_traces_raw.json (métro), data/_idfm_autres.json et
data/_traces_autres.json (autres modes) et data/_paris.json.
La ligne 18 est écartée : IDFM la date du 1er décembre 2026, mais son ouverture
a été repoussée à 2027.
"""
import json
from pathlib import Path

# Les six tronçons du prolongement de la 11 n'ont pas de date dans la source
SANS_DATE = {"11": "2024-06-13"}
D = Path(__file__).resolve().parent.parent / "data"


def ecrire(nom, lignes):
    txt = "[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in lignes) + "\n]\n"
    (D / nom).write_text(txt, "utf8")


gares = json.loads((D / "_idfm_raw.json").read_text("utf8"))
ecrire("source_gares.json", [
    {"zdc": g["id_ref_zdc"], "nom": g["nom_iv"], "ligne": g["indice_lig"], "date": g["date_mise"][:10],
     "lon": round(g["geo_point_2d"]["lon"], 6), "lat": round(g["geo_point_2d"]["lat"], 6)}
    for g in gares if g["indice_lig"] != "18"])
traces = json.loads((D / "_traces_raw.json").read_text("utf8"))["features"]
ecrire("source_traces.json", [
    {"ligne": f["properties"]["indice_lig"], "date": (f["properties"]["date_mes"] or SANS_DATE[f["properties"]["indice_lig"]])[:10],
     "coords": [[round(x, 6), round(y, 6)] for x, y, *_ in f["geometry"]["coordinates"]]}
    for f in traces if f["properties"]["indice_lig"] != "18"])

# Autres modes : les TER ne servent qu'à dater les voies, ils ne sont pas dessinés
MODES = {"RER": "rail", "TRAIN": "rail", "TER": "rail", "TRAMWAY": "tram",
         "NAVETTE": "navette", "VAL": "navette", "CABLE": "navette"}


def code(res):
    res = res.replace("FUNICULAIRE MONTMARTRE", "FUN").replace("FUNICULAIRE MONTMART", "FUN")
    if res.startswith("TER"):
        return "TER"
    return res.replace("RER ", "").replace("TRAIN ", "").replace("TRAM ", "T").replace("CABLE ", "C")


autres = json.loads((D / "_idfm_autres.json").read_text("utf8"))
ecrire("source_gares_autres.json", [
    {"zdc": g["id_ref_zdc"], "nom": g["nom_iv"], "ligne": code(g["res_com"]), "mode": MODES[g["mode"]],
     "date": (g["date_mise"] or "")[:10],
     "lon": round(g["geo_point_2d"]["lon"], 6), "lat": round(g["geo_point_2d"]["lat"], 6)}
    for g in autres])
voies = json.loads((D / "_traces_autres.json").read_text("utf8"))
ecrire("source_traces_autres.json", [
    {"ligne": code(f["properties"]["res_com"]), "mode": MODES[f["properties"]["mode"]],
     "date": (f["properties"]["date_mes"] or "1843-05-09")[:10],
     "coords": [[round(x, 5), round(y, 5)] for x, y, *_ in f["geometry"]["coordinates"]]}
    for f in voies])
paris = json.loads((D / "_paris.json").read_text("utf8"))["geometry"]["coordinates"][0]
# Seine : tracé simplifié, posé à la main de pont en pont
seine = [[2.411, 48.768], [2.418, 48.79], [2.413, 48.808], [2.4105, 48.8155], [2.393, 48.8265],
         [2.3806, 48.8337], [2.3746, 48.838], [2.3654, 48.8449], [2.359, 48.85], [2.349, 48.8553],
         [2.3415, 48.8575], [2.33, 48.8603], [2.3196, 48.8636], [2.3136, 48.8639], [2.3013, 48.8635],
         [2.2925, 48.8597], [2.2875, 48.8557], [2.28, 48.8504], [2.2757, 48.8467], [2.269, 48.8391],
         [2.258, 48.829], [2.235, 48.823], [2.224, 48.831], [2.2235, 48.841], [2.2275, 48.868],
         [2.242, 48.879], [2.251, 48.8855], [2.27, 48.9], [2.285, 48.905], [2.299, 48.911],
         [2.322, 48.922], [2.338, 48.937]]
(D / "source_fond.json").write_text(json.dumps({"paris": paris, "seine": seine}), "utf8")
