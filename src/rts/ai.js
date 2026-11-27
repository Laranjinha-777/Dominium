// =====================================================================
//  IA DO RTS — pensa uma vez por segundo, usa os mesmos comandos do jogador.
//  Economia (aldeões, casas, depósitos, fazendas), avanço de idade,
//  prédios escolhidos pela ideologia do povo, exército e ondas de ataque.
// =====================================================================
import { RACES } from '../core/data.js';
import { UNITS, BUILDINGS, TECHS, AGES } from './defs.js';
import { walkable } from './path.js';
import {
  DT, tileAt, nodeOf, nearestNode, canAfford, cmdTrain, cmdResearch, cmdBuild, cmdMove, cmdAttack, cmdBuildHelp, canPlace, cmdDelete,
  availableBuildings, hasBuilt, techAvailable, techCost, unitCost, isEnemy, edgeDist, center, armyPower, aiAcceptsTruce,
  aiAcceptsPact, makeTruce, declareWar, buildReqMissing,
} from './sim.js';

export function aiTick(s, p) {
  const ai = p.ai;
  ai.think -= DT;
  if (ai.think > 0) return;
  ai.think = 1;
  const mine = s.units.filter(u => u.owner === p.id);
  const vills = mine.filter(u => UNITS[u.type].villager);
  const army = mine.filter(u => !UNITS[u.type].villager);
  const blds = s.buildings.filter(b => b.owner === p.id);
  const tc = blds.find(b => b.type === 'centro' && b.built >= 1);
  if (!tc) { if (army.length) defend(s, p, army, blds); return; }
  wildlife(s, p, vills, army, tc);
  prepareLand(s, p, vills, tc);
  economy(s, p, vills, blds, tc);
  military(s, p, army, blds, tc);
  if (s.tickN % 400 < 20) diplomacy(s, p);
}

const count = (blds, type) => blds.filter(b => b.type === type).length;
const share = age => (age === 0 ? { comida: 0.55, madeira: 0.38, ouro: 0.04, pedra: 0.03 }
  : age === 1 ? { comida: 0.45, madeira: 0.32, ouro: 0.15, pedra: 0.08 }
    : { comida: 0.38, madeira: 0.27, ouro: 0.2, pedra: 0.07, ferro: 0.08 });

