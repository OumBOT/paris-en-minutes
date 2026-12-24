"""Corrections historiques appliquées aux données ouvertes d'IDFM.

IDFM date chaque tronçon selon sa ligne ACTUELLE. Or des tronçons ont changé
de ligne : l'est de la 6 est daté de 1942 alors qu'il a ouvert en 1909.
Source : « Chronologie du métro de Paris », Wikipédia (CC BY-SA 4.0).

Convention : une année décrit le réseau au 31 décembre.
"""

# Codes des anciennes lignes. "14a" est la ligne 14 de 1937 à 1976, sans
# rapport avec la 14 actuelle.
ANCIENNES = {"2S": "2 Sud", "A": "A (Nord-Sud)", "B": "B (Nord-Sud)", "14a": "14 (ancienne)"}

# (ligne actuelle, stations consécutives, année d'ouverture,
#  [(ligne exploitante, première année), ...])
TRONCONS = [
    # Ligne 6 : 2 Sud, puis 5, puis 6
    ("6", ["Charles De Gaulle-Étoile", "Kléber", "Boissière", "Trocadéro"], 1900,
     [("2S", 1900), ("5", 1907), ("6", 1942)]),
    ("6", ["Trocadéro", "Passy"], 1903, [("2S", 1903), ("5", 1907), ("6", 1942)]),
    ("6", ["Passy", "Bir-Hakeim", "Dupleix", "La Motte Picquet-Grenelle", "Cambronne",
           "Sèvres-Lecourbe", "Pasteur", "Montparnasse-Bienvenüe", "Edgar Quinet", "Raspail",
           "Denfert-Rochereau", "Saint-Jacques", "Glacière", "Corvisart", "Place d'Italie"],
     1906, [("2S", 1906), ("5", 1907), ("6", 1942)]),
    ("6", ["Place d'Italie", "Nationale", "Chevaleret", "Quai de la Gare", "Bercy", "Dugommier",
           "Daumesnil", "Bel-Air", "Picpus", "Nation"], 1909, [("6", 1909)]),
    # Ligne 3 bis : détachée de la 3 en 1971
    ("3bis", ["Gambetta", "Pelleport", "Saint-Fargeau", "Porte des Lilas"], 1921,
     [("3", 1921), ("3bis", 1971)]),
    # Ligne 7 : sud repris à la 10 en 1931
    ("7", ["Pont Marie", "Sully-Morland"], 1930, [("7", 1930)]),
    ("7", ["Sully-Morland", "Jussieu", "Place Monge"], 1931, [("7", 1931)]),
    ("7", ["Place Monge", "Censier-Daubenton", "Les Gobelins", "Place d'Italie", "Tolbiac",
           "Maison Blanche", "Porte d'Italie", "Porte de Choisy"], 1930,
     [("10", 1930), ("7", 1931)]),
    ("7", ["Porte de Choisy", "Porte d'Ivry"], 1931, [("7", 1931)]),
    # Ligne 7 bis : détachée de la 7 en 1967
    ("7bis", ["Louis Blanc", "Jaurès", "Bolivar", "Buttes-Chaumont", "Botzaris"], 1911,
     [("7", 1911), ("7bis", 1967)]),
    # Ligne 8
    ("8", ["Opéra", "Madeleine", "Concorde", "Invalides", "La Tour Maubourg",
           "École Militaire", "La Motte Picquet-Grenelle"], 1913, [("8", 1913)]),
    ("8", ["La Motte Picquet-Grenelle", "Commerce", "Félix Faure", "Boucicaut", "Lourmel",
           "Balard"], 1937, [("8", 1937)]),
    # Ligne 9
    ("9", ["Exelmans", "Michel Ange-Molitor", "Michel Ange-Auteuil", "Jasmin", "Ranelagh",
           "La Muette", "Rue de la Pompe", "Trocadéro"], 1922, [("9", 1922)]),
    ("9", ["Exelmans", "Porte de Saint-Cloud"], 1923, [("9", 1923)]),
    # Ligne 10 : l'ouest appartenait à la 8 jusqu'en 1937
    ("10", ["La Motte Picquet-Grenelle", "Avenue Émile Zola", "Charles Michels",
            "Javel - André Citroën"], 1913, [("8", 1913), ("10", 1937)]),
    ("10", ["La Motte Picquet-Grenelle", "Ségur", "Duroc"], 1937, [("10", 1937)]),
    ("10", ["Duroc", "Vaneau", "Sèvres-Babylone"], 1923, [("10", 1923)]),
    ("10", ["Sèvres-Babylone", "Mabillon"], 1925, [("10", 1925)]),
    ("10", ["Mabillon", "Odéon"], 1926, [("10", 1926)]),
    ("10", ["Odéon", "Cluny-La Sorbonne", "Maubert-Mutualité"], 1930, [("10", 1930)]),
    ("10", ["Maubert-Mutualité", "Cardinal Lemoine", "Jussieu"], 1931, [("10", 1931)]),
    # Ligne 12 : Nord-Sud ligne A jusqu'en 1930
    ("12", ["Porte de Versailles", "Convention", "Vaugirard", "Volontaires", "Pasteur",
            "Falguière", "Montparnasse-Bienvenüe", "Notre-Dame-des-Champs", "Rennes",
            "Sèvres-Babylone", "Rue du Bac", "Solférino", "Assemblée Nationale", "Concorde",
            "Madeleine", "Saint-Lazare", "Trinité d'Estienne d'Orves", "Notre-Dame-de-Lorette"],
     1910, [("A", 1910), ("12", 1930)]),
    ("12", ["Notre-Dame-de-Lorette", "Saint-Georges", "Pigalle"], 1911, [("A", 1911), ("12", 1930)]),
    ("12", ["Pigalle", "Abbesses", "Lamarck-Caulaincourt", "Jules Joffrin"], 1912,
     [("A", 1912), ("12", 1930)]),
    ("12", ["Jules Joffrin", "Marcadet-Poissonniers", "Marx Dormoy", "Porte de la Chapelle"],
     1916, [("A", 1916), ("12", 1930)]),
    # Ligne 13 : Nord-Sud ligne B au nord, 10 puis ancienne 14 au sud
    ("13", ["Saint-Lazare", "Liège", "Place de Clichy", "La Fourche", "Guy Môquet",
            "Porte de Saint-Ouen"], 1911, [("B", 1911), ("13", 1930)]),
    ("13", ["La Fourche", "Brochant", "Porte de Clichy"], 1912, [("B", 1912), ("13", 1930)]),
    ("13", ["Duroc", "Saint-François-Xavier", "Varenne", "Invalides"], 1923,
     [("10", 1923), ("14a", 1937), ("13", 1976)]),
    ("13", ["Duroc", "Montparnasse-Bienvenüe", "Gaîté", "Pernety", "Plaisance",
            "Porte de Vanves"], 1937, [("14a", 1937), ("13", 1976)]),
]

