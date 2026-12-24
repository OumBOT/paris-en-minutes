// Calcul des temps de trajet. Même modèle que scripts/temps.py, qui sert de référence.
(function (racine) {
  const MARCHE = 4.5, DETOUR = 1.25, SORTIR = 1;
  // [km/h arrêts compris, minutes pour rejoindre le quai et attendre]
  const ALLURE = [[25, 4], [45, 8], [18, 4], [30, 5]]; // métro, rail, tram, navette
  const ALLURE_LIGNE = { 14: [40, 4], T4: [30, 6], T11: [38, 6], T12: [32, 6], T13: [34, 6], T14: [30, 8],
    ORLYVAL: [50, 6], FUN: [8, 3], C1: [15, 2], A: [45, 6], B: [45, 6], C: [45, 6], D: [45, 6], E: [45, 6] };
  // Le Nord-Sud (métro) avait aussi des lignes A et B, d'où le mode en plus du code
  const allure = (code, mode) => mode === 0 && code !== '14' ? ALLURE[0] : ALLURE_LIGNE[code] || ALLURE[mode];
  const KX = 73.2, KY = 111.2;
  const aPied = (x1, y1, x2, y2) =>
    Math.hypot((x1 - x2) * KX, (y1 - y2) * KY) * DETOUR / MARCHE * 60;

  function creer(r) {
    const st = r.stations, n = st.length;
    const pied = new Float64Array(n * n);
    for (let i = 0; i < n; i++)
      for (let j = 0; j < n; j++) pied[i * n + j] = aPied(st[i][1], st[i][2], st[j][1], st[j][2]);
    const periodes = new Map(r.quais.map(([s, l, p]) => [s + '|' + l, p]));
    const quaiOuvert = (s, ligne, an) => {
      const p = periodes.get(s + '|' + ligne);
      return !p || p.some(([a, b]) => a <= an && an <= b);
    };
    const reseaux = new Map();

    // Le réseau d'une année : tronçons actifs, quais, stations ouvertes
    function reseau(an, modes = [1, 1, 1, 1]) {
      const cle = an + '|' + modes.join('');
      if (reseaux.has(cle)) return reseaux.get(cle);
      const adj = Array.from({ length: n }, () => []);
      const quai = new Map(), lignes = Array.from({ length: n }, () => new Set());
      const actifs = r.aretes.filter(e => modes[e[8]] && e[4] <= an && an <= e[5]);
      const noeud = (s, code, ligne, mode) => {
        const k = s + '|' + mode + code;
        if (!quai.has(k)) {
          const q = adj.push([]) - 1;
          quai.set(k, q);
          if (quaiOuvert(s, ligne, an)) {
            adj[s].push([q, allure(code, mode)[1]]);
            adj[q].push([s, SORTIR]);
            lignes[s].add(mode + code);
          }
        }
        return quai.get(k);
      };
      for (const [a, b, code, ligne, , , d, sens, mode] of actifs) {
        const qa = noeud(a, code, ligne, mode), qb = noeud(b, code, ligne, mode);
        const m = d / allure(code, mode)[0] * 60;
        adj[qa].push([qb, m]);
        if (!sens) adj[qb].push([qa, m]);
      }
      const res = { adj, actifs, lignes };
      reseaux.set(cle, res);
      return res;
    }

    function temps(depart, an, modes) {
      const { adj } = reseau(an, modes), N = adj.length;
      const t = new Float64Array(N).fill(Infinity), vu = new Uint8Array(N);
      t[depart] = 0;
      for (;;) {
        let u = -1, m = Infinity;
        for (let i = 0; i < N; i++) if (!vu[i] && t[i] < m) { m = t[i]; u = i; }
        if (u < 0) break;
        vu[u] = 1;
        for (const [v, w] of adj[u]) if (m + w < t[v]) t[v] = m + w;
        if (u < n) for (let v = 0; v < n; v++) {
          const x = m + pied[u * n + v];
          if (x < t[v]) t[v] = x;
        }
      }
      return t.slice(0, n);
    }
    return { n, reseau, temps, aPied };
  }
  racine.Moteur = { creer, aPied };
  if (typeof module !== 'undefined') module.exports = racine.Moteur;
})(typeof window !== 'undefined' ? window : globalThis);