function economy(s, p, vills, blds, tc) {
  const want = Math.min(60, 20 + p.age * 8);
  // aldeões
  // (sem fila de aldeão com a população cheia: ela travaria o avanço de idade atrás dela)
  if (vills.length < want && p.pop < p.popCap && tc.queue.filter(q => q.id === 'aldeao').length < 2) cmdTrain(s, tc, 'aldeao');
  // casas antes de travar
  const building = blds.filter(b => b.built < 1);
  const housesUp = building.filter(b => b.type === 'casa').length;
  // obra abandonada (o construtor foi coletar outra coisa): manda o aldeão mais perto terminar
  const seen = p.ai.sites || (p.ai.sites = {});
  for (const b of building) {
    // fundação que não sai do 0% em 45 s (lugar que ninguém alcança): desiste e devolve os recursos
    if (b.built < 0.02) { seen[b.id] ??= s.time; if (s.time - seen[b.id] > 45) { cmdDelete(s, b); delete seen[b.id]; continue; } } else delete seen[b.id];
    if (vills.some(v => v.order?.t === 'build' && v.order.id === b.id)) continue;
    const free = vills.filter(v => v.order?.t !== 'build');
    const v = free.sort((a, c) => (a.x - b.x) ** 2 + (a.y - b.y) ** 2 - ((c.x - b.x) ** 2 + (c.y - b.y) ** 2))[0];
    if (v) cmdBuildHelp(s, [v], b);
  }
  if (p.popCap < 200 && p.popCap - p.pop <= 3 + p.age * 2 && housesUp < 1 + (p.pop > 40 ? 1 : 0)) tryBuild(s, p, 'casa', vills, tc, 3, 12);
  // aldeões presos com carga (o depósito ficou fora de alcance): constrói um depósito ao lado deles
  for (const [res, type] of [['madeira', 'serraria'], ['comida', 'moinho'], ['ouro', 'mineracao'], ['pedra', 'mineracao'], ['ferro', 'mineracao']]) {
    const stuck = vills.filter(v => v.order?.t === 'return' && v.carry?.r === res && (v.order.wait || 0) > 4);
    if (!stuck.length || building.some(b => b.type === type) || !availableBuildings(s, p).includes(type)) continue;
    tryBuild(s, p, type, vills, { x: stuck[0].x - 1, y: stuck[0].y - 1, size: 2 }, 1, 5, stuck);
  }
  // depósitos perto de quem coleta longe
  for (const [res, type] of [['madeira', 'serraria'], ['ouro', 'mineracao'], ['pedra', 'mineracao'], ['ferro', 'mineracao']]) {
    const gs = vills.filter(v => v.order?.t === 'gather' && v.order.res === res);
    if (gs.length < 3 || building.some(b => b.type === type)) continue;
    const far = gs.filter(v => { const dist = Math.min(...blds.filter(b => b.built >= 1 && BUILDINGS[b.type].drop?.includes(res)).map(b => edgeDist(b, v.order.x, v.order.y))); return dist > 5; });
    if (far.length >= 2) {
      const o = far[0].order;
      tryBuild(s, p, type, vills, { x: o.x - 1, y: o.y - 1, size: 2 }, 2, 6, gs);
    }
  }
  // moinho e fazendas quando a comida natural acaba
  const food = vills.filter(v => (v.order?.t === 'gather' && v.order.res === 'comida') || v.order?.t === 'farm').length;
  if (!count(blds, 'moinho') && (vills.length >= 7 || s.time > 100 || !nearestNode(s, tc.x + 1, tc.y + 1, 'comida', 12))) tryBuild(s, p, 'moinho', vills, tc, 3, 9);
  // fazendas antes de precisar: com o moinho pronto, mantém uma fazenda vazia esperando (para quem
  // terminar a coleta de frutas já ir plantar) — e guarda madeira para isso
  const farmsNow = blds.filter(b => b.type === 'fazenda');
  const idleFarm = farmsNow.some(f => f.built < 1 || !s.units.some(u => u.order?.t === 'farm' && u.order.id === f.id));
  if (hasBuilt(s, p.id, 'moinho') && !idleFarm && food >= farmsNow.length && farmsNow.length < 16 && p.res.madeira >= 60) {
    const mill = blds.find(b => b.type === 'moinho' && b.built >= 1);
    tryBuild(s, p, 'fazenda', vills, mill || tc, 2, 7);
  }
  // prédios militares e de ideologia
  const lean = RACES[p.race].tendencia;
  const plan = [
    ['quartel', vills.length >= 9 && !count(blds, 'quartel')],
    ['ferraria', p.age >= 1 && vills.length >= 18 && !count(blds, 'ferraria')],
    ['arquearia', p.age >= 1 && vills.length >= 16 && !count(blds, 'arquearia')],
    ['estabulo', p.age >= 1 && vills.length >= 20 && !count(blds, 'estabulo')],
    ['templo', p.age >= 1 && vills.length >= 20 && !count(blds, 'templo') && (lean.fe || 0.3) + p.axes.fe / 20 > 0.8],
    ['biblioteca', p.age >= 1 && vills.length >= 22 && !count(blds, 'biblioteca') && (lean.razao || 0.3) + p.axes.razao / 20 > 0.8],
    ['altar', p.age >= 1 && !count(blds, 'altar') && p.chaos > 12],
    ['camara', p.age >= 1 && !count(blds, 'camara') && p.race === 'vampiros'],
    ['torre', p.age >= 1 && count(blds, 'torre') < 2 && p.res.pedra > 200],
    ['quartel', p.age >= 2 && count(blds, 'quartel') < 2 && vills.length >= 30],
    ['mercado', p.age >= 2 && !count(blds, 'mercado') && (lean.comercio || 0.3) + p.axes.comercio / 20 > 0.8],
    ['oficina', p.age >= 2 && !count(blds, 'oficina') && vills.length >= 28],
    ['fortaleza', p.age >= 2 && !count(blds, 'fortaleza') && p.res.pedra >= 650],
    ['centro', p.age >= 1 && count(blds, 'centro') < 2 && vills.length >= 35 && p.res.madeira > 400],
  ];
  for (const [type, cond] of plan) {
    if (!cond || building.some(b => b.type === type)) continue;
    if (!availableBuildings(s, p).includes(type)) continue;
    if (tryBuild(s, p, type, vills, tc, 4, 14)) break;
  }
  // fazendas (cada fazenda ocupa um aldeão)
  const farms = blds.filter(b => b.type === 'fazenda');
  const freeFarm = farms.find(f => f.built >= 1 && !s.units.some(u => u.order?.t === 'farm' && u.order.id === f.id));
  // avanço de idade
  const nextAge = AGES[p.age + 1];
  if (nextAge && vills.length >= 14 + p.age * 7 && techAvailable(s, p, tc, 'idade') && canAfford(p, nextAge.custo)) cmdResearch(s, tc, 'idade');
  // arado e tear têm prioridade: comida vem das fazendas
  for (const b of blds) {
    if (b.built < 1 || b.queue.length) continue;
    for (const id of ['arado', 'tear']) if ((BUILDINGS[b.type].pesquisa || []).includes(id) && techAvailable(s, p, b, id) && canAfford(p, techCost(p, id)) && p.res.comida > techCost(p, id).comida + 60) { cmdResearch(s, b, id); break; }
  }
  // pesquisas econômicas e militares quando sobra
  for (const b of blds) {
    if (b.built < 1 || b.queue.length) continue;
    for (const id of BUILDINGS[b.type].pesquisa || []) {
      if (id === 'idade' || !techAvailable(s, p, b, id)) continue;
      const c = techCost(p, id);
      if (Object.entries(c).every(([k, v]) => p.res[k] >= v * 1.6)) { cmdResearch(s, b, id); break; }
    }
  }
  // emergência: quase sem comida e ninguém coletando comida — dois aldeões largam o que fazem
  if (p.res.comida < 100 && food === 0) {
    for (const v of vills.filter(v => v.order?.t === 'gather' && v.order.res === 'madeira' && !v.carry).slice(0, 2)) v.order = null;
  }
  // aldeões parados: vão para o recurso mais em falta
  const idle = vills.filter(v => !v.order);
  // proporção desejada, corrigida pelo estoque (muito de um recurso = menos gente nele)
  const sh = share(p.age);
  // estoque alto = quase ninguém nesse recurso (sem acumular à toa: madeira parada é floresta a menos)
  for (const r in sh) sh[r] *= p.res[r] > 2500 ? 0.02 : p.res[r] > 1200 ? 0.12 : p.res[r] > 900 ? 0.3 : p.res[r] > 500 ? 0.6 : p.res[r] < 100 ? 1.4 : 1;
  const tot = Object.values(sh).reduce((a, b) => a + b, 0);
  for (const r in sh) sh[r] /= tot;
  const cnt = { comida: food, madeira: 0, ouro: 0, pedra: 0, ferro: 0 };
  for (const v of vills) if (v.order?.t === 'gather' && cnt[v.order.res] != null && v.order.res !== 'comida' && !v.order.clear) cnt[v.order.res]++;
  // a cada 8 s, tira um aldeão do recurso que mais sobra e põe no que mais falta
  if (s.tickN % 160 < 20) {
    let over = null, od = 1;
    for (const [r, f] of Object.entries(sh)) { const d = cnt[r] - f * vills.length; if (r !== 'comida' && d > od) { od = d; over = r; } }
    // com muito estoque sobrando, tira vários de uma vez (sem carga, para não perder o que levam)
    const nMove = over && p.res[over] > 1200 ? 3 : 1;
    for (const mover of over ? vills.filter(v => v.order?.t === 'gather' && v.order.res === over && !v.carry && !v.order.clear).slice(0, nMove) : []) { mover.order = null; cnt[over]--; idle.push(mover); }
  }
  if (!idle.length) return;
  for (const v of idle) {
    let best = 'madeira', bd = -Infinity;
    for (const [r, f] of Object.entries(sh)) { const d = f * vills.length - cnt[r]; if (d > bd) { bd = d; best = r; } }
    cnt[best]++;
    if (best === 'comida') {
      const nt = nearestNode(s, tc.x + 1.5, tc.y + 1.5, 'comida', 12, t => wolfNear(s, t.x + 0.5, t.y + 0.5, 6));
      if (nt) { v.order = { t: 'gather', x: nt.x, y: nt.y, res: 'comida' }; continue; }
      const f = farms.find(f2 => f2.built >= 1 && !s.units.some(u => u.order?.t === 'farm' && u.order.id === f2.id));
      if (f) { v.order = { t: 'farm', id: f.id }; continue; }
      if (hasBuilt(s, p.id, 'moinho') && p.res.madeira >= 60) {
        if (tryBuild(s, p, 'fazenda', [v], tc, 3, 9)) continue;
        // sem lugar para a fazenda: esse aldeão vai limpar o mato perto do moinho (a terra vira fazenda depois)
        const mill = blds.find(b => b.type === 'moinho' && b.built >= 1);
        const vt = mill && nearestNode(s, mill.x + 1, mill.y + 1, 'mato', 8, t => wolfNear(s, t.x + 0.5, t.y + 0.5, 6));
        if (vt) { v.order = { t: 'gather', x: vt.x, y: vt.y, res: 'madeira', clear: true, cx: vt.x, cy: vt.y }; continue; }
      }
      best = 'madeira';
    }
    // madeira já sobrando: não derruba floresta à toa — limpa mato perto da vila (espaço para crescer) ou espera
    if (best === 'madeira' && p.res.madeira > 1500) {
      const vt = nearestNode(s, tc.x + 1.5, tc.y + 1.5, 'mato', 12, t => wolfNear(s, t.x + 0.5, t.y + 0.5, 6));
      if (vt) v.order = { t: 'gather', x: vt.x, y: vt.y, res: 'madeira', clear: true, cx: vt.x, cy: vt.y };
      continue;
    }
    const anchor = nearestDrop(s, p.id, best) || tc;
    const safe = t => wolfNear(s, t.x + 0.5, t.y + 0.5, 6);
    const ax = anchor.x + anchor.size / 2, ay = anchor.y + anchor.size / 2;
    const log = best === 'madeira' ? nearestNode(s, ax, ay, 'madeira', 14, t => !t.felled || safe(t)) : null;
    const nt = log || nearestNode(s, ax, ay, best, 14, safe) || nearestNode(s, tc.x + 1, tc.y + 1, best, 24, safe);
    if (nt) v.order = { t: 'gather', x: nt.x, y: nt.y, res: best };
    else if (p.res.madeira < 1500) {
      const wood = nearestNode(s, v.x, v.y, 'madeira', 24);
      if (wood) v.order = { t: 'gather', x: wood.x, y: wood.y, res: 'madeira' };
    }
  }
  void freeFarm;
}
function nearestDrop(s, pid, res) {
  return s.buildings.find(b => b.owner === pid && b.built >= 1 && b.type !== 'centro' && BUILDINGS[b.type].drop?.includes(res));
}

