// =====================================================================
//  MODO DEV — ferramentas de teste. Liga quando o "Nome do povo" na tela
//  inicial é DEV_NAME (maiúsculas, espaços e hífens não importam).
//  O estado fica em s.dev; partida comum não tem s.dev e nada daqui roda.
// =====================================================================
import { RACES, FACTIONS, AXES, EVENTS } from '../core/data.js';
import { UNITS, BUILDINGS, AGES, RES, POP_MAX } from './defs.js';
import { placeBuilding, spawnUnit, recalcPop, cmdDelete, tileAt, tilesInR, makeTruce, setStatus, isEnemy } from './sim.js';
import { updatePass } from './path.js';

export const DEV_NAME = 'devtools'; // troque aqui para mudar o nome secreto
export const isDevName = nome => String(nome || '').toLowerCase().replace(/[\s_-]/g, '') === DEV_NAME;

export function enableDev(s) {
  s.dev = { infinito: false, instantaneo: false, invencivel: false, iaParada: false };
}

/** Roda depois de cada passo da simulação: mantém as trapaças ligadas. */
export function devTick(s) {
  const p = s.players[s.playerId];
  if (s.dev.infinito) for (const k of RES) p.res[k] = Math.max(p.res[k], 9999);
  if (s.dev.instantaneo) {
    let done = false;
    for (const b of s.buildings) {
      if (b.owner !== p.id) continue;
      if (b.built < 1) { b.built = 1; b.hp = b.maxhp; done = true; }
      if (b.queue[0]) b.queue[0].t = b.queue[0].total;
    }
    if (done) recalcPop(s, p);
    p.popCap = POP_MAX; // treinar na hora não pode travar por falta de casas
  }
}

// ---------------------------------------------------------- sociedade
export const devFactions = race => Object.keys(FACTIONS).filter(id => FACTIONS[id].racas === '*' || FACTIONS[id].racas.includes(race));

function resetAxes(p) { for (const k in AXES) p.axes[k] = RACES[p.race].axesIniciais[k] || 0; }

export function devSetRace(p, race) {
  p.race = race;
  if (p.faction && !devFactions(race).includes(p.faction)) devSetFaction(null, p, null);
  else if (!p.faction) resetAxes(p);
}
export function devSetAge(p, age) { p.age = Math.max(0, Math.min(AGES.length - 1, age)); }
/** Facção na hora. `destino` trava a escolha: a simulação não troca a facção sozinha depois. */
export function devSetFaction(s, p, id) {
  p.faction = id;
  p.destino = id;
  if (!id) { resetAxes(p); return; }
  p.age = Math.max(p.age, FACTIONS[id].minEra);
  p.factionHistory.push({ id, t: s.time });
}

// ---------------------------------------------------------- criar coisas
function clearTile(s, t) {
  Object.assign(t, { t: 'planicie', res: null, amt: 0, veg: false, felled: false, muda: null, carc: null, quarry: false });
  updatePass(s, t.y * s.w + t.x);
}
/** O modo dev constrói em qualquer terreno (aplaina o chão); só não passa por cima de outro prédio. */
export function devCanPlace(s, type, x, y) {
  const n = BUILDINGS[type].size;
  for (let dy = 0; dy < n; dy++) for (let dx = 0; dx < n; dx++) {
    const t = tileAt(s, x + dx, y + dy);
    if (!t) return 'Fora do mapa';
    if (t.bld !== -1) return 'Já há algo construído aqui';
  }
  return null;
}
export function devBuild(s, owner, type, x, y) {
  const err = devCanPlace(s, type, x, y);
  if (err) return err;
  const n = BUILDINGS[type].size;
  for (let dy = 0; dy < n; dy++) for (let dx = 0; dx < n; dx++) clearTile(s, tileAt(s, x + dx, y + dy));
  const b = placeBuilding(s, owner, type, x, y);
  b.built = 1; b.hp = b.maxhp;
  recalcPop(s, s.players[owner]);
  return b;
}
export function devSpawn(s, owner, type, n, x, y) {
  if (!tileAt(s, Math.floor(x), Math.floor(y))) return 'Fora do mapa';
  if (type === 'elite' && !s.players[owner].faction) return 'A elite precisa de uma facção';
  // duas unidades por tile, nos tiles livres mais perto do clique (pode ser em cima de um prédio ou de árvores)
  const free = tilesInR(s, Math.floor(x), Math.floor(y), 8).filter(t => s.pass[t.y * s.w + t.x])
    .sort((a, b) => Math.hypot(a.x + 0.5 - x, a.y + 0.5 - y) - Math.hypot(b.x + 0.5 - x, b.y + 0.5 - y));
  if (!free.length) return 'Sem chão livre por perto';
  for (let i = 0; i < n; i++) {
    const t = free[(i >> 1) % free.length], o = i % 2 ? 0.25 : -0.25;
    spawnUnit(s, owner, type, t.x + 0.5 + o, t.y + 0.5 - o);
  }
  recalcPop(s, s.players[owner]);
  return null;
}

