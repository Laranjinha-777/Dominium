// Geração procedural do mundo: continente + recursos.
// Recursos base sempre nascem perto do início; os de "end game" ficam
// mais prováveis quanto mais longe dos pontos de partida (mas podem dar sorte).
import { TERRAINS, RESOURCES } from './data.js';
import { makeNoise } from './rng.js';

const N8 = [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]];

export function generateWorld(rng, w, h, nCivs, minDist = 7) {
  for (let attempt = 0; attempt < 40; attempt++) {
    const r = tryGenerate(rng, w, h, nCivs, attempt < 25 ? minDist : Math.max(7, minDist * 0.7));
    if (r) return r;
  }
  throw new Error('Não foi possível gerar um mundo válido');
}

function tryGenerate(rng, w, h, nCivs, minDist) {
  const hN = makeNoise(rng.int(1, 2 ** 30));
  const mN = makeNoise(rng.int(1, 2 ** 30));
  const scale = 9 + rng.range(0, 5);
  const elev = new Float64Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const nx = (x / (w - 1)) * 2 - 1, ny = (y / (h - 1)) * 2 - 1;
    const edge = Math.pow(Math.max(Math.abs(nx), Math.abs(ny)), 3);
    elev[y * w + x] = hN(x / scale, y / scale, 4) - edge * 0.55;
  }
  const sorted = Array.from(elev).sort((a, b) => a - b);
  const waterT = sorted[Math.floor(sorted.length * 0.38)];
  const hillT = sorted[Math.floor(sorted.length * 0.86)];
  const mountT = sorted[Math.floor(sorted.length * 0.955)];

  const tiles = [];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const e = elev[y * w + x];
    const m = mN(x / 7 + 100, y / 7 + 100, 3);
    let t;
    if (e < waterT) t = 'agua';
    else if (e >= hillT) t = 'colina';
    else if (m < 0.36) t = 'deserto';
    else if (m > 0.62 && e < waterT + 0.05) t = 'pantano';
    // florestas menores e mais abertas: na borda as árvores ficam espaçadas, no miolo mais juntas (com clareiras)
    else if (m > 0.585) t = rng.next() < Math.min(0.85, 0.5 + (m - 0.585) * 4) ? 'floresta' : 'planicie';
    else t = 'planicie';
    tiles.push({ x, y, t, res: null, owner: -1, city: -1, v: rng.int(0, 3) });
  }

  // maior massa de terra conectada (sem barcos no protótipo: todos nascem nela)
  const comp = new Int32Array(w * h).fill(-1);
  let best = -1, bestSize = 0, cid = 0;
  for (let i = 0; i < tiles.length; i++) {
    if (comp[i] >= 0 || !TERRAINS[tiles[i].t].passavel) continue;
    let size = 0; const stack = [i]; comp[i] = cid;
    while (stack.length) {
      const c = stack.pop(); size++;
      const cx = c % w, cy = (c / w) | 0;
      for (const [dx, dy] of N8) {
        const nx = cx + dx, ny = cy + dy;
        if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
        const ni = ny * w + nx;
        if (comp[ni] >= 0 || !TERRAINS[tiles[ni].t].passavel) continue;
        comp[ni] = cid; stack.push(ni);
      }
    }
    if (size > bestSize) { bestSize = size; best = cid; }
    cid++;
  }
  if (bestSize < w * h * 0.33) return null;

  const landAround = (t, r = 3) => {
    let n = 0;
    for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
      const x = t.x + dx, y = t.y + dy;
      if (x < 0 || y < 0 || x >= w || y >= h) continue;
      if (TERRAINS[tiles[y * w + x].t].passavel) n++;
    }
    return n;
  };
  const cands = tiles.filter((t, i) => comp[i] === best && ['planicie', 'floresta', 'colina'].includes(t.t)
    && t.x > 2 && t.y > 2 && t.x < w - 3 && t.y < h - 3 && landAround(t) >= 20 && landAround(t, 6) >= 110); // espaço para a vila crescer (nada de península espremida)
  if (cands.length < nCivs * 4) return null;

  const starts = [];
  const first = rng.pick(cands);
  starts.push([first.x, first.y]);
  while (starts.length < nCivs) {
    let bestC = null, bestD = -1;
    for (let k = 0; k < 300; k++) {
      const c = rng.pick(cands);
      const d = Math.min(...starts.map(([sx, sy]) => Math.hypot(sx - c.x, sy - c.y)));
      if (d > bestD) { bestD = d; bestC = c; }
    }
    if (bestD < minDist) return null;
    starts.push([bestC.x, bestC.y]);
  }
  for (const [sx, sy] of starts) tiles[sy * w + sx].t = 'planicie';

  placeResources(rng, tiles, w, h, starts);
  placeQuarries(rng, tiles, w, h, starts, comp, best, elev, mountT);
  return { tiles, starts };
}