// procura um lugar livre ao redor de um ponto, deixando corredores entre os prédios
function tryBuild(s, p, type, vills, anchor, r0, r1, pool = null) {
  if (!canAfford(p, BUILDINGS[type].custo) || buildReqMissing(s, p.id, type)) return false;
  const B = BUILDINGS[type];
  const ax = Math.floor(anchor.x + (anchor.size || 1) / 2), ay = Math.floor(anchor.y + (anchor.size || 1) / 2);
  const spots = [];
  for (let r = r0; r <= r1; r++) {
    for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
      if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
      const x = ax + dx - Math.floor(B.size / 2), y = ay + dy - Math.floor(B.size / 2);
      if (!canPlace(s, p.id, type, x, y)) {
        if (!B.farm && (!ringFree(s, x, y, B.size) || !keepsPassage(s, x, y, B.size))) continue;
        spots.push([x, y]);
      }
    }
    if (spots.length) break;
  }
  if (!spots.length) { clearLand(s, p, vills, ax, ay, r1); return false; }
  const [x, y] = s.rng.pick(spots);
  const src = (pool || vills).filter(v => !v.carry || v.carry.a < 3);
  const builders = (src.length ? src : vills).slice().sort((a, b) => (a.x - x) ** 2 + (a.y - y) ** 2 - ((b.x - x) ** 2 + (b.y - y) ** 2)).slice(0, type === 'casa' || B.farm ? 1 : 2);
  if (!builders.length) return false;
  const res = cmdBuild(s, p.id, builders, type, x, y);
  return typeof res !== 'string';
}
// o prédio não pode fechar uma passagem: os tiles livres em volta dele precisam continuar
// ligados entre si (dando a volta por perto), senão aldeões ficam presos do lado de lá
function keepsPassage(s, x, y, size) {
  const x0 = x - 3, y0 = y - 3, W = size + 6;
  const inFoot = (cx, cy) => cx >= x && cy >= y && cx < x + size && cy < y + size;
  const free = (cx, cy) => cx >= x0 && cy >= y0 && cx < x0 + W && cy < y0 + W && !inFoot(cx, cy) && walkable(s, cx, cy);
  const ring = [];
  for (let dy = -1; dy <= size; dy++) for (let dx = -1; dx <= size; dx++) {
    if (dx >= 0 && dx < size && dy >= 0 && dy < size) continue;
    if (free(x + dx, y + dy)) ring.push((y + dy) * s.w + x + dx);
  }
  if (ring.length <= 1) return ring.length === 1;
  const seen = new Set([ring[0]]), q = [ring[0]];
  while (q.length) {
    const i = q.pop(), cx = i % s.w, cy = (i / s.w) | 0;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = cx + dx, ny = cy + dy, ni = ny * s.w + nx;
      if (!seen.has(ni) && free(nx, ny)) { seen.add(ni); q.push(ni); }
    }
  }
  return ring.every(i => seen.has(i));
}
function ringFree(s, x, y, size) {
  for (let dy = -1; dy <= size; dy++) for (let dx = -1; dx <= size; dx++) {
    if (dx >= 0 && dx < size && dy >= 0 && dy < size) continue;
    const t = tileAt(s, x + dx, y + dy);
    if (t && t.bld !== -1 && !s.ents.get(t.bld)?.walk) return false;
  }
  return true;
}

