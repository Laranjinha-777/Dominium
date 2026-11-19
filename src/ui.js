// Interface HTML sobre o canvas: barra superior, painel lateral, janelas.
import { RACES, ERAS, UNITS, BUILDINGS, FACTIONS, AXES, RESOURCES, TERRAINS, EVENT_BY_ID } from './data.js';
import {
  citiesOf, unitsOf, unitsAt, cityAt, tileAt, cityById, factionOf, unitName, unitTypeName, unitStrength,
  cityYields, growthNeed, itemCost, availableUnits, availableBuildings, canFound, tileYield, isMilitary,
  relationLabel, STATUS_LABEL, factionScores, eventOptions, fillText, leaderTitle, eraName, canProposePact,
  agentTargets, SECRET_OPS, opChance, buyCost, cityStrength, defenseStrength, bestTier, enemiesOf, duelOdds,
} from './game.js';
import { playDuel } from './scenes.js';
import { MATERIALS, IMPROVEMENTS } from './data.js';
import { matCap, itemMat, missingMat, improvementOptions, canPillage, matPrice } from './game.js';
import { materialIconURL } from './sprites.js';

export const matIcon = k => `<img class="mi" src="${materialIconURL(k)}" alt="${MATERIALS[k].nome}" title="${MATERIALS[k].nome}">`;
// "8🪵 12🪨" com vermelho no que falta
export function matCostHtml(civ, m) {
  return Object.entries(m || {}).map(([k, v]) => `<span class="mc ${(civ.mat[k] || 0) < v ? 'miss' : ''}">${matIcon(k)}${v}</span>`).join(' ');
}

export const esc = v => String(v).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const $ = id => document.getElementById(id);
const pct = v => Math.round(v);
const bar = (v, col) => `<span class="bar"><span style="width:${Math.max(0, Math.min(100, v))}%;background:${col}"></span></span>`;

export function describeBonus(b) {
  const out = [];
  const m = (k, label) => { if (b[k] && b[k] !== 1) out.push(`${label} ${b[k] > 1 ? '+' : ''}${Math.round((b[k] - 1) * 100)}%`); };
  m('military', 'Força militar'); m('prod', 'Produção'); m('gold', 'Ouro'); m('edu', 'Educação'); m('growth', 'Crescimento');
  if (b.happy) out.push(`Felicidade ${b.happy > 0 ? '+' : ''}${b.happy}`);
  if (b.security) out.push(`Segurança ${b.security > 0 ? '+' : ''}${b.security}`);
  if (b.spy) out.push(`Operações secretas +${Math.round(b.spy * 100)}%`);
  if (b.praga) out.push('A praga se espalha para cidades inimigas próximas');
  if (b.infighting) out.push('Brigas internas matam unidades às vezes');
  return out;
}

// ------------------------------------------------------------ barra superior
export function renderTop(app) {
  const s = app.s, p = s.civs[s.playerId];
  const F = factionOf(p), m = p.metrics;
  const rel = m.poderRel;
  const relTxt = rel >= 1.2 ? 'superior' : rel >= 0.85 ? 'equilibrado' : 'inferior';
  const met = (label, v, col, title) => `<div class="met" title="${esc(title)}"><b>${label}</b>${bar(v, col)}<i>${pct(v)}</i></div>`;
  $('topbar').innerHTML = `
    <div class="civname"><span class="sw" style="background:${p.color}"></span>${esc(p.nome)}
      <small>${RACES[p.race].nome} · ${F ? `<span class="fac">${esc(F.nome)}</span>` : '<span class="muted">sociedade sem forma definida</span>'}</small></div>
    <div class="pill">Era <b>${ERAS[p.era].nome}</b></div>
    <div class="pill">Turno <b>${s.turn}</b></div>
    <div class="pill gold" title="Ouro (renda por turno)">◉ <b>${Math.floor(p.gold)}</b> <small>${p.income >= 0 ? '+' : ''}${p.income.toFixed(1)}</small></div>
    <div class="pill" title="População total">☺ <b>${m.populacao}</b></div>
    <div class="mats" id="top-mats" title="Materiais (clique para abrir o painel de Recursos)">${Object.keys(MATERIALS)
      .filter(k => !MATERIALS[k].raro || p.mat[k] > 0 || p.matIncome[k] > 0)
      .map(k => { const inc = p.matIncome[k] || 0; const full = p.mat[k] >= matCap(s, p, k);
        return `<span class="${full ? 'full' : ''}">${matIcon(k)}<b>${Math.floor(p.mat[k])}</b>${inc ? `<small>+${inc}</small>` : ''}</span>`; }).join('')}</div>
    ${met('ECO', m.economia, '#e6b422', 'Economia')}
    ${met('SEG', m.seguranca, '#5aa0e0', 'Segurança: guarnições, muralhas, ameaças próximas')}
    ${met('FEL', m.felicidade, '#5ad06a', 'Felicidade: abaixo de 30 reduz produção; abaixo de 25 trava o crescimento')}
    ${met('EDU', m.educacao, '#b07ae0', 'Educação: acelera o progresso entre eras')}
    <div class="pill" title="Poder bélico comparado ao maior rival conhecido">⚔ <b>${Math.round(m.poder)}</b> <small class="${relTxt}">${relTxt} (${rel.toFixed(2)}x)</small></div>`;
  $('top-mats').addEventListener('click', () => openResources(app));
}

