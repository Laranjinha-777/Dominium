// =====================================================================
//  MOTOR RTS — simulação em tempo real (passo fixo de 1/20 s).
//  Não depende do navegador: roda no Node para testes de IA x IA.
// =====================================================================
import { TERRAINS, RACES, FACTIONS, AXES, CHAOS_KEYS, chaosTotal, EVENTS, EVENT_BY_ID, CIV_COLORS, raceRelation } from '../core/data.js';
import { RNG, hashString, makeNoise } from '../core/rng.js';
import { generateWorld } from '../core/world.js';
import { RES, START_RES, NODES, AGES, UNITS, BUILDINGS, TECHS, RTS_MAPS, MAX_AI, POP_MAX, RACE_UNIT_NAMES } from './defs.js';
import { findPath, walkable, buildGrid, unitsNear, rebuildPass, updatePass, clearLine } from './path.js';
import { GAIA, makeGaia, spawnWildlife, animalThink, makeCarcass } from './animals.js';
import { deed as deedRaw, habitsTick } from './deeds.js';
// registra um feito do povo (a sociedade muda pelo que ele faz)
const deed = (s, p, key, qty = 1) => deedRaw(s, p, key, qty, gainAxes, chron, feed);

export const DT = 0.05;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const d2 = (ax, ay, bx, by) => (ax - bx) ** 2 + (ay - by) ** 2;

// ---------------------------------------------------------- criação
export function createRTS(opts) {
  const seedStr = String(opts.seed ?? '').trim() || String(Date.now());
  const seed = /^\d+$/.test(seedStr) ? Number(seedStr) >>> 0 : hashString(seedStr);
  const rng = new RNG(seed);
  const size = RTS_MAPS[opts.size] || RTS_MAPS.medio;
  // "Mundo vivo": uma vila de IA para cada sociedade possível (raça + facção a que ela tende)
  const destinies = opts.todas ? societySlots() : null;
  const nPlayers = 1 + (destinies ? destinies.length : clamp(opts.opponents ?? size.civs, 1, MAX_AI));
  const minDist = Math.round(Math.min(size.w * 0.32, Math.sqrt((size.w * size.h) / nPlayers) * 0.7));
  const world = generateWorld(rng, size.w, size.h, nPlayers, minDist);
  const s = {
    seed, seedStr, rng, w: size.w, h: size.h, tiles: world.tiles, time: 0, tickN: 0, nextId: 1,
    ents: new Map(), units: [], buildings: [], proj: [], fx: [], feed: [], queue: [], players: [],
    playerId: 0, over: null, vis: new Uint8Array(size.w * size.h), grid: null, alerts: {},
  };
  for (const t of s.tiles) { t.bld = -1; t.amt = 0; nodeInit(t); }
  const others = rng.shuffle(Object.keys(RACES).filter(r => r !== opts.race));
  for (let i = 0; i < nPlayers; i++) {
    const d = destinies && i > 0 ? destinies[i - 1] : null;
    const race = i === 0 ? opts.race : d ? d.race : others[(i - 1) % others.length];
    const p = makePlayer(s, i, race, i === 0 ? opts.nome : null, i === 0 && !opts.allAI);
    if (d) seedDestiny(p, d.faction);
    s.players.push(p);
  }
  for (const a of s.players) for (const b of s.players) if (a !== b) { a.diplo[b.id] = 'guerra'; a.since[b.id] = 0; a.rel[b.id] = raceRelation(a.race, b.race) - 10; }
  s.players[GAIA] = makeGaia(); // a Natureza: dona dos animais (não entra nos laços de jogadores)
  for (const p of s.players) p.diplo[GAIA] = 'guerra';
  rebuildPass(s);
  s.players.forEach((p, i) => setupStart(s, p, world.starts[i]));
  carveTrails(s);
  placeVegetation(s);
  spawnWildlife(s, spawnUnit);
  buildGrid(s);
  updateVision(s);
  return s;
}

// Com as árvores bloqueando, uma floresta pode fechar o caminho entre vilas: abre trilhas
// (o caminho mais curto que evita floresta; só derruba as árvores que estiverem no meio).
function carveTrails(s) {
  const W = s.w, N = W * s.h;
  // ponto de partida de cada vila: um tile livre logo ao lado do Centro da Vila
  const starts = s.players.map(p => {
    for (let r = 2; r <= 5; r++) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
      const x = p.start[0] + dx, y = p.start[1] + dy;
      if (x >= 0 && y >= 0 && x < W && y < s.h && s.pass[y * W + x]) return y * W + x;
    }
    return p.start[1] * W + p.start[0];
  });
  const land = i => TERRAINS[s.tiles[i].t].passavel && (s.tiles[i].bld === -1 || s.ents.get(s.tiles[i].bld)?.walk);
  const reach = from => {
    const seen = new Uint8Array(N), q = [from]; seen[from] = 1;
    for (let k = 0; k < q.length; k++) {
      const i = q[k], x = i % W, y = (i / W) | 0;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const nx = x + dx, ny = y + dy, ni = ny * W + nx;
        if (nx >= 0 && ny >= 0 && nx < W && ny < s.h && !seen[ni] && s.pass[ni]) { seen[ni] = 1; q.push(ni); }
      }
    }
    return seen;
  };
  for (let k = 1; k < starts.length; k++) {
    if (reach(starts[0])[starts[k]]) continue;
    // Dijkstra: floresta custa caro, o resto custa 1
    const dist = new Float64Array(N).fill(Infinity), prev = new Int32Array(N).fill(-1), done = new Uint8Array(N);
    const heap = [[0, starts[k]]]; dist[starts[k]] = 0;
    const ok = reach(starts[0]);
    let end = -1;
    while (heap.length) {
      let bi = 0; for (let j = 1; j < heap.length; j++) if (heap[j][0] < heap[bi][0]) bi = j;
      const [d, i] = heap[bi]; heap[bi] = heap[heap.length - 1]; heap.pop();
      if (done[i]) continue; done[i] = 1;
      if (ok[i]) { end = i; break; }
      const x = i % W, y = (i / W) | 0;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const nx = x + dx, ny = y + dy, ni = ny * W + nx;
        if (nx < 0 || ny < 0 || nx >= W || ny >= s.h || done[ni] || !land(ni)) continue;
        const nd = d + (s.tiles[ni].t === 'floresta' ? 8 : 1);
        if (nd < dist[ni]) { dist[ni] = nd; prev[ni] = i; heap.push([nd, ni]); }
      }
    }
    for (let i = end; i !== -1; i = prev[i]) {
      const t = s.tiles[i];
      if (t.t === 'floresta') { t.t = 'planicie'; t.res = null; t.amt = 0; updatePass(s, i); }
      t.trail = true; // trilha: a mata não volta a crescer aqui
    }
  }
}

// Vegetação densa: manchas de mato nas planícies e na beira das florestas. Dá para andar,
// mas não dá para construir em cima — é preciso mandar aldeões limparem.
function placeVegetation(s) {
  const noise = makeNoise(s.rng.int(1, 2 ** 30));
  const nearStart = (x, y) => s.players.some(p => Math.max(Math.abs(p.start[0] - x), Math.abs(p.start[1] - y)) <= 4);
  const forestAround = (x, y) => { let n = 0; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if (tileAt(s, x + dx, y + dy)?.t === 'floresta') n++; return n; };
  for (const t of s.tiles) {
    if ((t.t !== 'planicie' && t.t !== 'colina') || t.res || t.bld !== -1 || t.quarry || nearStart(t.x, t.y)) continue;
    const n = noise(t.x / 6, t.y / 6, 3);
    const edge = forestAround(t.x, t.y);
    if (n > 0.63 || (edge && s.rng.next() < 0.14 + edge * 0.05)) { t.veg = true; t.amt = NODES.mato.amt; }
  }
}

// Todas as sociedades: as facções de cada raça; as do Caos ficam com os demônios.
function societySlots() {
  const out = [];
  for (const [id, F] of Object.entries(FACTIONS)) {
    if (F.racas === '*') out.push({ race: 'demonios', faction: id });
    else for (const r of F.racas) out.push({ race: r, faction: id });
  }
  return out;
}
// a vila nasce já inclinada para a sua sociedade (e continua sendo puxada até chegar lá)
function seedDestiny(p, faction) {
  p.destino = faction;
  for (const [k, v] of Object.entries(FACTIONS[faction].reforco || {})) if (k in p.axes) p.axes[k] += v * 25;
}

function nodeInit(t) {
  if (t.t === 'floresta') { t.amt = NODES.floresta.amt; if (t.res === 'madeira') t.amt = NODES.madeira.amt; return; }
  if (t.res && NODES[t.res] && TERRAINS[t.t].passavel) t.amt = NODES[t.res].amt;
  else if (t.res === 'peixe') t.res = null;
}
// recurso coletável no tile (ou null)
export function nodeOf(t) {
  if (!t || t.amt <= 0) return null;
  if (t.veg) return NODES.mato;
  if (t.t === 'floresta') return t.felled ? NODES.tronco : t.res === 'madeira' ? NODES.madeira : NODES.floresta;
  return t.res ? NODES[t.res] : null;
}

function genLeader(rng, race) { const [a, b] = RACES[race].nomes; return rng.pick(a) + rng.pick(b); }
function makePlayer(s, id, race, nome, isPlayer) {
  const R = RACES[race];
  const axes = {};
  for (const k in AXES) axes[k] = R.axesIniciais[k] || 0;
  const cn = s.rng.int(0, R.cidades.length - 1);
  return {
    id, race, color: CIV_COLORS[id % CIV_COLORS.length], isPlayer, alive: true,
    nome: nome?.trim() || `${R.povo} de ${R.cidades[cn]}`, cityName: R.cidades[cn],
    res: { ...START_RES }, pop: 0, popCap: 0, age: 0, ups: new Set(),
    axes, chaos: 0, faction: null, factionHistory: [], commander: { nome: genLeader(s.rng, race), alive: true },
    rel: {}, diplo: {}, since: {}, met: new Set(), chronicle: [], recentEvents: [], mods: [],
    nextEvent: 150 + s.rng.range(0, 60), lastAlert: -99,
    stats: { mortos: 0, perdidos: 0, coletado: 0, construidos: 0, destruidos: 0 },
    ai: isPlayer ? null : { nextWave: 360 + s.rng.range(0, 180), waveSize: 3, think: s.rng.range(0, 1) },
  };
}

