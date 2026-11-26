// =====================================================================
//  ANIMAIS SELVAGENS — lobos (em bando, agressivos) e cervos (sozinhos,
//  fogem). Eles são unidades comuns cujo dono é a Natureza (id -1), então
//  andam, lutam e morrem com as mesmas regras das outras unidades.
// =====================================================================
import { UNITS, NODES } from './defs.js';
import { TERRAINS } from '../core/data.js';

export const GAIA = -1;

/** "Jogador" da Natureza: fica em s.players[-1] (os laços for...of não o enxergam). */
export function makeGaia() {
  return {
    id: GAIA, race: 'humanos', nome: 'Natureza', color: '#9a9484', isPlayer: false, alive: true, gaia: true,
    res: {}, ups: new Set(), mods: [], axes: {}, faction: null, rel: {}, since: {}, met: new Set(),
    diplo: new Proxy({}, { get: () => 'guerra' }), // tudo é presa ou caçador
    stats: { mortos: 0, perdidos: 0, coletado: 0, construidos: 0, destruidos: 0 },
    chronicle: [], recentEvents: [], ai: null,
  };
}

const okTile = (s, x, y) => {
  const t = x >= 0 && y >= 0 && x < s.w && y < s.h ? s.tiles[y * s.w + x] : null;
  return t && TERRAINS[t.t].passavel && s.pass[y * s.w + x] && t.bld === -1 && !(t.res && t.amt > 0) ? t : null;
};
const nearStart = (s, x, y, r) => s.players.some(p => p.start && Math.hypot(p.start[0] - x, p.start[1] - y) < r);

// tamanho do bando: 3 é o mais comum, 2 às vezes, 4 a 6 raro, 1 bem raro
function packSize(rng) {
  const r = rng.next();
  if (r < 0.45) return 3;
  if (r < 0.70) return 2;
  if (r < 0.80) return 4;
  if (r < 0.86) return 5;
  if (r < 0.90) return 6;
  return 1;
}

/** Cervos onde o mapa tinha "caça" e bandos de lobos longe dos inícios. */
export function spawnWildlife(s, spawnUnit) {
  // cervos são raros: a "caça" antiga do mapa some; nascem poucos, sozinhos, longe das vilas
  // (cerca de 1 para cada 900 tiles, nunca a menos de 12 tiles de um início) — comida de verdade
  // vem das fazendas
  for (const t of s.tiles) if (t.res === 'caca') { t.res = null; t.amt = 0; }
  const deer = Math.max(3, Math.round((s.w * s.h) / 900));
  const spots = [];
  for (let k = 0; k < 600 && spots.length < deer; k++) {
    const x = s.rng.int(2, s.w - 3), y = s.rng.int(2, s.h - 3);
    if (!okTile(s, x, y) || nearStart(s, x, y, 12) || spots.some(p => Math.hypot(p[0] - x, p[1] - y) < 8)) continue;
    spots.push([x + 0.5, y + 0.5]);
  }
  for (const p of spots) {
    const u = spawnUnit(s, GAIA, 'cervo', p[0], p[1]);
    u.home = p;
    u.wander = s.rng.range(2, 10);
  }
  // lobos
  const packs = Math.max(1, Math.round((s.w * s.h) / 3200)); // poucos bandos: difíceis de achar
  const dens = [];
  for (let k = 0; k < 400 && dens.length < packs; k++) {
    const x = s.rng.int(3, s.w - 4), y = s.rng.int(3, s.h - 4);
    if (!okTile(s, x, y) || nearStart(s, x, y, 18) || dens.some(d => Math.hypot(d[0] - x, d[1] - y) < 12)) continue;
    dens.push([x, y]);
  }
  s.packs = [];
  for (const [x, y] of dens) {
    const pack = { id: s.packs.length, home: [x + 0.5, y + 0.5], target: null, members: [] };
    s.packs.push(pack);
    const n = packSize(s.rng);
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2, r = n > 1 ? 0.8 : 0;
      const ux = x + 0.5 + Math.cos(a) * r, uy = y + 0.5 + Math.sin(a) * r;
      const u = spawnUnit(s, GAIA, 'lobo', okTile(s, Math.floor(ux), Math.floor(uy)) ? ux : x + 0.5, okTile(s, Math.floor(ux), Math.floor(uy)) ? uy : y + 0.5);
      u.pack = pack.id; u.home = pack.home; u.wander = s.rng.range(3, 12);
      pack.members.push(u.id);
    }
  }
}

// ponto andável perto de (x, y), procurando em volta
function freePoint(s, x, y) {
  for (let r = 0; r < 4; r++) for (let k = 0; k < 8; k++) {
    const a = k / 8 * Math.PI * 2, px = x + Math.cos(a) * r, py = y + Math.sin(a) * r;
    if (px > 0.5 && py > 0.5 && px < s.w - 0.5 && py < s.h - 0.5 && s.pass[Math.floor(py) * s.w + Math.floor(px)]) return [px, py];
  }
  return null;
}
const isPrey = (s, v) => v.owner !== GAIA && !v.dead;

