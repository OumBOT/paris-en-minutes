# Paris en minutes

La carte des transports parisiens de 1836 à aujourd'hui, où la distance au centre est un **temps de trajet**. À chaque ouverture de ligne, la ville se contracte.

![Paris se contracte de 1836 à 2026](docs/apercu.gif)

Métro, RER, trains, tramways, Orlyval, CDGVAL, funiculaire et téléphérique C1 : 969 stations, à afficher mode par mode. Au départ de Châtelet, rejoindre une station à moins de 15 km demandait en moyenne 114 minutes à pied en 1836. Il en faut 27 en 2026.

## Essayer

**En ligne** : https://oumbot.github.io/paris-en-minutes/

**En local** : ouvrez `index.html` dans un navigateur, il n'y a rien à installer.

- Touchez une station, ou choisissez-la dans la liste, pour en faire le point de départ.
- Faites glisser la frise pour changer d'année, ou lancez la lecture.
- Affichez ou masquez le métro, le RER et les trains, les trams et les navettes.

## Comment ça marche

1. `scripts/construire.py` associe chaque tronçon de voie à ses deux stations, mesure sa longueur et lui donne ses dates.
2. `js/moteur.js` construit le réseau de l'année choisie et calcule le trajet le plus rapide vers chaque station avec Dijkstra, transports et marche combinés.
3. `js/carte.js` garde la direction réelle de chaque lieu et remplace sa distance par ce temps. Le contour de Paris suit la même règle.

### Le piège des dates

Île-de-France Mobilités date chaque tronçon selon son **service actuel**, ce qui cache deux histoires.

- **Le métro a échangé ses tronçons.** L'est de la ligne 6 est daté de 1942 alors qu'il a ouvert en 1909, et la ligne 13 réunit une ligne du Nord-Sud, un bout de la 10 et une première ligne 14. Voir `scripts/historique.py`.
- **Le RER a repris de vieilles voies.** Le sud du RER D est daté de 1995, mais les trains y roulent depuis 1849. `scripts/rail.py` retrouve la date des rails grâce aux trains qui les partagent, et complète à la main là où il n'y en a pas.

## Hypothèses

| Mode | Vitesse, arrêts compris | Accès et attente |
| --- | --- | --- |
| Métro | 25 km/h, 40 sur la 14 actuelle | 4 min |
| RER | 45 km/h | 6 min |
| Train | 45 km/h | 8 min |
| Tramway | 18 km/h, 30 à 38 sur les trams-trains | 4 à 8 min |
| Orlyval, CDGVAL | 50 et 30 km/h | 6 et 5 min |
| Funiculaire, C1 | 8 et 15 km/h | 3 et 2 min |
| Marche | 4,5 km/h, avec un détour de 25 % | |

Ce sont des estimations fondées sur le service d'aujourd'hui, constantes sur toute la période : la carte montre l'effet du réseau, pas celui des trains plus rapides ou plus fréquents. Un train de 1850 était bien plus rare et plus lent.

## Limites

- Pas de bus : il n'existe pas, à ma connaissance, d'historique ouvert de leurs lignes.
- Les tramways disparus dans les années 1930, la Petite Ceinture, les stations fantômes et les fermetures de guerre sont absents.
- La ligne 18 est absente : la source la date du 1er décembre 2026, mais son ouverture a été repoussée à 2027.
- Les dates des trains du XIXe siècle viennent d'IDFM et de quelques repères généraux. Elles ont été moins vérifiées que celles du métro.
- Les stations sont à leur emplacement actuel et portent leur nom actuel. La Seine est un tracé simplifié.
- Chaque année décrit le réseau au 31 décembre.

## Organisation

```
index.html                   la page
js/moteur.js                 calcul des temps de trajet
js/carte.js                  dessin et interactions
data/source_*.json           données ouvertes, réduites aux champs utiles
data/reseau.json, .js        réseau daté, produit par les scripts
scripts/construire.py        assemble le réseau
scripts/historique.py        corrections de dates du métro, événements
scripts/rail.py              RER, trains, trams, navettes
scripts/temps.py             calcul de référence en Python
scripts/preparer_sources.py  réduction des exports bruts d'IDFM (exports non fournis)
tests/                       tests du réseau et des temps
```

## Développement

```bash
python scripts/construire.py                       # régénère data/reseau.json et reseau.js
python scripts/temps.py "Saint-Denis Pleyel" 2026  # les 15 stations les plus proches
pip install pytest && pytest                       # compare aussi Python et JavaScript, si Node est installé
```

Les scripts n'utilisent que la bibliothèque standard de Python.

## Sources et licences

- Stations et tracés : [Île-de-France Mobilités](https://data.iledefrance-mobilites.fr/), Licence Ouverte 2.0
- Dates corrigées : chronologies du [métro](https://fr.wikipedia.org/wiki/Chronologie_du_m%C3%A9tro_de_Paris), du [RER](https://fr.wikipedia.org/wiki/Chronologie_du_r%C3%A9seau_express_r%C3%A9gional_d%27%C3%8Ele-de-France) et du [tramway](https://fr.wikipedia.org/wiki/Chronologie_du_tramway_d%27%C3%8Ele-de-France), Wikipédia, CC BY-SA 4.0
- Contour de Paris : [france-geojson](https://github.com/gregoiredavid/france-geojson)
- Code : licence MIT