function setupStart(s, p, [sx, sy]) {
  p.start = [sx, sy];
  // limpa a área do centro e garante recursos por perto (como num mapa de AoE)
  for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) {
    const t = tileAt(s, sx + dx, sy + dy);
    if (t && (t.t === 'agua' || t.t === 'montanha' || t.t === 'floresta' || t.t === 'pantano')) { t.t = 'planicie'; }
    if (t) { t.res = null; t.amt = 0; }
  }
  const ring = (r0, r1) => {
    const out = [];
    for (let dy = -r1; dy <= r1; dy++) for (let dx = -r1; dx <= r1; dx++) {
      const d = Math.max(Math.abs(dx), Math.abs(dy));
      const t = tileAt(s, sx + dx, sy + dy);
      if (d >= r0 && d <= r1 && t && TERRAINS[t.t].passavel && t.t !== 'floresta' && !t.res) out.push(t);
    }
    return s.rng.shuffle(out);
  };
  const cluster = (res, n, r0, r1) => {
    const c = ring(r0, r1)[0];
    if (!c) return;
    let placed = 0;
    for (let k = 0; k < 30 && placed < n; k++) {
      const t = tileAt(s, c.x + s.rng.int(-1, 1), c.y + s.rng.int(-1, 1));
      if (t && TERRAINS[t.t].passavel && t.t !== 'floresta' && !t.res && Math.max(Math.abs(t.x - sx), Math.abs(t.y - sy)) > 3) { t.res = res; t.amt = NODES[res].amt; placed++; }
    }
  };
  cluster('trigo', 5, 5, 6);
  cluster('trigo', 3, 6, 9);
  cluster('ouro', 4, 7, 9);
  cluster('pedra', 3, 8, 10);
  cluster('ferro', 2, 11, 14);
  // um bosque perto, se não houver
  const forestNear = ring(4, 9).length && tilesInR(s, sx, sy, 9).filter(t => t.t === 'floresta').length;
  if (forestNear < 12) {
    const c = ring(6, 8)[0];
    if (c) for (const t of tilesInR(s, c.x, c.y, 2)) if (t.t !== 'agua' && t.t !== 'montanha' && !t.res && Math.max(Math.abs(t.x - sx), Math.abs(t.y - sy)) > 4) { t.t = 'floresta'; t.amt = NODES.floresta.amt; }
  }
  rebuildPass(s);
  const tc = placeBuilding(s, p.id, 'centro', sx - 1, sy - 1, true);
  tc.built = 1; tc.hp = tc.maxhp;
  for (let i = 0; i < 3; i++) spawnUnit(s, p.id, 'aldeao', sx + 2.2 + (i % 2) * 0.6, sy - 0.5 + i * 0.7);
  spawnUnit(s, p.id, 'guerreiro', sx - 2.2, sy + 1.5);
  recalcPop(s, p);
}

// ---------------------------------------------------------- utilidades
export const tileAt = (s, x, y) => (x >= 0 && y >= 0 && x < s.w && y < s.h ? s.tiles[y * s.w + x] : null);
export function tilesInR(s, x, y, r) {
  const out = [];
  for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) { const t = tileAt(s, x + dx, y + dy); if (t) out.push(t); }
  return out;
}
export const unitName = (s, u) => (u.type === 'elite' ? FACTIONS[u.eliteFac]?.elite.nome || 'Elite' : RACE_UNIT_NAMES[s.players[u.owner].race]?.[u.type] || UNITS[u.type].nome);
export const unitTypeName = (p, type) => (type === 'elite' ? FACTIONS[p.faction]?.elite.nome || 'Elite' : RACE_UNIT_NAMES[p.race]?.[type] || UNITS[type].nome);
export const isEnemy = (s, a, b) => a !== b && s.players[a].diplo[b] === 'guerra';
export const factionOf = p => (p.faction ? FACTIONS[p.faction] : null);
export const modSum = (p, k) => p.mods.reduce((a, m) => a + (m[k] || 0), 0);
export function feed(s, pid, msg, tipo = 'info', at = null) {
  if (pid === null || [].concat(pid).includes(s.playerId)) s.feed.push({ t: s.time, msg, tipo, at });
}
export function chron(s, p, msg, imp = false) { p.chronicle.push({ t: s.time, msg, importante: imp }); }
export const clock = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;

// distância de um ponto até a borda de uma entidade
export function edgeDist(e, x, y) {
  if (e.kind === 'u') return Math.sqrt(d2(e.x, e.y, x, y));
  const cx = clamp(x, e.x, e.x + e.size), cy = clamp(y, e.y, e.y + e.size);
  return Math.sqrt(d2(cx, cy, x, y));
}
export const center = e => (e.kind === 'u' ? [e.x, e.y] : [e.x + e.size / 2, e.y + e.size / 2]);

// ---------------------------------------------------------- multiplicadores (raça, facção, pesquisas)
export function unitStats(s, owner, type, u = null) {
  const p = s.players[owner], U = UNITS[type];
  if (U.animal) return { hp: U.hp, atk: U.atk, arm: [...U.arm], range: U.range };
  const R = RACES[p.race], F = factionOf(p);
  let hp = U.hp, atk = U.atk, arm = [...U.arm], range = U.range;
  if (type === 'elite') {
    const fac = FACTIONS[u?.eliteFac || p.faction];
    const m = fac?.elite.mult || 1.4;
    hp *= m; atk *= m;
  }
  if (U.classe !== 'civil') {
    hp *= R.militar; atk *= R.militar;
    if (F?.bonus.military) { hp *= F.bonus.military; atk *= F.bonus.military; }
    if (p.ups.has('veteranos') && U.classe === 'inf') hp *= 1.2;
    if (U.classe === 'inf' || U.classe === 'cav' || type === 'elite') {
      if (p.ups.has('forja1')) atk += 1;
      if (p.ups.has('forja2')) atk += 2;
      if (p.ups.has('armadura1')) { arm[0] += 1; arm[1] += 1; }
      if (p.ups.has('armadura2')) { arm[0] += 1; arm[1] += 2; }
    }
    if (U.classe === 'arq' && p.ups.has('flechas')) { atk += 1; range += 1; }
    atk *= 1 + modSum(p, 'military');
  } else if (p.ups.has('tear')) hp += 15;
  return { hp: Math.round(hp), atk, arm, range };
}
export function unitCost(p, type) {
  const c = { ...UNITS[type].custo };
  if (UNITS[type].classe !== 'civil') for (const k in c) c[k] = Math.round(c[k] * RACES[p.race].custoMilitar);
  return c;
}
// coleta 1,5x mais rápida (a progressão é que é lenta: idades caras e demoradas)
const GATHER_SPEED = 1.5;
// desgaste dos recursos do mapa: cada unidade coletada tira 5 do tile (árvore, minério, frutas...)
const NODE_WEAR = 5;
function gatherMult(p, res) {
  const R = RACES[p.race], F = factionOf(p);
  let m = GATHER_SPEED + modSum(p, 'gather') + (F?.bonus.happy || 0) / 200;
  if (res === 'madeira') { if (p.ups.has('machado')) m += 0.2; if (p.ups.has('serra')) m += 0.2; }
  if (res === 'pedra' || res === 'ouro' || res === 'ferro') { if (p.ups.has('picareta')) m += 0.2; }
  if (res === 'comida') { if (p.ups.has('arado')) m += 0.2; m *= R.crescimento ** 0.3 * (F?.bonus.growth || 1); }
  if (res === 'ouro') m *= R.ouro * (F?.bonus.gold || 1);
  return m;
}
const buildMult = p => RACES[p.race].producao * (factionOf(p)?.bonus.prod || 1);
const researchMult = p => RACES[p.race].educacao * (factionOf(p)?.bonus.edu || 1) * (p.ups.has('sabedoria') ? 1.25 : 1);
const trainMult = (p, type) => buildMult(p) * (UNITS[type].villager ? RACES[p.race].crescimento ** 0.5 : 1);

export function canAfford(p, c) { return Object.entries(c || {}).every(([k, v]) => p.res[k] >= v); }
export function pay(p, c) { for (const [k, v] of Object.entries(c || {})) p.res[k] -= v; }
export function refund(p, c) { for (const [k, v] of Object.entries(c || {})) p.res[k] += v; }