# Quais ouverts après le passage des premiers trains, ou fermés un temps :
# (station, ligne actuelle, [(première année, dernière année), ...])
QUAIS = [
    ("Quai de la Rapée", "5", [(1907, None)]),
    ("Oberkampf", "5", [(1907, None)]),
    ("Le Peletier", "7", [(1911, None)]),
    ("Buttes-Chaumont", "7bis", [(1912, None)]),
    ("Place des Fêtes", "7bis", [(1912, None)]),
    ("Concorde", "8", [(1914, None)]),
    ("Vaneau", "10", [(1924, None)]),
    ("Cluny-La Sorbonne", "10", [(1930, 1938), (1988, None)]),
    ("Ourcq", "5", [(1947, None)]),
    ("Porte de Clichy", "14", [(2021, None)]),
    ("Villejuif - Gustave Roussy", "14", [(2025, None)]),
]

# Boucles à sens unique : (ligne actuelle, sens de marche, année, exploitants)
BOUCLES = [
    ("7bis", ["Botzaris", "Place des Fêtes", "Pré Saint-Gervais", "Danube", "Botzaris"], 1911,
     [("7", 1911), ("7bis", 1967)]),
    ("10", ["Javel - André Citroën", "Église d'Auteuil", "Michel Ange-Auteuil",
            "Porte d'Auteuil", "Michel Ange-Molitor", "Chardon Lagache", "Mirabeau",
            "Javel - André Citroën"], 1913, [("8", 1913), ("10", 1937)]),
]