// ---------------------------------------------------------- exército
const PREF = { quartel: ['legiao', 'campeao', 'soldado', 'lanceiro', 'guerreiro'], arquearia: ['besteiro', 'arqueiro'], estabulo: ['cavaleiro', 'batedor'], oficina: ['ariete'], fortaleza: ['elite'] };
// começo de jogo: guerras de pequenos bandos (exército limitado até ~15 min, depois cresce)
const EARLY = 900;
function military(s, p, army, blds, tc) {
  const reserve = AGES[p.age + 1] ? AGES[p.age + 1].custo : {};
  const cap = s.time < EARLY ? 5 + Math.floor(s.time / 180) : Infinity;
  const rich = k => p.res[k] - (reserve[k] || 0) * 0.6;
  for (const b of blds) {
    const list = PREF[b.type];
    if (!list || b.built < 1 || b.queue.length >= 2 || army.length >= cap) continue;
    if (b.type === 'oficina' && army.filter(u => u.type === 'ariete').length >= 3) continue;
    for (const id of list) {
      if (UNITS[id].age > p.age || (id === 'elite' && !p.faction)) continue;
      const c = unitCost(p, id);
      if (Object.entries(c).every(([k, v]) => rich(k) >= v)) { cmdTrain(s, b, id); break; }
    }
  }
  if (defend(s, p, army, blds)) return;
  // ondas de ataque
  const ai = p.ai;
  const idleArmy = army.filter(u => !u.order || u.order.t === 'move');
  if (s.time >= ai.nextWave && army.length >= ai.waveSize) {
    const target = pickTarget(s, p, tc);
    if (target) {
      cmdMove(s, army, ...center(target), true);
      ai.waveTarget = target.id;
      ai.nextWave = s.time + 200 + s.rng.range(0, 80);
      ai.waveSize = s.time < EARLY ? Math.min(6, ai.waveSize + 1) : Math.min(35, ai.waveSize + 3);
    }
  }
  // tropas que chegaram e não acharam nada: atacam o prédio inimigo mais próximo
  const tg = ai.waveTarget && s.ents.get(ai.waveTarget);
  if (idleArmy.length && ai.waveTarget) {
    const near = idleArmy.filter(u => !tg || edgeDist(tg, u.x, u.y) < 12);
    if (near.length) {
      const nb = s.buildings.filter(b => isEnemy(s, p.id, b.owner)).sort((a, b) => edgeDist(a, near[0].x, near[0].y) - edgeDist(b, near[0].x, near[0].y))[0];
      if (nb && edgeDist(nb, near[0].x, near[0].y) < 25) cmdAttack(s, near, nb);
      else if (!tg) { ai.waveTarget = null; cmdMove(s, near, tc.x + 1.5, tc.y + 4); }
    }
  }
}
function pickTarget(s, p, tc) {
  let best = null, bd = Infinity;
  for (const b of s.buildings) {
    if (!isEnemy(s, p.id, b.owner) || !s.players[b.owner].alive) continue;
    const pri = b.type === 'centro' ? 0 : 30;
    const d = Math.hypot(b.x - tc.x, b.y - tc.y) + pri;
    if (d < bd) { bd = d; best = b; }
  }
  return best;
}
function defend(s, p, army, blds) {
  let threat = null;
  for (const u of s.units) {
    if (!isEnemy(s, p.id, u.owner) || UNITS[u.type].classe === 'civil' || UNITS[u.type].passive) continue;
    if (blds.some(b => edgeDist(b, u.x, u.y) < 10)) { threat = u; break; }
  }
  if (!threat) return false;
  const free = army.filter(u => !u.order || u.order.t !== 'attack');
  if (free.length) cmdMove(s, free, threat.x, threat.y, true);
  return true;
}