// ---------------------------------------------------------- entidades
export function spawnUnit(s, owner, type, x, y, opts = {}) {
  const u = { id: s.nextId++, kind: 'u', owner, type, x, y, order: null, path: null, carry: null, cd: 0, face: 1, eliteFac: type === 'elite' ? s.players[owner].faction : null, acq: 0 };
  const st = unitStats(s, owner, type, u);
  u.hp = u.maxhp = st.hp;
  s.ents.set(u.id, u); s.units.push(u);
  return u;
}
export function placeBuilding(s, owner, type, x, y, free = false) {
  const B = BUILDINGS[type];
  const b = { id: s.nextId++, kind: 'b', owner, type, x, y, size: B.size, built: 0, queue: [], rally: null, cd: 0, walk: !!B.farm };
  const sec = factionOf(s.players[owner])?.bonus.security || 0;
  b.maxhp = Math.round(B.hp * (1 + sec / 50));
  b.hp = Math.max(1, b.maxhp * 0.1);
  if (B.farm) b.farmAmt = NODES.fazenda.amt;
  s.ents.set(b.id, b); s.buildings.push(b);
  for (let dy = 0; dy < B.size; dy++) for (let dx = 0; dx < B.size; dx++) { const t = tileAt(s, x + dx, y + dy); t.bld = b.id; t.muda = null; updatePass(s, t.y * s.w + t.x); }
  // empurra unidades que estiverem em cima
  if (!B.farm) for (const u of s.units) if (u.x >= x && u.x < x + B.size && u.y >= y && u.y < y + B.size) nudgeOut(s, u, b);
  return b;
}
function nudgeOut(s, u, b) {
  const spot = freeSpotNear(s, b, u.x, u.y);
  if (spot) { u.x = spot[0]; u.y = spot[1]; }
}
export function canPlace(s, pid, type, x, y) {
  const B = BUILDINGS[type];
  for (let dy = 0; dy < B.size; dy++) for (let dx = 0; dx < B.size; dx++) {
    const t = tileAt(s, x + dx, y + dy);
    if (!t) return 'Fora do mapa';
    if (!TERRAINS[t.t].passavel || t.t === 'floresta') return 'Terreno impróprio';
    if (t.bld !== -1) return 'Já há algo construído aqui';
    if (t.veg) return 'Vegetação no caminho (mande aldeões limparem)';
    if (t.res && t.amt > 0) return 'Há recursos aqui';
    if (pid === s.playerId && !s.vis[t.y * s.w + t.x]) return 'Área inexplorada';
  }
  for (const u of s.units) if (u.owner !== pid && isEnemy(s, pid, u.owner) && u.x >= x - 0.3 && u.x <= x + B.size + 0.3 && u.y >= y - 0.3 && u.y <= y + B.size + 0.3) return 'Inimigos no caminho';
  return null;
}
export function availableBuildings(s, p) {
  return Object.keys(BUILDINGS).filter(id => {
    const B = BUILDINGS[id];
    if (B.age > p.age) return false;
    if (B.raca && B.raca !== p.race) return false;
    if (B.cond && !B.cond(p)) return false;
    return true;
  });
}
export const hasBuilt = (s, pid, type) => s.buildings.some(b => b.owner === pid && b.type === type && b.built >= 1);
export function buildReqMissing(s, pid, type) {
  const B = BUILDINGS[type];
  return B.req && !hasBuilt(s, pid, B.req) ? BUILDINGS[B.req].nome : null;
}

function kill(s, e, by = null) {
  if (e.dead) return;
  e.dead = true;
  const killer = by != null && by >= 0 ? s.players[by] : null, victim = s.players[e.owner];
  if (killer && killer !== victim) {
    if (e.kind === 'u' && UNITS[e.type].animal) deed(s, killer, e.type === 'lobo' ? 'cacar_lobo' : 'cacar_cervo');
    else if (e.kind === 'u') {
      const civil = UNITS[e.type].villager;
      deed(s, killer, civil ? 'matar_aldeao' : 'matar_soldado');
      deed(s, victim, civil ? 'perder_povo' : 'perder_soldado');
      if (!victim.gaia) victim.rel[by] = clamp((victim.rel[by] ?? 0) - (civil ? 3 : 0.5), -100, 100);
    } else if (e.built >= 1) {
      deed(s, killer, 'destruir_predio');
      if (!victim.gaia) victim.rel[by] = clamp((victim.rel[by] ?? 0) - 4, -100, 100);
    }
  }
  s.ents.delete(e.id);
  const p = s.players[e.owner];
  if (e.kind === 'u') {
    s.units.splice(s.units.indexOf(e), 1);
    p.stats.perdidos++;
    if (by != null) s.players[by].stats.mortos++;
  } else {
    s.buildings.splice(s.buildings.indexOf(e), 1);
    for (let dy = 0; dy < e.size; dy++) for (let dx = 0; dx < e.size; dx++) { const t = tileAt(s, e.x + dx, e.y + dy); if (t && t.bld === e.id) { t.bld = -1; updatePass(s, t.y * s.w + t.x); } }
    if (e.built >= 1 && !BUILDINGS[e.type].farm) {
      s.fx.push({ kind: 'ruina', x: e.x + e.size / 2, y: e.y + e.size / 2, size: e.size, t: s.time });
      if (by != null) {
        s.players[by].stats.destruidos++;
        if (e.type === 'centro') {
          chron(s, s.players[by], `Destruímos o ${BUILDINGS[e.type].nome} de ${p.nome}.`, true);
          chron(s, p, `${s.players[by].nome} destruiu nosso ${BUILDINGS[e.type].nome}.`, true);
          gainAxes(s.players[by], 'guerra', 3);
          feed(s, [by, e.owner], `${s.players[by].nome} destruiu um Centro da Vila de ${p.nome}!`, by === s.playerId ? 'grande' : 'ruim', center(e));
        }
      }
    }
    recalcPop(s, p);
  }
}

export function recalcPop(s, p) {
  p.popCap = Math.min(POP_MAX, s.buildings.reduce((a, b) => a + (b.owner === p.id && b.built >= 1 ? BUILDINGS[b.type].pop || 0 : 0), 0));
  p.pop = s.units.reduce((a, u) => a + (u.owner === p.id ? 1 : 0), 0);
}

// ---------------------------------------------------------- comandos (jogador e IA usam os mesmos)
export function cmdMove(s, units, x, y, attackMove = false) {
  const n = units.length, side = Math.ceil(Math.sqrt(n));
  units.forEach((u, i) => {
    // formação simples em grade ao redor do ponto
    const ox = (i % side) - (side - 1) / 2, oy = Math.floor(i / side) - (side - 1) / 2;
    const tx = clamp(x + ox * 0.7, 0.5, s.w - 0.5), ty = clamp(y + oy * 0.7, 0.5, s.h - 0.5);
    setOrder(s, u, { t: attackMove ? 'amove' : 'move', x: tx, y: ty });
  });
}
export function cmdAttack(s, units, target) {
  for (const u of units) if (UNITS[u.type].atk > 0) setOrder(s, u, { t: 'attack', id: target.id });
}
export function cmdGather(s, units, x, y) {
  const t = tileAt(s, x, y);
  const N = nodeOf(t);
  for (const u of units) if (UNITS[u.type].villager) setOrder(s, u, N === NODES.mato ? { t: 'gather', x: t.x, y: t.y, res: 'madeira', clear: true, cx: t.x, cy: t.y } : { t: 'gather', x: t.x, y: t.y, res: N?.res });
}
export function cmdBuildHelp(s, units, b) {
  for (const u of units) if (UNITS[u.type].villager) {
    if (BUILDINGS[b.type].farm && b.built >= 1) setOrder(s, u, { t: 'farm', id: b.id });
    else setOrder(s, u, { t: 'build', id: b.id });
  }
}
export function cmdBuild(s, pid, units, type, x, y) {
  const p = s.players[pid];
  const err = canPlace(s, pid, type, x, y) || buildReqMissing(s, pid, type) && `Precisa de ${buildReqMissing(s, pid, type)}`;
  if (err) return err;
  if (!canAfford(p, BUILDINGS[type].custo)) return 'Recursos insuficientes';
  pay(p, BUILDINGS[type].custo);
  const b = placeBuilding(s, pid, type, x, y);
  cmdBuildHelp(s, units, b);
  return b;
}
export function cmdTrain(s, b, type) {
  const p = s.players[b.owner];
  if (b.built < 1 || b.queue.length >= 5) return 'Fila cheia';
  if (type === 'elite' && !p.faction) return 'Sua sociedade ainda não tem facção';
  if (UNITS[type].age > p.age) return `Precisa da idade ${AGES[UNITS[type].age].nome}`;
  const c = unitCost(p, type);
  if (!canAfford(p, c)) return 'Recursos insuficientes';
  pay(p, c);
  b.queue.push({ kind: 'unit', id: type, t: 0, total: UNITS[type].tempo, custo: c });
  return null;
}
export function techCost(p, id) { return id === 'idade' ? AGES[p.age + 1]?.custo : TECHS[id].custo; }
export function techAvailable(s, p, b, id) {
  if (id === 'idade') return p.age < AGES.length - 1 && !s.buildings.some(x => x.owner === p.id && x.queue.some(q => q.id === 'idade'));
  const T = TECHS[id];
  if (p.ups.has(id) || T.age > p.age || (T.req && !p.ups.has(T.req))) return false;
  return !s.buildings.some(x => x.owner === p.id && x.queue.some(q => q.id === id));
}
export function cmdResearch(s, b, id) {
  const p = s.players[b.owner];
  if (b.built < 1 || b.queue.length >= 5) return 'Fila cheia';
  if (!techAvailable(s, p, b, id)) return 'Indisponível';
  const c = techCost(p, id);
  if (!canAfford(p, c)) return 'Recursos insuficientes';
  pay(p, c);
  b.queue.push({ kind: 'tech', id, t: 0, total: id === 'idade' ? AGES[p.age + 1].tempo : TECHS[id].tempo, custo: c });
  return null;
}
export function cmdCancel(s, b, i) {
  const q = b.queue[i];
  if (!q) return;
  refund(s.players[b.owner], q.custo);
  b.queue.splice(i, 1);
}
export function cmdRally(s, b, x, y) { b.rally = [x, y]; }
export function cmdStop(s, units) { for (const u of units) setOrder(s, u, null); }
export function cmdDelete(s, e) { if (e.kind === 'b' && e.built < 1) refund(s.players[e.owner], BUILDINGS[e.type].custo); kill(s, e); }

// clique direito "inteligente" (como em todo RTS)
export function smartCommand(s, pid, units, x, y) {
  if (!units.length) return null;
  const tx = Math.floor(x), ty = Math.floor(y), t = tileAt(s, tx, ty);
  if (!t) return null;
  // inimigo sob o cursor?
  const enemyU = s.units.find(u => isEnemy(s, pid, u.owner) && d2(u.x, u.y, x, y) < 0.36 && (pid !== s.playerId || s.vis[Math.floor(u.y) * s.w + Math.floor(u.x)] === 2));
  const b = t.bld !== -1 ? s.ents.get(t.bld) : null;
  if (enemyU) { cmdAttack(s, units, enemyU); return { kind: 'attack', target: enemyU }; }
  if (b && isEnemy(s, pid, b.owner)) { cmdAttack(s, units, b); return { kind: 'attack', target: b }; }
  const vill = units.filter(u => UNITS[u.type].villager), others = units.filter(u => !UNITS[u.type].villager);
  if (b && b.owner === pid) {
    if (vill.length) {
      if (b.built < 1 || b.hp < b.maxhp || BUILDINGS[b.type].farm) cmdBuildHelp(s, vill, b);
      else if (BUILDINGS[b.type].drop) for (const u of vill) setOrder(s, u, u.carry ? { t: 'return', resume: u.order } : { t: 'move', x: x, y: y });
      else cmdMove(s, vill, x, y);
    }
    if (others.length) cmdMove(s, others, x, y);
    return { kind: 'move' };
  }
  if (nodeOf(t) && vill.length) {
    cmdGather(s, vill, tx, ty);
    if (others.length) cmdMove(s, others, x, y);
    return { kind: 'gather', res: nodeOf(t).res };
  }
  cmdMove(s, units, x, y);
  return { kind: 'move' };
}