// ------------------------------------------------------------ painel lateral
export function renderSide(app) {
  const s = app.s, sel = app.sel, el = $('side');
  if (!sel) { el.innerHTML = idleHelp(app); return; }
  if (sel.kind === 'unit') {
    const u = s.units.find(v => v.id === sel.id && !v.dead);
    if (!u) { app.sel = null; el.innerHTML = idleHelp(app); return; }
    el.innerHTML = unitPanel(app, u);
  } else if (sel.kind === 'city') {
    const c = cityById(s, sel.id);
    if (!c) { app.sel = null; el.innerHTML = idleHelp(app); return; }
    el.innerHTML = c.civ === s.playerId ? cityPanel(app, c) : foreignCityPanel(app, c);
  } else el.innerHTML = tilePanel(app, sel.x, sel.y);
  el.querySelectorAll('[data-act]').forEach(b => b.addEventListener('click', () => app.action(b.dataset.act, b.dataset)));
}
function idleHelp(app) {
  const s = app.s;
  const idle = citiesOf(s, s.playerId).filter(c => !c.queue).length;
  const ready = unitsOf(s, s.playerId).filter(u => u.mov > 0 && !u.fortified && !u.path).length;
  return `<h3>Comandos</h3>
    <p class="muted">Clique esquerdo: selecionar · Clique direito: mover/atacar · Arrastar: mover a câmera · Roda: zoom</p>
    <ul class="keys"><li><kbd>Enter</kbd> fim do turno</li><li><kbd>N</kbd> próxima unidade</li><li><kbd>B</kbd> fundar cidade</li>
    <li><kbd>F</kbd> fortificar</li><li><kbd>WASD</kbd> câmera</li><li><kbd>Esc</kbd> limpar seleção</li></ul>
    ${idle ? `<p class="warn">${idle} cidade(s) sem produção</p>` : ''}
    ${ready ? `<p>${ready} unidade(s) aguardando ordens</p>` : ''}`;
}
function unitPanel(app, u) {
  const s = app.s, civ = s.civs[u.civ], mine = u.civ === s.playerId;
  const U = UNITS[u.type];
  const t = tileAt(s, u.x, u.y);
  let h = `<h3><span class="sw" style="background:${civ.color}"></span>${esc(unitName(s, u))}</h3>
    <p class="muted">${esc(civ.nome)}${u.vet ? ' · veterana' : ''}</p>
    <table class="kv">
    <tr><td>Força</td><td>${unitStrength(s, u).toFixed(1)}${isMilitary(u) ? ` <small class="muted">(defendendo aqui: ${defenseStrength(s, u).toFixed(1)})</small>` : ''}</td></tr>
    <tr><td>Vida</td><td>${Math.round(u.hp)}%</td></tr>
    <tr><td>Movimento</td><td>${u.mov} / ${U.mov}</td></tr>
    <tr><td>Terreno</td><td>${TERRAINS[t.t].nome}</td></tr></table>`;
  const stack = unitsAt(s, u.x, u.y).filter(v => v.civ === u.civ);
  if (stack.length > 1) h += `<p class="muted">Pilha: ${stack.map(v => `<a data-act="selunit" data-id="${v.id}" class="${v === u ? 'on' : ''}">${esc(unitName(s, v))}</a>`).join(', ')}</p>`;
  if (!mine) return h;
  h += '<div class="btns">';
  if (u.type === 'colono') {
    const err = canFound(s, u);
    h += `<button data-act="found" ${err ? 'disabled' : ''} title="${esc(err || '')}">Fundar cidade (B)</button>`;
    if (err) h += `<p class="warn small">${esc(err)}</p>`;
  }
  if (u.type === 'agente') {
    const targets = agentTargets(s, u);
    if (!targets.length) h += '<p class="muted small">Leve o agente a até 2 tiles de uma cidade estrangeira para operações secretas (guerra fria).</p>';
    for (const c of targets) {
      const tc = s.civs[c.civ];
      h += `<p class="small"><b>${esc(c.nome)}</b> (${esc(tc.nome)})</p>`;
      for (const [op, O] of Object.entries(SECRET_OPS)) {
        if (op === 'assassinar' && !tc.commander.alive) continue;
        h += `<button data-act="op" data-op="${op}" data-city="${c.id}" ${u.mov <= 0 ? 'disabled' : ''} title="${esc(O.desc)}">${O.nome} · ${Math.round(opChance(s, s.civs[u.civ], tc, op) * 100)}%</button>`;
      }
    }
  }
  if (u.type === 'trabalhador') {
    h += '</div>';
    if (u.work) {
      const I = IMPROVEMENTS[u.work.imp];
      h += `<div class="queue"><b>Construindo:</b> ${esc(I.nome)}<br>${bar((u.work.total - u.work.left) / u.work.total * 100, '#e6b422')} faltam ${u.work.left} turno(s)
        <div class="btns"><button data-act="cancelwork">Cancelar obra</button></div></div>`;
    } else {
      const opts = improvementOptions(s, u);
      const tt = tileAt(s, u.x, u.y);
      if (opts.length) {
        h += '<h4>Construir aqui</h4><div class="list">';
        for (const id of opts) {
          const I = IMPROVEMENTS[id];
          h += `<a data-act="improve" data-imp="${id}" class="${u.mov <= 0 ? 'off' : ''}">${esc(I.nome)}${tt.imp ? ` <small class="warn">(substitui ${esc(IMPROVEMENTS[tt.imp].nome)})</small>` : ''}<small>${esc(I.desc)} · ${I.turnos} turnos</small></a>`;
        }
        h += '</div>';
        if (u.mov <= 0) h += '<p class="muted small">Sem movimento: começa a obra no próximo turno.</p>';
      } else {
        h += `<p class="muted small">${tt.owner !== u.civ ? 'Só dá para construir no território do seu povo.' : tt.imp ? `Já há uma ${esc(IMPROVEMENTS[tt.imp].nome)} aqui.` : 'Nada para construir neste terreno.'} Leve os trabalhadores a uma floresta (serraria), colina (pedreira), planície (fazenda) ou recurso (mina, pasto).</p>`;
      }
    }
    h += '<div class="btns">';
  }
  if (canPillage(s, u)) h += '<button data-act="pillage" title="Destrói a melhoria inimiga e leva ouro e materiais">Saquear melhoria</button>';
  if (isMilitary(u)) h += `<button data-act="fortify">${u.fortified ? 'Fortificada ✓' : 'Fortificar (F)'}</button>`;
  if (u.path) h += '<button data-act="cancelpath">Cancelar rota</button>';
  h += '<button data-act="skip">Pular turno</button><button data-act="disband" class="danger">Dispensar</button></div>';
  return h;
}
function cityPanel(app, c) {
  const s = app.s, civ = s.civs[c.civ];
  const y = cityYields(s, c);
  const surplus = y.food - y.upkeep;
  const need = growthNeed(c);
  let h = `<h3>${c.capital ? '★ ' : ''}${esc(c.nome)}</h3>
    <table class="kv">
      <tr><td>População</td><td>${c.pop} <small class="muted">(${Math.floor(c.food)}/${need} comida, ${surplus >= 0 ? '+' : ''}${surplus.toFixed(1)}/t)</small></td></tr>
      <tr><td>Produção</td><td>${y.prod.toFixed(1)}/turno</td></tr>
      <tr><td>Ouro</td><td>${y.gold.toFixed(1)}/turno</td></tr>
      <tr><td>Materiais</td><td>${Object.entries(y.mat).filter(([, v]) => v).map(([k, v]) => `<span class="mc">${matIcon(k)}+${v}</span>`).join(' ')}</td></tr>
      <tr><td>Defesa</td><td>${cityStrength(s, c).toFixed(1)} · muralhas ${Math.round(c.hp)}%</td></tr>
      ${c.servos ? '<tr><td colspan=2 class="warn small">População escravizada (+2 produção)</td></tr>' : ''}
      ${c.rebanho ? '<tr><td colspan=2 class="small">Rebanho de sangue: sacia a Fome</td></tr>' : ''}
      ${c.racaOriginal !== civ.race ? `<tr><td colspan=2 class="small muted">Povo original: ${RACES[c.racaOriginal].nome}</td></tr>` : ''}
    </table>`;
  if (c.queue) {
    const cost = itemCost(s, civ, c.queue);
    const name = c.queue.kind === 'unit' ? unitTypeName(civ, c.queue.id) : BUILDINGS[c.queue.id].nome;
    const turns = y.prod > 0 ? Math.max(1, Math.ceil((cost - c.prodStore) / y.prod)) : '∞';
    const bc = buyCost(s, civ, c);
    const miss = missingMat(civ, c.queue);
    const missTxt = Object.entries(miss).map(([k, v]) => `${matIcon(k)}${v}`).join(' ');
    h += `<div class="queue"><b>Produzindo:</b> ${esc(name)}<br>${bar(c.prodStore / cost * 100, '#e6b422')} ${Math.floor(c.prodStore)}/${cost} · ${turns} turno(s)
      ${Object.keys(itemMat(c.queue)).length ? `<br><small>Materiais: ${matCostHtml(civ, itemMat(c.queue))}</small>` : ''}
      ${missTxt ? `<p class="warn small">Faltam ${missTxt} — ${c.blocked ? 'a obra está PARADA.' : 'vai parar quando a produção terminar.'} Compre no painel de Recursos ou faça uma melhoria que produza.</p>` : ''}
      <div class="btns"><button data-act="buy" ${civ.gold < bc || missTxt ? 'disabled' : ''} title="${missTxt ? 'Faltam materiais' : ''}">Comprar agora (${bc} ◉)</button><button data-act="resources">Recursos</button></div></div>`;
  } else h += '<p class="warn">Sem produção! A produção está virando ouro (50%).</p>';
  h += '<h4>Treinar</h4><div class="list">';
  for (const id of availableUnits(s, civ)) {
    const U = UNITS[id];
    const cost = itemCost(s, civ, { kind: 'unit', id });
    const t = y.prod > 0 ? Math.ceil(Math.max(0, cost - c.prodStore) / y.prod) : '∞';
    const str = id === 'elite' ? `força ${(UNITS[bestTier(civ)].str * factionOf(civ).elite.mult).toFixed(0)}` : U.tipo === 'militar' ? `força ${U.str}`
      : U.tipo === 'colono' ? 'funda cidades (-1 pop)' : U.tipo === 'trabalhador' ? 'constrói fazendas, minas, serrarias...' : 'guerra fria';
    h += `<a data-act="build" data-kind="unit" data-id="${id}" class="${c.queue?.id === id ? 'on' : ''}">${esc(unitTypeName(civ, id))}<small>${str} · ${cost} prod · ${t}t ${matCostHtml(civ, U.mat)}</small></a>`;
  }
  h += '</div><h4>Construir</h4><div class="list">';
  for (const id of availableBuildings(s, civ, c)) {
    const B = BUILDINGS[id];
    const t = y.prod > 0 ? Math.ceil(Math.max(0, B.custo - c.prodStore) / y.prod) : '∞';
    h += `<a data-act="build" data-kind="building" data-id="${id}" class="${c.queue?.id === id ? 'on' : ''}">${esc(B.nome)}<small>${esc(B.desc)} · ${B.custo} prod · ${t}t ${matCostHtml(civ, B.mat)}</small></a>`;
  }
  h += '</div>';
  if (c.buildings.length) h += `<h4>Construções</h4><p class="small">${c.buildings.map(b => esc(BUILDINGS[b].nome)).join(' · ')}</p>`;
  return h;
}
function foreignCityPanel(app, c) {
  const s = app.s, civ = s.civs[c.civ], p = s.civs[s.playerId];
  return `<h3><span class="sw" style="background:${civ.color}"></span>${esc(c.nome)}</h3>
    <p>${esc(civ.nome)} · ${RACES[civ.race].nome}</p>
    <table class="kv"><tr><td>População</td><td>${c.pop}</td></tr>
    <tr><td>Defesa</td><td>${cityStrength(s, c).toFixed(1)} · muralhas ${Math.round(c.hp)}%</td></tr>
    <tr><td>Relação</td><td>${STATUS_LABEL[p.diplo[civ.id]]} · ${relationLabel(p.rel[civ.id])}</td></tr></table>
    <div class="btns"><button data-act="diplo">Diplomacia</button></div>`;
}
function tilePanel(app, x, y) {
  const s = app.s, t = tileAt(s, x, y);
  if (!s.vis[y * s.w + x]) return '<h3>Desconhecido</h3><p class="muted">Explore para revelar.</p>';
  const yy = tileYield(t);
  const R = t.res ? RESOURCES[t.res] : null;
  const imps = Object.keys(IMPROVEMENTS).filter(id => IMPROVEMENTS[id].ok(t) && id !== t.imp);
  const matTxt = Object.entries(yy.mat).map(([k, v]) => `<span class="mc">${matIcon(k)}+${v}</span>`).join(' ');
  return `<h3>${TERRAINS[t.t].nome}</h3>
    <p>Comida ${yy.f} · Produção ${yy.p} · Ouro ${yy.g}${matTxt ? ` · ${matTxt}` : ''}</p>
    ${t.imp ? `<p><b>${esc(IMPROVEMENTS[t.imp].nome)}</b> <small class="muted">${esc(IMPROVEMENTS[t.imp].desc)}</small></p>` : ''}
    ${imps.length && t.owner === s.playerId ? `<p class="small muted">Trabalhadores podem construir: ${imps.map(id => esc(IMPROVEMENTS[id].nome)).join(', ')}</p>` : ''}
    ${TERRAINS[t.t].defesa ? `<p class="small">Defesa ${TERRAINS[t.t].defesa > 0 ? '+' : ''}${Math.round(TERRAINS[t.t].defesa * 100)}%</p>` : ''}
    ${R ? `<p><b style="color:${R.cor}">${R.nome}</b> <small class="muted">(${R.tier === 'endgame' ? 'raro — fim de jogo' : R.tier === 'avancado' ? 'estratégico' : 'básico'})</small>${R.efeito ? `<br><small>${esc(R.efeito)}</small>` : ''}</p>` : ''}
    <p class="muted">${t.owner >= 0 ? `Território de ${esc(s.civs[t.owner].nome)}` : 'Terra livre'}</p>`;
}