// ---------------------------------------------------------- diplomacia
function diplomacy(s, p) {
  for (const o of s.players) {
    if (!o.alive || o === p || !p.met.has(o.id)) continue;
    const st = p.diplo[o.id];
    const ratio = armyPower(s, p.id) / Math.max(1, armyPower(s, o.id));
    if (st === 'guerra' && s.time - p.since[o.id] > 300 && (ratio < 0.6 || p.rel[o.id] > -10) && !(p.lastProp?.[o.id] > s.time - 240)) {
      p.lastProp = p.lastProp || {};
      p.lastProp[o.id] = s.time;
      if (o.isPlayer) s.queue.push({ type: 'proposta', kind: 'tregua', from: p.id });
      else if (aiAcceptsTruce(s, o, p)) makeTruce(s, p, o);
    } else if ((st === 'paz' || st === 'tregua') && s.time - p.since[o.id] > 240) {
      if (p.rel[o.id] < -35 && ratio > 1.4 && s.rng.chance(0.3)) declareWar(s, p, o);
      else if (p.rel[o.id] >= 50 && !(p.lastProp?.[o.id] > s.time - 300)) {
        p.lastProp = p.lastProp || {};
        p.lastProp[o.id] = s.time;
        if (o.isPlayer) s.queue.push({ type: 'proposta', kind: 'pacto', from: p.id });
        else if (aiAcceptsPact(s, o, p)) makeTruce(s, p, o, 'pacto');
      }
    }
  }
}

