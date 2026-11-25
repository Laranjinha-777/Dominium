// =====================================================================
//  IA DO RTS — pensa uma vez por segundo, usa os mesmos comandos do jogador.
//  Economia (aldeões, casas, depósitos, fazendas), avanço de idade,
//  prédios escolhidos pela ideologia do povo, exército e ondas de ataque.
// =====================================================================
import { RACES } from '../core/data.js';
import { UNITS, BUILDINGS, TECHS, AGES } from './defs.js';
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
  if (!count(blds, 'moinho') && (s.time > 240 || !nearestNode(s, tc.x + 1, tc.y + 1, 'comida', 12))) tryBuild(s, p, 'moinho', vills, tc, 3, 9);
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
  // pesquisas econômicas e militares quando sobra
  for (const b of blds) {
    if (b.built < 1 || b.queue.length) continue;
    for (const id of BUILDINGS[b.type].pesquisa || []) {
      if (id === 'idade' || !techAvailable(s, p, b, id)) continue;
      const c = techCost(p, id);
      if (Object.entries(c).every(([k, v]) => p.res[k] >= v * 1.6)) { cmdResearch(s, b, id); break; }
    }
  }
  // aldeões parados: vão para o recurso mais em falta
  const idle = vills.filter(v => !v.order);
  // proporção desejada, corrigida pelo estoque (muito de um recurso = menos gente nele)
  const sh = share(p.age);
  for (const r in sh) sh[r] *= p.res[r] > 900 ? 0.3 : p.res[r] > 500 ? 0.6 : p.res[r] < 100 ? 1.4 : 1;
  const tot = Object.values(sh).reduce((a, b) => a + b, 0);
  for (const r in sh) sh[r] /= tot;
  const cnt = { comida: food, madeira: 0, ouro: 0, pedra: 0, ferro: 0 };
  for (const v of vills) if (v.order?.t === 'gather' && cnt[v.order.res] != null && v.order.res !== 'comida') cnt[v.order.res]++;
  // a cada 8 s, tira um aldeão do recurso que mais sobra e põe no que mais falta
  if (s.tickN % 160 < 20) {
    let over = null, od = 1;
    for (const [r, f] of Object.entries(sh)) { const d = cnt[r] - f * vills.length; if (r !== 'comida' && d > od) { od = d; over = r; } }
    const mover = over && vills.find(v => v.order?.t === 'gather' && v.order.res === over && !v.carry);
    if (mover) { mover.order = null; cnt[over]--; idle.push(mover); }
  }
  if (!idle.length) return;
  for (const v of idle) {
    let best = 'madeira', bd = -Infinity;
    for (const [r, f] of Object.entries(sh)) { const d = f * vills.length - cnt[r]; if (d > bd) { bd = d; best = r; } }
    cnt[best]++;
    if (best === 'comida') {
      const nt = nearestNode(s, tc.x + 1.5, tc.y + 1.5, 'comida', 12);
      if (nt) { v.order = { t: 'gather', x: nt.x, y: nt.y, res: 'comida' }; continue; }
      const f = farms.find(f2 => f2.built >= 1 && !s.units.some(u => u.order?.t === 'farm' && u.order.id === f2.id));
      if (f) { v.order = { t: 'farm', id: f.id }; continue; }
      if (hasBuilt(s, p.id, 'moinho') && p.res.madeira >= 60 && tryBuild(s, p, 'fazenda', [v], tc, 3, 9)) continue;
      best = 'madeira';
    }
    const anchor = nearestDrop(s, p.id, best) || tc;
    const nt = nearestNode(s, anchor.x + anchor.size / 2, anchor.y + anchor.size / 2, best, 14) || nearestNode(s, tc.x + 1, tc.y + 1, best, 24);
    if (nt) v.order = { t: 'gather', x: nt.x, y: nt.y, res: best };
    else {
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
        if (!B.farm && !ringFree(s, x, y, B.size)) continue;
        spots.push([x, y]);
      }
    }
    if (spots.length) break;
  }
  if (!spots.length) return false;
  const [x, y] = s.rng.pick(spots);
  const src = (pool || vills).filter(v => !v.carry || v.carry.a < 3);
  const builders = (src.length ? src : vills).slice().sort((a, b) => (a.x - x) ** 2 + (a.y - y) ** 2 - ((b.x - x) ** 2 + (b.y - y) ** 2)).slice(0, type === 'casa' || B.farm ? 1 : 2);
  if (!builders.length) return false;
  const res = cmdBuild(s, p.id, builders, type, x, y);
  return typeof res !== 'string';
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
function military(s, p, army, blds, tc) {
  const reserve = AGES[p.age + 1] ? AGES[p.age + 1].custo : {};
  const rich = k => p.res[k] - (reserve[k] || 0) * 0.6;
  for (const b of blds) {
    const list = PREF[b.type];
    if (!list || b.built < 1 || b.queue.length >= 2) continue;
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
      ai.waveSize = Math.min(35, ai.waveSize + 3);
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
    if (!isEnemy(s, p.id, u.owner) || UNITS[u.type].classe === 'civil') continue;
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