// ------------------------------------------------------------ conselheiro
// Sempre diz o próximo passo. Clicar numa dica leva até o lugar certo.
export function renderAdvisor(app) {
  const s = app.s, p = s.civs[s.playerId], el = $('advisor');
  if (!el) return;
  const tips = [];
  const cities = citiesOf(s, p.id), units = unitsOf(s, p.id);
  if (!cities.length) {
    const c = units.find(u => u.type === 'colono');
    if (c) tips.push({ t: 'Selecione os <b>Colonos</b> e aperte <kbd>B</kbd> para fundar sua primeira cidade.', a: `unit:${c.id}` });
  }
  const idle = cities.filter(c => !c.queue);
  if (idle.length) tips.push({ t: `<b>${esc(idle[0].nome)}</b> está sem produção. Clique aqui para escolher.`, a: `city:${idle[0].id}` });
  const blocked = cities.find(c => c.queue && Object.keys(missingMat(p, c.queue)).length && (c.blocked || c.prodStore > 0));
  if (blocked) {
    const miss = Object.entries(missingMat(p, blocked.queue)).map(([k, v]) => `${matIcon(k)}${v}`).join(' ');
    tips.push({ t: `<b>${esc(blocked.nome)}</b> precisa de ${miss}. Compre no painel de Recursos ou extraia com Trabalhadores.`, a: 'res' });
  }
  const workers = units.filter(u => u.type === 'trabalhador');
  if (cities.length && !workers.length && s.turn > 3 && !cities.some(c => c.queue?.id === 'trabalhador')) {
    tips.push({ t: 'Treine <b>Trabalhadores</b>: eles constroem serrarias, pedreiras e minas, que rendem muito mais material.', a: `city:${cities[0].id}` });
  }
  const unworked = s.tiles.find(t => t.owner === p.id && t.res && ['ferro', 'cristal', 'obsidiana', 'cavalos', 'veu'].includes(t.res) && !t.imp);
  if (unworked && workers.length) tips.push({ t: `Há <b>${esc(RESOURCES[unworked.res].nome)}</b> no seu território sem melhoria. Mande trabalhadores para lá.` });
  const waiting = units.filter(u => u.mov > 0 && !u.fortified && !u.path);
  if (waiting.length && cities.length) tips.push({ t: `${waiting.length} unidade(s) esperando ordens. Clique ou aperte <kbd>N</kbd>.`, a: 'next' });
  const wars = enemiesOf(s, p);
  if (wars.length) tips.push({ t: `Em guerra com <b>${esc(wars[0].nome)}</b>${wars.length > 1 ? ` e mais ${wars.length - 1}` : ''}. Deixe uma tropa em cada cidade.` });
  if (cities.length && cities.length < 3 && !units.some(u => u.type === 'colono') && !cities.some(c => c.queue?.id === 'colono')) {
    const big = cities.find(c => c.pop >= 2);
    tips.push(big ? { t: `Expanda: produza <b>Colonos</b> em ${esc(big.nome)}.`, a: `city:${big.id}` } : { t: 'Sua cidade precisa de 2 de população para fazer Colonos. Um <b>Celeiro</b> ajuda.' });
  }
  if (s.turn > 6 && !p.met.size) tips.push({ t: 'Explore: mande um guerreiro para as áreas escuras do mapa para achar outros povos.' });
  const near = factionScores(p).find(f => f.id !== p.faction && f.eraOk && f.score >= f.limiar * 0.7);
  if (near) tips.push({ t: `Sua sociedade está perto de virar <b>${esc(FACTIONS[near.id].nome)}</b> (${Math.round(near.score / near.limiar * 100)}%).`, a: 'soc' });
  if (!tips.length) tips.push({ t: 'Tudo em ordem. Aperte <kbd>Enter</kbd> para passar o turno.' });
  const closed = el.classList.contains('closed');
  el.innerHTML = `<div class="adv-h">Conselheiro <span>${closed ? '▸' : '▾'}</span></div>`
    + tips.slice(0, 4).map(x => `<div class="adv ${x.a ? 'click' : ''}" data-a="${x.a || ''}">${x.t}</div>`).join('');
  el.querySelector('.adv-h').addEventListener('click', () => { el.classList.toggle('closed'); renderAdvisor(app); });
  el.querySelectorAll('.adv.click').forEach(d => d.addEventListener('click', () => app.advisor(d.dataset.a)));
}