// ---------------------------------------------------------- natureza: caça, lobos e terreno
const wolves = s => s.units.filter(u => u.type === 'lobo' && !u.dead);
function wolfNear(s, x, y, r) {
  for (const u of s.units) if (u.type === 'lobo' && Math.abs(u.x - x) < r && Math.abs(u.y - y) < r && Math.hypot(u.x - x, u.y - y) < r) return true;
  return false;
}
// bandos vivos: centro e tamanho
function packsAlive(s) {
  const out = [];
  for (const pk of s.packs || []) {
    const m = pk.members.map(id => s.ents.get(id)).filter(Boolean);
    if (!m.length) continue;
    out.push({ pk, m, x: m.reduce((a, u) => a + u.x, 0) / m.length, y: m.reduce((a, u) => a + u.y, 0) / m.length });
  }
  return out;
}

function wildlife(s, p, vills, army, tc) {
  const ai = p.ai;
  const cx = tc.x + tc.size / 2, cy = tc.y + tc.size / 2;
  const fighting = v => v.order?.t === 'attack';

  // 1) bandos de lobos perto da vila: só vai atrás com força suficiente (sozinho, o lobo é fraco;
  //    em bando, mata aldeões) — exército primeiro, senão um grupo grande de aldeões
  for (const pk of packsAlive(s)) {
    const d = Math.hypot(pk.x - cx, pk.y - cy);
    if (d > 18) continue;
    const need = pk.m.length * 2;
    const free = army.filter(u => !fighting(u));
    if (free.length >= Math.ceil(pk.m.length * 1.2)) {
      for (const u of free) u.order = { t: 'attack', id: pk.m[0].id }, u.path = null;
      break;
    }
    // sem exército: aldeões em grupo (3 para cada lobo) só se o bando já estiver encostando na vila
    if (d < 11 && vills.length >= pk.m.length * 3 + 4) {
      const grp = vills.filter(v => !fighting(v)).sort((a, b) => Math.hypot(a.x - pk.x, a.y - pk.y) - Math.hypot(b.x - pk.x, b.y - pk.y)).slice(0, pk.m.length * 3);
      if (grp.length >= need) { pk.m.forEach((w, i) => { for (const v of grp.filter((_, k) => k % pk.m.length === i)) v.order = { t: 'attack', id: w.id, back: v.order }, v.path = null; }); break; }
    }
  }

  // 2) caça: 2 aldeões vão atrás de um cervo perto (longe de lobos); depois de matar, pegam a carne
  ai.huntT = (ai.huntT || 0) - 1;
  const hunters = vills.filter(v => fighting(v) && s.ents.get(v.order.id)?.type === 'cervo');
  // só caça quando a carne já caçada perto da vila acabou (sem desperdício)
  const meatLeft = nearestNode(s, cx, cy, 'comida', 16, t => t.res !== 'carne');
  if (ai.huntT <= 0 && hunters.length === 0 && !meatLeft && vills.length >= 5) {
    ai.huntT = 6;
    let deer = null, bd = p.res.comida < 150 ? 28 : 16;
    for (const u of s.units) {
      if (u.type !== 'cervo') continue;
      const d = Math.hypot(u.x - cx, u.y - cy);
      if (d < bd && !wolfNear(s, u.x, u.y, 7)) { bd = d; deer = u; }
    }
    if (deer) {
      const pool = vills.filter(v => !fighting(v) && v.order?.t !== 'build' && (!v.carry || v.carry.r === 'comida'))
        .sort((a, b) => Math.hypot(a.x - deer.x, a.y - deer.y) - Math.hypot(b.x - deer.x, b.y - deer.y)).slice(0, 2);
      for (const v of pool) { v.order = { t: 'attack', id: deer.id }; v.path = null; }
    }
  }
  void wolves;
}