function setOrder(s, u, order) {
  u.order = order;
  u.path = null; u.pathTo = null; u.stuck = 0;
}

// ---------------------------------------------------------- movimento
function ensurePath(s, u, goal) {
  const key = goal.x * 100000 + goal.y * 10 + (goal.w || 1);
  if (u.path && u.pathTo === key) return;
  if (s.pathBudget <= 0 || (u.nextPath && u.nextPath > s.time)) { u.path = null; return; }
  s.pathBudget--;
  u.path = findPath(s, u.x, u.y, goal);
  u.pathTo = key;
  u.nextPath = s.time + 0.6; // não recalcula mais rápido que isso
}
// anda pelo caminho; devolve true quando chegou ao fim
function walk(s, u, dt, finalX, finalY) {
  const sp = UNITS[u.type].speed * (u.run ? UNITS[u.type].runMult || 1 : 1) * (1 + modSum(s.players[u.owner], 'speed')) * dt;
  let tx, ty;
  if (u.path && u.path.length) [tx, ty] = u.path[0];
  else if (finalX != null) { tx = finalX; ty = finalY; } else return true;
  const dx = tx - u.x, dy = ty - u.y, d = Math.hypot(dx, dy);
  if (dx) u.face = dx > 0 ? 1 : -1;
  if (d <= sp) {
    u.x = tx; u.y = ty;
    if (u.path && u.path.length) u.path.shift();
    return !(u.path && u.path.length) && (finalX == null || (Math.abs(u.x - finalX) < 0.05 && Math.abs(u.y - finalY) < 0.05));
  }
  const nx = u.x + dx / d * sp, ny = u.y + dy / d * sp;
  if (walkable(s, Math.floor(nx), Math.floor(ny)) || !walkable(s, Math.floor(u.x), Math.floor(u.y))) { u.x = nx; u.y = ny; u.stuck = 0; }
  else { u.path = null; u.pathTo = null; u.stuck = (u.stuck || 0) + 1; u.direct = false; }
  return false;
}
function moveToward(s, u, dt, goal, fx, fy) {
  // perto e com caminho livre: anda reto, sem A*
  const dd = Math.hypot(fx - u.x, fy - u.y);
  if (dd < 9 && (s.tickN + u.id) % 10 === 0) u.direct = clearLine(s, u.x, u.y, fx, fy);
  if (u.direct && dd < 9) { u.path = null; return walk(s, u, dt, fx, fy); }
  ensurePath(s, u, goal);
  if (!u.path && Math.hypot(fx - u.x, fy - u.y) > 2) {
    // sem caminho calculado ainda: espera um pouco (o orçamento de A* volta no próximo passo)
    return false;
  }
  return walk(s, u, dt, u.path && u.path.length ? null : fx, u.path && u.path.length ? null : fy);
}

// ---------------------------------------------------------- comportamento das unidades
function nearestDrop(s, u, res) {
  let best = null, bd = Infinity;
  for (const b of s.buildings) {
    if (b.owner !== u.owner || b.built < 1) continue;
    const D = BUILDINGS[b.type].drop;
    if (!D || !D.includes(res)) continue;
    const d = edgeDist(b, u.x, u.y);
    if (d < bd) { bd = d; best = b; }
  }
  return best;
}
export function nearestNode(s, x, y, res, r = 8, skip = null) {
  let best = null, bd = Infinity;
  const x0 = Math.floor(x), y0 = Math.floor(y);
  for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
    const t = tileAt(s, x0 + dx, y0 + dy);
    const N = nodeOf(t);
    if (!N || (res === 'mato' ? N !== NODES.mato : N === NODES.mato || (res && N.res !== res)) || t === skip || t.noReach > s.time || (typeof skip === 'function' && skip(t))) continue;
    // só recursos com um lado livre (árvore no meio da mata fechada não dá para alcançar)
    if (!reachableSide(s, t.x, t.y)) continue;
    const d = dx * dx + dy * dy;
    if (d < bd) { bd = d; best = t; }
  }
  return best;
}
function reachableSide(s, x, y) {
  for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]]) if (walkable(s, x + dx, y + dy)) return true;
  return false;
}
function deplete(s, t) {
  if (t.veg) { t.veg = false; t.amt = 0; s.fx.push({ kind: 'mato', x: t.x, y: t.y, t: s.time }); return; }
  if (t.t === 'floresta' && !t.felled) {
    // a árvore cai: fica um tronco no chão (mais um pouco de madeira) até alguém tirar
    t.felled = true; t.fallT = s.time; t.amt = NODES.tronco.amt;
    return;
  }
  if (t.t === 'floresta') {
    // tronco retirado: o chão fica limpo e plano (dá para construir)
    const oak = t.res === 'madeira';
    t.t = 'planicie'; t.res = null; t.felled = false; t.exForest = true; // a mata tenta voltar aqui
    (s.exForest ??= []).push(t.y * s.w + t.x);
    updatePass(s, t.y * s.w + t.x);
    s.fx.push({ kind: 'toco', x: t.x, y: t.y, t: s.time, oak });
  } else {
    if (t.carc) s.fx.push({ kind: 'sumir', x: t.carc.x, y: t.carc.y, type: t.carc.type, dir: t.carc.dir, id: t.carc.id, t: s.time });
    t.res = null; t.carc = null;
  }
  t.amt = 0;
}

// ---- a mata se renova: na beira das florestas nascem mudas que viram árvores com o tempo
// (carvalho = madeira nobre, mais comum perto de outros carvalhos). Nunca perto de prédios,
// nas trilhas, nem onde a árvore fecharia uma passagem.
export const MUDA_TEMPO = 240;           // segundos de muda até árvore adulta
const RING8 = [[1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]];
function mudaSpot(s, t) {
  if (t.t !== 'planicie' || t.res || t.veg || t.muda || t.trail || t.quarry || t.bld !== -1) return false;
  let trees = 0, arcs = 0;
  const open = RING8.map(([dx, dy]) => { const n = tileAt(s, t.x + dx, t.y + dy); return !!n && s.pass[n.y * s.w + n.x] === 1; });
  for (let k = 0; k < 8; k++) {
    const n = tileAt(s, t.x + RING8[k][0], t.y + RING8[k][1]);
    if (n?.t === 'floresta' && !n.felled) trees++;
    if (open[k] && !open[(k + 7) % 8]) arcs++;
  }
  if ((trees < 1 && !t.exForest) || arcs > 1) return false;   // perto da mata (ou onde ela estava); mais de um trecho livre em volta = é passagem
  for (const b of s.buildings) if (t.x >= b.x - 3 && t.x < b.x + b.size + 3 && t.y >= b.y - 3 && t.y < b.y + b.size + 3) return false;
  return true;
}
function forestTick(s) {
  s.mudas ??= [];
  // crescem
  for (let k = s.mudas.length - 1; k >= 0; k--) {
    const t = s.tiles[s.mudas[k]];
    if (!t.muda) { s.mudas.splice(k, 1); continue; }
    if (s.time - t.muda.t0 < MUDA_TEMPO) continue;
    if (t.bld !== -1 || t.res || s.units.some(u => Math.floor(u.x) === t.x && Math.floor(u.y) === t.y)) continue; // espera o chão ficar livre
    t.t = 'floresta'; t.res = t.muda.oak ? 'madeira' : null; t.felled = false; t.muda = null; t.trail = false;
    nodeInit(t); updatePass(s, s.mudas[k]); s.mudas.splice(k, 1);
  }
  // nascem
  // até ~1 muda para cada 120 tiles do mapa; tenta bastante lugar por vez (as mudas são a única
  // forma de a madeira voltar, e cada árvore rende pouco com o desgaste dos recursos)
  if (s.mudas.length >= Math.max(10, (s.w * s.h) / 80)) return;
  s.exForest ??= [];
  for (let n = 0; n < 60; n++) {
    // metade das tentativas é onde já houve floresta derrubada
    const i = n % 2 && s.exForest.length ? s.exForest[s.rng.int(0, s.exForest.length - 1)] : s.rng.int(0, s.w * s.h - 1), t = s.tiles[i];
    if (!mudaSpot(s, t)) continue;
    let oaks = 0;
    for (const [dx, dy] of RING8) { const o = tileAt(s, t.x + dx, t.y + dy); if (o?.t === 'floresta' && o.res === 'madeira') oaks++; }
    t.muda = { t0: s.time, oak: s.rng.chance(oaks ? 0.4 : 0.05) };
    s.mudas.push(i);
  }
}