// ------------------------------------------------------------ feed
export function renderFeed(app) {
  const s = app.s;
  const items = s.feed.filter(f => f.turn >= s.turn - 1).slice(-7);
  $('feed').innerHTML = items.map(f => `<div class="fi ${f.tipo}">${esc(f.msg)}</div>`).join('');
}

// ------------------------------------------------------------ janelas
export function modal(html, { wide = false, closable = true, onClose = null } = {}) {
  const root = $('modal-root');
  const back = document.createElement('div');
  back.className = 'modal-back';
  back.innerHTML = `<div class="modal ${wide ? 'wide' : ''}">${closable ? '<button class="x" data-close>×</button>' : ''}${html}</div>`;
  root.appendChild(back);
  const close = () => { back.remove(); onClose && onClose(); };
  back.querySelectorAll('[data-close]').forEach(b => b.addEventListener('click', close));
  if (closable) back.addEventListener('mousedown', e => { if (e.target === back) close(); });
  return { el: back, close };
}
export const modalOpen = () => $('modal-root').children.length > 0;

// escolha com opções; resolve com o índice
export function choice(title, text, options, { subtitle = '', art = '' } = {}) {
  return new Promise(resolve => {
    const m = modal(`${art}<h2>${esc(title)}</h2>${subtitle ? `<p class="muted">${subtitle}</p>` : ''}<p class="ev">${esc(text)}</p>
      <div class="opts">${options.map((o, i) => `<button data-i="${i}">${esc(o.label)}${o.hint ? `<small>${o.hint}</small>` : ''}</button>`).join('')}</div>`, { closable: false });
    m.el.querySelectorAll('[data-i]').forEach(b => b.addEventListener('click', () => { m.close(); resolve(Number(b.dataset.i)); }));
  });
}
export function info(title, html) {
  return new Promise(resolve => {
    const m = modal(`<h2>${esc(title)}</h2>${html}<div class="opts"><button data-close>Continuar</button></div>`, { onClose: resolve });
  });
}

