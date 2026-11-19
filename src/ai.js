// IA das outras civilizações: expansão, produção, guerra, diplomacia e espionagem.
// Ela usa exatamente as mesmas regras do jogador.
import { UNITS, BUILDINGS, RACES, TERRAINS, MATERIALS, IMPROVEMENTS, chaosTotal } from './data.js';
import {
  citiesOf, unitsOf, unitsAt, cityAt, tileAt, dist, tilesInRadius, isMilitary, enemiesOf, factionOf,
  availableUnits, availableBuildings, findPath, stepAlong, attack, attackTargetCiv, canFound, foundCity,
  unitStrength, defenseStrength, cityStrength, declareWar, makeTruce, makePact, aiAcceptsTruce, aiAcceptsPact,
  canProposePact, secretOp, agentTargets, tileYield, killUnit, capitalOf, N8, buyCost, buyItem,
  hasMat, missingMat, matCap, matPrice, tradeMat, improvementOptions, startImprovement, canPillage, pillage,
} from './game.js';

export function runAI(s, civ) {
  if (!civ.alive) return;
  aiDiplomacy(s, civ);
  aiTrade(s, civ);
  for (const city of citiesOf(s, civ.id)) {
    // parada há muito tempo esperando material raro? troca de ideia
    city.blockedTurns = city.blocked ? (city.blockedTurns || 0) + 1 : 0;
    if (city.blockedTurns > 5) { city.queue = null; city.blocked = false; city.blockedTurns = 0; }
    if (!city.queue) city.queue = chooseProduction(s, civ, city);
  }
  // gasta o ouro excedente comprando produção (prioriza guerra e cidades pequenas)
  const reserve = 60 + civ.era * 20;
  const cs = citiesOf(s, civ.id).filter(c => c.queue).sort((a, b) => (enemiesOf(s, civ).length ? b.pop - a.pop : a.pop - b.pop));
  for (const c of cs) {
    if (civ.gold - buyCost(s, civ, c) < reserve) continue;
    if (buyItem(s, civ, c) && !c.queue) c.queue = chooseProduction(s, civ, c);
  }
  const garrisoned = new Set();
  for (const u of unitsOf(s, civ.id)) {
    if (u.dead) continue;
    if (u.type === 'colono') aiSettler(s, civ, u);
    else if (u.type === 'trabalhador') aiWorker(s, civ, u);
    else if (u.type === 'agente') aiAgent(s, civ, u);
    else aiMilitary(s, civ, u, garrisoned);
  }
}

// ------------------------------------------------------------ produção
function chooseProduction(s, civ, city) {
  const cities = citiesOf(s, civ.id);
  const units = unitsOf(s, civ.id);
  const mil = units.filter(isMilitary).length;
  const wars = enemiesOf(s, civ).length;
  const desired = Math.min(cities.length * 4 + 4, Math.ceil(cities.length * 1.5 + Math.min(2, wars) * cities.length + civ.era + (civ.gold > 400 ? 4 : 0)));
  const avail = availableUnits(s, civ);
  const settlers = units.filter(u => u.type === 'colono').length;
  const targetCities = 3 + civ.era * 2;

  const workers = units.filter(u => u.type === 'trabalhador').length;
  const wantWorkers = Math.min(cities.length + (civ.era >= 2 ? 1 : 0), improvableCount(s, civ));

  if (mil < Math.min(2, desired)) return { kind: 'unit', id: bestMilitary(s, civ, avail) };
  if (workers < wantWorkers && mil >= 1 && s.rng.chance(0.6)) return { kind: 'unit', id: 'trabalhador' };
  if (!wars && settlers === 0 && cities.length < targetCities && city.pop >= 2 && s.rng.chance(0.6)) return { kind: 'unit', id: 'colono' };
  if (mil < desired && (wars || s.rng.chance(0.5))) return { kind: 'unit', id: bestMilitary(s, civ, avail) };
  if (avail.includes('agente') && !units.some(u => u.type === 'agente') && s.rng.chance(0.12)) return { kind: 'unit', id: 'agente' };

  const blds = availableBuildings(s, civ, city).filter(b => matReachable(civ, { kind: 'building', id: b }));
  if (blds.length) {
    const lean = RACES[civ.race].tendencia;
    const id = s.rng.weighted(blds, b => {
      const B = BUILDINGS[b];
      let w = hasMat(civ, { kind: 'building', id: b }) ? 1 : 0.3;
      if (B.armazem && Object.keys(MATERIALS).some(k => civ.mat[k] >= matCap(s, civ, k) * 0.85)) w += 4;
      if (B.food && city.pop < 6) w += 3;
      if (B.prod) w += 2;
      if (B.gold && civ.income < 3) w += 3;
      if (B.happy && civ.metrics.felicidade < 50) w += 3;
      if (B.security && wars) w += 3;
      for (const [k, v] of Object.entries(B.axes || {})) w += v * 6 * (lean[k] ?? 0.3) * (1 + civ.axes[k] / 30);
      return w;
    });
    return { kind: 'building', id };
  }
  if (mil < desired) return { kind: 'unit', id: bestMilitary(s, civ, avail) };
  return null; // sem fila: a produção vira ouro
}
function bestMilitary(s, civ, avail) {
  const mil = avail.filter(id => UNITS[id].tipo === 'militar' && matReachable(civ, { kind: 'unit', id }));
  if (mil.includes('elite') && s.rng.chance(0.35)) return 'elite';
  return mil.filter(id => id !== 'elite').sort((a, b) => UNITS[b].str - UNITS[a].str)[0] || 'guerreiro';
}
// tem o material, ou ao menos dá para produzir/comprar (raro só se já tiver)
function matReachable(civ, item) {
  const miss = missingMat(civ, item);
  return Object.keys(miss).every(k => !MATERIALS[k].raro && (k !== 'ferro' || civ.res.has('ferro') || civ.gold > 80));
}

