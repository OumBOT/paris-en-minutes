import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))
import temps as T  # noqa: E402

R = T.lire()
NOMS = [s[0] for s in R["stations"]]
I = {n: i for i, n in enumerate(NOMS)}


def lignes(annee, mode=0):
    return {e[2] for e in R["aretes"] if e[8] == mode and e[4] <= annee <= e[5]}


def test_stations():
    assert len(NOMS) == len(set(NOMS)) == 969
    metro = {i for e in R["aretes"] if e[8] == 0 and e[5] == R["fin"] for i in e[:2]}
    assert len(metro) == 321


def test_reseau_connexe_sauf_le_funiculaire():
    voisins = {i: set() for i in range(len(NOMS))}
    for e in R["aretes"]:
        if e[5] == R["fin"]:
            voisins[e[0]].add(e[1])
            voisins[e[1]].add(e[0])
    vus, pile = {0}, [0]
    while pile:
        for v in voisins[pile.pop()] - vus:
            vus.add(v)
            pile.append(v)
    assert all("Funiculaire" in NOMS[i] for i in set(voisins) - vus)


@pytest.mark.parametrize("annee,attendu", [
    (1899, set()),
    (1900, {"1", "2", "2S"}),
    (1911, {"1", "2", "3", "4", "5", "6", "7", "A", "B"}),
    (1977, {"1", "2", "3", "3bis", "4", "5", "6", "7", "7bis", "8", "9", "10", "11", "12", "13"}),
])
def test_lignes_en_service(annee, attendu):
    assert lignes(annee) == attendu


def test_echanges_de_lignes():
    def exploitant(a, b, an):
        return {e[2] for e in R["aretes"] if {e[0], e[1]} == {I[a], I[b]} and e[4] <= an <= e[5]}
    assert exploitant("Nation", "Picpus", 1909) == {"6"}
    assert exploitant("Kléber", "Boissière", 1920) == {"5"}
    assert exploitant("Varenne", "Invalides", 1930) == {"10"}
    assert exploitant("Varenne", "Invalides", 1950) == {"14a"}
    assert exploitant("Varenne", "Invalides", 1980) == {"13"}


def test_quai_ferme():
    assert T.quai_ouvert(R, I["Cluny-La Sorbonne"], "10", 1935)
    assert not T.quai_ouvert(R, I["Cluny-La Sorbonne"], "10", 1960)
    assert T.quai_ouvert(R, I["Cluny-La Sorbonne"], "10", 1990)


def test_rer():
    assert not lignes(1976, 1) & set("ABCDE")
    assert lignes(1977, 1) & set("ABCDE") == {"A", "B"}
    assert lignes(1999, 1) >= set("ABCDE")


def test_trams():
    assert lignes(1991, 2) == set()
    assert lignes(1992, 2) == {"T1"}
    assert len(lignes(2026, 2)) == 15


def test_le_d_sud_est_plus_vieux_que_le_rer():
    def exploitant(an):
        return {e[2] for e in R["aretes"] if {e[0], e[1]} == {I["Brunoy"], I["Yerres"]} and e[4] <= an <= e[5]}
    assert exploitant(1848) == set()
    assert exploitant(1900) == {"tD"}
    assert exploitant(2000) == {"D"}


def test_filtrer_un_mode_ne_raccourcit_jamais_un_trajet():
    tout = T.temps(R, I["Châtelet"], 2026)
    metro = T.temps(R, I["Châtelet"], 2026, modes=(0,))
    assert all(a <= b + 1e-9 for a, b in zip(tout, metro))


def test_avant_le_train_tout_est_a_pied():
    d = I["Châtelet"]
    o = R["stations"][d][1:]
    for t, s in zip(T.temps(R, d, 1836), R["stations"]):
        assert t == pytest.approx(T.marche(o, s[1:]))


@pytest.mark.skipif(not shutil.which("node"), reason="Node absent")
def test_python_et_javascript_donnent_les_memes_temps():
    cas = [(I["Châtelet"], 1850), (I["Melun"], 2010), (I["Saint-Denis Pleyel"], 1931), (I["Balard"], 1985), (I["Danube"], 2026)]
    js = ("const M=require('./js/moteur.js').creer(require('./data/reseau.json'));"
          f"console.log(JSON.stringify({json.dumps(cas)}.map(c=>[...M.temps(...c)])))")
    sortie = json.loads(subprocess.check_output(["node", "-e", js], cwd=RACINE))
    for (d, an), t in zip(cas, sortie):
        assert t == pytest.approx(T.temps(R, d, an), abs=1e-6)