# Branchements absents des tracés sous forme de paire de stations :
# (ligne, départ, arrivée, sens unique, début, fin, exploitants)
SPECIAUX = [
    ("10", "Boulogne - Jean Jaurès", "Michel Ange-Molitor", True, 1980, None, [("10", 1980)]),
    ("10", "Porte d'Auteuil", "Boulogne - Jean Jaurès", True, 1980, None, [("10", 1980)]),
    # Avant le transfert à la 7, la 10 filait vers Place Monge.
    ("10", "Maubert-Mutualité", "Place Monge", False, 1930, 1930, [("10", 1930)]),
]

EVENEMENTS = {
    1900: "La ligne 1 relie Porte Maillot à Porte de Vincennes",
    1902: "La ligne 2 Nord avance d'Étoile à Anvers",
    1903: "La ligne 2 Nord atteint Nation",
    1904: "La ligne 3 ouvre de Villiers à Père Lachaise",
    1905: "La ligne 3 monte à Gambetta",
    1906: "La rive gauche a son métro, de Passy à Place d'Italie",
    1907: "La ligne 5 rejoint la gare du Nord",
    1908: "La ligne 4 ouvre de Clignancourt à Châtelet",
    1909: "La ligne 6 ouvre de Place d'Italie à Nation",
    1910: "La 4 traverse la Seine, la 7 et le Nord-Sud ouvrent",
    1911: "Le Nord-Sud file vers Saint-Ouen, la 7 vers le Pré-Saint-Gervais",
    1912: "Le Nord-Sud passe sous Montmartre",
    1913: "La ligne 8 relie Opéra à Auteuil",
    1914: "Concorde ouvre sur la ligne 8",
    1916: "Le Nord-Sud atteint Porte de la Chapelle",
    1921: "La ligne 3 pousse jusqu'à Porte des Lilas",
    1922: "La ligne 9 ouvre de Trocadéro à Exelmans",
    1923: "La ligne 10 ouvre, la 9 rejoint Chaussée d'Antin",
    1924: "Vaneau ouvre sur la ligne 10",
    1925: "La ligne 10 atteint Mabillon",
    1926: "La 7 arrive à Pont Marie, la 10 à Odéon",
    1928: "Les lignes 8 et 9 se retrouvent à Richelieu-Drouot",
    1930: "Le Nord-Sud disparaît : ses lignes deviennent la 12 et la 13",
    1931: "La 8 traverse l'est, la 7 descend à Porte d'Ivry",
    1933: "La ligne 9 atteint Porte de Montreuil",
    1934: "Le métro sort de Paris : Boulogne, Issy, Vincennes",
    1935: "La ligne 11 relie Châtelet à Porte des Lilas",
    1937: "Grand échange entre les 8, 10 et 14, la 9 va à Montreuil",
    1939: "La ligne 10 atteint Austerlitz, Cluny ferme",
    1942: "La 5 va à Pantin, la 6 prend sa forme actuelle",
    1946: "La ligne 7 atteint Mairie d'Ivry",
    1947: "Ourcq ouvre enfin sur la ligne 5",
    1952: "La ligne 13 atteint Carrefour Pleyel",
    1967: "La branche du Pré-Saint-Gervais devient la 7 bis",
    1970: "La ligne 8 entre à Maisons-Alfort",
    1971: "La ligne 3 file à Gallieni, la 3 bis naît",
    1972: "La ligne 8 atteint Les Juilliottes",
    1973: "La ligne 13 descend à Miromesnil",
    1974: "La ligne 8 arrive à Créteil",
    1975: "La ligne 13 atteint les Champs-Élysées",
    1976: "La 13 absorbe la 14 et traverse Paris du nord au sud",
    1979: "La ligne 7 entre à Aubervilliers",
    1980: "La 13 passe la Seine, la 10 entre à Boulogne",
    1981: "La ligne 10 atteint Pont de Saint-Cloud",
    1982: "La ligne 7 arrive au Kremlin-Bicêtre",
    1985: "La 5 va à Bobigny, la 7 à Villejuif",
    1987: "La ligne 7 atteint La Courneuve",
    1988: "Cluny rouvre après 49 ans de fermeture",
    1992: "La ligne 1 arrive à La Défense",
    1998: "La 14 automatique ouvre, la 13 atteint l'université de Saint-Denis",
    2003: "La ligne 14 rejoint Saint-Lazare",
    2007: "La ligne 14 atteint Olympiades",
    2008: "La ligne 13 atteint Les Courtilles",
    2011: "La ligne 8 atteint Pointe du Lac",
    2012: "La ligne 12 atteint Front Populaire",
    2013: "La ligne 4 sort de Paris, à Montrouge",
    2020: "La ligne 14 monte à Mairie de Saint-Ouen",
    2021: "Porte de Clichy ouvre sur la ligne 14",
    2022: "La 4 va à Bagneux, la 12 à Mairie d'Aubervilliers",
    2024: "La 14 relie Orly à Saint-Denis Pleyel, la 11 va à Rosny",
    2025: "Villejuif - Gustave Roussy ouvre sur la ligne 14",
}