// ------------------------------------------------------------ materiais
function aiTrade(s, civ) {
  // vende o que está quase transbordando
  for (const k in MATERIALS) {
    const cap = matCap(s, civ, k);
    if (civ.mat[k] > cap * 0.9) tradeMat(s, civ, k, -Math.floor(civ.mat[k] - cap * 0.7));
  }
  // compra o que falta para as filas andarem (somando todas as cidades, prioridade às quase prontas)
  const need = {};
  const qs = citiesOf(s, civ.id).filter(c => c.queue).sort((a, b) => b.prodStore - a.prodStore);
  for (const c of qs) {
    const m = c.queue.kind === 'building' ? BUILDINGS[c.queue.id].mat : UNITS[c.queue.id].mat;
    for (const [k, v] of Object.entries(m || {})) need[k] = (need[k] || 0) + v;
  }
  for (const [k, v] of Object.entries(need)) {
    if (MATERIALS[k].raro) continue;
    const falta = Math.min(Math.ceil(v - (civ.mat[k] || 0)), Math.floor(matCap(s, civ, k) - (civ.mat[k] || 0)));
    if (falta <= 0) continue;
    const pode = Math.floor((civ.gold - 40) / matPrice(s, civ, k, true));
    const q = Math.min(falta, pode);
    if (q > 0) tradeMat(s, civ, k, q);
  }
}
function improvableCount(s, civ) {
  let n = 0;
  for (const t of s.tiles) if (t.owner === civ.id && t.city === -1 && !t.imp && Object.values(IMPROVEMENTS).some(I => I.ok(t))) n++;
  return n;
}
// escolhe a melhor melhoria por perto: primeiro recursos estratégicos, depois o material mais em falta
function aiWorker(s, civ, u) {
  if (u.work) return;
  const here = improvementOptions(s, u);
  const score = (t, id) => {
    let sc = { mina: 6, fenda: civ.race === 'demonios' || chaosTotal(civ.axes) > 15 ? 6 : 1, pasto: 4, pedreira: 3, serraria: 3, fazenda: 2.5 }[id] || 1;
    const y = IMPROVEMENTS[id].y(t);
    for (const k of Object.keys(y.mat || {})) sc += 3 * (1 - (civ.mat[k] || 0) / matCap(s, civ, k));
    if (citiesOf(s, civ.id).some(c => dist(c.x, c.y, t.x, t.y) <= Math.min(2, c.radius))) sc += 2; // perto = trabalhado antes
    return sc;
  };
  if (here.length && (!u.target || (u.target[0] === u.x && u.target[1] === u.y))) {
    const t = tileAt(s, u.x, u.y);
    const best = here.sort((a, b) => score(t, b) - score(t, a))[0];
    if (!t.imp || score(t, best) > 6) { startImprovement(s, u, best); u.target = null; return; }
  }
  if (!u.target || !u.path) {
    const taken = new Set(unitsOf(s, civ.id).filter(v => v !== u && v.type === 'trabalhador').map(v => v.target ? `${v.target[0]},${v.target[1]}` : `${v.x},${v.y}`));
    let best = null, bs = -Infinity;
    for (const t of tilesInRadius(s, u.x, u.y, 9)) {
      if (t.owner !== civ.id || t.city !== -1 || t.imp || taken.has(`${t.x},${t.y}`)) continue;
      const opts = Object.keys(IMPROVEMENTS).filter(id => IMPROVEMENTS[id].ok(t));
      if (!opts.length) continue;
      const sc = Math.max(...opts.map(id => score(t, id))) - dist(u.x, u.y, t.x, t.y) * 0.4;
      if (sc > bs) { bs = sc; best = t; }
    }
    if (!best) { u.fortified = true; return; }
    u.target = [best.x, best.y];
    u.path = findPath(s, u, best.x, best.y);
    if (!u.path) { u.target = null; return; }
  }
  stepAlong(s, u);
  if (!u.path && u.target && (u.x !== u.target[0] || u.y !== u.target[1])) u.target = null;
  if (u.mov > 0 && u.target && u.x === u.target[0] && u.y === u.target[1]) {
    const opts = improvementOptions(s, u);
    if (opts.length) { const t = tileAt(s, u.x, u.y); startImprovement(s, u, opts.sort((a, b) => score(t, b) - score(t, a))[0]); u.target = null; }
  }
}

