// =====================================================================
//  REGRAS DO JOGO — estado, economia, combate, facções, diplomacia.
//  Não depende do navegador (dá pra simular no Node).
// =====================================================================
import {
  TERRAINS, RESOURCES, RACES, ERAS, UNITS, TIERS, BUILDINGS, FACTIONS, AXES,
  CHAOS_KEYS, chaosTotal, EVENTS, EVENT_BY_ID, CIV_COLORS, MAP_SIZES, raceRelation,
  MATERIALS, IMPROVEMENTS, NEEDS_IMPROVEMENT, MAX_RIVALS,
} from './data.js';
import { RNG, hashString } from './rng.js';
import { generateWorld } from './world.js';

export const N8 = [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]];
export const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const inb = (s, x, y) => x >= 0 && y >= 0 && x < s.w && y < s.h;
export const tileAt = (s, x, y) => (inb(s, x, y) ? s.tiles[y * s.w + x] : null);
export const dist = (ax, ay, bx, by) => Math.max(Math.abs(ax - bx), Math.abs(ay - by));
export function tilesInRadius(s, x, y, r) {
  const out = [];
  for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) { const t = tileAt(s, x + dx, y + dy); if (t) out.push(t); }
  return out;
}
export const citiesOf = (s, id) => s.cities.filter(c => c.civ === id);
export const unitsOf = (s, id) => s.units.filter(u => !u.dead && u.civ === id);
export const unitsAt = (s, x, y) => s.units.filter(u => !u.dead && u.x === x && u.y === y);
export const cityById = (s, id) => s.cities.find(c => c.id === id) || null;
export const cityAt = (s, x, y) => { const t = tileAt(s, x, y); return t && t.city !== -1 ? cityById(s, t.city) : null; };
export const factionOf = civ => (civ.faction ? FACTIONS[civ.faction] : null);
export const isMilitary = u => UNITS[u.type].tipo === 'militar';
export const enemiesOf = (s, civ) => s.civs.filter(o => o.alive && o.id !== civ.id && civ.diplo[o.id] === 'guerra');
export const capitalOf = (s, civ) => { const cs = citiesOf(s, civ.id); return cs.find(c => c.capital) || cs[0] || null; };
export const modSum = (civ, k) => civ.mods.reduce((a, m) => a + (m[k] || 0), 0);
export const leaderTitle = civ => factionOf(civ)?.lider || RACES[civ.race].titulo;
export const eraName = civ => ERAS[civ.era].nome;

// ---------------------------------------------------------- mensagens
// at = [x, y] opcional: a notificação leva até o lugar quando clicada
export function feed(s, civIds, msg, tipo = 'info', at = null) {
  const ids = [].concat(civIds);
  if (civIds === null || ids.includes(s.playerId)) s.feed.push({ turn: s.turn, msg, tipo, at });
}
// notícia "mundial": jogador só fica sabendo se conhece algum dos envolvidos
export function feedWorld(s, civIds, msg, tipo = 'info', at = null) {
  const p = s.civs[s.playerId];
  if ([].concat(civIds).some(id => id === p.id || p.met.has(id))) s.feed.push({ turn: s.turn, msg, tipo, at });
}
// calendário estilo Civilization: os primeiros turnos valem séculos
export function yearOf(turn) {
  let y = -4000;
  for (let t = 1; t < turn; t++) y += t < 60 ? 40 : t < 120 ? 20 : t < 200 ? 10 : 5;
  return y < 0 ? `${-y} a.C.` : `${y || 1} d.C.`;
}
export function chron(s, civ, msg, importante = false) { civ.chronicle.push({ turn: s.turn, msg, importante }); }

// ---------------------------------------------------------- criação
function genLeader(rng, race) {
  const [a, b] = RACES[race].nomes;
  return rng.pick(a) + rng.pick(b);
}

export function createGame(opts) {
  const seedStr = String(opts.seed ?? '').trim() || String(Date.now());
  const seed = /^\d+$/.test(seedStr) ? Number(seedStr) >>> 0 : hashString(seedStr);
  const rng = new RNG(seed);
  const size = MAP_SIZES[opts.size] || MAP_SIZES.medio;
  const nCivs = 1 + clamp(opts.opponents ?? size.civs, 1, MAX_RIVALS);
  const world = generateWorld(rng, size.w, size.h, nCivs);
  const s = {
    seed, seedStr, rng, w: size.w, h: size.h, tiles: world.tiles, civs: [], units: [], cities: [],
    turn: 1, nextId: 1, playerId: 0, queue: [], feed: [], fx: [], over: null, vis: new Uint8Array(size.w * size.h),
  };
  const others = rng.shuffle(Object.keys(RACES).filter(r => r !== opts.race));
  for (let i = 0; i < nCivs; i++) {
    const race = i === 0 ? opts.race : others[(i - 1) % others.length];
    s.civs.push(makeCiv(s, i, race, i === 0 ? opts.nome : null, CIV_COLORS[i % CIV_COLORS.length], i === 0, !!opts.allAI));
  }
  for (const a of s.civs) for (const b of s.civs) if (a !== b) { a.diplo[b.id] = 'paz'; a.since[b.id] = 0; a.rel[b.id] = 0; }
  for (const a of s.civs) for (const b of s.civs) if (a !== b) a.rel[b.id] = attitude(s, a, b);
  s.civs.forEach((civ, i) => {
    const [x, y] = world.starts[i];
    createUnit(s, civ.id, 'colono', x, y);
    createUnit(s, civ.id, 'guerreiro', x, y);
    civ.start = [x, y];
  });
  updateVisibility(s);
  return s;
}

function makeCiv(s, id, race, nome, color, isPlayer, allAI) {
  const R = RACES[race];
  const axes = {};
  for (const k in AXES) axes[k] = R.axesIniciais[k] || 0;
  const cityNameIdx = isPlayer ? 0 : s.rng.int(0, R.cidades.length - 1);
  return {
    id, race, color, isPlayer: isPlayer && !allAI, alive: true,
    nome: nome?.trim() || `${R.povo} de ${R.cidades[cityNameIdx]}`,
    gold: 20, income: 0, axes, faction: null, factionHistory: [], era: 0, progress: 0,
    rel: {}, diplo: {}, since: {}, warTurns: {}, met: new Set(), lastProposal: {},
    metrics: { populacao: 0, economia: 30, seguranca: 50, felicidade: 60, educacao: 0, poder: 0, poderRel: 1 },
    mods: [], commander: { nome: genLeader(s.rng, race), alive: true, respawn: 0 },
    chronicle: [], res: new Set(), resOwned: new Set(), recentEvents: [], cityNameIdx, everFounded: false,
    mat: { madeira: 20, pedra: 10, ferro: 0, cristal: 0, obsidiana: 0, essencia: 0 }, matIncome: {},
    stats: { fundadas: 0, conquistadas: 0, arrasadas: 0, anexadas: 0, vitorias: 0, derrotas: 0, perdidas: 0, exterminados: 0 },
  };
}

// ---------------------------------------------------------- unidades
export function unitName(s, u) {
  const civ = s.civs[u.civ];
  if (u.type === 'elite') return FACTIONS[u.eliteFac]?.elite.nome || 'Elite';
  return RACES[civ.race].unidades[u.type] || UNITS[u.type].nome;
}
export function unitTypeName(civ, type) {
  if (type === 'elite') return factionOf(civ)?.elite.nome || 'Elite';
  return RACES[civ.race].unidades[type] || UNITS[type].nome;
}
export function createUnit(s, civId, type, x, y, opts = {}) {
  const u = {
    id: s.nextId++, civ: civId, type, x, y, hp: 100, mov: UNITS[type].mov, path: null,
    fortified: false, dead: false, vet: !!opts.vet, eliteFac: type === 'elite' ? s.civs[civId].faction : null, moved: false,
  };
  s.units.push(u);
  return u;
}
export function killUnit(s, u) { u.dead = true; u.path = null; }
export function purgeDead(s) { s.units = s.units.filter(u => !u.dead); }