// abre espaço para construir: derruba a árvore mais perto da vila (o aldeão corta e depois tira o tronco)
function clearLand(s, p, vills, ax, ay, r) {
  const ai = p.ai;
  if ((ai.clearT || 0) > s.time) return;
  ai.clearT = s.time + 8;
  let best = null, bd = Infinity;
  for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
    const t = tileAt(s, ax + dx, ay + dy);
    if (!t || !(t.veg || t.t === 'floresta') || !nodeOf(t)) continue;
    // custo: distância + trabalho (mato é rápido; tronco caído já está pela metade; árvore é a mais cara)
    const d = dx * dx + dy * dy + (t.veg ? -30 : t.felled ? -10 : 10);
    if (d < bd) { bd = d; best = t; }
  }
  if (!best) return;
  if (best.veg) { sendClearers(s, p, vills, best, 2); return; }
  // dois aldeões por vez (um corta, o outro já tira o tronco da vizinha)
  const crew = vills.filter(u => u.order?.t !== 'build' && u.order?.t !== 'attack' && !(u.order?.t === 'gather' && u.order.res === 'madeira' && Math.hypot(u.order.x - ax, u.order.y - ay) <= r))
    .sort((a, b) => Math.hypot(a.x - best.x, a.y - best.y) - Math.hypot(b.x - best.x, b.y - best.y)).slice(0, 2);
  for (const v of crew) { v.order = { t: 'gather', x: best.x, y: best.y, res: 'madeira' }; v.path = null; }
}