function placeResources(rng, tiles, w, h, starts) {
  const ids = tier => Object.keys(RESOURCES).filter(k => RESOURCES[k].tier === tier);
  // pedra só nasce em pedreiras (placeQuarries) e perto do início, nunca solta pelo mapa
  const base = ids('base').filter(id => id !== 'pedra'), adv = ids('avancado'), end = ids('endgame');
  const fits = (id, t) => RESOURCES[id].terrenos.includes(t.t);
  const tryPlace = (t, pool) => {
    if (t.res) return false;
    const ok = pool.filter(id => fits(id, t));
    if (!ok.length) return false;
    t.res = rng.pick(ok);
    return true;
  };
  const isStart = t => starts.some(([sx, sy]) => sx === t.x && sy === t.y);

  // recursos básicos garantidos perto de cada início
  for (const [sx, sy] of starts) {
    const ring = [];
    for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) {
      if (!dx && !dy) continue;
      const x = sx + dx, y = sy + dy;
      if (x < 0 || y < 0 || x >= w || y >= h) continue;
      ring.push(tiles[y * w + x]);
    }
    const sh = rng.shuffle(ring);
    let food = 0, prod = 0, extra = rng.chance(0.5) ? 0 : 1;
    for (const t of sh) {
      if (food < 2 && tryPlace(t, ['trigo', 'caca', 'peixe'])) { food++; continue; }
      if (prod < 1 && tryPlace(t, ['madeira'])) { prod++; continue; }
      if (extra < 1 && tryPlace(t, adv)) { extra++; continue; }
    }
  }

  // espalhados pelo mundo, com raridade crescendo com a distância
  const maxD = Math.hypot(w, h) / 2;
  for (const t of tiles) {
    if (t.res || isStart(t)) continue;
    const d = Math.min(...starts.map(([sx, sy]) => Math.hypot(sx - t.x, sy - t.y))) / maxD;
    const pEnd = 0.003 + 0.04 * d * d;
    const pAdv = 0.012 + 0.02 * d;
    const pBase = 0.06;
    const r = rng.next();
    if (r < pEnd) tryPlace(t, end);
    else if (r < pEnd + pAdv) tryPlace(t, adv);
    else if (r < pEnd + pAdv + pBase) tryPlace(t, base);
  }

  // garante pelo menos um de cada recurso de end game, o mais longe possível
  for (const id of end) {
    if (tiles.some(t => t.res === id)) continue;
    let bestT = null, bestD = -1;
    for (const t of tiles) {
      if (t.res || !fits(id, t) || isStart(t)) continue;
      const d = Math.min(...starts.map(([sx, sy]) => Math.hypot(sx - t.x, sy - t.y))) + rng.next() * 3;
      if (d > bestD) { bestD = d; bestT = t; }
    }
    if (bestT) bestT.res = id;
  }
}

// Pedreiras: poucas regiões com muitas pedras juntas, nos pontos mais altos do terreno
// (onde antes ficavam as montanhas). O chão da região é marcado (t.quarry) para o
// desenho usar o piso de pedra.
function placeQuarries(rng, tiles, w, h, starts, comp, best, elev, highT) {
  const want = Math.max(2, Math.round((w * h) / 2200));
  const farFromStarts = t => starts.every(([sx, sy]) => Math.hypot(sx - t.x, sy - t.y) >= 12);
  const ok = (t, i) => comp[i] === best && TERRAINS[t.t].passavel && t.x > 3 && t.y > 3 && t.x < w - 4 && t.y < h - 4 && farFromStarts(t);
  let cands = tiles.map((t, i) => [t, i]).filter(([t, i]) => ok(t, i) && elev[i] >= highT);
  if (cands.length < want * 3) cands = tiles.map((t, i) => [t, i]).filter(([t, i]) => ok(t, i) && t.t === 'colina');
  if (cands.length < want) cands = tiles.map((t, i) => [t, i]).filter(([t, i]) => ok(t, i));
  cands = rng.shuffle(cands);
  const centers = [];
  for (const [t] of cands) {
    if (centers.length >= want) break;
    if (centers.some(c => Math.hypot(c.x - t.x, c.y - t.y) < 16)) continue;
    centers.push(t);
  }
  for (const c of centers) {
    const r = 2.6 + rng.next() * 0.8;
    for (let dy = -4; dy <= 4; dy++) for (let dx = -4; dx <= 4; dx++) {
      const x = c.x + dx, y = c.y + dy;
      if (x < 0 || y < 0 || x >= w || y >= h) continue;
      const t = tiles[y * w + x], d = Math.hypot(dx, dy);
      if (d > r || !TERRAINS[t.t].passavel) continue;
      if (t.t === 'floresta' || t.t === 'pantano') t.t = 'colina';
      t.quarry = true;
      // mais pedras no meio, mais espaçadas na beira (sobra caminho entre elas)
      if (!t.res && rng.next() < 0.75 - (d / r) * 0.45) t.res = 'pedra';
    }
  }
}