// ------------------------------------------------------------ colonos
function siteScore(s, civ, x, y) {
  let sc = 0;
  for (const t of tilesInRadius(s, x, y, 2)) {
    if (t.owner !== -1 && t.owner !== civ.id) continue;
    const yy = tileYield(t);
    sc += yy.f * 1.5 + yy.p + yy.g * 0.7 + (t.res ? 2 : 0);
  }
  return sc;
}
function aiSettler(s, civ, u) {
  if (!canFound(s, u) && (u.target == null || (u.x === u.target[0] && u.y === u.target[1]) || citiesOf(s, civ.id).length === 0)) {
    const here = siteScore(s, civ, u.x, u.y);
    const best = bestSiteNear(s, civ, u);
    if (!best || here >= best.score * 0.85 || citiesOf(s, civ.id).length === 0) { foundCity(s, civ.id, u.x, u.y); killUnit(s, u); return; }
  }
  if (!u.target || !u.path) {
    const best = bestSiteNear(s, civ, u);
    if (!best) { u.idle = (u.idle || 0) + 1; if (u.idle > 12) killUnit(s, u); return; }
    u.target = [best.x, best.y];
    u.path = findPath(s, u, best.x, best.y);
    if (!u.path) { u.target = null; return; }
  }
  stepAlong(s, u);
  if (u.target && u.x === u.target[0] && u.y === u.target[1] && !canFound(s, u)) { foundCity(s, civ.id, u.x, u.y); killUnit(s, u); }
  else if (!u.path) u.target = null;
}
function bestSiteNear(s, civ, u) {
  const cands = [];
  for (const t of tilesInRadius(s, u.x, u.y, 10)) {
    if (!TERRAINS[t.t].passavel || t.city !== -1) continue;
    if (t.owner !== -1 && t.owner !== civ.id) continue;
    if (s.cities.some(c => dist(c.x, c.y, t.x, t.y) < 4)) continue;
    if (s.units.some(v => !v.dead && v.civ !== civ.id && v.x === t.x && v.y === t.y)) continue;
    cands.push({ x: t.x, y: t.y, score: siteScore(s, civ, t.x, t.y) - dist(u.x, u.y, t.x, t.y) * 1.2 });
  }
  cands.sort((a, b) => b.score - a.score);
  for (const c of cands.slice(0, 5)) if (c.x === u.x && c.y === u.y || findPath(s, u, c.x, c.y)) return c;
  return null;
}