// ---------------------------------------------------------- terreno: limpar vegetação com estratégia
// A cada 10 s a IA conta quantos lugares livres para uma casa existem perto do Centro da Vila.
// Se estão acabando, manda uma pequena equipe limpar o mato — começando pelo mato mais perto do
// centro e que encosta em chão já livre (a área construível cresce em bloco, sem buracos).
// Quanto mais apertado, maior a equipe. Antes de avançar de idade (vem muito prédio), reforça.
function placeableSpots(s, p, tc, r) {
  let n = 0;
  const cx = tc.x + 1, cy = tc.y + 1;
  for (let dy = -r; dy <= r; dy += 2) for (let dx = -r; dx <= r; dx += 2) if (!canPlace(s, p.id, 'casa', cx + dx, cy + dy)) n++;
  return n;
}
function sendClearers(s, p, vills, tile, n) {
  const cap = Math.max(1, Math.floor(vills.length / 4)) - vills.filter(v => v.order?.clear).length;
  n = Math.min(n, cap);
  if (n <= 0) return 0;
  const busy = v => v.order?.t === 'build' || v.order?.t === 'attack' || v.order?.clear;
  const crew = vills.filter(v => !busy(v) && (!v.carry || v.carry.a < 3))
    .sort((a, b) => Math.hypot(a.x - tile.x, a.y - tile.y) - Math.hypot(b.x - tile.x, b.y - tile.y)).slice(0, n);
  for (const v of crew) { v.order = { t: 'gather', x: tile.x, y: tile.y, res: 'madeira', clear: true, cx: tile.x, cy: tile.y }; v.path = null; }
  return crew.length;
}
function prepareLand(s, p, vills, tc) {
  const ai = p.ai;
  if ((ai.landT || 0) > s.time) return;
  ai.landT = s.time + 10;
  if (vills.length < 4 || p.res.comida < 60) return; // no começo (ou com fome), todo aldeão é economia
  const clearing = vills.filter(v => v.order?.clear).length;
  const free = placeableSpots(s, p, tc, 10);
  const aging = tc.queue.some(q => q.id === 'idade');
  const want = free < 4 ? 3 : free < 10 || aging ? 2 : free < 16 ? 1 : 0;
  if (clearing >= want) return;
  // mato mais perto do centro, de preferência colado em chão livre
  const cx = tc.x + tc.size / 2, cy = tc.y + tc.size / 2;
  let best = null, bd = Infinity;
  for (let dy = -12; dy <= 12; dy++) for (let dx = -12; dx <= 12; dx++) {
    const t = tileAt(s, Math.floor(cx + dx), Math.floor(cy + dy));
    if (!t || !t.veg || t.amt <= 0 || wolfNear(s, t.x + 0.5, t.y + 0.5, 6)) continue;
    let open = 0;
    for (const [ox, oy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = tileAt(s, t.x + ox, t.y + oy); if (n && !n.veg && n.bld === -1 && n.t !== 'floresta' && n.t !== 'agua') open++; }
    const d = Math.hypot(dx, dy) - open * 1.5;
    if (d < bd) { bd = d; best = t; }
  }
  if (best) sendClearers(s, p, vills, best, want - clearing);
}