export function bestTier(civ) { let b = 'guerreiro'; for (const id of TIERS) if (UNITS[id].era <= civ.era) b = id; return b; }
export function baseStr(s, u) {
  const civ = s.civs[u.civ];
  if (u.type === 'elite') return UNITS[bestTier(civ)].str * (FACTIONS[u.eliteFac]?.elite.mult || 1.4);
  return UNITS[u.type].str;
}
export function unitStrength(s, u) {
  const civ = s.civs[u.civ];
  let st = baseStr(s, u);
  if (!isMilitary(u)) return Math.max(0.5, st);
  st *= RACES[civ.race].militar;
  const F = factionOf(civ);
  if (F?.bonus.military) st *= F.bonus.military;
  if (civ.res.has('ferro')) st *= 1.15;
  if (u.type === 'elite' && civ.res.has('obsidiana')) st *= 1.2;
  if (u.vet) st *= 1.1;
  if (u.forte) st *= 1.25;
  if (!civ.commander.alive) st *= 0.8;
  st *= 1 + modSum(civ, 'military');
  return st * (0.45 + 0.55 * u.hp / 100);
}
export function defenseStrength(s, u) {
  const t = tileAt(s, u.x, u.y);
  let m = 1 + TERRAINS[t.t].defesa + (u.fortified ? 0.25 : 0);
  const c = cityAt(s, u.x, u.y);
  if (c && c.civ === u.civ) { m += 0.4; if (c.buildings.includes('muralha')) m += 0.5; }
  return unitStrength(s, u) * m;
}
export function cityStrength(s, c) {
  const civ = s.civs[c.civ];
  let st = (5 + c.pop * 2 + civ.era * 5) * Math.sqrt(RACES[civ.race].militar);
  if (c.buildings.includes('muralha')) st *= 1.6;
  return st * (0.5 + 0.5 * c.hp / 100);
}

export function moveCost(civ, t) {
  const T = TERRAINS[t.t];
  if (!T.passavel) return Infinity;
  if (civ.race === 'bestiais' && t.t === 'floresta') return 1;
  return T.custo;
}
function blockedSet(s, civId) {
  const b = new Set();
  for (const u of s.units) if (!u.dead && u.civ !== civId) b.add(u.y * s.w + u.x);
  for (const c of s.cities) if (c.civ !== civId) b.add(c.y * s.w + c.x);
  return b;
}

class Heap {
  constructor() { this.a = []; }
  get size() { return this.a.length; }
  push(v, p) {
    const a = this.a; a.push([p, v]); let i = a.length - 1;
    while (i > 0) { const j = (i - 1) >> 1; if (a[j][0] <= a[i][0]) break; [a[i], a[j]] = [a[j], a[i]]; i = j; }
  }
  pop() {
    const a = this.a; const top = a[0]; const last = a.pop();
    if (a.length) {
      a[0] = last; let i = 0;
      for (;;) {
        const l = i * 2 + 1, r = l + 1; let m = i;
        if (l < a.length && a[l][0] < a[m][0]) m = l;
        if (r < a.length && a[r][0] < a[m][0]) m = r;
        if (m === i) break; [a[i], a[m]] = [a[m], a[i]]; i = m;
      }
    }
    return top[1];
  }
}

// A*: devolve lista de [x,y] (sem o tile inicial) ou null.
export function findPath(s, u, tx, ty, allowTarget = false) {
  if (!inb(s, tx, ty)) return null;
  const civ = s.civs[u.civ], W = s.w;
  const start = u.y * W + u.x, goal = ty * W + tx;
  if (start === goal) return [];
  if (moveCost(civ, s.tiles[goal]) === Infinity) return null;
  const blocked = blockedSet(s, u.civ);
  if (blocked.has(goal) && !allowTarget) return null;
  const g = new Float32Array(s.w * s.h).fill(Infinity);
  const came = new Int32Array(s.w * s.h).fill(-1);
  const heap = new Heap();
  g[start] = 0; heap.push(start, 0);
  let n = 0;
  while (heap.size) {
    const cur = heap.pop();
    if (cur === goal) break;
    if (++n > 20000) break;
    const cx = cur % W, cy = (cur / W) | 0;
    for (const [dx, dy] of N8) {
      const nx = cx + dx, ny = cy + dy;
      if (!inb(s, nx, ny)) continue;
      const ni = ny * W + nx;
      const c = moveCost(civ, s.tiles[ni]);
      if (c === Infinity) continue;
      if (blocked.has(ni) && ni !== goal) continue;
      const ng = g[cur] + c + (dx && dy ? 0.001 : 0);
      if (ng < g[ni]) { g[ni] = ng; came[ni] = cur; heap.push(ni, ng + Math.max(Math.abs(nx - tx), Math.abs(ny - ty))); }
    }
  }
  if (came[goal] === -1) return null;
  const path = [];
  let c = goal;
  while (c !== start) { path.push([c % W, (c / W) | 0]); c = came[c]; }
  return path.reverse();
}

// tiles alcançáveis neste turno: Map(idx -> movimento restante)
export function reachable(s, u) {
  const civ = s.civs[u.civ], W = s.w;
  const blocked = blockedSet(s, u.civ);
  const best = new Map();
  const start = u.y * W + u.x;
  best.set(start, u.mov);
  const q = [start];
  while (q.length) {
    const cur = q.shift(); const r = best.get(cur);
    if (r <= 0) continue;
    const cx = cur % W, cy = (cur / W) | 0;
    for (const [dx, dy] of N8) {
      const nx = cx + dx, ny = cy + dy;
      if (!inb(s, nx, ny)) continue;
      const ni = ny * W + nx;
      if (blocked.has(ni)) continue;
      const c = moveCost(civ, s.tiles[ni]);
      if (c === Infinity) continue;
      const nr = Math.max(0, r - c);
      if (!best.has(ni) || best.get(ni) < nr) { best.set(ni, nr); q.push(ni); }
    }
  }
  best.delete(start);
  return best;
}

export function stepAlong(s, u) {
  const civ = s.civs[u.civ];
  while (u.path && u.path.length && u.mov > 0) {
    const [nx, ny] = u.path[0];
    const t = tileAt(s, nx, ny);
    const occupied = s.units.some(v => !v.dead && v.civ !== u.civ && v.x === nx && v.y === ny)
      || (t.city !== -1 && cityById(s, t.city).civ !== u.civ);
    const c = moveCost(civ, t);
    if (occupied || c === Infinity) { u.path = null; break; }
    u.mov = Math.max(0, u.mov - c);
    if (!u.trail) u.trail = [[u.x, u.y]]; // trilha só para a animação no mapa
    u.trail.push([nx, ny]);
    u.x = nx; u.y = ny; u.path.shift();
    u.fortified = false; u.moved = true;
  }
  if (u.path && !u.path.length) u.path = null;
}
export function moveUnitTo(s, u, tx, ty) {
  const p = findPath(s, u, tx, ty);
  if (!p) return false;
  u.path = p;
  stepAlong(s, u);
  return true;
}

// quem está no tile alvo (para ataque). -1 se ninguém atacável.
export function attackTargetCiv(s, u, tx, ty) {
  const us = unitsAt(s, tx, ty).filter(v => v.civ !== u.civ);
  if (us.length) return us[0].civ;
  const c = cityAt(s, tx, ty);
  if (c && c.civ !== u.civ) return c.civ;
  return -1;
}

// ---------------------------------------------------------- cidades
export function canFound(s, u) {
  const t = tileAt(s, u.x, u.y);
  if (!TERRAINS[t.t].passavel) return 'Terreno inválido';
  if (t.owner !== -1 && t.owner !== u.civ) return 'Território de outro povo';
  for (const c of s.cities) if (dist(c.x, c.y, u.x, u.y) < 4) return 'Muito perto de outra cidade';
  return null;
}
export function foundCity(s, civId, x, y) {
  const civ = s.civs[civId], R = RACES[civ.race];
  const base = R.cidades[civ.cityNameIdx % R.cidades.length];
  const loop = Math.floor(civ.cityNameIdx / R.cidades.length);
  civ.cityNameIdx++;
  const city = {
    id: s.nextId++, civ: civId, nome: loop ? `${base} ${['', 'II', 'III', 'IV', 'V'][loop] || loop + 1}` : base,
    x, y, pop: 1, food: 0, prodStore: 0, queue: null, buildings: [], hp: 100,
    capital: citiesOf(s, civId).length === 0, fundada: s.turn, radius: 2,
    racaOriginal: civ.race, servos: false, rebanho: false,
  };
  s.cities.push(city);
  tileAt(s, x, y).city = city.id;
  tileAt(s, x, y).owner = civId;
  claimTerritory(s, city);
  civ.stats.fundadas++;
  civ.everFounded = true;
  updateCivResources(s, civ);
  chron(s, civ, `Fundou a cidade de ${city.nome}.`, city.capital);
  feed(s, civId, `${city.nome} foi fundada.`, 'bom', [x, y]);
  return city;
}
export function claimTerritory(s, city) {
  for (const t of tilesInRadius(s, city.x, city.y, city.radius)) if (t.owner === -1) t.owner = city.civ;
}
// res = recursos ATIVOS (estratégicos só contam com a melhoria certa); resOwned = todos no território
export function updateCivResources(s, civ) {
  civ.res = new Set(); civ.resOwned = new Set();
  for (const t of s.tiles) {
    if (t.owner !== civ.id || !t.res) continue;
    civ.resOwned.add(t.res);
    const need = NEEDS_IMPROVEMENT[t.res];
    if (!need || t.imp === need) civ.res.add(t.res);
  }
}
// rendimento de um tile trabalhado: comida, produção, ouro e materiais
export function tileYield(t) {
  const T = TERRAINS[t.t];
  let f = T.food, p = T.prod, g = T.gold;
  const mat = {};
  if (t.res) { const R = RESOURCES[t.res]; f += R.food || 0; p += R.prod || 0; g += R.gold || 0; }
  if (t.t === 'floresta') mat.madeira = 1;
  if (t.t === 'colina' || t.t === 'montanha') mat.pedra = 1;
  if (t.imp) {
    const y = IMPROVEMENTS[t.imp].y(t);
    f += y.f || 0; p += y.p || 0; g += y.g || 0;
    for (const [k, v] of Object.entries(y.mat || {})) mat[k] = (mat[k] || 0) + v;
  }
  return { f, p, g, mat };
}
const MAT_VAL = { madeira: 1, pedra: 1, ferro: 1.6, cristal: 2.5, obsidiana: 2.5, essencia: 2.5 };
export const matValue = m => Object.entries(m || {}).reduce((a, [k, v]) => a + v * MAT_VAL[k], 0);