function axesHint(ef) {
  const parts = [];
  for (const [k, v] of Object.entries(ef.axes || {})) parts.push(`<span style="color:${AXES[k].cor}">${v > 0 ? '+' : ''}${v} ${AXES[k].nome}</span>`);
  if (ef.gold) parts.push(`${ef.gold > 0 ? '+' : ''}${ef.gold} ouro`);
  if (ef.happy) parts.push(`${ef.happy[0] > 0 ? '+' : ''}${ef.happy[0]} felicidade (${ef.happy[1]}t)`);
  if (ef.pop) parts.push(`${ef.pop > 0 ? '+' : ''}${ef.pop} pop`);
  if (ef.unit) parts.push('+1 unidade');
  if (ef.progresso) parts.push(`+${ef.progresso} progresso`);
  if (ef.relacoes) parts.push(`relações ${ef.relacoes}`);
  if (ef.security) parts.push(`+${ef.security[0]} segurança`);
  return parts.join(' · ');
}

// processa a fila de eventos do jogador (eventos, propostas, facção, era...)
export async function processQueue(app) {
  const s = app.s;
  while (s.queue.length && !s.over) {
    const q = s.queue.shift();
    const p = s.civs[s.playerId];
    if (q.type === 'event') {
      const ev = EVENT_BY_ID[q.eventId];
      if (q.eventId === 'captura' && cityById(s, q.ctx.cityId)?.civ !== p.id) continue;
      const opts = eventOptions(s, p, ev, q.ctx);
      const i = await choice(ev.titulo, fillText(s, p, ev.texto, q.ctx), opts.map(o => ({
        label: o.texto,
        hint: (o.ef.duelo ? `<span class="duel-tag">⚔ duelo: você luta (${Math.round(duelOdds(p) * 100)}% de base)</span> · ` : '') + axesHint(o.ef),
      })), { subtitle: 'Suas escolhas moldam que sociedade vocês se tornarão.' });
      if (opts[i].ef.duelo) q.ctx.duelResult = await playDuel(s, { civ: p, foe: q.ctx.enemy != null ? s.civs[q.ctx.enemy] : null });
      app.resolveEvent(q.eventId, opts[i].i, q.ctx);
    } else if (q.type === 'proposta') {
      const from = s.civs[q.from];
      if (!from.alive) continue;
      const isTruce = q.kind === 'tregua';
      if (isTruce && p.diplo[from.id] !== 'guerra') continue;
      if (!isTruce && p.diplo[from.id] !== 'paz') continue;
      const i = await choice(isTruce ? 'Proposta de Trégua' : 'Proposta de Pacto de Paz',
        isTruce ? `${from.nome} (${RACES[from.race].nome}) propõe uma trégua de 12 turnos.` : `${from.nome} (${RACES[from.race].nome}) propõe um pacto de paz permanente. Pactos com todos os povos restantes levam à vitória diplomática.`,
        [{ label: 'Aceitar' }, { label: 'Recusar' }]);
      app.answerProposal(q, i === 0);
    } else if (q.type === 'faccao') {
      const F = FACTIONS[q.id];
      await info(q.revolucao ? 'Revolução!' : 'A Sociedade Toma Forma', factionCard(F, p, q.prev));
    } else if (q.type === 'era') {
      const E = ERAS[q.era];
      await info(`Era: ${E.nome}`, `<p class="ev">${esc(E.desc)}</p><p class="muted">Novas unidades e construções disponíveis.</p>`);
    } else if (q.type === 'contato') {
      const o = s.civs[q.civ];
      await info('Primeiro Contato', `<p class="ev"><span class="sw" style="background:${o.color}"></span><b>${esc(o.nome)}</b> — ${RACES[o.race].nome}</p><p>${esc(RACES[o.race].desc)}</p>
        <p class="muted">Sociedade: ${factionOf(o) ? esc(factionOf(o).nome) : 'ainda sem forma definida'} · Relação: ${relationLabel(p.rel[o.id])}</p>`);
    }
    app.refresh();
  }
  if (s.over) app.gameOver();
}

