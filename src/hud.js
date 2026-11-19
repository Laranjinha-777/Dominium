// =====================================================================
//  HUD estilo Civilization: barra superior, painel da unidade (inferior
//  esquerdo), tela da cidade (direita), notificações e o botão de
//  "próxima ação" (inferior direito) que sempre diz o que fazer.
// =====================================================================
import { RACES, ERAS, UNITS, BUILDINGS, RESOURCES, TERRAINS, MATERIALS, IMPROVEMENTS } from './data.js';
import {
  citiesOf, unitsOf, unitsAt, tileAt, cityById, factionOf, unitName, unitTypeName, unitStrength, cityYields, growthNeed,
  itemCost, availableUnits, availableBuildings, canFound, tileYield, isMilitary, relationLabel, STATUS_LABEL,
  agentTargets, SECRET_OPS, opChance, buyCost, cityStrength, defenseStrength, bestTier, matCap, itemMat, missingMat,
  improvementOptions, canPillage, yearOf, leaderTitle,
} from './game.js';
import { materialIconURL, yieldIconURL, unitIconURL, buildingIconURL } from './sprites.js';

const $ = id => document.getElementById(id);
export const esc = v => String(v).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const yi = (id, title = '') => `<img class="yi" src="${yieldIconURL(id)}" alt="" title="${esc(title)}">`;
export const mi = k => `<img class="yi" src="${materialIconURL(k)}" alt="" title="${MATERIALS[k].nome}">`;
const bar = (v, col, cls = '') => `<span class="bar ${cls}"><span style="width:${Math.max(0, Math.min(100, v))}%;background:${col}"></span></span>`;
const matList = (civ, m) => Object.entries(m || {}).map(([k, v]) => `<span class="mc ${(civ.mat[k] || 0) < v ? 'miss' : ''}">${mi(k)}${v}</span>`).join(' ');
const sign = v => (v >= 0 ? '+' : '') + (Math.round(v * 10) / 10);

// ------------------------------------------------------------ o que o jogador precisa fazer agora
export function pendingAction(s) {
  const p = s.civs[s.playerId];
  const idle = citiesOf(s, p.id).find(c => !c.queue);
  if (idle) return { kind: 'city', city: idle, title: 'Escolha a produção', sub: idle.nome };
  const units = waitingUnits(s);
  if (units.length) return { kind: 'unit', unit: units[0], title: 'Unidade precisa de ordens', sub: `${units.length} aguardando` };
  return { kind: 'end', title: 'Próximo turno', sub: yearOf(s.turn + 1) };
}
export function waitingUnits(s) {
  return unitsOf(s, s.playerId).filter(u => u.mov > 0 && !u.fortified && !u.path && !u.work && !u.sleep);
}