// ---------------------------------------------------------- materiais
export function matCap(s, civ, k) {
  const cs = citiesOf(s, civ.id);
  const arm = cs.filter(c => c.buildings.includes('armazem')).length;
  const base = MATERIALS[k].cap;
  return Math.round(base + Math.max(0, cs.length - 1) * base * 0.4 + arm * (MATERIALS[k].raro ? 10 : 40));
}
export function addMat(s, civ, k, v) {
  civ.mat[k] = clamp((civ.mat[k] || 0) + v, 0, matCap(s, civ, k));
}
export function itemMat(item) {
  if (!item) return {};
  return (item.kind === 'building' ? BUILDINGS[item.id].mat : UNITS[item.id].mat) || {};
}
export function missingMat(civ, item) {
  const out = {};
  for (const [k, v] of Object.entries(itemMat(item))) if ((civ.mat[k] || 0) < v) out[k] = v - Math.floor(civ.mat[k] || 0);
  return out;
}
export const hasMat = (civ, item) => Object.keys(missingMat(civ, item)).length === 0;
export function matPrice(s, civ, k, buy) {
  const base = MATERIALS[k].preco;
  const merc = citiesOf(s, civ.id).some(c => c.buildings.includes('mercado'));
  return buy ? Math.ceil(base * (merc ? 1.3 : 1.7)) : Math.max(1, Math.floor(base * (merc ? 0.75 : 0.5)));
}
// qty > 0 compra, qty < 0 vende. Devolve null se deu certo, senão o motivo.
export function tradeMat(s, civ, k, qty) {
  if (qty > 0) {
    if (MATERIALS[k].raro) return `${MATERIALS[k].nome} não se compra: só extraindo.`;
    const cost = matPrice(s, civ, k, true) * qty;
    if (civ.gold < cost) return 'Ouro insuficiente.';
    if ((civ.mat[k] || 0) + qty > matCap(s, civ, k)) return 'Sem espaço no armazém.';
    civ.gold -= cost; civ.mat[k] = (civ.mat[k] || 0) + qty;
  } else {
    const q = -qty;
    if ((civ.mat[k] || 0) < q) return 'Não há o suficiente para vender.';
    civ.mat[k] -= q; civ.gold += matPrice(s, civ, k, false) * q;
    gainAxes(civ, 'comercio', 0.05 * q / 10);
  }
  return null;
}

// ---------------------------------------------------------- trabalhadores
export function improvementOptions(s, u) {
  const t = tileAt(s, u.x, u.y);
  if (t.owner !== u.civ || t.city !== -1) return [];
  return Object.keys(IMPROVEMENTS).filter(id => IMPROVEMENTS[id].ok(t) && t.imp !== id);
}
export function startImprovement(s, u, id) {
  u.work = { imp: id, left: IMPROVEMENTS[id].turnos, total: IMPROVEMENTS[id].turnos, x: u.x, y: u.y };
  u.mov = 0; u.path = null;
}
// chamado a cada fim de turno
export function progressWork(s) {
  for (const u of s.units) {
    if (u.dead || !u.work) continue;
    const t = tileAt(s, u.x, u.y);
    if (u.x !== u.work.x || u.y !== u.work.y || t.owner !== u.civ) { u.work = null; continue; }
    if (--u.work.left > 0) continue;
    const imp = IMPROVEMENTS[u.work.imp];
    t.imp = u.work.imp;
    u.work = null;
    const civ = s.civs[u.civ];
    updateCivResources(s, civ);
    feed(s, civ.id, `${imp.nome} concluída.`, 'bom', [t.x, t.y]);
    if (s.fx && civ.id === s.playerId) s.fx.push({ x: t.x, y: t.y, text: imp.nome, color: '#9ad06a' });
  }
}
export function canPillage(s, u) {
  const t = tileAt(s, u.x, u.y);
  return isMilitary(u) && u.mov > 0 && !!t.imp && t.owner >= 0 && t.owner !== u.civ && s.civs[u.civ].diplo[t.owner] === 'guerra';
}
export function pillage(s, u) {
  const t = tileAt(s, u.x, u.y);
  const civ = s.civs[u.civ], vic = s.civs[t.owner];
  const nome = IMPROVEMENTS[t.imp].nome;
  const loot = IMPROVEMENTS[t.imp].y(t).mat || {};
  t.imp = null;
  updateCivResources(s, vic);
  civ.gold += 12;
  addMat(s, civ, 'madeira', 4); addMat(s, civ, 'pedra', 4);
  for (const [k, v] of Object.entries(loot)) addMat(s, civ, k, v * 4);
  u.mov = 0; u.moved = true; u.hp = Math.min(100, u.hp + 10);
  gainAxes(civ, 'feral', 0.4); gainAxes(civ, 'guerra', 0.3);
  feed(s, [civ.id, vic.id], `${unitName(s, u)} (${civ.nome}) saqueou uma ${nome} de ${vic.nome}.`, civ.isPlayer ? 'bom' : 'ruim');
  if (s.fx) s.fx.push({ x: t.x, y: t.y, text: 'saque!', color: '#ffb04a' });
}
export function cityYields(s, city) {
  const civ = s.civs[city.civ];
  const enemyIdx = new Set(s.units.filter(u => !u.dead && u.civ !== city.civ && civ.diplo[u.civ] === 'guerra').map(u => u.y * s.w + u.x));
  const cand = [];
  for (const t of tilesInRadius(s, city.x, city.y, city.radius)) {
    if (t.owner !== city.civ || t.city !== -1) continue;
    if (enemyIdx.has(t.y * s.w + t.x)) continue;
    cand.push({ t, y: tileYield(t) });
  }
  const val = y => y.f * 2 + y.p * 1.5 + y.g + matValue(y.mat) * 1.3;
  cand.sort((a, b) => val(b.y) - val(a.y));
  const worked = cand.slice(0, city.pop);
  const cy = tileYield(tileAt(s, city.x, city.y));
  let food = 2 + Math.max(1, cy.f), prod = 1 + Math.max(1, cy.p), gold = 1 + cy.g;
  const mat = { madeira: 1, pedra: 1 }; // a vila sempre junta um pouco de lenha e pedra
  for (const w of worked) {
    food += w.y.f; prod += w.y.p; gold += w.y.g;
    for (const [k, v] of Object.entries(w.y.mat)) mat[k] = (mat[k] || 0) + v;
  }
  let edu = 0, happy = 0, sec = 0;
  for (const b of city.buildings) {
    const B = BUILDINGS[b];
    food += B.food || 0; prod += B.prod || 0; gold += B.gold || 0;
    edu += B.edu || 0; happy += B.happy || 0; sec += B.security || 0;
  }
  if (city.servos) prod += 2;
  gold += city.pop * 0.5;
  const R = RACES[civ.race], F = factionOf(civ);
  prod *= R.producao * (F?.bonus.prod || 1);
  gold *= R.ouro * (F?.bonus.gold || 1);
  if (civ.metrics.felicidade < 30) { prod *= 0.75; gold *= 0.75; }
  return { food, prod, gold, edu, happy, sec, mat, worked: worked.map(w => w.t), upkeep: city.pop * 2 };
}
export const growthNeed = city => 10 + city.pop * 5;

export function itemCost(s, civ, item) {
  if (!item) return 0;
  if (item.kind === 'building') return BUILDINGS[item.id].custo;
  const U = UNITS[item.id];
  let c = item.id === 'elite' ? Math.round(UNITS[bestTier(civ)].custo * 1.35) : U.custo;
  if (U.tipo === 'militar') c *= RACES[civ.race].custoMilitar;
  return Math.round(c);
}
export function availableUnits(s, civ) {
  const out = [];
  const tiers = TIERS.filter(id => UNITS[id].era <= civ.era).slice(-2);
  out.push(...tiers);
  if (civ.era >= 2 && civ.res.has('cavalos')) out.push('cavaleiro');
  if (civ.faction) out.push('elite');
  out.push('colono', 'trabalhador');
  if (civ.era >= 1) out.push('agente');
  return out;
}
export function availableBuildings(s, civ, city) {
  return Object.keys(BUILDINGS).filter(id => {
    const B = BUILDINGS[id];
    if (B.era > civ.era || city.buildings.includes(id)) return false;
    if (B.raca && B.raca !== civ.race) return false;
    if (B.cond && !B.cond(civ)) return false;
    return true;
  });
}

