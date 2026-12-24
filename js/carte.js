// Dessin et interactions de la carte
{
  const R = window.RESEAU, M = Moteur.creer(R), n = M.n, DEBUT = 1836, FIN = R.fin;
  const $ = id => document.getElementById(id);
  const C = { 1: '#ffbe00', 2: '#0055c8', 3: '#837902', '3bis': '#4fb3dc', 4: '#cf009e', 5: '#ff7e2e', 6: '#4fbf80',
    7: '#fa7fa9', '7bis': '#4fbf80', 8: '#c77fd0', 9: '#a5ad00', 10: '#c9910d', 11: '#704b1c', 12: '#007852',
    13: '#4fb3dc', 14: '#62259d', '2S': '#0055c8', A: '#007852', B: '#4fb3dc', '14a': '#62259d' };
  const ANCIEN = '#66718f';
  const teinte = (mode, code) => mode === 0 ? C[code] : R.couleurs[code] || ANCIEN;
  const RER = /^[A-E]$/;
  // La moyenne porte sur les stations proches, sinon les gares lointaines l'écrasent
  const proches = R.stations.map((s, i) => i).filter(i =>
    Math.hypot((R.stations[i][1] - 2.3488) * 73.2, (R.stations[i][2] - 48.8534) * 111.2) < 15);
  // Années où le réseau change, événement marquant ou non
  const CHANGE = new Set([DEBUT, ...R.aretes.flatMap(e => [e[4], e[5] + 1]), ...R.quais.flatMap(q => q[2].flatMap(p => [p[0], p[1] + 1]))]);
  let modes = [1, 1, 1, 1];
  const NOMS = { '2S': '2S', '3bis': '3b', '7bis': '7b', '14a': '14' };
  // Par ordre d'importance : les premiers passent en priorité sur petit écran
  const REPERES = ['La Défense', "Aéroport d'Orly", 'Nation', 'Versailles Château', 'Saint-Denis Pleyel',
    'Marne-la-Vallée-Chessy', 'Terminal 2 - Gare TGV', 'Saint-Germain-en-Laye', 'Melun', 'Massy-Palaiseau',
    'Créteil-Préfecture', 'Mairie de Montreuil', 'Cergy Le Haut', "Porte d'Orléans", 'Boissy-Saint-Léger']
    .map(x => R.stations.findIndex(s => s[0] === x)).filter(i => i >= 0);
  const calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cv = $('carte'), g = cv.getContext('2d'), scene = $('scene');

  // Points du fond (Paris et Seine), assez serrés pour bien se courber
  const serrer = (pts, pas) => pts.flatMap((p, i) => {
    const q = pts[i + 1];
    if (!q) return [p];
    const k = Math.max(1, Math.ceil(M.aPied(...p, ...q) / pas));
    return Array.from({ length: k }, (_, j) => [p[0] + (q[0] - p[0]) * j / k, p[1] + (q[1] - p[1]) * j / k]);
  });
  const paris = serrer(R.paris, 4), seine = serrer(R.seine, 4), fond = [...paris, ...seine];
  const piedFond = fond.map(p => Float64Array.from(R.stations, s => M.aPied(p[0], p[1], s[1], s[2])));

  let dep = R.stations.findIndex(s => s[0] === 'Châtelet'), an = DEBUT, demi = 50, joue = false;
  let cible, moy = [], W = 0, H = 0, ox = 0, oy = 0, px = 4, survol = -1, boucle = 0, minuterie = 0;
  let cur = new Float64Array(n), curF = new Float64Array(fond.length), dirS, dirF, pos = [];

  const angle = (x, y) => {
    const o = R.stations[dep], a = (x - o[1]) * 73.2, b = -(y - o[2]) * 111.2, l = Math.hypot(a, b) || 1;
    return [a / l, b / l];
  };
  const viser = () => {
    const t = M.temps(dep, an, modes);
    cible = { s: t, f: Float64Array.from(piedFond, p => {
      let m = Infinity;
      for (let i = 0; i < n; i++) if (t[i] + p[i] < m) m = t[i] + p[i];
      return m;
    }) };
  };
  const moyenne = t => proches.reduce((x, i) => x + t[i], 0) / proches.length;
  // Les moyennes de toutes les années se calculent par petits bouts, sans bloquer l'écran
  let calcul = 0;
  const moyennes = () => {
    const tour = ++calcul;
    let a = DEBUT;
    moy = Array(FIN - DEBUT + 1).fill(null);
    const bout = () => {
      if (tour !== calcul) return;
      const fin = performance.now() + 14;
      while (a <= FIN && performance.now() < fin) {
        moy[a - DEBUT] = CHANGE.has(a) ? moyenne(M.temps(dep, a, modes)) : moy[a - DEBUT - 1];
        a++;
      }
      courbe();
      if (a <= FIN) setTimeout(bout, 8);
    };
    bout();
  };
  const partir = i => {
    // Le départ change : on repart des positions à pied pour que la carte se recompose
    dep = i;
    dirS = R.stations.map(s => angle(s[1], s[2]));
    dirF = fond.map(p => angle(...p));
    viser();
    moyennes();
    const o = R.stations[dep];
    cur = Float64Array.from(cible.s, (t, k) => calme ? t : (t + M.aPied(o[1], o[2], R.stations[k][1], R.stations[k][2])) / 2);
    curF = Float64Array.from(cible.f, (t, k) => calme ? t : (t + piedFond[k][dep]) / 2);
    $('station').value = i;
    survol = -1;
    textes(); courbe(); lancer();
  };
  const fait = () => {
    if (an === DEBUT) return "Avant le train et le métro, tout se fait à pied : c'est la vraie carte";
    let a = an;
    while (a > DEBUT && !R.evenements[a]) a--;
    const e = R.evenements[a] || '';
    return a < an ? `En ${a} : ${e.replace(/^(La|Le|Les|Grand) /, x => x.toLowerCase())}` : e;
  };
  const textes = () => {
    $('an').textContent = an;
    $('fait').textContent = fait();
    const m = Math.round(moyenne(cible.s));
    $('moy').textContent = m + ' min';
    $('annee').value = an;
    $('annee').setAttribute('aria-valuetext', `${an}, ${m} minutes en moyenne`);
  };
  const aller = a => { an = Math.max(DEBUT, Math.min(FIN, a)); viser(); textes(); courbe(); lancer(); };

  // Frise : la courbe du temps moyen sert de curseur
  const courbe = () => {
    const s = $('courbe'), w = s.clientWidth, h = 52, max = moy[0];
    if (!w) return;
    const x = a => (a - DEBUT) / (FIN - DEBUT) * w, y = v => h - v / max * (h - 6);
    let fini = 0, d = `M0 ${y(moy[0])}`;
    moy.forEach((v, i) => { if (i && v !== null) { fini = i; d += `H${x(DEBUT + i).toFixed(1)}V${y(v).toFixed(1)}`; } });
    const reps = w < 500 ? [1850, 1900, 1950, 2000] : [1850, 1875, 1900, 1925, 1950, 1975, 2000, 2025];
    s.innerHTML = `<path d="${d}H${x(DEBUT + fini)}V${h}H0Z" fill="#2c55b8"/><clipPath id="passe"><rect width="${x(an)}" height="${h}"/></clipPath>
      <path d="${d}H${x(DEBUT + fini)}V${h}H0Z" fill="#fdfcf6" clip-path="url(#passe)"/>
      ${reps.map(a => `<text x="${x(a)}" y="${h + 18}" fill="#c3d0f2" font-size="14" text-anchor="${a === 2025 ? 'end' : 'middle'}">${a}</text>`).join('')}
      <path d="M${x(an)} -4V${h + 4}" stroke="#ffcd00" stroke-width="3"/><circle cx="${x(an)}" cy="${y(moyenne(cible.s))}" r="8" fill="#ffcd00" stroke="#0a2462" stroke-width="2"/>`;
  };

  const placer = (d, t) => [ox + d[0] * t * px, oy + d[1] * t * px];
  const chemin = (pts, ferme) => {
    g.beginPath();
    pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
    if (ferme) g.closePath();
  };
  const tailler = () => {
    const dpr = Math.min(2, devicePixelRatio || 1);
    W = scene.clientWidth; H = scene.clientHeight;
    cv.width = W * dpr; cv.height = H * dpr;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const haut = W < 700 ? scene.querySelector('.haut').offsetHeight : 20;
    const bas = H - scene.querySelector('.bas').offsetHeight;
    ox = W / 2; oy = (haut + bas) / 2;
    px = Math.max(Math.min(W, bas - haut) / 2, 150) / demi;
  };

  const dessiner = () => {
    const { actifs, lignes } = M.reseau(an, modes);
    g.clearRect(0, 0, W, H);
    pos = dirS.map((d, i) => placer(d, cur[i]));
    const pf = dirF.map((d, i) => placer(d, curF[i]));
    const pp = pf.slice(0, paris.length), ps = pf.slice(paris.length);
    chemin(pp, true); g.fillStyle = '#fdfcf6'; g.fill();
    g.lineJoin = g.lineCap = 'round';
    chemin(ps); g.lineWidth = 7; g.strokeStyle = '#7fa3ee'; g.stroke();

    // Cercles de temps
    g.font = '600 13px "Sofia Sans",sans-serif';
    const pas = demi > 160 ? 60 : demi > 80 ? 30 : 15;
    for (let m = pas; m * px < Math.hypot(W, H) / 2; m += pas) {
      g.beginPath(); g.arc(ox, oy, m * px, 0, 7);
      g.setLineDash([2, 6]); g.lineWidth = 1.5; g.strokeStyle = '#6f8fd8'; g.stroke(); g.setLineDash([]);
    }

    // Lignes : liseré clair, puis couleur
    const o = R.stations[dep], traits = new Map();
    for (const e of actifs) {
      const [a, b] = e, code = e[8] + e[2], A = R.stations[a], B = R.stations[b], pts = [];
      for (let k = 0; k <= 5; k++) {
        const u = k / 5;
        if (k === 0) pts.push(pos[a]);
        else if (k === 5) pts.push(pos[b]);
        else pts.push(placer(angle(A[1] + (B[1] - A[1]) * u, A[2] + (B[2] - A[2]) * u), cur[a] + (cur[b] - cur[a]) * u));
      }
      // Autour du départ, l'angle saute : on trace droit
      (traits.get(code) || traits.set(code, []).get(code)).push(a === dep || b === dep ? [pos[a], pos[b]] : pts);
    }
    const trait = Math.max(2.5, Math.min(5, px * .8));
    // Trains et trams fins en dessous, puis RER, puis métro
    const rang = k => k[0] === '0' ? 3 : RER.test(k.slice(1)) ? 2 : k[0] === '1' ? 0 : 1;
    const ordre = [...traits].sort((a, b) => rang(a[0]) - rang(b[0]));
    for (const niveau of [0, 1, 2, 3]) for (const liser of [1, 0]) for (const [k, ls] of ordre) {
      if (rang(k) !== niveau) continue;
      const large = niveau === 3 ? trait : niveau === 2 ? trait + .6 : Math.max(1.6, trait * .55);
      g.beginPath();
      for (const l of ls) l.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
      g.lineWidth = liser ? large + (niveau > 1 ? 2.5 : 1.6) : large;
      g.strokeStyle = liser ? '#fdfcf6' : teinte(+k[0], k.slice(1)); g.stroke();
    }

    // Stations
    const r = Math.max(1.3, trait * .42);
    for (let i = 0; i < n; i++) {
      const p = pos[i], k = lignes[i].size;
      if (!k) { g.fillStyle = '#8fa3cf'; g.fillRect(p[0] - 1, p[1] - 1, 2, 2); continue; }
      if (p[0] < -9 || p[1] < -9 || p[0] > W + 9 || p[1] > H + 9) continue;
      g.beginPath(); g.arc(p[0], p[1], k > 1 ? r + 1.4 : r, 0, 7);
      g.fillStyle = k > 1 ? '#0a2462' : '#fff'; g.fill();
    }

    // Pastilles aux terminus, puis noms, sans chevauchement
    const pris = [[ox - 9, oy - 9, 18, 18]];
    const libre = (x, y, w, h) => {
      if (x < 2 || x + w > W - 2 || pris.some(q => x < q[0] + q[2] && q[0] < x + w && y < q[1] + q[3] && q[1] < y + h)) return false;
      pris.push([x, y, w, h]); return true;
    };
    g.textAlign = 'center'; g.textBaseline = 'middle';
    const nom = (i, gros) => {
      const txt = R.stations[i][0] + (i === dep ? '' : `  ${Math.round(cur[i])} min`), p = pos[i];
      g.font = `${gros ? 800 : 600} ${gros ? 16 : 14}px "Sofia Sans",sans-serif`;
      const w = g.measureText(txt).width + 12;
      // D'abord vers l'extérieur, pour laisser le réseau visible
      const v = dirS[i], cote = Math.sign(v[0]) * (w / 2 + 12), haut = Math.sign(v[1]) * 20;
      const essais = i === dep || i === survol ? [[0, -22], [0, 22]] : [[cote, 0], [cote, haut], [0, haut]];
      for (const [dx, dy] of essais) {
        const x = p[0] + dx - w / 2, y = p[1] + dy - 11;
        if (!libre(x, y, w, 22) && !gros) continue;
        g.fillStyle = gros ? '#ffcd00' : '#0a2462'; g.beginPath(); g.roundRect(x, y, w, 22, 3); g.fill();
        g.fillStyle = gros ? '#0a2462' : '#fdfcf6'; g.fillText(txt, x + w / 2, y + 12);
        return;
      }
    };
    g.beginPath(); g.arc(ox, oy, 8, 0, 7); g.fillStyle = '#ffcd00'; g.fill();
    g.lineWidth = 3; g.strokeStyle = '#0a2462'; g.stroke();
    nom(dep, true);
    if (survol >= 0 && survol !== dep) nom(survol, true);
    REPERES.slice(0, W < 700 ? 6 : 15).forEach(i => { if (i !== dep && i !== survol) nom(i, false); });
    const deg = new Map();
    for (const [a, b, code, , , , , , mode] of actifs) if (mode === 0 || RER.test(code)) for (const s of [a, b]) deg.set(mode + code + '|' + s, (deg.get(mode + code + '|' + s) || 0) + 1);
    g.font = '800 13px "Sofia Sans",sans-serif';
    for (const [k, d] of deg) {
      const [cle, s] = k.split('|'), code = cle.slice(1), mode = +cle[0];
      if (d !== 1 || +s === dep) continue;
      const v = dirS[s], x = pos[s][0] + v[0] * 15, y = pos[s][1] + v[1] * 15;
      if (!libre(x - 10, y - 10, 20, 20)) continue;
      g.beginPath(); mode ? g.roundRect(x - 10, y - 10, 20, 20, 5) : g.arc(x, y, 10, 0, 7); g.fillStyle = teinte(mode, code); g.fill();
      g.lineWidth = 1.5; g.strokeStyle = '#fdfcf6'; g.stroke();
      g.fillStyle = mode || ['2', '2S', '4', '11', '12', 'A', '14', '14a', '3'].includes(code) ? '#fff' : '#0a2462';
      g.fillText(NOMS[code] || code, x, y + 1);
    }
    g.font = '600 13px "Sofia Sans",sans-serif';
    for (let m = pas; m * px < W / 2 + 200; m += pas) for (const s of [.62, -.62, 2.4, -2.4]) {
      const x = ox + Math.cos(s) * m * px, y = oy + Math.sin(s) * m * px, w = 48;
      if (y < 0 || y > H || !libre(x - w / 2, y - 9, w, 18)) continue;
      g.fillStyle = '#c3d0f2'; g.beginPath(); g.roundRect(x - w / 2, y - 9, w, 18, 9); g.fill();
      g.fillStyle = '#0a2462'; g.fillText(m + ' min', x, y + 1);
      break;
    }
  };

  let avant = 0;
  const image = t => {
    const k = calme ? 1 : 1 - Math.exp(-Math.min(60, t - avant || 16) / 190);
    avant = t;
    let reste = 0;
    for (let i = 0; i < n; i++) { const d = cible.s[i] - cur[i]; cur[i] += d * k; reste = Math.max(reste, Math.abs(d)); }
    for (let i = 0; i < curF.length; i++) curF[i] += (cible.f[i] - curF[i]) * k;
    dessiner();
    boucle = reste > .05 ? requestAnimationFrame(image) : 0;
  };
  const lancer = () => { if (!boucle) { avant = performance.now(); boucle = requestAnimationFrame(image); } };

  // Lecture : on s'attarde sur les années où quelque chose ouvre
  const icone = () => {
    $('jouer').innerHTML = joue ? '<svg viewBox="0 0 24 24"><path d="M5 3h5v18H5zM14 3h5v18h-5z"/></svg>'
      : '<svg viewBox="0 0 24 24"><path d="M6 3l15 9-15 9z"/></svg>';
    $('jouer').setAttribute('aria-label', joue ? 'Pause' : 'Lecture');
  };
  const pause = () => { joue = false; clearTimeout(minuterie); icone(); };
  const suite = () => {
    if (!joue) return;
    if (an >= FIN) return pause();
    aller(an + 1);
    minuterie = setTimeout(suite, R.evenements[an] ? 440 : 35);
  };
  const lire = attente => {
    if (an >= FIN) aller(DEBUT);
    joue = true; icone();
    minuterie = setTimeout(suite, attente);
  };

  $('station').innerHTML = R.stations.map((s, i) => [s[0], i])
    .sort((a, b) => a[0].localeCompare(b[0], 'fr')).map(([nom, i]) => `<option value="${i}">${nom}</option>`).join('');
  $('station').addEventListener('change', e => partir(+e.target.value));
  $('annee').addEventListener('input', e => { pause(); aller(+e.target.value); });
  $('jouer').addEventListener('click', () => joue ? pause() : lire(500));
  document.querySelectorAll('.modes button').forEach((b, i) => b.addEventListener('click', () => {
    modes = modes.map((m, k) => k === i ? 1 - m : m);
    b.setAttribute('aria-pressed', !!modes[i]);
    viser(); moyennes(); textes(); lancer();
  }));
  const zoomer = f => { demi = Math.max(20, Math.min(320, demi * f)); tailler(); lancer(); };
  $('plus').addEventListener('click', () => zoomer(1 / 1.35));
  $('moins').addEventListener('click', () => zoomer(1.35));
  const proche = e => {
    const b = cv.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top;
    let m = 22, k = -1;
    pos.forEach((p, i) => { const d = Math.hypot(p[0] - x, p[1] - y); if (d < m) { m = d; k = i; } });
    return k;
  };
  cv.addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse') return;
    const k = proche(e);
    if (k !== survol) { survol = k; lancer(); }
  });
  cv.addEventListener('pointerleave', () => { survol = -1; lancer(); });
  cv.addEventListener('click', e => { const k = proche(e); if (k >= 0) partir(k); });
  const ro = new ResizeObserver(() => { tailler(); courbe(); lancer(); });

  const demarrer = etat => {
    if (etat && etat.nom) {
      an = etat.an; demi = etat.demi; modes = etat.modes || modes;
      document.querySelectorAll('.modes button').forEach((b, i) => b.setAttribute('aria-pressed', !!modes[i]));
      dep = Math.max(0, R.stations.findIndex(s => s[0] === etat.nom));
    }
    $('nb').textContent = proches.length;
    icone(); partir(dep); tailler(); ro.observe(scene);
    document.fonts && document.fonts.ready.then(lancer);
    if (!etat || !etat.nom) { if (calme) aller(FIN); else lire(1800); }
  };
  const chaud = window.claude && window.claude.hot;
  if (chaud && chaud.snapshot) chaud.snapshot(() => ({ nom: R.stations[dep][0], an, demi, modes }));
  if (chaud && chaud.ready) chaud.ready(demarrer); else demarrer(chaud && chaud.data);
}