# Remplacent ou complètent les précédents quand tous les modes sont là
EVENEMENTS_TOUS_MODES = {
    1837: "Le premier train de banlieue relie Saint-Lazare au Pecq",
    1839: "Un train relie Saint-Lazare à Versailles",
    1840: "Montparnasse rejoint Versailles, Austerlitz rejoint Corbeil",
    1843: "Les trains s'élancent vers Rouen et Orléans",
    1846: "La gare du Nord ouvre, la ligne de Sceaux aussi",
    1847: "Le train grimpe jusqu'à Saint-Germain-en-Laye",
    1849: "Les trains de l'Est vont vers Meaux, ceux de Lyon vers Melun",
    1854: "La ligne d'Auteuil ouvre, celle de Sceaux file vers Orsay",
    1859: "La ligne de Vincennes part de la Bastille",
    1867: "Le train atteint Saint-Rémy-lès-Chevreuse",
    1877: "Le train arrive à Conflans-Fin-d'Oise",
    1884: "Le train rejoint Saint-Nom-la-Bretèche",
    1889: "La ligne des Moulineaux longe la Seine",
    1892: "Un train suit la Seine de Conflans à Mantes",
    1895: "La ligne de Sceaux s'enfonce jusqu'au Luxembourg",
    1900: "La ligne 1 du métro ouvre, la gare d'Orsay aussi",
    1969: "Le métro régional arrive à Nation, la gare de la Bastille ferme",
    1970: "Le futur RER A relie Étoile à La Défense",
    1972: "Le métro régional atteint Saint-Germain-en-Laye",
    1976: "La 13 traverse Paris, le train rejoint Roissy",
    1977: "Le RER naît : le A et le B se croisent à Châtelet-Les Halles",
    1979: "Le RER C naît en reliant Orsay aux Invalides",
    1980: "Le RER A atteint Torcy, la 13 et la 10 sortent de Paris",
    1981: "Le RER B traverse Paris jusqu'à la gare du Nord",
    1987: "Le RER D arrive à Châtelet, la 7 à La Courneuve",
    1988: "Le RER A file vers Cergy, le C vers le nord-ouest",
    1991: "Orlyval relie Antony à Orly",
    1992: "Le tram T1 ouvre, le RER A atteint Marne-la-Vallée",
    1994: "Le RER B entre dans le terminal 2 de Roissy",
    1995: "Le RER D relie enfin le nord et le sud",
    1997: "Le tram T2 relie La Défense à Issy",
    1999: "Le RER E ouvre à Haussmann-Saint-Lazare",
    2003: "Le RER E va à Tournan, le T1 à Noisy-le-Sec, la 14 à Saint-Lazare",
    2006: "Le tram revient dans Paris avec le T3, le T4 ouvre",
    2007: "La 14 atteint Olympiades, CDGVAL relie les terminaux de Roissy",
    2009: "Le T2 rejoint Porte de Versailles",
    2012: "Le T3b ouvre, le T1 va aux Courtilles, la 12 à Front Populaire",
    2013: "Les trams T5 et T7 ouvrent, la 4 sort de Paris",
    2014: "Les trams T6 et T8 ouvrent",
    2017: "Le T11 ouvre d'Épinay au Bourget",
    2018: "Le T3b atteint Porte d'Asnières",
    2019: "Le T4 part vers Montfermeil",
    2021: "Le T9 relie Porte de Choisy à Orly",
    2022: "Le T13 ouvre, la 4 va à Bagneux, la 12 à Aubervilliers",
    2023: "Les T10 et T12 ouvrent",
    2024: "La 14 relie Orly à Saint-Denis Pleyel, le RER E atteint Nanterre",
    2025: "Le téléphérique C1 ouvre au sud de Créteil",
}