// comprar com ouro o que falta da produção atual
export function buyCost(s, civ, city) {
  if (!city.queue) return Infinity;
  const left = Math.max(0, itemCost(s, civ, city.queue) - city.prodStore);
  return Math.ceil(left * 2 + 10);
}
export function buyItem(s, civ, city) {
  const cost = buyCost(s, civ, city);
  if (civ.gold < cost) return false;
  if (city.queue.kind === 'unit' && city.queue.id === 'colono' && city.pop < 2) return false;
  if (!hasMat(civ, city.queue)) return false;
  civ.gold -= cost;
  city.prodStore = Math.max(city.prodStore, itemCost(s, civ, city.queue));
  return completeItem(s, civ, city);
}

function completeItem(s, civ, city) {
  const item = city.queue;
  const cost = itemCost(s, civ, item);
  if (item.kind === 'unit' && item.id === 'colono' && city.pop < 2) return false; // espera crescer
  if (!hasMat(civ, item)) {
    if (!city.blocked) feed(s, civ.id, `${city.nome} parou: faltam materiais.`, 'ruim', [city.x, city.y]);
    city.blocked = true;
    return false;
  }
  city.blocked = false;
  for (const [k, v] of Object.entries(itemMat(item))) civ.mat[k] -= v;
  if (item.kind === 'unit') {
    const u = createUnit(s, civ.id, item.id, city.x, city.y, { vet: city.buildings.includes('quartel') });
    if (city.buildings.includes('forja_sombria') && UNITS[item.id].tipo === 'militar') u.forte = true;
    if (UNITS[item.id].pop) city.pop -= UNITS[item.id].pop;
    feed(s, civ.id, `${city.nome} treinou ${unitName(s, u)}.`, 'info', [city.x, city.y]);
  } else {
    city.buildings.push(item.id);
    feed(s, civ.id, `${city.nome} construiu ${BUILDINGS[item.id].nome}.`, 'bom', [city.x, city.y]);
  }
  city.prodStore -= cost;
  city.queue = null;
  return true;
}

export function hasFeeding(s, civ) {
  if (enemiesOf(s, civ).length) return true;
  return citiesOf(s, civ.id).some(c => c.rebanho || c.buildings.includes('camara'));
}

// ---------------------------------------------------------- métricas
export function computeMetrics(s, civ) {
  const cities = citiesOf(s, civ.id);
  let pop = 0, eduB = 0, happyB = 0, secB = 0, overcrowd = 0, garr = 0;
  const myMil = unitsOf(s, civ.id).filter(isMilitary);
  for (const c of cities) {
    pop += c.pop;
    for (const b of c.buildings) { const B = BUILDINGS[b]; eduB += B.edu || 0; happyB += B.happy || 0; secB += B.security || 0; }
    overcrowd += Math.max(0, c.pop - 4) * 1.5;
    if (c.servos) happyB -= 4;
    if (myMil.some(u => u.x === c.x && u.y === c.y)) garr++;
  }
  const F = factionOf(civ), R = RACES[civ.race];
  const wars = enemiesOf(s, civ).length;
  // felicidade é a média do império: construções e superlotação contam por cidade
  const nc = Math.max(1, cities.length);
  let fel = 58 + (happyB / nc) * 2 + (F?.bonus.happy || 0) + R.felicidade + modSum(civ, 'happy') - (overcrowd / nc) * 2
    - wars * 4 - Math.max(0, cities.length - 4) * 2;
  if (civ.race === 'vampiros' && !hasFeeding(s, civ)) fel -= 8;
  fel = clamp(fel, 0, 100);
  const edu = clamp((eduB + civ.era * 6 + (civ.res.has('cristal') ? 12 : 0)) * R.educacao * (F?.bonus.edu || 1), 0, 100);
  const econ = clamp(civ.income * 4 + cities.length * 4 + Math.min(civ.gold, 200) / 8, 0, 100);
  let threat = 0;
  const enemyIds = new Set(enemiesOf(s, civ).map(o => o.id));
  for (const u of s.units) {
    if (u.dead || !enemyIds.has(u.civ) || !isMilitary(u)) continue;
    if (cities.some(c => dist(c.x, c.y, u.x, u.y) <= 3)) threat++;
  }
  const seg = clamp(40 + secB + (cities.length ? (garr / cities.length) * 25 : 0) + (F?.bonus.security || 0)
    + modSum(civ, 'security') - threat * 6 - (100 - fel) * 0.15 + (civ.commander.alive ? 5 : -10), 0, 100);
  const poder = myMil.reduce((a, u) => a + unitStrength(s, u), 0);
  civ.metrics = { populacao: pop, economia: econ, seguranca: seg, felicidade: fel, educacao: edu, poder, poderRel: civ.metrics.poderRel ?? 1 };
}
export function computePowerRatios(s) {
  for (const civ of s.civs) {
    if (!civ.alive) continue;
    const rivals = s.civs.filter(o => o.alive && o.id !== civ.id && civ.met.has(o.id));
    const max = Math.max(1, ...rivals.map(o => o.metrics.poder));
    civ.metrics.poderRel = rivals.length ? civ.metrics.poder / max : 1;
  }
}

// ---------------------------------------------------------- ideologia
export function gainAxes(civ, k, v) {
  if (!(k in civ.axes)) return;
  if (v > 0) v *= RACES[civ.race].afinidade[k] || 1;
  civ.axes[k] = Math.max(0, civ.axes[k] + v);
}
export function factionScores(civ) {
  const out = [];
  for (const [id, F] of Object.entries(FACTIONS)) {
    if (F.racas !== '*' && !F.racas.includes(civ.race)) continue;
    let sc = F.score(civ.axes);
    if (F.racaBonus?.[civ.race]) sc *= F.racaBonus[civ.race];
    out.push({ id, score: sc, limiar: F.limiar, eraOk: civ.era >= F.minEra, minEra: F.minEra });
  }
  return out.sort((a, b) => b.score - a.score);
}
function evaluateFaction(s, civ) {
  const all = factionScores(civ);
  const ok = all.filter(f => f.eraOk && f.score >= f.limiar);
  if (!ok.length) return;
  const best = ok[0];
  if (!civ.faction) return adoptFaction(s, civ, best.id, false);
  if (best.id === civ.faction) return;
  const cur = all.find(f => f.id === civ.faction)?.score ?? 0;
  if (best.score > cur * 1.15 + 4) adoptFaction(s, civ, best.id, true);
}
function adoptFaction(s, civ, id, revolucao) {
  const prev = factionOf(civ);
  const F = FACTIONS[id];
  civ.faction = id;
  civ.factionHistory.push({ id, turn: s.turn });
  civ.commander = { nome: genLeader(s.rng, civ.race), alive: true, respawn: 0 };
  let msg;
  if (!prev) msg = `A sociedade se cristalizou: tornou-se ${F.nome}.`;
  else if (F.tags.includes('caos') && !prev.tags.includes('caos')) msg = `O Caos corrompeu a sociedade! ${prev.nome} caiu e ergueu-se ${F.nome}.`;
  else msg = `Revolução! ${prev.nome} deu lugar a ${F.nome}.`;
  if (revolucao) civ.mods.push({ happy: -15, security: -10, turns: 6, src: 'Revolução' });
  chron(s, civ, msg, true);
  feedWorld(s, civ.id, civ.isPlayer ? msg : `${civ.nome}: ${msg}`, civ.isPlayer ? 'grande' : 'info');
  if (civ.isPlayer) s.queue.push({ type: 'faccao', id, revolucao, prev: prev?.nome });
}