// ------------------------------------------------------------ barra superior
export function renderTop(app) {
  const s = app.s, p = s.civs[s.playerId], m = p.metrics, F = factionOf(p);
  const next = ERAS[p.era + 1];
  const eraTip = next ? `Próxima era: ${next.nome} — progresso ${Math.floor(p.progress)}/${next.prog} e população ${m.populacao}/${next.pop}` : 'Era final';
  const eraPct = next ? Math.min(p.progress / next.prog, m.populacao / Math.max(1, next.pop)) * 100 : 100;
  const rel = m.poderRel;
  const mats = Object.keys(MATERIALS).filter(k => !MATERIALS[k].raro || p.mat[k] > 0 || p.matIncome[k] > 0);
  const stat = (id, v, title, warn) => `<span class="ts ${warn ? 'warn' : ''}" title="${esc(title)}">${yi(id)}${Math.round(v)}</span>`;
  $('top-info').innerHTML = `
    <div class="t-civ" title="${esc(RACES[p.race].desc)}"><span class="emblem" style="background:${p.color}"></span>
      <div><b>${esc(p.nome)}</b><small>${RACES[p.race].nome} · ${F ? `<span class="fac">${esc(F.nome)}</span>` : 'sem ideologia definida'}</small></div></div>
    <div class="t-group">
      <span class="ts gold" title="Ouro · renda por turno">${yi('gold')}<b>${Math.floor(p.gold)}</b><small class="${p.income < 0 ? 'neg' : ''}">${sign(p.income)}</small></span>
      <span class="ts" title="População total">${yi('pop')}<b>${m.populacao}</b></span>
    </div>
    <div class="t-group t-mats" id="top-mats" title="Materiais — clique para comprar/vender">${mats.map(k => {
      const inc = p.matIncome[k] || 0, full = p.mat[k] >= matCap(s, p, k);
      return `<span class="ts ${full ? 'warn' : ''}">${mi(k)}<b>${Math.floor(p.mat[k])}</b>${inc ? `<small>+${inc}</small>` : ''}</span>`;
    }).join('')}</div>
    <div class="t-group" title="${esc(eraTip)}"><span class="ts">${yi('edu')}<b>${ERAS[p.era].nome}</b></span>${bar(eraPct, '#b07ae0', 'era')}</div>
    <div class="t-group">
      ${stat('happy', m.felicidade, 'Felicidade — abaixo de 30 reduz a produção; abaixo de 25 trava o crescimento', m.felicidade < 30)}
      ${stat('sec', m.seguranca, 'Segurança — guarnições, muralhas, ameaças próximas', m.seguranca < 30)}
      ${stat('edu', m.educacao, 'Educação — acelera a chegada da próxima era')}
      <span class="ts ${rel < 0.85 ? 'warn' : ''}" title="Poder bélico comparado ao maior rival conhecido">${yi('str')}${Math.round(m.poder)}<small>${rel.toFixed(1)}x</small></span>
    </div>
    <div class="t-turn"><b>Turno ${s.turn}</b><small>${yearOf(s.turn)}</small></div>`;
  $('top-mats').onclick = () => app.openResources();
}