// ------------------------------------------------------------ militares
function aiMilitary(s, civ, u, garrisoned) {
  const myCities = citiesOf(s, civ.id);
  const enemies = enemiesOf(s, civ);
  const onCity = myCities.find(c => c.x === u.x && c.y === u.y);
  if (onCity && !garrisoned.has(onCity.id)) { garrisoned.add(onCity.id); u.fortified = true; tryAttackAdjacent(s, civ, u, 0.9); return; }

  if (u.hp < 40) { // recua para curar
    const home = nearest(myCities, u);
    if (home && dist(home.x, home.y, u.x, u.y) > 0) { moveToward(s, u, home.x, home.y); }
    u.fortified = true;
    return;
  }

  if (enemies.length) {
    if (tryAttackAdjacent(s, civ, u, 0.75)) return;
    if (canPillage(s, u) && s.rng.chance(0.7)) { pillage(s, u); return; }
    const eIds = new Set(enemies.map(e => e.id));
    const targets = [
      ...s.units.filter(v => !v.dead && eIds.has(v.civ)).map(v => ({ x: v.x, y: v.y })),
      ...s.cities.filter(c => eIds.has(c.civ)).map(c => ({ x: c.x, y: c.y, city: true })),
    ];
    const tgt = nearest(targets, u, t => (t.city ? -2 : 0));
    if (tgt && dist(tgt.x, tgt.y, u.x, u.y) <= 25) {
      moveToward(s, u, tgt.x, tgt.y, true);
      tryAttackAdjacent(s, civ, u, 0.75);
      return;
    }
  }
  // sem guerra: guarnição de cidades vazias, senão patrulha
  const empty = myCities.filter(c => !garrisoned.has(c.id) && !unitsAt(s, c.x, c.y).some(v => v.civ === civ.id && isMilitary(v) && v !== u));
  if (empty.length) {
    const c = nearest(empty, u);
    garrisoned.add(c.id);
    moveToward(s, u, c.x, c.y);
    return;
  }
  if (s.rng.chance(0.35)) {
    const base = myCities.length ? s.rng.pick(myCities) : { x: u.x, y: u.y };
    const tx = base.x + s.rng.int(-4, 4), ty = base.y + s.rng.int(-4, 4);
    const t = tileAt(s, tx, ty);
    if (t && TERRAINS[t.t].passavel) moveToward(s, u, tx, ty);
  } else u.fortified = true;
}
function tryAttackAdjacent(s, civ, u, minRatio) {
  if (u.dead || u.mov <= 0) return false;
  let best = null;
  for (const [dx, dy] of N8) {
    const tx = u.x + dx, ty = u.y + dy;
    const t = tileAt(s, tx, ty);
    if (!t) continue;
    const tc = attackTargetCiv(s, u, tx, ty);
    if (tc < 0 || civ.diplo[tc] !== 'guerra') continue;
    const defs = unitsAt(s, tx, ty).filter(v => v.civ !== u.civ && isMilitary(v));
    const city = cityAt(s, tx, ty);
    const def = defs.length ? Math.max(...defs.map(d => defenseStrength(s, d))) : city ? cityStrength(s, city) : 0.5;
    const ratio = unitStrength(s, u) / def;
    const bonus = city && !defs.length ? (city.hp < 50 ? 0.4 : 0.15) : 0;
    if (ratio + bonus >= minRatio && (!best || ratio + bonus > best.r)) best = { tx, ty, r: ratio + bonus };
  }
  if (!best) return false;
  attack(s, u, best.tx, best.ty);
  return true;
}
function moveToward(s, u, tx, ty, allowTarget = false) {
  const p = findPath(s, u, tx, ty, allowTarget);
  if (!p || !p.length) return;
  if (allowTarget) {
    const last = p[p.length - 1];
    if (unitsAt(s, last[0], last[1]).some(v => v.civ !== u.civ) || (cityAt(s, last[0], last[1])?.civ ?? u.civ) !== u.civ) p.pop();
  }
  u.path = p;
  stepAlong(s, u);
  u.path = null;
}
function nearest(list, u, bias = () => 0) {
  let best = null, bd = Infinity;
  for (const it of list) { const d = dist(it.x, it.y, u.x, u.y) + bias(it); if (d < bd) { bd = d; best = it; } }
  return best;
}