// ---------------------------------------------------------- eventos
function eventCtx(s, civ) { return { res: civ.resOwned, atWar: enemiesOf(s, civ).length > 0, cities: citiesOf(s, civ.id).length }; }
export function eventOptions(s, civ, ev, ctx) {
  const c = eventCtx(s, civ);
  return ev.opcoes.map((o, i) => ({ ...o, i })).filter(o => !o.cond || o.cond(civ, c, ctx));
}
export function fillText(s, civ, txt, ctx = {}) {
  const cap = capitalOf(s, civ);
  return txt
    .replaceAll('{capital}', cap ? cap.nome : 'seu acampamento')
    .replaceAll('{lider}', `${leaderTitle(civ)} ${civ.commander.nome}`)
    .replaceAll('{inimigo}', ctx.enemy != null ? s.civs[ctx.enemy].nome : 'o inimigo')
    .replaceAll('{cidade}', ctx.cityId != null ? (cityById(s, ctx.cityId)?.nome || 'A cidade') : 'A cidade');
}
function rollEvent(s, civ) {
  const c = eventCtx(s, civ);
  const pool = EVENTS.filter(e => !e.contexto && !civ.recentEvents.includes(e.id) && (!e.cond || e.cond(civ, c)));
  if (!pool.length) return;
  const ev = s.rng.weighted(pool, e => e.peso || 1);
  const ctx = {};
  if (ev.precisaInimigo) ctx.enemy = s.rng.pick(enemiesOf(s, civ)).id;
  triggerEvent(s, civ, ev.id, ctx);
}
export function triggerEvent(s, civ, evId, ctx) {
  civ.recentEvents.push(evId);
  if (civ.recentEvents.length > 6) civ.recentEvents.shift();
  if (civ.isPlayer) { s.queue.push({ type: 'event', eventId: evId, ctx }); return; }
  const ev = EVENT_BY_ID[evId];
  const opts = eventOptions(s, civ, ev, ctx);
  const R = RACES[civ.race];
  const pick = s.rng.weighted(opts, o => {
    let w = 0.3;
    for (const [k, v] of Object.entries(o.ef.axes || {})) if (v > 0) w += v * (R.tendencia[k] ?? 0.25) * (1 + civ.axes[k] / 25);
    return w;
  });
  resolveEvent(s, civ, evId, pick.i, ctx);
}
export function resolveEvent(s, civ, evId, optIndex, ctx = {}) {
  const ev = EVENT_BY_ID[evId];
  const opt = ev.opcoes[optIndex];
  applyEffects(s, civ, opt.ef, ctx);
  chron(s, civ, `${ev.titulo}: ${opt.texto}.`, true);
}
export function applyEffects(s, civ, ef, ctx = {}) {
  if (ef.axes) for (const [k, v] of Object.entries(ef.axes)) gainAxes(civ, k, v);
  if (ef.gold) civ.gold = Math.max(0, civ.gold + ef.gold);
  if (ef.happy) civ.mods.push({ happy: ef.happy[0], turns: ef.happy[1], src: 'Evento' });
  if (ef.security) civ.mods.push({ security: ef.security[0], turns: ef.security[1], src: 'Evento' });
  if (ef.progresso) civ.progress += ef.progresso;
  if (ef.mat) for (const [k, v] of Object.entries(ef.mat)) addMat(s, civ, k, v);
  const city = ctx.cityId != null ? cityById(s, ctx.cityId) : capitalOf(s, civ);
  if (ef.pop && city && city.civ === civ.id) city.pop = Math.max(1, city.pop + ef.pop);
  if (ef.unit) { const cap = capitalOf(s, civ); if (cap) createUnit(s, civ.id, ef.unit, cap.x, cap.y); }
  if (ef.relacoes) for (const o of s.civs) if (o.alive && o.id !== civ.id && o.met.has(civ.id)) o.rel[civ.id] = clamp(o.rel[civ.id] + ef.relacoes, -100, 100);
  if (ef.relacaoAlvo && ctx.enemy != null) { const o = s.civs[ctx.enemy]; o.rel[civ.id] = clamp(o.rel[civ.id] + ef.relacaoAlvo, -100, 100); }
  if (ef.captura) applyCapture(s, civ, ctx, ef.captura);
  if (ef.duelo) applyDuel(s, civ, ctx);
}

// Duelo: o jogador luta na cena visual (ctx.duelResult vem pronto); a IA rola.
export function duelOdds(civ) { return clamp(0.5 + (RACES[civ.race].militar - 1) * 0.6, 0.3, 0.75); }
function applyDuel(s, civ, ctx) {
  const win = ctx.duelResult ?? s.rng.chance(duelOdds(civ));
  ctx.duelResult = win;
  const foe = ctx.enemy != null ? s.civs[ctx.enemy] : null;
  const lider = `${leaderTitle(civ)} ${civ.commander.nome}`;
  if (win) {
    civ.mods.push({ happy: 8, security: 5, turns: 6, src: 'Vitória em duelo' });
    if (foe) foe.mods.push({ military: -0.15, happy: -6, turns: 6, src: 'Campeão humilhado' });
    chron(s, civ, foe ? `Nosso campeão derrotou o campeão de ${foe.nome} em duelo.` : `${lider} venceu o duelo e calou os desafiantes.`, true);
    feed(s, civ.id, foe ? `Vitória no duelo contra ${foe.nome}! Moral alta.` : `${lider} venceu o duelo!`, 'bom');
  } else if (foe) {
    civ.mods.push({ military: -0.15, happy: -6, turns: 6, src: 'Campeão derrotado' });
    foe.mods.push({ happy: 6, turns: 6, src: 'Vitória em duelo' });
    chron(s, civ, `Nosso campeão caiu em duelo diante de ${foe.nome}.`, true);
    feed(s, civ.id, `Nosso campeão foi morto em duelo. As tropas vacilam.`, 'ruim');
  } else {
    const novo = genLeader(s.rng, civ.race);
    civ.commander = { nome: novo, alive: true, respawn: 0 };
    civ.mods.push({ security: -12, happy: -5, turns: 6, src: 'Líder morto em duelo' });
    gainAxes(civ, 'feral', 4);
    chron(s, civ, `${lider} morreu em duelo. O desafiante, ${novo}, tomou o poder.`, true);
    feed(s, civ.id, `${lider} morreu em duelo! ${novo} agora governa.`, 'ruim');
  }
}

// ---------------------------------------------------------- combate
function combatDamage(s, a, d) {
  const r = a / Math.max(0.1, d);
  const dD = Math.min(100, 32 * Math.pow(r, 0.85) * s.rng.range(0.8, 1.2));
  const dA = Math.min(100, 32 * Math.pow(1 / r, 0.85) * s.rng.range(0.8, 1.2));
  return [dA, dD];
}
// previsão (sem aleatoriedade) para a UI
export function previewAttack(s, u, tx, ty) {
  const atk = unitStrength(s, u);
  const defs = unitsAt(s, tx, ty).filter(v => v.civ !== u.civ && isMilitary(v));
  const city = cityAt(s, tx, ty);
  let def;
  if (defs.length) def = Math.max(...defs.map(d => defenseStrength(s, d)));
  else if (city && city.civ !== u.civ) def = cityStrength(s, city);
  else return { atk, def: 0, dA: 0, dD: 100 };
  const r = atk / Math.max(0.1, def);
  return { atk, def, dA: Math.min(100, 32 * Math.pow(1 / r, 0.85)), dD: Math.min(100, 32 * Math.pow(r, 0.85)) };
}