function factionCard(F, civ, prev) {
  return `${prev ? `<p class="muted">${esc(prev)} deu lugar a...</p>` : ''}
    <div class="faccard"><h3>${esc(F.nome)}</h3>
    <p class="lema">“${esc(F.lema)}”</p>
    <p>${esc(F.desc)}</p>
    <p><b>Líder:</b> ${esc(F.lider)} ${esc(civ.commander.nome)}<br><b>Unidade de elite:</b> ${esc(F.elite.nome)}</p>
    <ul>${describeBonus(F.bonus).map(b => `<li>${esc(b)}</li>`).join('')}</ul>
    ${F.placeholder ? '<p class="muted small">Facção provisória: ainda não está no documento de design.</p>' : ''}</div>`;
}

// ------------------------------------------------------------ Sociedade
export function openSociety(app) {
  const s = app.s, p = s.civs[s.playerId];
  const F = factionOf(p);
  const max = Math.max(20, ...Object.values(p.axes));
  const axes = Object.entries(p.axes).sort((a, b) => b[1] - a[1]);
  const scores = factionScores(p).slice(0, 6);
  const html = `<h2>Sociedade</h2>
    <div class="cols"><div>
      ${F ? factionCard(F, p) : `<div class="faccard"><h3>Sem forma definida</h3><p>Seu povo ainda não se cristalizou numa ideologia. As decisões em eventos, as construções e as guerras vão empurrá-lo para algum caminho.</p></div>`}
      <p class="small"><b>${esc(leaderTitle(p))}:</b> ${esc(p.commander.nome)} ${p.commander.alive ? '' : `<span class="warn">(morto — novo líder em ${p.commander.respawn}t)</span>`}</p>
      ${p.mods.length ? `<p class="small"><b>Efeitos ativos:</b> ${p.mods.map(m => `${esc(m.src || 'Efeito')} (${m.turns}t)`).join(', ')}</p>` : ''}
      <h4>Caminhos possíveis</h4>
      ${scores.map(f => {
        const FF = FACTIONS[f.id];
        const prog = Math.max(0, Math.min(100, (f.score / f.limiar) * 100));
        return `<div class="path ${p.faction === f.id ? 'cur' : ''}"><span>${esc(FF.nome)}${FF.placeholder ? '*' : ''}</span>${bar(prog, FF.tags.includes('caos') ? '#c0306a' : '#6aa0e0')}
          <small>${f.eraOk ? '' : `requer era ${ERAS[f.minEra].nome}`}</small></div>`;
      }).join('')}
      <p class="muted small">A barra mostra a afinidade da sua sociedade com cada facção. Ao passar de 100% (na era certa), ela se transforma.</p>
    </div><div>
      <h4>Eixos ideológicos</h4>
      ${axes.map(([k, v]) => `<div class="axis"><span>${AXES[k].nome}</span>${bar(v / max * 100, AXES[k].cor)}<i>${v.toFixed(1)}</i></div>`).join('')}
      <p class="muted small">Eventos, construções, conquistas e o próprio regime empurram esses eixos todo turno. Ninguém escolhe ser o Imperium — o povo se torna o Imperium.</p>
    </div></div>
    ${p.factionHistory.length ? `<h4>Histórico</h4><p class="small">${p.factionHistory.map(h => `T${h.turn}: ${esc(FACTIONS[h.id].nome)}`).join(' → ')}</p>` : ''}`;
  modal(html, { wide: true });
}