function unitUpdate(s, u, dt) {
  const U = UNITS[u.type], p = s.players[u.owner];
  u.working = null;
  if (u.cd > 0) u.cd -= dt;
  if (U.animal) animalThink(s, u, dt, unitsNear, setOrder);
  let o = u.order;
  // militares parados procuram inimigos por perto
  if ((!o || o.t === 'amove') && U.classe !== 'civil' && !U.animal) {
    u.acq -= dt;
    if (u.acq <= 0) {
      u.acq = 0.5;
      const tgt = findTarget(s, u, U.los);
      if (tgt) { u.order = { t: 'attack', id: tgt.id, back: o }; u.path = null; o = u.order; }
    }
  }
  if (!o) return;
  switch (o.t) {
    case 'move':
    case 'amove': {
      const done = moveToward(s, u, dt, { x: Math.floor(o.x), y: Math.floor(o.y) }, o.x, o.y);
      if (done || (u.stuck > 20)) u.order = null;
      if (!u.path && Math.hypot(o.x - u.x, o.y - u.y) < 0.6) u.order = null;
      break;
    }
    case 'attack': {
      const tg = s.ents.get(o.id);
      if (!tg || tg.dead || !isEnemy(s, u.owner, tg.owner)) { u.order = o.back && (o.back.t === 'amove' || UNITS[u.type].villager) ? o.back : null; u.path = null; break; }
      const st = unitStats(s, u.owner, u.type, u);
      const [cx, cy] = center(tg);
      const dist = edgeDist(tg, u.x, u.y);
      if (dist <= st.range + 0.25) {
        u.path = null;
        u.face = cx > u.x ? 1 : -1;
        if (u.cd <= 0) { u.cd = U.rof; strike(s, u, tg, st); }
      } else {
        // se o alvo andou muito, recalcula o caminho
        if (tg.kind === 'u' && u.path && u.chase && Math.hypot(u.chase[0] - tg.x, u.chase[1] - tg.y) > 2) u.pathTo = null;
        if (tg.kind === 'u' && !u.path) u.chase = [tg.x, tg.y];
        const goal = tg.kind === 'u' ? { x: Math.floor(tg.x), y: Math.floor(tg.y) } : { x: tg.x, y: tg.y, w: tg.size, h: tg.size };
        moveToward(s, u, dt, goal, cx, cy);
        if (u.stuck > 40) u.order = null;
        // perseguição longa demais: desiste
        if (tg.kind === 'u' && o.back !== undefined && dist > U.los + 6) u.order = o.back || null;
      }
      break;
    }
    case 'gather': {
      const t = tileAt(s, o.x, o.y);
      let N = nodeOf(t);
      if (!N && o.clear) {
        // limpando: segue para o mato vizinho (perto de onde mandaram limpar)
        const nt = nearestNode(s, o.cx + 0.5, o.cy + 0.5, 'mato', 3);
        if (nt) { u.order = { ...o, x: nt.x, y: nt.y }; u.path = null; }
        else { u.order = u.carry ? { t: 'return', resume: null } : null; if (!u.order) idleAlert(s, u); }
        break;
      }
      if (!N) {
        const nt = nearestNode(s, u.x, u.y, o.res, 8);
        if (nt) { u.order = { t: 'gather', x: nt.x, y: nt.y, res: o.res }; u.path = null; }
        else if (u.carry) u.order = { t: 'return', resume: null };
        else { u.order = null; idleAlert(s, u); }
        break;
      }
      if (u.carry && (u.carry.r !== N.res || u.carry.a >= U.carry)) { u.order = { t: 'return', resume: o }; u.path = null; break; }
      const dist = Math.hypot(t.x + 0.5 - u.x, t.y + 0.5 - u.y);
      if (dist <= 1.5) {
        u.path = null;
        u.face = t.x + 0.5 > u.x ? 1 : -1;
        // cada golpe tira NODE_WEAR vezes mais do recurso no mapa do que o aldeão leva
        // (o ganho por golpe não muda; os recursos do mapa é que acabam mais rápido)
        const wear = Math.min(N.rate * gatherMult(p, N.res) * dt * NODE_WEAR, t.amt);
        const amt = wear / NODE_WEAR;
        t.amt -= wear;
        if (!u.carry) u.carry = { r: N.res, a: 0 };
        u.carry.a += amt;
        u.working = N.res;
        if (t.t === 'floresta') t.chopT = s.time;
        if (N.caos) deed(s, p, 'colher_veu', amt);
        else if (N.res === 'ouro') deed(s, p, 'minerar_ouro', amt);
        else if (N.res === 'madeira') deed(s, p, 'derrubar_mata', amt);
        if (t.amt <= 0) deplete(s, t);
      } else {
        moveToward(s, u, dt, { x: t.x, y: t.y }, t.x + 0.5, t.y + 0.5);
        // parado há 3 s sem chegar (recurso cercado): procura outro do mesmo tipo
        if (o.lp && Math.hypot(u.x - o.lp[0], u.y - o.lp[1]) < 0.02) o.wait = (o.wait || 0) + dt; else { o.wait = 0; o.lp = [u.x, u.y]; }
        if (o.wait > 3) {
          t.noReach = s.time + 90; // ninguém consegue chegar aqui por um tempo: os outros também evitam
          const nt = nearestNode(s, u.x, u.y, N.res, 10, t);
          if (nt) { u.order = { t: 'gather', x: nt.x, y: nt.y, res: o.res }; u.path = null; u.pathTo = null; }
          else { u.order = u.carry ? { t: 'return', resume: null } : null; if (!u.order) idleAlert(s, u); }
        }
      }
      break;
    }
    case 'farm': {
      const b = s.ents.get(o.id);
      if (!b || b.dead || b.farmAmt <= 0) { u.order = null; idleAlert(s, u); break; }
      if (u.carry && (u.carry.r !== 'comida' || u.carry.a >= U.carry)) { u.order = { t: 'return', resume: o }; u.path = null; break; }
      const [cx, cy] = center(b);
      if (Math.hypot(cx - u.x, cy - u.y) <= 1.1) {
        const amt = Math.min(NODES.fazenda.rate * gatherMult(p, 'comida') * dt, b.farmAmt);
        b.farmAmt -= amt;
        deed(s, p, 'cultivar', amt);
        if (!u.carry) u.carry = { r: 'comida', a: 0 };
        u.carry.a += amt;
        u.working = 'fazenda';
        if (b.farmAmt <= 0) { feed(s, u.owner, 'Uma fazenda se esgotou.', 'info', [cx, cy]); kill(s, b); }
      } else { u.path = null; walk(s, u, dt, cx + (u.id % 3 - 1) * 0.4, cy + ((u.id >> 2) % 3 - 1) * 0.4); }
      break;
    }
    case 'return': {
      if (!u.carry || u.carry.a <= 0) { u.carry = null; u.order = o.resume || null; u.path = null; break; }
      const b = nearestDrop(s, u, u.carry.r);
      if (!b) { u.order = null; if (u.owner === s.playerId) alertOnce(s, 'nodrop', 'Construa um depósito (Serraria, Mineração ou Moinho) perto dos recursos.'); break; }
      if (edgeDist(b, u.x, u.y) <= 0.9) {
        const a = Math.floor(u.carry.a * 10) / 10;
        p.res[u.carry.r] += a;
        p.stats.coletado += a;
        u.carry = null;
        u.order = o.resume || null; u.path = null;
      } else {
        moveToward(s, u, dt, { x: b.x, y: b.y, w: b.size, h: b.size }, ...center(b));
        // parado sem chegar (depósito fora de alcance): marca, para a IA construir um depósito perto
        if (o.lp && Math.hypot(u.x - o.lp[0], u.y - o.lp[1]) < 0.02) o.wait = (o.wait || 0) + dt; else { o.wait = 0; o.lp = [u.x, u.y]; }
      }
      break;
    }
    case 'build': {
      const b = s.ents.get(o.id);
      if (!b || b.dead) { u.order = null; break; }
      const done = b.built >= 1 && b.hp >= b.maxhp;
      if (done) { afterBuilt(s, u, b); break; }
      if (edgeDist(b, u.x, u.y) <= 0.9) {
        u.path = null;
        u.working = 'build';
        const B = BUILDINGS[b.type];
        if (b.built < 1) {
          const n = s.units.filter(v => v.order?.t === 'build' && v.order.id === b.id).length;
          const step = dt / B.tempo * buildMult(p) * (n ** 0.7) / n;
          b.built = Math.min(1, b.built + step);
          b.hp = Math.min(b.maxhp, b.hp + b.maxhp * step * 0.9);
          if (b.built >= 1) completeBuilding(s, b);
        } else b.hp = Math.min(b.maxhp, b.hp + b.maxhp * dt / B.tempo * 0.5); // reparo
      } else moveToward(s, u, dt, { x: b.x, y: b.y, w: b.size, h: b.size }, ...center(b));
      break;
    }
  }
}
function afterBuilt(s, u, b) {
  const B = BUILDINGS[b.type];
  if (B.farm) { u.order = { t: 'farm', id: b.id }; return; }
  // terminou um depósito: começa a coletar o recurso mais próximo dele
  if (B.drop && b.type !== 'centro') {
    const pref = B.drop[0];
    const nt = nearestNode(s, b.x + b.size / 2, b.y + b.size / 2, pref, 7) || (B.drop[1] && nearestNode(s, b.x + 1, b.y + 1, B.drop[1], 7)) || (B.drop[2] && nearestNode(s, b.x + 1, b.y + 1, B.drop[2], 7));
    if (nt) { u.order = { t: 'gather', x: nt.x, y: nt.y, res: nodeOf(nt).res }; u.path = null; return; }
  }
  // senão ajuda a construir algo próximo inacabado
  const other = s.buildings.find(x => x.owner === u.owner && x.built < 1 && edgeDist(x, u.x, u.y) < 8);
  if (other) { u.order = { t: 'build', id: other.id }; u.path = null; return; }
  u.order = null;
  idleAlert(s, u);
}
function completeBuilding(s, b) {
  const p = s.players[b.owner];
  b.hp = Math.max(b.hp, b.maxhp * 0.98);
  p.stats.construidos++;
  recalcPop(s, p);
  if (b.owner === s.playerId) feed(s, b.owner, `${BUILDINGS[b.type].nome} concluído.`, 'bom', center(b));
}
function idleAlert(s, u) { /* aldeões ociosos aparecem no botão de "aldeão ocioso" */ }
function alertOnce(s, key, msg) {
  if (s.alerts[key] && s.time - s.alerts[key] < 60) return;
  s.alerts[key] = s.time;
  feed(s, s.playerId, msg, 'ruim');
}