export function attack(s, u, tx, ty) {
  const civ = s.civs[u.civ];
  const t = tileAt(s, tx, ty);
  const tId = attackTargetCiv(s, u, tx, ty);
  if (tId < 0 || civ.diplo[tId] !== 'guerra' || !isMilitary(u) || u.mov <= 0) return null;
  const tciv = s.civs[tId];
  const city = cityAt(s, tx, ty);
  u.mov = 0; u.fortified = false; u.moved = true;
  const atk = unitStrength(s, u);
  const here = unitsAt(s, tx, ty).filter(v => v.civ !== u.civ);
  const mil = here.filter(isMilitary);
  const fromX = u.x, fromY = u.y;
  // "battle" descreve a luta para as cenas/animações (não afeta as regras)
  const battle = {
    a: { name: unitName(s, u), type: u.type, civ: civ.id, hp0: u.hp, hp1: u.hp, str: atk },
    d: null, terrain: t.t, fromX, fromY, x: tx, y: ty, morreuA: false, morreuD: false, capturou: false,
  };
  const res = { venceu: false, morreu: false, capturou: false, battle };
  const fx = (x, y, text, color) => s.fx && s.fx.push({ x, y, text, color });

  if (here.length && !mil.length) {
    battle.d = { kind: 'civis', name: unitName(s, here[0]), type: here[0].type, civ: tId, hp0: 100, hp1: 0, str: 0.5 };
    battle.morreuD = true;
    // trabalhadores são capturados; colonos e agentes, mortos
    for (const d of here) {
      if (d.type === 'trabalhador') { d.civ = civ.id; d.work = null; d.mov = 0; d.path = null; }
      else killUnit(s, d);
    }
    fx(tx, ty, 'capturados!', '#ffd04a');
    feed(s, [civ.id, tId], `${unitName(s, u)} de ${civ.nome} eliminou civis de ${tciv.nome}.`, civ.isPlayer ? 'bom' : 'ruim', [tx, ty]);
    if (!city) { u.x = tx; u.y = ty; res.venceu = true; return res; }
  }
  if (mil.length) {
    const d = mil.reduce((a, b) => (defenseStrength(s, a) >= defenseStrength(s, b) ? a : b));
    const dStr = defenseStrength(s, d);
    const [dA, dD] = combatDamage(s, atk, dStr);
    battle.d = { kind: 'unit', name: unitName(s, d), type: d.type, civ: tId, hp0: d.hp, hp1: Math.max(0, d.hp - dD), str: dStr };
    d.hp -= dD; u.hp -= dA;
    battle.a.hp1 = Math.max(0, u.hp);
    battle.morreuD = d.hp <= 0; battle.morreuA = u.hp <= 0;
    fx(tx, ty, `-${Math.round(dD)}`, '#ff5a4a');
    fx(fromX, fromY, `-${Math.round(dA)}`, '#ffb04a');
    const nameA = unitName(s, u), nameD = unitName(s, d);
    if (d.hp <= 0) {
      killUnit(s, d); civ.stats.vitorias++; tciv.stats.derrotas++; res.venceu = true;
      feed(s, [civ.id, tId], `${nameA} (${civ.nome}) destruiu ${nameD} (${tciv.nome}).`, civ.isPlayer ? 'bom' : 'ruim', [tx, ty]);
      gainAxes(civ, 'guerra', 0.3);
      if (s.rng.chance(0.25)) triggerEvent(s, civ, 'prisioneiros', { enemy: tId });
    } else {
      feed(s, [civ.id, tId], `${nameA} (${civ.nome}) atacou ${nameD} (${tciv.nome}): -${Math.round(dD)} / -${Math.round(dA)} HP.`, 'info', [tx, ty]);
    }
    if (u.hp <= 0) {
      killUnit(s, u); res.morreu = true; tciv.stats.vitorias++; civ.stats.derrotas++;
      feed(s, [civ.id, tId], `${nameA} (${civ.nome}) tombou em combate.`, civ.isPlayer ? 'ruim' : 'bom', [tx, ty]);
    }
    if (!u.dead && !city && !unitsAt(s, tx, ty).some(v => v.civ !== u.civ) && TERRAINS[t.t].passavel) { u.x = tx; u.y = ty; }
    return res;
  }
  if (city && city.civ !== u.civ) {
    const cStr = cityStrength(s, city);
    const [dA, dD] = combatDamage(s, atk, cStr);
    battle.d = { kind: 'city', name: city.nome, civ: tId, era: tciv.era, hp0: Math.max(0, city.hp), hp1: Math.max(0, city.hp - dD), str: cStr };
    city.hp -= dD; u.hp -= dA * 0.8;
    battle.a.hp1 = Math.max(0, u.hp);
    battle.morreuA = u.hp <= 0; battle.capturou = !battle.morreuA && city.hp <= 0;
    fx(tx, ty, `-${Math.round(dD)}`, '#ff5a4a');
    fx(fromX, fromY, `-${Math.round(dA * 0.8)}`, '#ffb04a');
    if (u.hp <= 0) {
      killUnit(s, u); res.morreu = true;
      feed(s, [civ.id, tId], `${unitName(s, u)} (${civ.nome}) morreu atacando ${city.nome}.`, civ.isPlayer ? 'ruim' : 'bom', [tx, ty]);
    } else if (city.hp <= 0) {
      captureCity(s, civ, city, u); res.capturou = true;
    } else {
      feed(s, [civ.id, tId], `${city.nome} resiste ao ataque de ${civ.nome} (muralhas ${Math.max(0, Math.round(city.hp))}%).`, 'info', [tx, ty]);
    }
  }
  return res;
}

function captureCity(s, civ, city, u) {
  const old = s.civs[city.civ];
  u.x = city.x; u.y = city.y;
  for (const v of unitsAt(s, city.x, city.y)) if (v.civ === old.id) killUnit(s, v);
  const wasCapital = city.capital;
  city.civ = civ.id; city.capital = false; city.hp = 40; city.queue = null; city.prodStore = 0;
  city.pop = Math.max(1, city.pop - 1);
  for (const t of tilesInRadius(s, city.x, city.y, city.radius)) if (t.owner === old.id) t.owner = civ.id;
  tileAt(s, city.x, city.y).owner = civ.id;
  civ.stats.conquistadas++; old.stats.perdidas++;
  if (wasCapital) { const nc = citiesOf(s, old.id).sort((a, b) => b.pop - a.pop)[0]; if (nc) nc.capital = true; }
  if (!citiesOf(s, civ.id).some(c => c.capital)) city.capital = true;
  updateCivResources(s, civ); updateCivResources(s, old);
  chron(s, civ, `Conquistou ${city.nome} de ${old.nome}.`, true);
  chron(s, old, `Perdeu ${city.nome} para ${civ.nome}.`, true);
  feedWorld(s, [civ.id, old.id], `${civ.nome} conquistou ${city.nome}!`, civ.isPlayer ? 'grande' : old.isPlayer ? 'ruim' : 'info', [city.x, city.y]);
  triggerEvent(s, civ, 'captura', { cityId: city.id, enemy: old.id });
  checkElimination(s, old, civ);
}

function applyCapture(s, civ, ctx, tipo) {
  const city = cityById(s, ctx.cityId);
  if (!city || city.civ !== civ.id) return;
  const diffRace = city.racaOriginal !== civ.race;
  if (tipo === 'anexar') {
    civ.stats.anexadas++;
    if (diffRace) civ.mods.push({ happy: -4, turns: 10, src: 'Povo anexado' });
  } else if (tipo === 'escravizar') {
    city.servos = true;
    civ.mods.push({ happy: -3, turns: 8, src: 'Escravidão' });
  } else if (tipo === 'converter') {
    civ.mods.push({ happy: -3, turns: 6, src: 'Conversão forçada' });
    city.racaOriginal = civ.race;
  } else if (tipo === 'rebanho') {
    city.rebanho = true;
  } else if (tipo === 'sacrificar') {
    city.pop = 1;
    for (const o of s.civs) if (o.alive && o.id !== civ.id && o.met.has(civ.id)) o.rel[civ.id] = clamp(o.rel[civ.id] - 8, -100, 100);
  } else if (tipo === 'arrasar') {
    civ.stats.arrasadas++;
    destroyCity(s, city);
    for (const o of s.civs) if (o.alive && o.id !== civ.id && o.met.has(civ.id)) o.rel[civ.id] = clamp(o.rel[civ.id] - 6, -100, 100);
    feedWorld(s, civ.id, `${civ.nome} arrasou ${city.nome} até o chão.`, 'ruim');
  }
}
function destroyCity(s, city) {
  s.cities = s.cities.filter(c => c !== city);
  tileAt(s, city.x, city.y).city = -1;
  const own = citiesOf(s, city.civ);
  for (const t of tilesInRadius(s, city.x, city.y, city.radius)) {
    if (t.owner !== city.civ) continue;
    if (!own.some(c => dist(c.x, c.y, t.x, t.y) <= c.radius)) t.owner = -1;
  }
  if (city.capital) { const nc = own.sort((a, b) => b.pop - a.pop)[0]; if (nc) nc.capital = true; }
  updateCivResources(s, s.civs[city.civ]);
}
export function checkElimination(s, civ, by = null) {
  if (!civ.alive) return;
  if (citiesOf(s, civ.id).length) return;
  if (unitsOf(s, civ.id).some(u => u.type === 'colono')) return; // ainda pode refundar
  civ.alive = false;
  for (const u of unitsOf(s, civ.id)) killUnit(s, u);
  for (const t of s.tiles) if (t.owner === civ.id) t.owner = -1;
  if (by) { by.stats.exterminados++; chron(s, by, `${civ.nome} (${RACES[civ.race].nome}) foi varrido do mundo por nossas mãos.`, true); }
  chron(s, civ, 'Fomos extintos.', true);
  feedWorld(s, civ.id, `${civ.nome} foi extinto!`, 'grande');
}

// ---------------------------------------------------------- diplomacia
export function setStatus(s, a, b, st) {
  a.diplo[b.id] = st; b.diplo[a.id] = st;
  a.since[b.id] = s.turn; b.since[a.id] = s.turn;
  a.warTurns[b.id] = 0; b.warTurns[a.id] = 0;
}
export function attitude(s, a, b) {
  let v = raceRelation(a.race, b.race);
  const fa = factionOf(a), fb = factionOf(b);
  if (fa && fb) {
    if (a.faction === b.faction) v += 20;
    if (fa.odeia.some(tag => tag === b.faction || fb.tags.includes(tag))) v -= 35;
    if (fb.odeia.some(tag => tag === a.faction || fa.tags.includes(tag))) v -= 15;
  }
  let d = 0;
  for (const k in AXES) d += Math.abs(a.axes[k] - b.axes[k]);
  v += 15 - Math.min(45, d * 0.12);
  if (a.race !== b.race) v -= a.axes.xenofobia * 0.6 - a.axes.integracao * 0.4;
  const st = a.diplo[b.id];
  if (st === 'guerra') v -= 25;
  if (st === 'pacto') v += 20;
  const ca = citiesOf(s, a.id), cb = citiesOf(s, b.id);
  if (ca.some(x => cb.some(y => dist(x.x, x.y, y.x, y.y) <= 7))) v -= 8;
  return clamp(v, -100, 100);
}
export function relationLabel(v) {
  if (v <= -50) return 'Hostil';
  if (v <= -15) return 'Desconfiado';
  if (v < 20) return 'Neutro';
  if (v < 50) return 'Cordial';
  return 'Amigável';
}
export const STATUS_LABEL = { paz: 'Paz', guerra: 'Guerra', tregua: 'Trégua', pacto: 'Pacto de Paz' };