/** Prédios que a sociedade pode ter em alguma idade (o Altar vale para qualquer povo do Caos). */
export const devBuildings = p => Object.keys(BUILDINGS).filter(id => {
  const B = BUILDINGS[id];
  if (B.raca && B.raca !== p.race) return false;
  return !B.cond || B.cond(p) || !!(p.faction && FACTIONS[p.faction].tags.includes('caos'));
});

// lugar livre mais perto de (x, y) para o prédio (a vaga da fileira pode já ter um prédio)
function freeSite(s, type, x, y) {
  let best = null, bd = Infinity;
  for (let dy = -8; dy <= 8; dy++) for (let dx = -8; dx <= 8; dx++) {
    const dist = dx * dx + dy * dy;
    if (dist < bd && !devCanPlace(s, type, x + dx, y + dy)) { best = [x + dx, y + dy]; bd = dist; }
  }
  return best;
}
/** Pátio de exposição: aplaina o chão em volta do ponto e ergue um prédio de cada tipo, em fileiras. */
export function devShowcase(s, owner, cx, cy) {
  const types = devBuildings(s.players[owner]).filter(t => t !== 'fazenda');
  const perRow = 4, rows = Math.ceil(types.length / perRow), E = 9, D = 13; // passo em x-y (tela: lado) e em x+y (tela: fundo)
  const half = Math.ceil(((perRow - 1) * E + (rows - 1) * D) / 4) + 4;
  const mid = (v, size) => (size > half * 2 ? Math.max(half, Math.min(size - half, v)) : size / 2);
  cx = Math.round(mid(cx, s.w)); cy = Math.round(mid(cy, s.h));
  const e2 = (perRow - 1) * E / 2 + 5, d2 = (rows - 1) * D / 2 + 7;
  for (let y = cy - half - 3; y <= cy + half + 3; y++) for (let x = cx - half - 3; x <= cx + half + 3; x++) {
    const t = tileAt(s, x, y), e = x - y - (cx - cy), d = x + y - (cx + cy);
    if (t && t.bld === -1 && Math.abs(e) <= e2 && Math.abs(d) <= d2) clearTile(s, t);
  }
  let made = 0;
  types.forEach((type, i) => {
    const r = Math.floor(i / perRow), inRow = Math.min(perRow, types.length - r * perRow), n = BUILDINGS[type].size;
    const e = (i % perRow - (inRow - 1) / 2) * E, d = (r - (rows - 1) / 2) * D;
    const spot = freeSite(s, type, Math.round(cx + (d + e) / 2 - n / 2), Math.round(cy + (d - e) / 2 - n / 2));
    if (spot && typeof devBuild(s, owner, type, ...spot) !== 'string') made++;
  });
  return { made, total: types.length, cx, cy };
}

// ---------------------------------------------------------- resto
export function devRemove(s, list) { for (const e of list) if (!e.dead) cmdDelete(s, e); }

/** Paz com todos por trégua (o pacto com todos encerraria a partida), ou guerra de novo. */
export function devDiplomacy(s, paz) {
  const p = s.players[s.playerId];
  for (const o of s.players) if (o.alive && o !== p) { if (paz) makeTruce(s, p, o); else setStatus(s, p, o, 'guerra'); }
}

export const devEvents = () => EVENTS.filter(e => !e.contexto).map(e => ({ id: e.id, titulo: e.titulo }));
export function devEvent(s, id) {
  const p = s.players[s.playerId], ev = EVENTS.find(e => e.id === id), ctx = {};
  if (ev.precisaInimigo) {
    const foe = s.players.find(o => o.alive && o !== p && isEnemy(s, p.id, o.id)) || s.players.find(o => o.alive && o !== p);
    if (!foe) return 'Este evento precisa de outro povo vivo';
    ctx.enemy = foe.id;
  }
  s.queue.push({ type: 'event', eventId: id, ctx });
  return null;
}
export const devUnits = () => Object.keys(UNITS).filter(id => !UNITS[id].animal);