// ------------------------------------------------------------ painel da unidade (inferior esquerdo)
export function renderUnitPanel(app) {
  const s = app.s, el = $('unitbar');
  const u = app.sel?.kind === 'unit' ? s.units.find(v => v.id === app.sel.id && !v.dead) : null;
  if (!u) { el.classList.add('hidden'); el.innerHTML = ''; return; }
  el.classList.remove('hidden');
  const civ = s.civs[u.civ], mine = u.civ === s.playerId, U = UNITS[u.type];
  const t = tileAt(s, u.x, u.y);
  const stack = unitsAt(s, u.x, u.y).filter(v => v.civ === u.civ);
  const btn = (act, label, key, extra = '', disabled = false, title = '') =>
    `<button class="act" data-act="${act}" ${extra} ${disabled ? 'disabled' : ''} title="${esc(title)}">${label}${key ? `<kbd>${key}</kbd>` : ''}</button>`;
  let acts = '', sub = '';
  if (mine) {
    if (u.type === 'colono') {
      const err = canFound(s, u);
      acts += btn('found', '🏰 Fundar cidade', 'B', 'class="act big"', !!err, err || 'Funda uma cidade aqui');
      sub = err ? `<span class="warn">${esc(err)}.</span> Mova para outro lugar (clique direito).` : 'Funde aqui ou mova (clique direito). Prefira lugares com recursos, florestas e colinas por perto.';
    }
    if (u.type === 'trabalhador') {
      if (u.work) {
        const I = IMPROVEMENTS[u.work.imp];
        sub = `Construindo <b>${esc(I.nome)}</b> — faltam ${u.work.left} turno(s). ${bar((u.work.total - u.work.left) / u.work.total * 100, '#e6b422')}`;
        acts += btn('cancelwork', '✖ Cancelar obra');
      } else {
        const opts = improvementOptions(s, u);
        for (const id of opts) acts += btn('improve', `⚒ ${IMPROVEMENTS[id].nome} · ${IMPROVEMENTS[id].turnos}t`, '', `data-imp="${id}"`, u.mov <= 0, IMPROVEMENTS[id].desc);
        sub = opts.length ? (u.mov <= 0 ? 'Sem movimento: a obra começa no próximo turno.' : 'Escolha uma melhoria para este tile.')
          : t.owner !== u.civ ? 'Leve os trabalhadores para dentro do seu território.'
            : 'Nada a construir aqui. Florestas → serraria, colinas → pedreira, planícies → fazenda, recursos → mina/pasto.';
      }
    }
    if (u.type === 'agente') {
      const targets = agentTargets(s, u);
      for (const c of targets) {
        const tc = s.civs[c.civ];
        for (const [op, O] of Object.entries(SECRET_OPS)) {
          if (op === 'assassinar' && !tc.commander.alive) continue;
          acts += btn('op', `🗡 ${O.nome} (${c.nome}) · ${Math.round(opChance(s, civ, tc, op) * 100)}%`, '', `data-op="${op}" data-city="${c.id}"`, u.mov <= 0, O.desc);
        }
      }
      if (!targets.length) sub = 'Leve o agente a até 2 tiles de uma cidade estrangeira para assassinar, sabotar ou incitar revolta.';
    }
    if (canPillage(s, u)) acts += btn('pillage', '🔥 Saquear', '', '', false, 'Destrói a melhoria inimiga e leva ouro e materiais');
    if (isMilitary(u)) acts += btn('fortify', u.fortified ? '🛡 Fortificada' : '🛡 Fortificar', 'F', u.fortified ? 'class="act on"' : '', false, '+25% de defesa; a unidade deixa de pedir ordens');
    if (u.path) acts += btn('cancelpath', '✖ Cancelar rota');
    acts += btn('skip', '⏭ Pular', 'Espaço', '', false, 'Não faz nada neste turno');
    acts += btn('disband', '🗑', 'Del', 'class="act danger"', false, 'Dispensar unidade');
    if (!sub) sub = u.mov > 0 ? 'Clique direito no mapa para <b>mover</b> ou <b>atacar</b>.' : 'Sem movimento neste turno.';
  } else {
    const p = s.civs[s.playerId];
    sub = `${esc(civ.nome)} · ${STATUS_LABEL[p.diplo[civ.id]] || '—'} · ${relationLabel(p.rel[civ.id] ?? 0)}`;
  }
  el.innerHTML = `
    <div class="up-head">
      <div class="portrait" style="border-color:${civ.color}"><img src="${unitIconURL(u.type, civ.color, civ.race)}" alt=""></div>
      <div class="up-info">
        <b>${esc(unitName(s, u))}</b>${u.vet ? ' <small class="vet">veterana</small>' : ''}
        <small>${esc(civ.nome)} · ${TERRAINS[t.t].nome}</small>
        <div class="up-stats">
          <span title="Força${isMilitary(u) ? ` (defendendo aqui: ${defenseStrength(s, u).toFixed(1)})` : ''}">${yi('str')}${unitStrength(s, u).toFixed(1)}</span>
          <span title="Vida">${yi('hp')}${bar(u.hp, u.hp > 50 ? '#5d5' : u.hp > 25 ? '#dd5' : '#e44')}</span>
          <span title="Movimento restante">${yi('mov')}${u.mov}/${U.mov}</span>
        </div>
      </div>
    </div>
    ${stack.length > 1 ? `<div class="up-stack">${stack.map(v => `<button class="chip ${v === u ? 'on' : ''}" data-act="selunit" data-id="${v.id}" title="${esc(unitName(s, v))}"><img src="${unitIconURL(v.type, civ.color, civ.race)}" alt=""></button>`).join('')}</div>` : ''}
    <div class="up-sub">${sub}</div>
    ${acts ? `<div class="up-acts">${acts}</div>` : ''}`;
  el.querySelectorAll('[data-act]').forEach(b => b.addEventListener('click', () => app.action(b.dataset.act, b.dataset)));
}