// ------------------------------------------------------------ agentes
function aiAgent(s, civ, u) {
  const here = agentTargets(s, u).filter(c => { const o = s.civs[c.civ]; return civ.diplo[c.civ] === 'guerra' || civ.rel[c.civ] < -20 || o.faction === 'corte_visconde'; });
  if (here.length) {
    const c = here[0];
    const target = s.civs[c.civ];
    const atWar = civ.diplo[c.civ] === 'guerra';
    const op = target.faction === 'corte_visconde' && target.commander.alive ? 'assassinar'
      : atWar ? s.rng.weighted(['assassinar', 'sabotar'], o => (o === 'assassinar' && target.commander.alive ? 1 : 1.5)) : s.rng.pick(['sabotar', 'revolta']);
    secretOp(s, civ, target, op, c, u);
    return;
  }
  const hostile = s.cities.filter(c => c.civ !== civ.id && civ.met.has(c.civ) && (civ.diplo[c.civ] === 'guerra' || civ.rel[c.civ] < -20));
  const tgt = nearest(hostile, u);
  if (!tgt) { u.fortified = true; return; }
  // vai para um tile vizinho à cidade alvo
  const spots = tilesInRadius(s, tgt.x, tgt.y, 2).filter(t => TERRAINS[t.t].passavel && t.city === -1 && !unitsAt(s, t.x, t.y).some(v => v.civ !== u.civ));
  const spot = nearest(spots, u);
  if (spot) moveToward(s, u, spot.x, spot.y);
}

// ------------------------------------------------------------ diplomacia
function aiDiplomacy(s, civ) {
  const F = factionOf(civ);
  const aggr = Math.min(2.5, 0.6 + civ.axes.guerra / 40 + civ.axes.carnificina / 30 + (F?.bonus.infighting ? 0.8 : 0) + (civ.race === 'demonios' ? 0.3 : 0));
  const chaotic = !!F?.tags.includes('caos');
  for (const o of s.civs) {
    if (!o.alive || o.id === civ.id || !civ.met.has(o.id)) continue;
    const st = civ.diplo[o.id];
    const ratio = civ.metrics.poder / Math.max(1, o.metrics.poder);
    const rel = civ.rel[o.id];
    const last = civ.lastProposal[o.id] ?? -99;

    if (st === 'guerra') {
      const tired = (civ.warTurns[o.id] || 0) >= 8 && (ratio < 0.9 || rel > -25 || civ.metrics.felicidade < 35);
      if (tired && s.turn - last >= 8) {
        civ.lastProposal[o.id] = s.turn;
        if (o.isPlayer) s.queue.push({ type: 'proposta', kind: 'tregua', from: civ.id });
        else if (aiAcceptsTruce(s, o, civ)) makeTruce(s, civ, o);
      }
    } else if (st === 'paz') {
      const calm = s.turn - (civ.since[o.id] || 0);
      if (s.turn > 20 && calm >= 10 && rel < -25 && ratio >= 1.25 && s.rng.chance(0.05 * aggr)) { declareWar(s, civ, o); continue; }
      if (rel >= 55 && !canProposePact(s, civ, o) && s.turn - last >= 12 && s.rng.chance(0.25)) {
        civ.lastProposal[o.id] = s.turn;
        if (o.isPlayer) s.queue.push({ type: 'proposta', kind: 'pacto', from: civ.id });
        else if (aiAcceptsPact(s, o, civ)) makePact(s, civ, o);
      }
    } else if (st === 'tregua' || st === 'pacto') {
      // trair uma trégua/pacto é raro — só o Caos costuma fazer isso
      if (chaotic && rel < -60 && ratio > 1.6 && s.turn - civ.since[o.id] >= 5 && s.rng.chance(0.01 * aggr)) declareWar(s, civ, o);
    }
    // guerra fria abstrata (além dos agentes no mapa)
    if (civ.era >= 1 && rel < -35 && civ.gold >= 40 && s.rng.chance(0.03 + (F?.bonus.spy || 0) * 0.1)) {
      const cap = capitalOf(s, o);
      if (cap) {
        civ.gold -= 30;
        const op = s.rng.pick(o.commander.alive ? ['assassinar', 'sabotar', 'revolta'] : ['sabotar', 'revolta']);
        secretOp(s, civ, o, op, cap, null);
      }
    }
  }
}