export function declareWar(s, a, b) {
  const prev = a.diplo[b.id];
  setStatus(s, a, b, 'guerra');
  a.rel[b.id] = clamp(a.rel[b.id] - 30, -100, 100);
  b.rel[a.id] = clamp(b.rel[a.id] - 40, -100, 100);
  if (prev === 'pacto' || prev === 'tregua') {
    for (const c of s.civs) if (c.alive && c !== a && c !== b) c.rel[a.id] = clamp(c.rel[a.id] - 15, -100, 100);
    chron(s, a, `Quebrou ${prev === 'pacto' ? 'o pacto de paz' : 'a trégua'} com ${b.nome}.`, true);
  }
  gainAxes(a, 'guerra', 3);
  chron(s, a, `Declarou guerra a ${b.nome}.`, true);
  chron(s, b, `${a.nome} nos declarou guerra.`, true);
  feedWorld(s, [a.id, b.id], `${a.nome} declarou GUERRA a ${b.nome}!`, b.isPlayer ? 'ruim' : 'grande');
}
export function makeTruce(s, a, b) {
  setStatus(s, a, b, 'tregua');
  a.rel[b.id] = clamp(a.rel[b.id] + 10, -100, 100); b.rel[a.id] = clamp(b.rel[a.id] + 10, -100, 100);
  chron(s, a, `Trégua firmada com ${b.nome}.`, true); chron(s, b, `Trégua firmada com ${a.nome}.`, true);
  feedWorld(s, [a.id, b.id], `${a.nome} e ${b.nome} firmaram uma trégua.`, 'bom');
}
export function makePact(s, a, b) {
  setStatus(s, a, b, 'pacto');
  chron(s, a, `Pacto de paz eterna com ${b.nome}.`, true); chron(s, b, `Pacto de paz eterna com ${a.nome}.`, true);
  feedWorld(s, [a.id, b.id], `${a.nome} e ${b.nome} selaram um PACTO DE PAZ.`, 'grande');
}
// IA decide se aceita uma trégua proposta por "from"
export function aiAcceptsTruce(s, ai, from) {
  if (ai.diplo[from.id] !== 'guerra') return false;
  if ((ai.warTurns[from.id] || 0) < 4) return false;
  const ratio = ai.metrics.poder / Math.max(1, from.metrics.poder);
  if (ai.faction === 'vastrak' && ratio > 0.6) return false;
  return ratio < 1.15 || ai.rel[from.id] > -40 || s.rng.chance(0.15);
}
export function pactBlocked(a, b) {
  // ódio ideológico (ex.: Imperium x Caos, Azkhem x Arnylke) impede pactos
  const fa = factionOf(a), fb = factionOf(b);
  if (!fa || !fb) return false;
  const hates = (x, xid, y, yid) => x.odeia.some(t => t === yid || y.tags.includes(t));
  return hates(fa, a.faction, fb, b.faction) || hates(fb, b.faction, fa, a.faction);
}
export function canProposePact(s, a, b) {
  if (a.diplo[b.id] !== 'paz') return 'Só é possível após um período de paz (não durante guerra ou trégua).';
  if (s.turn - a.since[b.id] < 8) return `Precisa de ${8 - (s.turn - a.since[b.id])} turno(s) a mais de paz.`;
  if (a.era < 2) return 'Sua sociedade precisa estar ao menos na era do Reino.';
  return null;
}
export function aiAcceptsPact(s, ai, from) {
  if (canProposePact(s, from, ai)) return false;
  if (pactBlocked(ai, from)) return false;
  return ai.rel[from.id] >= 50;
}
export function giveGift(s, a, b, gold) {
  if (a.gold < gold) return false;
  a.gold -= gold;
  b.gold += gold;
  b.rel[a.id] = clamp(b.rel[a.id] + gold / 2.5, -100, 100);
  return true;
}

// ---------------------------------------------------------- guerra fria
export const SECRET_OPS = {
  assassinar: { nome: 'Assassinar o comandante', base: 0.35, desc: 'Mata o líder inimigo: -20% força militar por 10 turnos. Se o alvo for a Corte do Visconde, ela se fragmenta.' },
  sabotar: { nome: 'Sabotar a cidade', base: 0.55, desc: 'Destrói a produção acumulada e danifica as defesas da cidade.' },
  revolta: { nome: 'Incitar revolta', base: 0.5, desc: 'Felicidade e segurança do alvo despencam por alguns turnos.' },
};
export function opChance(s, civ, target, op) {
  const F = factionOf(civ);
  return clamp(SECRET_OPS[op].base + (F?.bonus.spy || 0) + civ.metrics.educacao / 400 - target.metrics.seguranca / 250, 0.05, 0.9);
}
// agentes: precisa estar a até 2 tiles de uma cidade do alvo
export function agentTargets(s, u) {
  return s.cities.filter(c => c.civ !== u.civ && dist(c.x, c.y, u.x, u.y) <= 2);
}
export function secretOp(s, civ, target, op, city, agent = null) {
  const chance = opChance(s, civ, target, op);
  const ok = s.rng.chance(chance);
  const found = s.rng.chance(ok ? 0.4 : 0.75);
  let msg = '';
  if (ok) {
    if (op === 'assassinar') {
      const nome = `${leaderTitle(target)} ${target.commander.nome}`;
      target.commander.alive = false; target.commander.respawn = 10;
      msg = `${nome}, de ${target.nome}, foi assassinado!`;
      chron(s, target, `${nome} foi assassinado.`, true);
      if (factionOf(target)?.visconde) {
        target.mods.push({ security: -40, happy: -20, turns: 12, src: 'Corte fragmentada' });
        gainAxes(target, 'ordem', -10); gainAxes(target, 'feral', 8);
        const mil = unitsOf(s, target.id).filter(isMilitary);
        for (const u of mil) if (s.rng.chance(0.3)) killUnit(s, u);
        msg += ' Sem o Visconde, as castas se fragmentam em traições e disputas!';
        chron(s, target, 'Sem o Visconde, a Corte se fragmentou.', true);
      }
    } else if (op === 'sabotar') {
      city.prodStore = 0; city.hp = Math.max(10, city.hp - 40);
      msg = `${city.nome} foi sabotada: produção perdida e defesas danificadas.`;
    } else {
      target.mods.push({ happy: -20, security: -15, turns: 6, src: 'Revolta incitada' });
      msg = `Revolta incitada entre o povo de ${target.nome}.`;
    }
    gainAxes(civ, 'sussurros', 0.6);
  } else {
    msg = `A operação "${SECRET_OPS[op].nome}" contra ${target.nome} falhou.`;
  }
  if (agent && (op === 'assassinar' || !ok || found)) killUnit(s, agent);
  if (found) {
    const pen = op === 'assassinar' ? 40 : 25;
    target.rel[civ.id] = clamp(target.rel[civ.id] - pen, -100, 100);
    msg += ` ${target.nome} descobriu quem estava por trás!`;
    chron(s, target, `Descobrimos uma operação secreta de ${civ.nome}.`, true);
    if (!target.isPlayer && target.diplo[civ.id] !== 'guerra' && target.rel[civ.id] < -50 && target.metrics.poder >= civ.metrics.poder * 0.8) {
      declareWar(s, target, civ);
    }
  }
  chron(s, civ, `Operação secreta contra ${target.nome}: ${ok ? 'sucesso' : 'fracasso'}${found ? ' (descoberta)' : ''}.`);
  const tipo = ok ? (civ.isPlayer ? 'bom' : 'ruim') : (civ.isPlayer ? 'ruim' : 'info');
  if (civ.isPlayer) feed(s, civ.id, msg, tipo);
  else if (target.isPlayer && (ok || found)) feed(s, target.id, found ? `${civ.nome}: ${msg}` : msg, 'ruim');
  return { ok, found, msg };
}