// ------------------------------------------------------------ tela da cidade / tile (direita)
export function renderSide(app) {
  const s = app.s, sel = app.sel, el = $('side');
  let html = '';
  if (sel?.kind === 'city') {
    const c = cityById(s, sel.id);
    if (c) html = c.civ === s.playerId ? cityScreen(app, c) : foreignCity(app, c);
  } else if (sel?.kind === 'tile') html = tileInfo(app, sel.x, sel.y);
  el.classList.toggle('hidden', !html);
  el.innerHTML = html;
  el.querySelectorAll('[data-act]').forEach(b => b.addEventListener('click', () => app.action(b.dataset.act, b.dataset)));
  el.querySelectorAll('[data-tab]').forEach(b => b.addEventListener('click', () => { app.cityTab = b.dataset.tab; renderSide(app); }));
}

function itemIcon(civ, item) {
  if (item.kind === 'unit') return unitIconURL(item.id, civ.color, civ.race);
  return buildingIconURL(item.id, BUILDINGS[item.id]);
}
function itemName(civ, item) { return item.kind === 'unit' ? unitTypeName(civ, item.id) : BUILDINGS[item.id].nome; }
function itemDesc(civ, item) {
  if (item.kind === 'building') return BUILDINGS[item.id].desc;
  const U = UNITS[item.id];
  if (item.id === 'elite') return `Elite da sua facção · força ${(UNITS[bestTier(civ)].str * (factionOf(civ)?.elite.mult || 1.4)).toFixed(0)}`;
  if (U.tipo === 'militar') return `Militar · força ${U.str} · movimento ${U.mov}`;
  if (U.tipo === 'colono') return 'Funda uma nova cidade · custa 1 de população';
  if (U.tipo === 'trabalhador') return 'Constrói fazendas, serrarias, pedreiras, minas...';
  return 'Espionagem: assassinato, sabotagem, revolta';
}