// ---------------------------------------------------------- combate
const targetBuf = [];
function findTarget(s, u, r) {
  let best = null, bs = Infinity;
  for (const v of unitsNear(s, u.x, u.y, r, targetBuf)) {
    if (!isEnemy(s, u.owner, v.owner) || UNITS[v.type].passive) continue;
    const civil = UNITS[v.type].classe === 'civil';
    const sc = d2(u.x, u.y, v.x, v.y) + (civil ? 9 : 0);
    if (sc < bs) { bs = sc; best = v; }
  }
  if (best) return best;
  // prédios inimigos por perto
  if (u.owner === GAIA) return best;
  for (const b of s.buildings) {
    if (!isEnemy(s, u.owner, b.owner)) continue;
    const d = edgeDist(b, u.x, u.y);
    if (d <= r && d < bs) { bs = d; best = b; }
  }
  return best;
}
function damage(s, st, attackerType, ownerId, tg, perf) {
  const U = UNITS[attackerType];
  let atk = st.atk;
  if (tg.kind === 'u') {
    const cls = UNITS[tg.type].classe;
    atk += U.bonus?.[cls] || 0;
    const ts = unitStats(s, tg.owner, tg.type, tg);
    atk -= perf ? ts.arm[1] : ts.arm[0];
  } else {
    atk += U.bonus?.predio || 0;
    atk -= perf ? 6 : 2;
  }
  return Math.max(1, atk);
}
function strike(s, u, tg, st) {
  const U = UNITS[u.type];
  if (U.perf) {
    const [cx, cy] = center(tg);
    s.proj.push({ x: u.x, y: u.y - 0.3, tx: cx, ty: cy, t: 0, dur: Math.max(0.15, Math.hypot(cx - u.x, cy - u.y) / 9), tid: tg.id, dmg: damage(s, st, u.type, u.owner, tg, true), owner: u.owner });
  } else hit(s, tg, damage(s, st, u.type, u.owner, tg, false), u.owner, u);
}
function hit(s, tg, dmg, by, attacker = null) {
  if (!tg || tg.dead) return;
  tg.hp -= dmg;
  tg.hitT = s.time;
  if (tg.owner === s.playerId && s.time - s.players[s.playerId].lastAlert > 15) {
    s.players[s.playerId].lastAlert = s.time;
    feed(s, s.playerId, tg.kind === 'b' ? `${BUILDINGS[tg.type].nome} sob ataque!` : 'Suas unidades estão sob ataque!', 'ruim', center(tg));
  }
  if (attacker) tg.lastHitBy = attacker.id;
  // revida ou foge
  if (tg.kind === 'u' && attacker && !tg.dead) {
    const TU = UNITS[tg.type], AU = UNITS[attacker.type];
    if (TU.classe !== 'civil' && !TU.animal && (!tg.order || tg.order.t === 'amove' || tg.order.t === 'move' && tg.owner !== s.playerId)) tg.order = { t: 'attack', id: attacker.id, back: tg.order };
    if (TU.villager && AU.animal && tg.order?.t !== 'attack') {
      tg.order = { t: 'attack', id: attacker.id, back: tg.order }; tg.path = null;
      if (tg.owner !== s.playerId) for (const v of unitsNear(s, tg.x, tg.y, 5, [])) {
        if (v.owner === tg.owner && UNITS[v.type].villager && v.order?.t !== 'attack') { v.order = { t: 'attack', id: attacker.id, back: v.order }; v.path = null; }
      }
    }
  }
  if (tg.hp <= 0) {
    if (tg.kind === 'u' && UNITS[tg.type].animal) {
      const t = makeCarcass(s, tg);
      // todos os aldeões que caçavam esse animal já começam a pegar a carne
      if (t) for (const v of s.units) {
        if (!UNITS[v.type].villager || v.order?.t !== 'attack' || v.order.id !== tg.id) continue;
        if (v.order.back && v.order.back.res !== 'comida') continue; // estava fazendo outra coisa: volta para ela
        v.order = { t: 'gather', x: t.x, y: t.y, res: 'comida' }; v.path = null;
      }
    } else if (tg.kind === 'u') s.fx.push({ kind: 'morte', x: tg.x, y: tg.y, t: s.time, owner: tg.owner, type: tg.type, id: tg.id });
    kill(s, tg, by);
  }
}
function buildingUpdate(s, b, dt) {
  const B = BUILDINGS[b.type], p = s.players[b.owner];
  if (b.built < 1) return;
  // fila de produção
  const q = b.queue[0];
  if (q) {
    if (q.kind === 'unit') {
      if (p.pop >= p.popCap) { if (b.owner === s.playerId) alertOnce(s, 'pop', 'População no limite: construa Casas.'); }
      else {
        q.t += dt * trainMult(p, q.id);
        if (q.t >= q.total) {
          b.queue.shift();
          const spot = freeSpotNear(s, b, b.rally?.[0], b.rally?.[1]);
          if (spot) {
            const u = spawnUnit(s, b.owner, q.id, spot[0], spot[1]);
            p.pop++;
            if (b.rally) {
              const rt = tileAt(s, Math.floor(b.rally[0]), Math.floor(b.rally[1]));
              if (UNITS[q.id].villager && nodeOf(rt)) u.order = { t: 'gather', x: rt.x, y: rt.y, res: nodeOf(rt).res };
              else u.order = { t: 'move', x: b.rally[0], y: b.rally[1] };
            }
          }
        }
      }
    } else {
      q.t += dt * researchMult(p);
      if (q.t >= q.total) { b.queue.shift(); finishTech(s, p, q.id, b); }
    }
  }
  // flechas
  if (B.tiro) {
    b.cd -= dt;
    if (b.cd <= 0) {
      b.cd = B.tiro.rof;
      const [cx, cy] = center(b);
      let tg = null, bd = Infinity;
      for (const v of unitsNear(s, cx, cy, B.tiro.range + b.size / 2, targetBuf)) {
        if (!isEnemy(s, b.owner, v.owner)) continue;
        const d = d2(cx, cy, v.x, v.y);
        if (d < bd) { bd = d; tg = v; }
      }
      if (tg) {
        const ts = unitStats(s, tg.owner, tg.type, tg);
        s.proj.push({ x: cx, y: cy - 0.8, tx: tg.x, ty: tg.y, t: 0, dur: Math.max(0.2, Math.sqrt(bd) / 9), tid: tg.id, dmg: Math.max(1, B.tiro.dmg - ts.arm[1]), owner: b.owner });
      }
    }
  }
  // cura (templo, câmara de sangue)
  if (B.cura && s.tickN % 20 === 0) {
    const [cx, cy] = center(b);
    for (const v of unitsNear(s, cx, cy, 5, targetBuf)) if (v.owner === b.owner && v.hp < v.maxhp) v.hp = Math.min(v.maxhp, v.hp + B.cura);
  }
}
function freeSpotNear(s, b, rx, ry) {
  const cx = b.x + b.size / 2, cy = b.y + b.size / 2;
  const cands = [];
  for (let r = 1; r <= 4; r++) {
    for (let dy = -r; dy < b.size + r; dy++) for (let dx = -r; dx < b.size + r; dx++) {
      if (dx > -r && dx < b.size + r - 1 && dy > -r && dy < b.size + r - 1) continue;
      const x = b.x + dx, y = b.y + dy;
      if (walkable(s, x, y)) cands.push([x + 0.5, y + 0.5]);
    }
    if (cands.length) break;
  }
  if (!cands.length) return null;
  const tx = rx ?? cx + 3, ty = ry ?? cy + 3;
  cands.sort((a, c) => d2(a[0], a[1], tx, ty) - d2(c[0], c[1], tx, ty));
  return cands[0];
}

function finishTech(s, p, id, b) {
  if (id === 'idade') {
    p.age++;
    const A = AGES[p.age];
    chron(s, p, `Avançou para a idade: ${A.nome}.`, true);
    feed(s, p.id === s.playerId ? p.id : null, p.id === s.playerId ? `Nova idade: ${A.nome}! ${A.desc}` : `${p.nome} avançou para a idade ${A.nome}.`, p.id === s.playerId ? 'grande' : 'info');
    if (p.id === s.playerId) s.queue.push({ type: 'era', era: p.age });
    evaluateFaction(s, p);
    return;
  }
  p.ups.add(id);
  deed(s, p, 'pesquisar');
  if (id === 'tear') for (const u of s.units) if (u.owner === p.id && UNITS[u.type].villager) { u.maxhp += 15; u.hp += 15; }
  if (id === 'veteranos') for (const u of s.units) if (u.owner === p.id && UNITS[u.type].classe === 'inf') { const st = unitStats(s, p.id, u.type, u); u.hp = u.hp * st.hp / u.maxhp; u.maxhp = st.hp; }
  feed(s, p.id, `Pesquisa concluída: ${TECHS[id].nome}.`, 'bom', center(b));
}