// ------------------------------------------------------------ Diplomacia
export function openDiplomacy(app) {
  const s = app.s, p = s.civs[s.playerId];
  const known = s.civs.filter(c => c.id !== p.id && p.met.has(c.id));
  const unknown = s.civs.filter(c => c.id !== p.id && !p.met.has(c.id) && c.alive).length;
  let html = `<h2>Diplomacia</h2>
    <p class="muted small">Vitória: derrote todas as civilizações <b>ou</b> tenha um Pacto de Paz com todas as que restarem.</p>
    <table class="diplo"><tr><th>Povo</th><th>Sociedade</th><th>Era</th><th>Poder</th><th>Status</th><th>Relação</th><th></th></tr>`;
  for (const c of known) {
    const st = p.diplo[c.id];
    const F = factionOf(c);
    if (!c.alive) { html += `<tr class="dead"><td><span class="sw" style="background:${c.color}"></span>${esc(c.nome)}</td><td colspan=6>Extinto</td></tr>`; continue; }
    const ratio = c.metrics.poder / Math.max(1, p.metrics.poder);
    const pw = ratio > 1.3 ? 'Muito mais forte' : ratio > 1.05 ? 'Mais forte' : ratio > 0.8 ? 'Parecido' : 'Mais fraco';
    let acts = '';
    if (st === 'guerra') acts += `<button data-d="tregua" data-c="${c.id}">Propor trégua</button>`;
    else {
      acts += `<button data-d="guerra" data-c="${c.id}" class="danger">Declarar guerra</button>`;
      if (st === 'paz') {
        const why = canProposePact(s, p, c);
        acts += `<button data-d="pacto" data-c="${c.id}" ${why ? `disabled title="${esc(why)}"` : ''}>Propor pacto</button>`;
      }
    }
    acts += `<button data-d="presente" data-c="${c.id}" ${p.gold < 30 ? 'disabled' : ''}>Presente (30◉)</button>`;
    html += `<tr><td><span class="sw" style="background:${c.color}"></span>${esc(c.nome)}<br><small>${RACES[c.race].nome}</small></td>
      <td>${F ? esc(F.nome) : '<span class="muted">—</span>'}</td><td>${eraName(c)}</td><td>${pw}</td>
      <td class="st-${st}">${STATUS_LABEL[st]}${st === 'tregua' ? ` <small>(${Math.max(0, 12 - (s.turn - p.since[c.id]))}t)</small>` : ''}</td>
      <td>${relationLabel(p.rel[c.id])}<br><small>${Math.round(c.rel[p.id])} deles · ${Math.round(p.rel[c.id])} seu</small></td><td class="acts">${acts}</td></tr>`;
  }
  html += '</table>';
  if (!known.length) html += '<p>Vocês ainda não encontraram outros povos. Explore!</p>';
  if (unknown) html += `<p class="muted">${unknown} povo(s) ainda desconhecido(s).</p>`;
  const m = modal(html, { wide: true });
  m.el.querySelectorAll('[data-d]').forEach(b => b.addEventListener('click', async () => {
    m.close();
    await app.diplomacy(b.dataset.d, Number(b.dataset.c));
    openDiplomacy(app);
  }));
}