/**
 * Decide o que o animal faz (chamado todo passo antes da ordem ser executada).
 * Devolve uma nova ordem (ou undefined para manter a atual).
 */
export function animalThink(s, u, dt, unitsNear, setOrder) {
  const U = UNITS[u.type];
  u.think = (u.think || 0) - dt;
  if (u.think > 0) return;
  u.think = 0.4;

  if (U.passive) { // ------------------------------ cervo
    if (u.fleeUntil && s.time < u.fleeUntil) return; // fugindo
    if (u.run) { u.run = false; u.tired = s.time + 4; } // cansou: anda devagar por uns segundos
    const scared = s.time >= (u.tired || 0);
    let threat = null;
    if (scared) {
      if (u.hitT && s.time - u.hitT < 0.6) threat = u.lastHitBy ? s.ents.get(u.lastHitBy) : null;
      if (!threat) for (const v of unitsNear(s, u.x, u.y, 3.5, [])) if (isPrey(s, v) && !UNITS[v.type].animal) { threat = v; break; }
    }
    if (threat) {
      const dx = u.x - threat.x, dy = u.y - threat.y, d = Math.hypot(dx, dy) || 1;
      const p = freePoint(s, u.x + dx / d * 5 + s.rng.range(-1, 1), u.y + dy / d * 5 + s.rng.range(-1, 1));
      if (p) { u.run = true; u.fleeUntil = s.time + 2.2; setOrder(s, u, { t: 'move', x: p[0], y: p[1] }); }
      return;
    }
    wander(s, u, 3.5, setOrder);
    return;
  }

  // ------------------------------------------------ lobo (age em bando)
  const pack = s.packs?.[u.pack];
  if (!pack) { wander(s, u, 3, setOrder); return; }
  const leash = 11;
  let tg = pack.target != null ? s.ents.get(pack.target) : null;
  if (tg && (tg.dead || Math.hypot(tg.x - pack.home[0], tg.y - pack.home[1]) > leash)) { tg = null; pack.target = null; }
  if (!tg) {
    // alguém chegou perto de qualquer lobo do bando (ou mordeu um deles)?
    for (const id of pack.members) {
      const w = s.ents.get(id);
      if (!w) continue;
      if (w.hitT && s.time - w.hitT < 1 && w.lastHitBy && s.ents.get(w.lastHitBy)) { tg = s.ents.get(w.lastHitBy); break; }
      for (const v of unitsNear(s, w.x, w.y, U.los, [])) {
        if (!isPrey(s, v) || UNITS[v.type].animal) continue;
        if (Math.hypot(v.x - pack.home[0], v.y - pack.home[1]) > leash) continue;
        if (!tg || Math.hypot(v.x - w.x, v.y - w.y) < Math.hypot(tg.x - w.x, tg.y - w.y)) tg = v;
      }
      if (tg) break;
    }
    if (tg) pack.target = tg.id;
  }
  if (tg) {
    u.run = true;
    if (u.order?.t !== 'attack' || u.order.id !== tg.id) setOrder(s, u, { t: 'attack', id: tg.id });
    return;
  }
  // sem presa: volta para a toca e fica rondando
  u.run = false;
  if (u.order?.t === 'attack') setOrder(s, u, null);
  if (Math.hypot(u.x - pack.home[0], u.y - pack.home[1]) > 4 && !u.order) {
    const p = freePoint(s, pack.home[0] + s.rng.range(-1.5, 1.5), pack.home[1] + s.rng.range(-1.5, 1.5));
    if (p) setOrder(s, u, { t: 'move', x: p[0], y: p[1] });
    return;
  }
  wander(s, u, 3, setOrder);
}

function wander(s, u, r, setOrder) {
  if (u.order) return;
  u.wander = (u.wander || 0) - 0.4;
  if (u.wander > 0) return;
  u.wander = s.rng.range(5, 14);
  const h = u.home || [u.x, u.y];
  const p = freePoint(s, h[0] + s.rng.range(-r, r), h[1] + s.rng.range(-r, r));
  if (p) setOrder(s, u, { t: 'move', x: p[0], y: p[1] });
}

/** O animal morreu: vira uma carcaça com carne no chão (um tile perto de onde caiu). */
export function makeCarcass(s, u, dir) {
  const fx = Math.floor(u.x), fy = Math.floor(u.y);
  let t = null;
  for (let r = 0; r <= 2 && !t; r++) for (let dy = -r; dy <= r && !t; dy++) for (let dx = -r; dx <= r && !t; dx++) {
    const c = okTile(s, fx + dx, fy + dy);
    if (c && c.t !== 'floresta') t = c;
  }
  if (!t) return null;
  t.res = 'carne';
  t.amt = UNITS[u.type].carne || NODES.carne.amt;
  t.carc = { type: u.type, dir: dir || null, id: u.id, t: s.time, x: u.x, y: u.y };
  return t;
}