// ---------------------------------------------------------- ideologia, facções e eventos (do jogo original)
export function gainAxes(p, k, v) {
  if (!(k in p.axes)) return;
  if (v > 0) v *= RACES[p.race].afinidade[k] || 1;
  p.axes[k] = Math.max(0, p.axes[k] + v);
}
export function factionScores(p) {
  const out = [];
  for (const [id, F] of Object.entries(FACTIONS)) {
    if (F.racas !== '*' && !F.racas.includes(p.race)) continue;
    let sc = F.score(p.axes);
    if (F.racaBonus?.[p.race]) sc *= F.racaBonus[p.race];
    out.push({ id, score: sc, limiar: F.limiar, eraOk: p.age >= F.minEra, minEra: F.minEra });
  }
  return out.sort((a, b) => b.score - a.score);
}
function evaluateFaction(s, p) {
  if (p.age < 1) return;
  const all = factionScores(p);
  // vila com destino (Mundo vivo): a sociedade para a qual ela tende ganha preferência assim que
  // a idade permitir; quem já chegou lá não muda à toa
  const d = p.destino && all.find(f => f.id === p.destino);
  if (d && p.faction === p.destino) return;
  const ok = all.filter(f => f.eraOk && f.score >= f.limiar);
  if (d && d.eraOk && d.score >= d.limiar * 0.7 && !ok.includes(d)) ok.unshift(d);
  if (!ok.length) return;
  const best = d && ok.includes(d) ? d : ok[0];
  if (best.id === p.faction) return;
  const cur = all.find(f => f.id === p.faction)?.score ?? 0;
  if (p.faction && best.score <= cur * 1.15 + 4) return;
  const prev = factionOf(p);
  const F = FACTIONS[best.id];
  p.faction = best.id;
  p.factionHistory.push({ id: best.id, t: s.time });
  p.commander = { nome: genLeader(s.rng, p.race), alive: true };
  let msg;
  if (!prev) msg = `A sociedade se cristalizou: tornou-se ${F.nome}.`;
  else if (F.tags.includes('caos') && !prev.tags.includes('caos')) msg = `O Caos corrompeu a sociedade! ${prev.nome} caiu e ergueu-se ${F.nome}.`;
  else msg = `Revolução! ${prev.nome} deu lugar a ${F.nome}.`;
  if (prev) p.mods.push({ gather: -0.15, until: s.time + 60, src: 'Revolução' });
  chron(s, p, msg, true);
  if (p.id === s.playerId) { feed(s, p.id, msg, 'grande'); s.queue.push({ type: 'faccao', id: best.id, revolucao: !!prev, prev: prev?.nome }); }
  else if (p.met.has(s.playerId)) feed(s, s.playerId, `${p.nome}: ${msg}`, 'info');
}
// contexto que os eventos do jogo original esperam
function eventCiv(s, p) {
  const res = new Set();
  for (const b of s.buildings) if (b.owner === p.id) for (const t of tilesInR(s, b.x + 1, b.y + 1, 6)) if (t.res) res.add(t.res);
  return { civ: Object.assign(p, { era: p.age }), ctx: { res, atWar: s.players.some(o => o.alive && isEnemy(s, p.id, o.id) && p.met.has(o.id)), cities: 1 } };
}
export function eventOptions(s, p, ev, ctx) {
  const { civ, ctx: c } = eventCiv(s, p);
  return ev.opcoes.map((o, i) => ({ ...o, i })).filter(o => !o.cond || o.cond(civ, c, ctx));
}
function rollEvent(s, p) {
  const { civ, ctx } = eventCiv(s, p);
  const pool = EVENTS.filter(e => !e.contexto && !p.recentEvents.includes(e.id) && (!e.cond || e.cond(civ, ctx)));
  if (!pool.length) return;
  const ev = s.rng.weighted(pool, e => e.peso || 1);
  const ectx = {};
  if (ev.precisaInimigo) { const en = s.players.filter(o => o.alive && isEnemy(s, p.id, o.id) && p.met.has(o.id)); if (!en.length) return; ectx.enemy = s.rng.pick(en).id; }
  p.recentEvents.push(ev.id);
  if (p.recentEvents.length > 6) p.recentEvents.shift();
  if (p.isPlayer) { s.queue.push({ type: 'event', eventId: ev.id, ctx: ectx }); return; }
  const opts = eventOptions(s, p, ev, ectx);
  const R = RACES[p.race];
  const pick = s.rng.weighted(opts, o => {
    let w = 0.3;
    for (const [k, v] of Object.entries(o.ef.axes || {})) if (v > 0) w += v * (R.tendencia[k] ?? 0.25) * (1 + p.axes[k] / 25);
    return w;
  });
  resolveEvent(s, p, ev.id, pick.i, ectx);
}
export function resolveEvent(s, p, evId, i, ctx = {}) {
  const ev = EVENT_BY_ID[evId], opt = ev.opcoes[i];
  applyEffects(s, p, opt.ef, ctx);
  chron(s, p, `${ev.titulo}: ${opt.texto}.`, true);
}
export function fillText(s, p, txt, ctx = {}) {
  const lider = `${factionOf(p)?.lider || RACES[p.race].titulo} ${p.commander.nome}`;
  return txt.replaceAll('{capital}', p.cityName).replaceAll('{lider}', lider)
    .replaceAll('{inimigo}', ctx.enemy != null ? s.players[ctx.enemy].nome : 'o inimigo').replaceAll('{cidade}', 'a cidade');
}
export const leaderTitle = p => factionOf(p)?.lider || RACES[p.race].titulo;
export function duelOdds(p) { return clamp(0.5 + (RACES[p.race].militar - 1) * 0.6, 0.3, 0.75); }
function mainTC(s, p) { return s.buildings.find(b => b.owner === p.id && b.type === 'centro' && b.built >= 1) || s.buildings.find(b => b.owner === p.id); }
function applyEffects(s, p, ef, ctx) {
  for (const [k, v] of Object.entries(ef.axes || {})) gainAxes(p, k, v);
  if (ef.gold) p.res.ouro = Math.max(0, p.res.ouro + ef.gold);
  if (ef.mat) for (const [k, v] of Object.entries(ef.mat)) if (p.res[k] != null) p.res[k] += v;
  if (ef.progresso) p.res.ouro += ef.progresso;
  // felicidade vira ritmo de coleta (um povo feliz trabalha mais)
  if (ef.happy) p.mods.push({ gather: ef.happy[0] / 60, until: s.time + ef.happy[1] * 20, src: 'Ânimo do povo' });
  if (ef.security) p.mods.push({ military: ef.security[0] / 100, until: s.time + ef.security[1] * 20, src: 'Ordem' });
  const tc = mainTC(s, p);
  const spawnNear = type => { if (!tc) return; const sp = freeSpotNear(s, tc); if (sp) { spawnUnit(s, p.id, type, sp[0], sp[1]); p.pop++; } };
  if (ef.pop > 0) for (let i = 0; i < ef.pop; i++) spawnNear('aldeao');
  if (ef.pop < 0) { const v = s.units.find(u => u.owner === p.id && UNITS[u.type].villager); if (v) kill(s, v); }
  if (ef.unit) spawnNear('guerreiro');
  if (ef.relacoes) for (const o of s.players) if (o !== p) o.rel[p.id] = clamp((o.rel[p.id] || 0) + ef.relacoes, -100, 100);
  if (ef.relacaoAlvo && ctx.enemy != null) { const o = s.players[ctx.enemy]; o.rel[p.id] = clamp(o.rel[p.id] + ef.relacaoAlvo, -100, 100); }
  if (ef.duelo) {
    const win = ctx.duelResult ?? s.rng.chance(duelOdds(p));
    ctx.duelResult = win;
    if (win) p.mods.push({ military: 0.1, gather: 0.05, until: s.time + 120, src: 'Vitória em duelo' });
    else {
      p.mods.push({ military: -0.1, until: s.time + 120, src: 'Campeão derrotado' });
      if (ctx.enemy == null) { const novo = genLeader(s.rng, p.race); chron(s, p, `${p.commander.nome} morreu em duelo. ${novo} tomou o poder.`, true); p.commander = { nome: novo, alive: true }; }
    }
    feed(s, p.id, win ? 'Vitória no duelo! O povo se inflama.' : 'Derrota no duelo.', win ? 'bom' : 'ruim');
  }
}

function ideologyTick(s, p) {
  habitsTick(s, p, s.units, { isVillager: u => UNITS[u.type].villager, deed: (pp, k, q) => deed(s, pp, k, q) });
  // cada prédio puxa a sociedade um pouco por segundo
  for (const b of s.buildings) {
    if (b.owner !== p.id || b.built < 1) continue;
    for (const [k, v] of Object.entries(BUILDINGS[b.type].axes || {})) gainAxes(p, k, v / 60);
  }
  const F = factionOf(p);
  if (F?.reforco) for (const [k, v] of Object.entries(F.reforco)) gainAxes(p, k, v / 20);
  if (p.destino && p.faction !== p.destino) for (const [k, v] of Object.entries(FACTIONS[p.destino].reforco || {})) gainAxes(p, k, v / 12);
  for (const k in p.axes) p.axes[k] *= 0.9995;
  p.chaos = chaosTotal(p.axes);
  p.mods = p.mods.filter(m => !m.until || m.until > s.time);
  // facções especiais
  if (F?.bonus.praga) for (const v of s.units) if (isEnemy(s, p.id, v.owner) && s.buildings.some(b => b.owner === p.id && edgeDist(b, v.x, v.y) < 6)) v.hp -= 0.4;
  if (F?.bonus.infighting && s.rng.chance(1 / 40)) {
    const mil = s.units.filter(u => u.owner === p.id && UNITS[u.type].classe !== 'civil');
    if (mil.length > 4) { const v = s.rng.pick(mil); v.hp -= 15; if (v.owner === s.playerId) feed(s, p.id, `Briga interna: ${unitName(s, v)} foi ferido pelos irmãos de armas.`, 'ruim', [v.x, v.y]); }
  }
  for (const v of s.units) if (v.hp <= 0) kill(s, v);
}