// ------------------------------------------------------------ Recursos
export function openResources(app) {
  const s = app.s, p = s.civs[s.playerId];
  const merc = citiesOf(s, p.id).some(c => c.buildings.includes('mercado'));
  let html = `<h2>Recursos</h2>
    <p class="muted small">Materiais vêm dos tiles que suas cidades trabalham: floresta dá madeira, colina dá pedra. Com <b>Trabalhadores</b> você constrói melhorias que rendem muito mais — e só uma <b>Mina</b> extrai ferro, cristal e obsidiana.</p>
    <table class="diplo res"><tr><th>Material</th><th>Estoque</th><th>Por turno</th><th>Mercado${merc ? ' (com Mercado)' : ''}</th></tr>`;
  for (const [k, M] of Object.entries(MATERIALS)) {
    const cap = matCap(s, p, k), have = Math.floor(p.mat[k] || 0), inc = p.matIncome[k] || 0;
    const buy = matPrice(s, p, k, true), sell = matPrice(s, p, k, false);
    html += `<tr><td>${matIcon(k)} ${esc(M.nome)}</td>
      <td>${bar(have / cap * 100, M.cor)} ${have}/${cap}</td>
      <td>${inc ? `+${inc}` : '<span class="muted">0</span>'}</td>
      <td class="acts">${M.raro ? '<small class="muted">raro: só extraindo</small>' : `<button data-t="${k}" data-q="10" ${p.gold < buy * 10 ? 'disabled' : ''}>Comprar 10 (${buy * 10}◉)</button>`}
        <button data-t="${k}" data-q="-10" ${have < 10 ? 'disabled' : ''}>Vender 10 (+${sell * 10}◉)</button></td></tr>`;
  }
  html += '</table><h4>Melhorias que os Trabalhadores constroem</h4><div class="imps">';
  for (const I of Object.values(IMPROVEMENTS)) html += `<div><b>${esc(I.nome)}</b> <small class="muted">${I.turnos} turnos</small><br><small>${esc(I.desc)}</small></div>`;
  html += '</div><p class="muted small">Inimigos em guerra podem <b>saquear</b> suas melhorias (e você as deles). Trabalhadores atacados são capturados.</p>';
  const m = modal(html, { wide: true });
  m.el.querySelectorAll('[data-t]').forEach(b => b.addEventListener('click', () => {
    const err = app.trade(b.dataset.t, Number(b.dataset.q));
    m.close();
    openResources(app);
    if (err) app.toast(err);
  }));
}

// ------------------------------------------------------------ Crônica
export function openChronicle(app) {
  const p = app.s.civs[app.s.playerId];
  const items = p.chronicle.slice().reverse();
  modal(`<h2>Crônica de ${esc(p.nome)}</h2><div class="chron">${items.map(e => `<div class="${e.importante ? 'imp' : ''}"><b>T${e.turn}</b> ${esc(e.msg)}</div>`).join('') || '<p class="muted">Nada ainda.</p>'}</div>`, { wide: true });
}

// ------------------------------------------------------------ Fim de jogo
export function showEnd(app) {
  const s = app.s, p = s.civs[s.playerId];
  const F = factionOf(p);
  const tipo = s.over.tipo;
  const top = Object.entries(p.axes).sort((a, b) => b[1] - a[1]).slice(0, 3).filter(([, v]) => v > 3);
  const titulo = tipo === 'conquista' ? 'Vitória por Conquista' : tipo === 'paz' ? 'Vitória pela Paz' : 'Sua Civilização Caiu';
  const visao = F ? (tipo === 'derrota' ? 'Seu nome será lembrado apenas nas crônicas dos vencedores.' : F.visao[tipo === 'paz' ? 'paz' : 'conquista'])
    : tipo === 'derrota' ? 'Nem chegaram a descobrir quem queriam ser.' : 'Um povo sem ideologia dominante, que venceu pela simples teimosia de sobreviver.';
  const hist = p.factionHistory.map(h => FACTIONS[h.id].nome).join(' → ');
  const marcos = p.chronicle.filter(e => e.importante).slice(-10);
  const st = p.stats;
  const html = `<div class="end"><h1>${titulo}</h1>
    <p class="big"><span class="sw" style="background:${p.color}"></span>${esc(p.nome)} — ${RACES[p.race].nome}, era ${ERAS[p.era].nome}, turno ${s.turn}</p>
    <h3>${F ? `Tornaram-se: ${esc(F.nome)}` : 'Nunca abraçaram uma ideologia'}</h3>
    ${F ? `<p class="lema">“${esc(F.lema)}”</p>` : ''}
    ${hist ? `<p class="muted">Caminho: ${esc(hist)}</p>` : ''}
    ${top.length ? `<p><b>O que pregavam:</b> ${top.map(([k]) => esc(AXES[k].frase)).join('; ')}.</p>` : ''}
    <h3>Como o mundo será marcado</h3><p class="ev">${esc(visao)}</p>
    <p class="small">Cidades fundadas ${st.fundadas} · conquistadas ${st.conquistadas} · anexadas ${st.anexadas} · arrasadas ${st.arrasadas} · povos extintos ${st.exterminados} · batalhas vencidas ${st.vitorias}</p>
    <h4>Momentos marcantes</h4><div class="chron">${marcos.map(e => `<div><b>T${e.turn}</b> ${esc(e.msg)}</div>`).join('')}</div>
    <div class="opts"><button data-act="again">Novo mundo</button><button data-close>Ver o mapa</button></div></div>`;
  const m = modal(html, { wide: true });
  m.el.querySelector('[data-act="again"]').addEventListener('click', () => location.reload());
}