// ---------------------------------------------------------- turno de uma civ
export function processCivTurn(s, civ) {
  if (!civ.alive) return;
  const R = RACES[civ.race], F = factionOf(civ);
  const cities = citiesOf(s, civ.id);
  let gold = 0;
  // coleta de materiais primeiro (o que chega neste turno já pode ser usado)
  const ys = new Map(cities.map(c => [c, cityYields(s, c)]));
  const before = { ...civ.mat };
  for (const y of ys.values()) for (const [k, v] of Object.entries(y.mat)) addMat(s, civ, k, v);
  civ.matIncome = {};
  for (const k in MATERIALS) civ.matIncome[k] = (civ.mat[k] || 0) - (before[k] || 0);
  for (const city of cities) {
    const y = ys.get(city);
    let surplus = y.food - y.upkeep;
    if (surplus > 0) surplus *= R.crescimento * (F?.bonus.growth || 1) * (civ.metrics.felicidade < 25 ? 0.3 : 1);
    city.food += surplus;
    if (city.food >= growthNeed(city)) {
      city.food = Math.floor(growthNeed(city) * 0.1);
      city.pop++;
      if (city.pop === 6 && city.radius < 3) { city.radius = 3; claimTerritory(s, city); updateCivResources(s, civ); }
    } else if (city.food < 0) {
      if (city.pop > 1) { city.pop--; city.food = growthNeed(city) * 0.5; feed(s, civ.id, `Fome em ${city.nome}! A população diminuiu.`, 'ruim', [city.x, city.y]); }
      else city.food = 0;
    }
    if (city.queue) {
      const cost = itemCost(s, civ, city.queue);
      if (city.prodStore >= cost) gold += y.prod * 0.5; // parada esperando material: produção vira ouro
      else city.prodStore = Math.min(cost, city.prodStore + y.prod);
      if (city.prodStore >= cost) completeItem(s, civ, city);
    } else gold += y.prod * 0.5;
    gold += y.gold;
    for (const b of city.buildings) for (const [k, v] of Object.entries(BUILDINGS[b].axes || {})) gainAxes(civ, k, v);
  }
  // manutenção do exército
  const mil = unitsOf(s, civ.id).filter(u => u.type !== 'colono' && u.type !== 'trabalhador');
  const free = cities.length + 2;
  const upkeep = Math.max(0, mil.length - free) * (1 + civ.era * 0.5)
    + cities.reduce((a, c) => a + c.buildings.length, 0) * 0.25;
  civ.income = gold - upkeep;
  civ.gold += civ.income;
  if (civ.gold < 0) {
    const weakest = mil.sort((a, b) => unitStrength(s, a) - unitStrength(s, b))[0];
    if (weakest) { killUnit(s, weakest); feed(s, civ.id, `Sem ouro! ${unitName(s, weakest)} desertou.`, 'ruim'); }
    civ.gold = 0;
  }

  // deriva ideológica
  const wars = enemiesOf(s, civ);
  if (wars.length) gainAxes(civ, 'guerra', 0.1 * wars.length);
  if (civ.resOwned.has('veu')) for (const k of CHAOS_KEYS) gainAxes(civ, k, 0.15);
  if (F?.reforco) for (const [k, v] of Object.entries(F.reforco)) gainAxes(civ, k, v);
  for (const k in civ.axes) civ.axes[k] *= 0.996;

  // Vastrak: brigas internas
  if (F?.bonus.infighting && s.rng.chance(0.06)) {
    const vict = unitsOf(s, civ.id).filter(isMilitary);
    if (vict.length > 2) { const v = s.rng.pick(vict); killUnit(s, v); feed(s, civ.id, `Disputa interna: ${unitName(s, v)} foi morto pelos próprios irmãos de armas.`, 'ruim'); }
  }
  // Arnylke: a praga se espalha às cidades inimigas vizinhas
  if (F?.bonus.praga) {
    for (const c of s.cities) {
      if (c.civ === civ.id || civ.diplo[c.civ] !== 'guerra') continue;
      if (cities.some(m => dist(m.x, m.y, c.x, c.y) <= 6) && c.pop > 1 && s.rng.chance(0.12)) {
        c.pop--; feed(s, [civ.id, c.civ], `A praga de Arnylke assola ${c.nome}.`, c.civ === s.playerId ? 'ruim' : 'info');
      }
    }
  }

  // progresso e era
  const edu = civ.metrics.educacao;
  civ.progress += (3 + edu * 0.1 + Math.min(60, civ.metrics.populacao) * 0.12 + Math.min(8, cities.length) * 0.5) * R.educacao
    * (F?.bonus.edu ? Math.sqrt(F.bonus.edu) : 1) * (civ.res.has('cristal') ? 1.2 : 1);
  const next = ERAS[civ.era + 1];
  if (next && civ.progress >= next.prog && civ.metrics.populacao >= next.pop) {
    civ.era++;
    chron(s, civ, `Entrou na era: ${next.nome}.`, true);
    feedWorld(s, civ.id, civ.isPlayer ? `Nova era: ${next.nome}! ${next.desc}` : `${civ.nome} entrou na era ${next.nome}.`, civ.isPlayer ? 'grande' : 'info');
    if (civ.isPlayer) s.queue.push({ type: 'era', era: civ.era });
  }

  if (civ.era >= 1 && s.turn % 3 === civ.id % 3) evaluateFaction(s, civ);

  // modificadores temporários e comandante
  for (const m of civ.mods) m.turns--;
  civ.mods = civ.mods.filter(m => m.turns > 0);
  if (!civ.commander.alive && --civ.commander.respawn <= 0) {
    civ.commander = { nome: genLeader(s.rng, civ.race), alive: true, respawn: 0 };
    feed(s, civ.id, `Um novo ${leaderTitle(civ)} assumiu: ${civ.commander.nome}.`);
  }

  computeMetrics(s, civ);
  if (s.turn >= 4 && cities.length && s.rng.chance(0.2)) rollEvent(s, civ);
}

// ---------------------------------------------------------- mundo
export function updateVisibility(s) {
  const v = s.vis;
  for (let i = 0; i < v.length; i++) if (v[i] === 2) v[i] = 1;
  const pid = s.playerId;
  const see = (x, y, r) => {
    for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
      const nx = x + dx, ny = y + dy;
      if (inb(s, nx, ny) && dx * dx + dy * dy <= r * r + 1) v[ny * s.w + nx] = 2;
    }
  };
  for (const u of s.units) if (!u.dead && u.civ === pid) see(u.x, u.y, u.type === 'agente' ? 4 : 3);
  for (const c of s.cities) if (c.civ === pid) see(c.x, c.y, c.radius + 1);
  for (let i = 0; i < s.tiles.length; i++) if (s.tiles[i].owner === pid) v[i] = 2;
}
export function updateContacts(s) {
  const alive = s.civs.filter(c => c.alive);
  const pos = new Map(alive.map(c => [c.id, [...unitsOf(s, c.id).map(u => [u.x, u.y]), ...citiesOf(s, c.id).map(cc => [cc.x, cc.y])]]));
  for (const a of alive) for (const b of alive) {
    if (a.id >= b.id || a.met.has(b.id)) continue;
    const pa = pos.get(a.id), pb = pos.get(b.id);
    if (pa.some(([ax, ay]) => pb.some(([bx, by]) => dist(ax, ay, bx, by) <= 4))) {
      a.met.add(b.id); b.met.add(a.id);
      chron(s, a, `Primeiro contato com ${b.nome} (${RACES[b.race].nome}).`);
      chron(s, b, `Primeiro contato com ${a.nome} (${RACES[a.race].nome}).`);
      if (a.isPlayer || b.isPlayer) {
        const o = a.isPlayer ? b : a;
        feed(s, s.playerId, `Primeiro contato: ${o.nome} (${RACES[o.race].nome}).`, 'grande');
        s.queue.push({ type: 'contato', civ: o.id });
      }
    }
  }
}
export function updateRelations(s) {
  for (const a of s.civs) {
    if (!a.alive) continue;
    for (const b of s.civs) {
      if (a === b || !b.alive) continue;
      const att = attitude(s, a, b);
      a.rel[b.id] = clamp(a.rel[b.id] + (att - a.rel[b.id]) * 0.06, -100, 100);
      if (a.diplo[b.id] === 'guerra') a.warTurns[b.id] = (a.warTurns[b.id] || 0) + 1;
      if (a.id < b.id && a.diplo[b.id] === 'tregua' && s.turn - a.since[b.id] >= 12) {
        setStatus(s, a, b, 'paz');
        feedWorld(s, [a.id, b.id], `A trégua entre ${a.nome} e ${b.nome} terminou: agora há paz.`);
      }
    }
  }
}
export function checkVictory(s) {
  const p = s.civs[s.playerId];
  if (!p.alive) { s.over = { tipo: 'derrota' }; return; }
  const others = s.civs.filter(c => c.alive && c.id !== p.id);
  if (!others.length) { s.over = { tipo: 'conquista' }; return; }
  if (others.every(c => p.diplo[c.id] === 'pacto')) s.over = { tipo: 'paz' };
}