// ---------------------------------------------------------- diplomacia em tempo real
export function attitude(s, a, b) {
  let v = raceRelation(a.race, b.race);
  const fa = factionOf(a), fb = factionOf(b);
  if (fa && fb) {
    if (a.faction === b.faction) v += 20;
    if (fa.odeia.some(t => t === b.faction || fb.tags.includes(t))) v -= 35;
    if (fb.odeia.some(t => t === a.faction || fa.tags.includes(t))) v -= 15;
  }
  let d = 0;
  for (const k in AXES) d += Math.abs(a.axes[k] - b.axes[k]);
  v += 15 - Math.min(45, d * 0.12);
  if (a.race !== b.race) v -= a.axes.xenofobia * 0.6 - a.axes.integracao * 0.4;
  if (a.diplo[b.id] === 'guerra') v -= 15;
  if (a.diplo[b.id] === 'pacto') v += 20;
  return clamp(v, -100, 100);
}
export function setStatus(s, a, b, st) { a.diplo[b.id] = st; b.diplo[a.id] = st; a.since[b.id] = s.time; b.since[a.id] = s.time; }
export function declareWar(s, a, b) {
  const prev = a.diplo[b.id];
  setStatus(s, a, b, 'guerra');
  deed(s, a, 'declarar_guerra');
  if (prev === 'pacto' || prev === 'tregua') deed(s, a, 'trair_pacto');
  b.rel[a.id] = clamp(b.rel[a.id] - 30, -100, 100);
  if (prev === 'pacto' || prev === 'tregua') for (const c of s.players) if (c !== a && c !== b) c.rel[a.id] = clamp(c.rel[a.id] - 15, -100, 100);
  chron(s, a, `Declarou guerra a ${b.nome}.`, true); chron(s, b, `${a.nome} nos declarou guerra.`, true);
  if (a.id === s.playerId || b.id === s.playerId || s.players[s.playerId].met.has(a.id)) feed(s, null, `${a.nome} declarou GUERRA a ${b.nome}!`, b.id === s.playerId ? 'ruim' : 'info');
}
export function makeTruce(s, a, b, kind = 'tregua') {
  setStatus(s, a, b, kind);
  deed(s, a, 'fazer_paz'); deed(s, b, 'fazer_paz');
  for (const u of s.units) if ((u.owner === a.id || u.owner === b.id) && u.order?.t === 'attack') { const t = s.ents.get(u.order.id); if (t && (t.owner === a.id || t.owner === b.id)) u.order = null; }
  chron(s, a, `${kind === 'pacto' ? 'Pacto de paz' : 'Trégua'} com ${b.nome}.`, true); chron(s, b, `${kind === 'pacto' ? 'Pacto de paz' : 'Trégua'} com ${a.nome}.`, true);
  if (a.id === s.playerId || b.id === s.playerId) feed(s, null, `${a.nome} e ${b.nome}: ${kind === 'pacto' ? 'PACTO DE PAZ' : 'trégua'}.`, 'grande');
}
export function aiAcceptsTruce(s, ai, from) {
  if (ai.diplo[from.id] !== 'guerra' || s.time - ai.since[from.id] < 120) return false;
  const pw = armyPower(s, ai.id) / Math.max(1, armyPower(s, from.id));
  if (ai.faction === 'vastrak' && pw > 0.6) return false;
  return pw < 1.1 || ai.rel[from.id] > -30 || s.rng.chance(0.15);
}
export function aiAcceptsPact(s, ai, from) {
  if (ai.diplo[from.id] !== 'tregua' && ai.diplo[from.id] !== 'paz') return false;
  if (s.time - ai.since[from.id] < 180) return false;
  const fa = factionOf(ai), fb = factionOf(from);
  if (fa && fb && (fa.odeia.some(t => t === from.faction || fb.tags.includes(t)) || fb.odeia.some(t => t === ai.faction || fa.tags.includes(t)))) return false;
  return ai.rel[from.id] >= 40;
}
export function armyPower(s, pid) {
  let pw = 0;
  for (const u of s.units) if (u.owner === pid && UNITS[u.type].classe !== 'civil') pw += unitStats(s, pid, u.type, u).atk * u.hp / 10;
  return pw;
}
export function tribute(s, a, b, k, amt) {
  if (a.res[k] < amt) return false;
  a.res[k] -= amt; b.res[k] += amt;
  deed(s, a, 'dar_tributo'); deed(s, b, 'receber_tributo');
  b.rel[a.id] = clamp(b.rel[a.id] + amt / (k === 'ouro' ? 4 : 8), -100, 100);
  return true;
}
function diplomacyTick(s) {
  for (const a of s.players) {
    if (!a.alive) continue;
    for (const b of s.players) {
      if (a === b || !b.alive) continue;
      a.rel[b.id] = clamp(a.rel[b.id] + (attitude(s, a, b) - a.rel[b.id]) * 0.02, -100, 100);
      if (a.id < b.id && a.diplo[b.id] === 'tregua' && s.time - a.since[b.id] > 300) setStatus(s, a, b, 'paz');
    }
  }
}

// ---------------------------------------------------------- visão e contato
export function updateVision(s) {
  const v = s.vis, W = s.w;
  for (let i = 0; i < v.length; i++) if (v[i] === 2) v[i] = 1;
  const see = (x, y, r) => {
    const r2 = r * r, x0 = Math.floor(x), y0 = Math.floor(y), ri = Math.ceil(r);
    for (let dy = -ri; dy <= ri; dy++) for (let dx = -ri; dx <= ri; dx++) {
      const nx = x0 + dx, ny = y0 + dy;
      if (nx >= 0 && ny >= 0 && nx < W && ny < s.h && dx * dx + dy * dy <= r2) v[ny * W + nx] = 2;
    }
  };
  for (const u of s.units) if (u.owner === s.playerId) see(u.x, u.y, UNITS[u.type].los);
  for (const b of s.buildings) if (b.owner === s.playerId) see(b.x + b.size / 2, b.y + b.size / 2, BUILDINGS[b.type].los || b.size + 2);
}
function contactTick(s) {
  for (const a of s.players) for (const b of s.players) {
    if (a.id >= b.id || a.met.has(b.id) || !a.alive || !b.alive) continue;
    const near = s.units.some(u => u.owner === a.id && s.units.some(v => v.owner === b.id && d2(u.x, u.y, v.x, v.y) < 64))
      || s.units.some(u => u.owner === a.id && s.buildings.some(x => x.owner === b.id && edgeDist(x, u.x, u.y) < 8))
      || s.units.some(u => u.owner === b.id && s.buildings.some(x => x.owner === a.id && edgeDist(x, u.x, u.y) < 8));
    if (!near) continue;
    a.met.add(b.id); b.met.add(a.id);
    if (a.id === s.playerId || b.id === s.playerId) {
      const o = a.id === s.playerId ? b : a;
      feed(s, s.playerId, `Primeiro contato: ${o.nome} (${RACES[o.race].nome}).`, 'grande');
      s.queue.push({ type: 'contato', civ: o.id });
    }
  }
}
function eliminationTick(s) {
  for (const p of s.players) {
    if (!p.alive) continue;
    const any = s.units.some(u => u.owner === p.id) || s.buildings.some(b => b.owner === p.id && b.built >= 1);
    if (any) continue;
    p.alive = false;
    for (const b of s.buildings.filter(x => x.owner === p.id)) kill(s, b);
    chron(s, p, 'Fomos extintos.', true);
    feed(s, null, `${p.nome} foi extinto!`, 'grande');
  }
  const me = s.players[s.playerId];
  if (!me.alive) { s.over = { tipo: 'derrota' }; return; }
  const others = s.players.filter(p => p.alive && p.id !== me.id);
  if (!others.length) s.over = { tipo: 'conquista' };
  else if (others.every(p => me.diplo[p.id] === 'pacto')) s.over = { tipo: 'paz' };
}

// ---------------------------------------------------------- passo da simulação
export function step(s, aiFn) {
  s.time += DT; s.tickN++;
  s.pathBudget = 8;
  for (const u of s.units) { u.px = u.x; u.py = u.y; } // posição anterior, para o desenho interpolar
  buildGrid(s);
  for (let i = s.units.length - 1; i >= 0; i--) { const u = s.units[i]; if (u && !u.dead) unitUpdate(s, u, DT); }
  separate(s);
  for (let i = s.buildings.length - 1; i >= 0; i--) { const b = s.buildings[i]; if (b && !b.dead) buildingUpdate(s, b, DT); }
  // projéteis
  for (const pr of s.proj) {
    pr.t += DT;
    if (pr.t >= pr.dur && !pr.done) { pr.done = true; const tg = s.ents.get(pr.tid); if (tg) hit(s, tg, pr.dmg, pr.owner, null); }
  }
  s.proj = s.proj.filter(p => !p.done);
  // a cada segundo
  if (s.tickN % 20 === 0) {
    for (const p of s.players) if (p.alive) {
      ideologyTick(s, p);
      if (s.tickN % 200 === 0) evaluateFaction(s, p);
      if (s.time >= p.nextEvent) { p.nextEvent = s.time + 160 + s.rng.range(0, 80); if (s.buildings.some(b => b.owner === p.id)) rollEvent(s, p); }
      if (p.ups.has('medicina')) for (const u of s.units) if (u.owner === p.id && u.hp < u.maxhp) u.hp = Math.min(u.maxhp, u.hp + 0.5);
      recalcPop(s, p);
    }
    if (s.tickN % 100 === 0) { diplomacyTick(s); contactTick(s); forestTick(s); }
    eliminationTick(s);
  }
  if (aiFn) for (const p of s.players) if (p.alive && !p.isPlayer) aiFn(s, p);
  if (s.tickN % 5 === 0) updateVision(s);
  if (s.fx.length > 300) s.fx.splice(0, s.fx.length - 300);
}

// unidades se afastam um pouco umas das outras (evita amontoado)
const sepBuf = [];
function separate(s) {
  for (const u of s.units) {
    if (u.order?.t === 'gather' || u.order?.t === 'farm' || u.order?.t === 'build') continue;
    for (const v of unitsNear(s, u.x, u.y, 0.45, sepBuf)) {
      if (v === u) continue;
      let dx = u.x - v.x, dy = u.y - v.y, d = Math.hypot(dx, dy);
      if (d < 0.001) { dx = ((u.id * 7) % 5) - 2; dy = ((u.id * 3) % 5) - 2; d = Math.hypot(dx, dy) || 1; }
      const push = (0.45 - d) * 0.25;
      const nx = u.x + dx / d * push, ny = u.y + dy / d * push;
      if (walkable(s, Math.floor(nx), Math.floor(ny))) { u.x = nx; u.y = ny; }
    }
  }
}

// ---------------------------------------------------------- mercado (preço sobe quando compram, cai quando vendem)
export function marketPrice(p, res, buy) {
  p.market = p.market || { comida: 100, madeira: 100, pedra: 130, ferro: 160 };
  const base = p.market[res];
  return Math.round(buy ? base * 1.15 : base * 0.85);
}
export function trade(s, p, res, buy) {
  if (!s.buildings.some(b => b.owner === p.id && b.type === 'mercado' && b.built >= 1)) return 'Precisa de um Mercado';
  const price = marketPrice(p, res, buy);
  if (buy) { if (p.res.ouro < price) return 'Ouro insuficiente'; p.res.ouro -= price; p.res[res] += 100; p.market[res] = Math.min(400, p.market[res] + 6); }
  else { if (p.res[res] < 100) return 'Recurso insuficiente'; p.res[res] -= 100; p.res.ouro += price; p.market[res] = Math.max(25, p.market[res] - 6); }
  gainAxes(p, 'comercio', 0.2);
  return null;
}