function cityScreen(app, c) {
  const s = app.s, civ = s.civs[c.civ];
  const y = cityYields(s, c);
  const surplus = y.food - y.upkeep;
  const need = growthNeed(c);
  const growT = surplus > 0 ? Math.ceil((need - c.food) / surplus) : null;
  const tab = app.cityTab || 'unit';
  const turnsFor = item => (y.prod > 0 ? Math.max(1, Math.ceil(Math.max(0, itemCost(s, civ, item) - c.prodStore) / y.prod)) : '∞');

  let cur;
  if (c.queue) {
    const cost = itemCost(s, civ, c.queue);
    const miss = missingMat(civ, c.queue);
    const missTxt = Object.entries(miss).map(([k, v]) => `${mi(k)}${v}`).join(' ');
    const bc = buyCost(s, civ, c);
    cur = `<div class="cs-cur">
      <img class="ico" src="${itemIcon(civ, c.queue)}" alt="">
      <div class="grow1"><b>${esc(itemName(civ, c.queue))}</b>
        <div>${bar(c.prodStore / cost * 100, '#e6b422', 'wide')}</div>
        <small>${yi('prod')}${Math.floor(c.prodStore)}/${cost} · <b>${turnsFor(c.queue)} turno(s)</b> ${matList(civ, itemMat(c.queue))}</small>
        ${missTxt ? `<small class="warn">Faltam ${missTxt}${c.blocked ? ' — PARADA' : ''}. <a data-act="resources">Comprar</a></small>` : ''}
      </div>
      <button data-act="buy" ${civ.gold < bc || missTxt ? 'disabled' : ''} title="Termina agora pagando ouro">${yi('gold')}${bc}</button>
    </div>`;
  } else {
    cur = '<div class="cs-cur empty"><b>Nada em produção</b><small>Escolha abaixo o que construir. Sem produção, ela vira só 50% em ouro.</small></div>';
  }
  const card = item => {
    const on = c.queue && c.queue.kind === item.kind && c.queue.id === item.id;
    const m = item.kind === 'building' ? BUILDINGS[item.id].mat : UNITS[item.id].mat;
    const blocked = Object.keys(missingMat(civ, item)).length > 0;
    return `<button class="card ${on ? 'on' : ''} ${blocked ? 'short' : ''}" data-act="build" data-kind="${item.kind}" data-id="${item.id}" title="${esc(itemDesc(civ, item))}">
      <img class="ico" src="${itemIcon(civ, item)}" alt="">
      <span class="grow1"><b>${esc(itemName(civ, item))}</b><small>${esc(itemDesc(civ, item))}</small></span>
      <span class="cost"><b>${turnsFor(item)}t</b><small>${yi('prod')}${itemCost(s, civ, item)}</small><small>${matList(civ, m)}</small></span>
    </button>`;
  };
  let list = '';
  if (tab === 'unit') list = availableUnits(s, civ).map(id => card({ kind: 'unit', id })).join('');
  else if (tab === 'build') list = availableBuildings(s, civ, c).map(id => card({ kind: 'building', id })).join('') || '<p class="muted">Tudo construído nesta era. Avance de era para liberar mais.</p>';
  else list = c.buildings.map(b => `<div class="card done"><img class="ico" src="${buildingIconURL(b, BUILDINGS[b])}" alt=""><span class="grow1"><b>${esc(BUILDINGS[b].nome)}</b><small>${esc(BUILDINGS[b].desc)}</small></span></div>`).join('') || '<p class="muted">Nenhum prédio ainda.</p>';

  return `<div class="cs-head">
      <div class="popbadge" style="background:${civ.color}" title="População">${c.pop}</div>
      <div class="grow1"><h3>${c.capital ? '★ ' : ''}${esc(c.nome)}</h3>
        <small>${growT ? `Cresce em ${growT} turno(s)` : surplus < 0 ? '<span class="warn">Passando fome!</span>' : 'Estagnada'} ${bar(c.food / need * 100, '#7ad07a')}</small></div>
      <button class="x" data-act="close">×</button>
    </div>
    <div class="cs-yields">
      <span title="Comida (sobra por turno)">${yi('food')}${sign(surplus)}</span>
      <span title="Produção por turno">${yi('prod')}${y.prod.toFixed(1)}</span>
      <span title="Ouro por turno">${yi('gold')}${y.gold.toFixed(1)}</span>
      ${Object.entries(y.mat).filter(([, v]) => v).map(([k, v]) => `<span title="${MATERIALS[k].nome} por turno">${mi(k)}+${v}</span>`).join('')}
      <span title="Defesa · muralhas">${yi('sec')}${cityStrength(s, c).toFixed(0)}${c.hp < 100 ? ` <small>(${Math.round(c.hp)}%)</small>` : ''}</span>
    </div>
    ${c.servos || c.rebanho || c.racaOriginal !== civ.race ? `<p class="small muted">${c.servos ? 'População escravizada (+2 produção). ' : ''}${c.rebanho ? 'Rebanho de sangue: sacia a Fome. ' : ''}${c.racaOriginal !== civ.race ? `Povo original: ${RACES[c.racaOriginal].nome}.` : ''}</p>` : ''}
    <h4>Produzindo</h4>${cur}
    <div class="tabs">
      <button data-tab="unit" class="${tab === 'unit' ? 'on' : ''}">Treinar</button>
      <button data-tab="build" class="${tab === 'build' ? 'on' : ''}">Construir</button>
      <button data-tab="done" class="${tab === 'done' ? 'on' : ''}">Prédios (${c.buildings.length})</button>
    </div>
    <div class="cards">${list}</div>`;
}

function foreignCity(app, c) {
  const s = app.s, civ = s.civs[c.civ], p = s.civs[s.playerId];
  return `<div class="cs-head"><div class="popbadge" style="background:${civ.color}">${c.pop}</div>
      <div class="grow1"><h3>${esc(c.nome)}</h3><small>${esc(civ.nome)} · ${RACES[civ.race].nome}</small></div>
      <button class="x" data-act="close">×</button></div>
    <div class="cs-yields"><span title="Defesa">${yi('sec')}${cityStrength(s, c).toFixed(0)} <small>muralhas ${Math.round(c.hp)}%</small></span></div>
    <p>${STATUS_LABEL[p.diplo[civ.id]] || '—'} · ${relationLabel(p.rel[civ.id] ?? 0)}${factionOf(civ) ? ` · ${esc(factionOf(civ).nome)}` : ''}</p>
    <div class="up-acts"><button class="act" data-act="diplo">Diplomacia</button></div>`;
}

function tileInfo(app, x, y) {
  const s = app.s, t = tileAt(s, x, y);
  if (!s.vis[y * s.w + x]) return '<div class="cs-head"><div class="grow1"><h3>Desconhecido</h3><small>Explore para revelar.</small></div><button class="x" data-act="close">×</button></div>';
  const yy = tileYield(t);
  const R = t.res ? RESOURCES[t.res] : null;
  const imps = Object.keys(IMPROVEMENTS).filter(id => IMPROVEMENTS[id].ok(t) && id !== t.imp);
  return `<div class="cs-head"><div class="grow1"><h3>${TERRAINS[t.t].nome}</h3>
      <small>${t.owner >= 0 ? `Território de ${esc(s.civs[t.owner].nome)}` : 'Terra livre'}</small></div><button class="x" data-act="close">×</button></div>
    <div class="cs-yields"><span>${yi('food')}${yy.f}</span><span>${yi('prod')}${yy.p}</span><span>${yi('gold')}${yy.g}</span>
      ${Object.entries(yy.mat).map(([k, v]) => `<span>${mi(k)}+${v}</span>`).join('')}
      ${TERRAINS[t.t].defesa ? `<span title="Defesa">${yi('sec')}${TERRAINS[t.t].defesa > 0 ? '+' : ''}${Math.round(TERRAINS[t.t].defesa * 100)}%</span>` : ''}</div>
    ${R ? `<p><b style="color:${R.cor}">${R.nome}</b> <small class="muted">${R.tier === 'endgame' ? 'raro' : R.tier === 'avancado' ? 'estratégico' : 'básico'}</small>${R.efeito ? `<br><small>${esc(R.efeito)}</small>` : ''}</p>` : ''}
    ${t.imp ? `<p><b>${esc(IMPROVEMENTS[t.imp].nome)}</b><br><small class="muted">${esc(IMPROVEMENTS[t.imp].desc)}</small></p>` : ''}
    ${imps.length ? `<p class="small muted">Trabalhadores podem construir: ${imps.map(id => esc(IMPROVEMENTS[id].nome)).join(', ')}</p>` : ''}`;
}

// ------------------------------------------------------------ notificações (direita, acima do botão)
export function renderNotifs(app) {
  const s = app.s;
  const items = s.feed.filter(f => f.turn >= s.turn - 1).slice(-6);
  const el = $('notifs');
  el.innerHTML = items.map((f, i) => `<div class="nt ${f.tipo} ${f.at ? 'go' : ''}" data-i="${i}">${esc(f.msg)}</div>`).join('');
  el.querySelectorAll('.nt.go').forEach(d => d.addEventListener('click', () => { const f = items[Number(d.dataset.i)]; app.goTo(f.at[0], f.at[1]); }));
}

// ------------------------------------------------------------ botão de próxima ação
export function renderActionButton(app) {
  const s = app.s;
  const a = pendingAction(s);
  const btn = $('btn-action');
  btn.className = `action ${a.kind}`;
  btn.innerHTML = `<b>${a.title}</b><small>${esc(a.sub)}</small>`;
  $('btn-force').classList.toggle('hidden', a.kind === 'end');
}
