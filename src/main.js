// Ponto de entrada: tela inicial, entrada do jogador e cola entre regras e interface.
import { RACES, MAP_SIZES, UNITS, MAX_RIVALS, BUILDINGS } from './data.js';
import {
  createGame, unitsAt, unitsOf, citiesOf, cityAt, cityById, tileAt, dist, isMilitary, reachable, findPath, stepAlong,
  attack, attackTargetCiv, canFound, foundCity, killUnit, purgeDead, checkElimination, updateVisibility, checkVictory,
  resolveEvent, declareWar, makeTruce, makePact, aiAcceptsTruce, aiAcceptsPact, giveGift, secretOp, buyItem,
  cityYields, previewAttack, unitName, N8, clamp, STATUS_LABEL, computeMetrics, moveCost, itemCost, growthNeed,
  tradeMat, startImprovement, pillage, canPillage, improvementOptions, yearOf,
} from './game.js';
import { endTurn } from './turn.js';
import { Renderer } from './render.js';
import { loadAssets, unitSprite, buildingIcon } from './sprites.js';
import {
  renderAdvisor, processQueue, openSociety, openResources, openDiplomacy, openChronicle, showEnd,
  modalOpen, choice, info, esc,
} from './ui.js';
import { renderTop, renderUnitPanel, renderSide, renderNotifs, renderActionButton, pendingAction, waitingUnits } from './hud.js';
import { playBattle, playSpy, scenesEnabled, setScenesEnabled } from './scenes.js';

const $ = id => document.getElementById(id);
const sceneOpen = () => !!document.querySelector('.scene-back');
const mouse = { x: 0, y: 0 };

// ------------------------------------------------------------ tela inicial
function setupScreen() {
  const races = Object.entries(RACES);
  let race = 'humanos';
  const el = $('setup');
  const rivalOpts = def => Array.from({ length: MAX_RIVALS }, (_, i) => i + 1).map(n => `<option ${n === def ? 'selected' : ''}>${n}</option>`).join('');
  el.innerHTML = `<div class="setup-box">
    <h1>DOMINIUM</h1><p class="sub">Da tribo à metrópole. Ninguém escolhe sua ideologia — ela nasce das suas escolhas.</p>
    <div class="races">${races.map(([id, R]) => `<button class="race ${id === race ? 'on' : ''}" data-race="${id}">
      <canvas width="16" height="16" data-sprite="${id}"></canvas><b>${R.nome}</b><small>${esc(R.traco)}</small></button>`).join('')}</div>
    <p class="race-desc" id="race-desc"></p>
    <div class="form">
      <label>Nome do povo <input id="f-nome" maxlength="28" placeholder="(automático)"></label>
      <label>Mapa <select id="f-size">${Object.entries(MAP_SIZES).map(([k, v]) => `<option value="${k}" ${k === 'medio' ? 'selected' : ''}>${v.nome} (${v.w}x${v.h})</option>`).join('')}</select></label>
      <label>Rivais <select id="f-opp">${rivalOpts(MAP_SIZES.medio.civs)}</select></label>
      <label>Semente <input id="f-seed" placeholder="aleatória"></label>
    </div>
    <button class="start" id="f-start">Começar</button>
    <p class="muted small">Arte provisória gerada por código (substituível pela sua pixel art em /assets)</p></div>`;
  const desc = () => { $('race-desc').textContent = RACES[race].desc; };
  el.querySelectorAll('canvas[data-sprite]').forEach(c => {
    const g = c.getContext('2d');
    g.imageSmoothingEnabled = false;
    g.drawImage(unitSprite('guerreiro', '#e0b040', c.dataset.sprite), 0, 0);
  });
  el.querySelectorAll('.race').forEach(b => b.addEventListener('click', () => {
    race = b.dataset.race;
    el.querySelectorAll('.race').forEach(x => x.classList.toggle('on', x === b));
    desc();
  }));
  $('f-size').addEventListener('change', () => { $('f-opp').innerHTML = rivalOpts(MAP_SIZES[$('f-size').value].civs); });
  desc();
  $('f-start').addEventListener('click', () => {
    const opts = { race, nome: $('f-nome').value, size: $('f-size').value, opponents: Number($('f-opp').value), seed: $('f-seed').value };
    el.classList.add('hidden');
    start(opts);
  });
}

// ------------------------------------------------------------ jogo
let app;
function start(opts) {
  const s = createGame(opts);
  const renderer = new Renderer($('map'), $('minimap'));
  app = {
    s, renderer, sel: null, overlay: {}, cityTab: 'unit',
    refresh, action, resolveEvent: onResolveEvent, answerProposal, diplomacy, gameOver, advisor, toast,
    openResources: () => openResources(app),
    goTo: (x, y) => { renderer.panTo(x, y); const c = cityAt(s, x, y); if (c && c.civ === s.playerId) select({ kind: 'city', id: c.id }); },
    trade: (k, q) => { const err = tradeMat(s, s.civs[s.playerId], k, q); refresh(); return err; },
  };
  window.__dominium = s; window.__app = app; // útil para depurar no console (F12)
  const p = s.civs[s.playerId];
  renderer.centerOn(p.start[0], p.start[1]);
  $('ui').classList.remove('hidden');
  computeMetrics(s, p);
  bindInput();
  const settler = unitsOf(s, s.playerId).find(u => u.type === 'colono');
  if (settler) select({ kind: 'unit', id: settler.id });
  refresh();
  info('O Começo', `<p class="ev">${yearOf(1)}. Seu povo, <b>${esc(p.nome)}</b>, não passa de um bando de ${RACES[p.race].nome.toLowerCase()} ao redor de uma fogueira.
    Há ${s.civs.length - 1} outros povos espalhados por este mundo.</p>
    <p><b>Siga o botão grande no canto inferior direito.</b> Ele sempre diz o que fazer: fundar, escolher produção, dar ordens às unidades e, por fim, passar o turno (<kbd>Enter</kbd>).</p>
    <p>Comece fundando sua capital com os <b>Colonos</b> (<kbd>B</kbd>). Clique direito no mapa para mover.</p>
    <p class="muted">Cada escolha em eventos empurra sua sociedade para um caminho — fé, razão, sangue, comércio... ou o Caos.</p>`);
  requestAnimationFrame(loop);
}

function loop() {
  const s = app.s, r = app.renderer;
  const sp = 12 + r.cam.zoom * 3;
  if (!modalOpen() && !isTyping() && !sceneOpen()) {
    let moved = false;
    if (keys.has('a') || keys.has('arrowleft')) { r.cam.x -= sp; moved = true; }
    if (keys.has('d') || keys.has('arrowright')) { r.cam.x += sp; moved = true; }
    if (keys.has('w') || keys.has('arrowup')) { r.cam.y -= sp; moved = true; }
    if (keys.has('s') || keys.has('arrowdown')) { r.cam.y += sp; moved = true; }
    if (moved) r.camTarget = null;
  }
  r.draw(s, app.overlay);
  requestAnimationFrame(loop);
}
const isTyping = () => ['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement?.tagName);

function selUnit() {
  if (app.sel?.kind !== 'unit') return null;
  return app.s.units.find(u => u.id === app.sel.id && !u.dead) || null;
}
function select(sel) {
  if (sel?.kind === 'city' && app.sel?.kind === 'city' && app.sel.id !== sel.id) app.cityTab = 'unit';
  app.sel = sel;
  refresh();
}

// dados dos banners das cidades do jogador (produção e crescimento)
function bannerInfo() {
  const s = app.s, p = s.civs[s.playerId];
  const m = new Map();
  for (const c of citiesOf(s, p.id)) {
    const y = cityYields(s, c);
    let icon = null, turns = '', prod = 0;
    if (c.queue) {
      icon = c.queue.kind === 'unit' ? unitSprite(c.queue.id, p.color, p.race) : buildingIcon(c.queue.id, BUILDINGS[c.queue.id]);
      const cost = itemCost(s, p, c.queue);
      turns = y.prod > 0 ? String(Math.max(1, Math.ceil((cost - c.prodStore) / y.prod))) : '∞';
      prod = c.prodStore / cost;
    }
    m.set(c.id, { icon, turns, idle: !c.queue, prod, grow: c.food / growthNeed(c) });
  }
  return m;
}

function refresh() {
  const s = app.s;
  const u = selUnit();
  const ov = { revealAll: app.overlay.revealAll };
  if (u) {
    ov.selUnit = u;
    if (u.civ === s.playerId && u.mov > 0) {
      ov.reach = reachable(s, u);
      if (isMilitary(u)) ov.attackables = N8.map(([dx, dy]) => [u.x + dx, u.y + dy]).filter(([x, y]) => {
        const tc = attackTargetCiv(s, u, x, y);
        return tc >= 0 && s.civs[s.playerId].diplo[tc] === 'guerra';
      });
    }
    if (u.path) ov.path = u.path;
  }
  if (app.sel?.kind === 'city') {
    ov.selCity = app.sel.id;
    const c = cityById(s, app.sel.id);
    if (c && c.civ === s.playerId) ov.workedTiles = cityYields(s, c).worked;
  }
  ov.banners = bannerInfo();
  app.overlay = ov;
  $('tip').style.display = 'none';
  renderTop(app); renderSide(app); renderUnitPanel(app); renderNotifs(app); renderAdvisor(app); renderActionButton(app);
  document.documentElement.style.setProperty('--top', `${$('topbar').offsetHeight + 6}px`);
  $('btn-scenes').textContent = scenesEnabled() ? '🎬' : '🎬✖';
  $('btn-scenes').title = `Cenas de batalha, duelo e espionagem: ${scenesEnabled() ? 'ligadas' : 'desligadas'}`;
}

// ------------------------------------------------------------ entrada
const keys = new Set();
function bindInput() {
  const cv = $('map'), r = app.renderer;
  let down = null, dragged = false;
  window.addEventListener('resize', () => r.resize());
  cv.addEventListener('mousedown', e => { if (e.button === 0 || e.button === 1) { down = { x: e.clientX, y: e.clientY, cx: r.cam.x, cy: r.cam.y }; dragged = false; } });
  window.addEventListener('mousemove', e => {
    mouse.x = e.clientX; mouse.y = e.clientY;
    const tip = $('tip');
    if (tip.style.display === 'block') { tip.style.left = `${e.clientX + 16}px`; tip.style.top = `${e.clientY + 16}px`; }
    if (down) {
      const dx = e.clientX - down.x, dy = e.clientY - down.y;
      if (Math.abs(dx) + Math.abs(dy) > 6) dragged = true;
      if (dragged) { r.camTarget = null; r.cam.x = down.cx - dx; r.cam.y = down.cy - dy; }
    }
    if (e.target === cv) {
      const [tx, ty] = r.screenToTile(e.clientX, e.clientY);
      if (!r.hover || r.hover[0] !== tx || r.hover[1] !== ty) { r.hover = [tx, ty]; onHover(tx, ty); }
    } else if ($('tip').style.display === 'block') $('tip').style.display = 'none';
  });
  window.addEventListener('mouseup', e => {
    if (down && !dragged && e.target === cv && e.button === 0) {
      const [tx, ty] = r.screenToTile(e.clientX, e.clientY);
      onClick(tx, ty);
    }
    down = null;
  });
  cv.addEventListener('contextmenu', e => {
    e.preventDefault();
    const [tx, ty] = r.screenToTile(e.clientX, e.clientY);
    onOrder(tx, ty);
  });
  cv.addEventListener('wheel', e => { e.preventDefault(); r.camTarget = null; r.setZoom(r.cam.zoom + (e.deltaY < 0 ? 1 : -1), e.clientX, e.clientY); }, { passive: false });
  $('minimap').addEventListener('click', e => {
    const rect = e.target.getBoundingClientRect();
    const sc = (r.mmScale || 2) * (rect.width / e.target.width);
    r.panTo((e.clientX - rect.left) / sc, (e.clientY - rect.top) / sc);
  });
  window.addEventListener('keydown', e => {
    if (isTyping()) return;
    const k = e.key.toLowerCase();
    keys.add(k);
    if (sceneOpen()) return;
    if (modalOpen()) { if (k === 'escape') { const x = document.querySelector('.modal .x'); x && x.click(); } return; }
    if (k === 'enter') { e.preventDefault(); e.shiftKey ? onEndTurn() : onAction(); }
    else if (k === ' ') { e.preventDefault(); action('skip'); }
    else if (k === 'n') nextUnit();
    else if (k === 'b') action('found');
    else if (k === 'f') action('fortify');
    else if (k === 'delete') action('disband');
    else if (k === 'escape') select(null);
    else if (k === 'f9') { app.overlay.revealAll = !app.overlay.revealAll; refresh(); }
    else if (k === '+' || k === '=') r.setZoom(r.cam.zoom + 1);
    else if (k === '-') r.setZoom(r.cam.zoom - 1);
  });
  window.addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));
  window.addEventListener('blur', () => keys.clear());
  $('btn-action').addEventListener('click', onAction);
  $('btn-force').addEventListener('click', onEndTurn);
  $('btn-diplo').addEventListener('click', () => openDiplomacy(app));
  $('btn-soc').addEventListener('click', () => openSociety(app));
  $('btn-log').addEventListener('click', () => openChronicle(app));
  $('btn-scenes').addEventListener('click', () => { setScenesEnabled(!scenesEnabled()); refresh(); toast(`Cenas ${scenesEnabled() ? 'ligadas' : 'desligadas'}.`); });
  $('btn-help').addEventListener('click', showHelp);
  $('btn-res').addEventListener('click', () => openResources(app));
}

function showHelp() {
  info('Como jogar', `
    <ol class="help">
      <li><b>Siga o botão de ação</b> (canto inferior direito, ou <kbd>Enter</kbd>). Ele leva você à próxima coisa que precisa de atenção — uma cidade sem produção, uma unidade sem ordens — e, quando não há mais nada, passa o turno.</li>
      <li><b>Funde cidades</b> com Colonos (<kbd>B</kbd>). Os banners mostram população, o que a cidade produz e em quantos turnos.</li>
      <li><b>Cidade:</b> clique nela para ver o rendimento de cada tile e escolher o que treinar ou construir (abas <i>Treinar</i> e <i>Construir</i>).</li>
      <li><b>Unidades:</b> clique esquerdo seleciona, <b>clique direito move ou ataca</b>. O painel no canto inferior esquerdo mostra as ações. <kbd>Espaço</kbd> pula, <kbd>F</kbd> fortifica.</li>
      <li><b>Combate:</b> passe o mouse sobre um inimigo para ver se a luta é vantajosa. A batalha aparece como cena.</li>
      <li><b>Materiais:</b> madeira, pedra e ferro pagam prédios e tropas. Trabalhadores constroem serrarias, pedreiras e minas. Falta algo? Botão <b>Recursos</b>.</li>
      <li><b>Eventos</b> moldam sua sociedade (Fé, Razão, Sangue, Caos...). Alguns viram <b>duelos</b>: golpe forte vence finta, finta vence defesa, defesa vence golpe forte.</li>
      <li><b>Notificações</b> aparecem acima do botão de ação; clique para ir até o lugar.</li>
    </ol>
    <p class="muted">Vitória: derrotar todos os povos, ou ter Pacto de Paz com todos os que restarem (Diplomacia). <kbd>Shift+Enter</kbd> passa o turno mesmo com pendências.</p>`);
}

function advisor(a) {
  const s = app.s;
  if (!a) return;
  const [kind, id] = a.split(':');
  if (kind === 'unit' || kind === 'city') {
    const obj = kind === 'unit' ? s.units.find(u => u.id === Number(id)) : cityById(s, Number(id));
    if (!obj) return;
    select({ kind, id: obj.id });
    app.renderer.panTo(obj.x, obj.y);
  } else if (kind === 'next') nextUnit();
  else if (kind === 'soc') openSociety(app);
  else if (kind === 'res') openResources(app);
}

// ------------------------------------------------------------ fluxo de turno estilo Civ
function onAction() {
  if (modalOpen() || sceneOpen() || app.s.over) return;
  const a = pendingAction(app.s);
  if (a.kind === 'city') { app.cityTab = 'unit'; select({ kind: 'city', id: a.city.id }); app.renderer.panTo(a.city.x, a.city.y); }
  else if (a.kind === 'unit') { select({ kind: 'unit', id: a.unit.id }); app.renderer.panTo(a.unit.x, a.unit.y); }
  else onEndTurn();
}
// depois de uma ordem que esgota a unidade, pula para a próxima pendência (como no Civ)
function autoAdvance() {
  const u = selUnit();
  if (u && u.civ === app.s.playerId && (u.mov > 0 && !u.fortified && !u.work)) return;
  const a = pendingAction(app.s);
  if (a.kind === 'unit') { select({ kind: 'unit', id: a.unit.id }); app.renderer.panTo(a.unit.x, a.unit.y); }
  else if (a.kind === 'city') { select({ kind: 'city', id: a.city.id }); app.renderer.panTo(a.city.x, a.city.y); }
  else if (u) select(null);
}

// dica que segue o cursor dizendo o que o clique vai fazer
function onHover(tx, ty) {
  const u = selUnit(), s = app.s;
  const tip = $('tip');
  tip.style.display = 'none';
  const t = tileAt(s, tx, ty);
  if (!t) return;
  let html = null, cls = '';
  if (u && u.civ === s.playerId) {
    const tc = attackTargetCiv(s, u, tx, ty);
    const p = s.civs[s.playerId];
    if (tc >= 0 && isMilitary(u) && s.vis[ty * s.w + tx] === 2) {
      const pv = previewAttack(s, u, tx, ty);
      const r = pv.atk / Math.max(0.1, pv.def);
      const [lbl, c] = pv.def === 0 ? ['alvo indefeso', 'good'] : r >= 1.3 ? ['vantagem', 'good'] : r >= 0.85 ? ['equilibrado', ''] : ['arriscado', 'bad'];
      html = `<b>⚔ Atacar ${esc(s.civs[tc].nome)}</b> — <span class="${c}">${lbl}</span>
        <br><small>dano causado ~${Math.round(pv.dD)} · sofrido ~${Math.round(pv.dA)}</small>
        ${p.diplo[tc] !== 'guerra' ? '<br><span class="warn">exige declarar guerra</span>' : ''}
        ${dist(u.x, u.y, tx, ty) > 1 ? '<br><small>vai se aproximar antes</small>' : ''}<br><small class="muted">clique direito</small>`;
      cls = 'atk';
      app.overlay.path = null;
    } else if ((u.mov > 0 || u.path) && !(tx === u.x && ty === u.y)) {
      const path = findPath(s, u, tx, ty);
      app.overlay.path = path || null;
      if (!path) { html = '✖ Não dá para ir até lá'; cls = 'bad'; }
      else {
        const civ = s.civs[u.civ], max = UNITS[u.type].mov;
        let rem = u.mov, turns = 1;
        for (const [x, y] of path) { if (rem <= 0) { turns++; rem = max; } rem = Math.max(0, rem - moveCost(civ, tileAt(s, x, y))); }
        html = `➜ Mover${turns > 1 ? ` · <b>${turns} turnos</b>` : ' · este turno'}<br><small class="muted">clique direito</small>`;
        cls = 'move';
      }
    }
  } else {
    const mine = unitsAt(s, tx, ty).filter(v => v.civ === s.playerId);
    const c = cityAt(s, tx, ty);
    if (mine.length) html = `Clique para selecionar ${esc(unitName(s, mine[0]))}`;
    else if (c && c.civ === s.playerId) html = `Clique para abrir ${esc(c.nome)}`;
  }
  if (!html) return;
  tip.innerHTML = html;
  tip.className = cls;
  tip.style.left = `${mouse.x + 16}px`; tip.style.top = `${mouse.y + 16}px`;
  tip.style.display = 'block';
}

function onClick(x, y) {
  const s = app.s;
  if (!tileAt(s, x, y)) return;
  const visible = s.vis[y * s.w + x] === 2 || app.overlay.revealAll;
  const here = unitsAt(s, x, y);
  const mine = here.filter(u => u.civ === s.playerId);
  const cur = selUnit();
  const c = cityAt(s, x, y);
  // clicar na própria cidade abre a cidade; clicar de novo alterna para as unidades dela
  if (c && c.civ === s.playerId && (!cur || !mine.includes(cur)) && app.sel?.kind !== 'city') return select({ kind: 'city', id: c.id });
  if (mine.length) {
    if (cur && mine.includes(cur)) {
      const i = mine.indexOf(cur);
      if (i === mine.length - 1 && c && c.civ === s.playerId) return select({ kind: 'city', id: c.id });
      return select({ kind: 'unit', id: mine[(i + 1) % mine.length].id });
    }
    const pick = mine.find(u => u.mov > 0 && !u.fortified) || mine[0];
    return select({ kind: 'unit', id: pick.id });
  }
  if (c && (s.vis[y * s.w + x] || app.overlay.revealAll)) return select({ kind: 'city', id: c.id });
  if (here.length && visible) return select({ kind: 'unit', id: here[0].id });
  select({ kind: 'tile', x, y });
}

async function onOrder(x, y) {
  const s = app.s, u = selUnit();
  if (!u || u.civ !== s.playerId || modalOpen() || sceneOpen()) return;
  if (!tileAt(s, x, y) || (u.x === x && u.y === y)) return;
  const p = s.civs[s.playerId];
  const tc = attackTargetCiv(s, u, x, y);
  if (tc >= 0) {
    if (!isMilitary(u)) return toast('Esta unidade não pode atacar.');
    if (dist(u.x, u.y, x, y) > 1) {
      const path = findPath(s, u, x, y, true);
      if (!path) return toast('Sem caminho até o alvo.');
      path.pop();
      u.path = path; stepAlong(s, u); u.path = null;
      if (dist(u.x, u.y, x, y) > 1 || u.mov <= 0) return afterAction(true);
    }
    if (u.mov <= 0) return toast('Sem movimento restante.');
    if (p.diplo[tc] !== 'guerra') {
      const st = p.diplo[tc];
      const i = await choice('Declarar Guerra?', `Atacar significa declarar guerra a ${s.civs[tc].nome}.${st === 'pacto' || st === 'tregua' ? ` Vocês têm ${STATUS_LABEL[st].toLowerCase()} — quebrá-lo(a) é uma traição que todos verão.` : ''}`,
        [{ label: 'Declarar guerra e atacar' }, { label: 'Cancelar' }]);
      if (i !== 0) return;
      declareWar(s, p, s.civs[tc]);
    }
    $('tip').style.display = 'none';
    const r = attack(s, u, x, y);
    if (r?.battle && scenesEnabled()) await playBattle(s, r.battle);
    return afterAction(true);
  }
  const path = findPath(s, u, x, y);
  if (!path) return toast('Não há caminho até lá.');
  u.path = path; u.fortified = false; u.sleep = false;
  stepAlong(s, u);
  afterAction(true);
}

async function afterAction(advance = false) {
  const s = app.s;
  purgeDead(s);
  for (const c of s.civs) checkElimination(s, c, null);
  updateVisibility(s);
  computeMetrics(s, s.civs[s.playerId]);
  checkVictory(s);
  if (app.sel?.kind === 'unit' && !selUnit()) app.sel = null;
  refresh();
  await processQueue(app);
  if (advance) setTimeout(autoAdvance, 350); // deixa a animação de movimento aparecer
}

function nextUnit(quiet = false) {
  const s = app.s;
  const list = waitingUnits(s);
  if (!list.length) { if (!quiet) toast('Nenhuma unidade aguardando ordens.'); else refresh(); return; }
  const cur = selUnit();
  const i = cur ? list.indexOf(cur) : -1;
  const u = list[(i + 1) % list.length];
  select({ kind: 'unit', id: u.id });
  app.renderer.panTo(u.x, u.y);
}

async function onEndTurn() {
  const s = app.s;
  if (modalOpen() || sceneOpen() || s.over) return;
  $('btn-action').disabled = true;
  $('btn-action').innerHTML = '<b>Os outros povos jogam...</b>';
  await new Promise(r => setTimeout(r, 20));
  endTurn(s);
  $('btn-action').disabled = false;
  for (const u of unitsOf(s, s.playerId)) u.sleep = false;
  if (app.sel?.kind === 'unit' && !selUnit()) app.sel = null;
  refresh();
  await processQueue(app);
  if (s.over) return gameOver();
  // começa o turno já na primeira pendência
  const a = pendingAction(s);
  if (a.kind === 'unit') { select({ kind: 'unit', id: a.unit.id }); app.renderer.panTo(a.unit.x, a.unit.y); }
  else if (a.kind === 'city') { select({ kind: 'city', id: a.city.id }); app.renderer.panTo(a.city.x, a.city.y); }
}

// ------------------------------------------------------------ ações dos painéis
async function action(act, data = {}) {
  const s = app.s, p = s.civs[s.playerId];
  const u = selUnit();
  const city = app.sel?.kind === 'city' ? cityById(s, app.sel.id) : null;
  switch (act) {
    case 'found': {
      if (!u || u.civ !== p.id || u.type !== 'colono') return;
      const err = canFound(s, u);
      if (err) return toast(err);
      const c = foundCity(s, p.id, u.x, u.y);
      killUnit(s, u);
      app.cityTab = 'unit';
      select({ kind: 'city', id: c.id });
      return afterAction();
    }
    case 'fortify':
      if (u && u.civ === p.id && isMilitary(u)) { u.fortified = !u.fortified; if (u.fortified) { u.path = null; refresh(); return autoAdvance(); } }
      break;
    case 'skip': if (u && u.civ === p.id) { u.sleep = true; refresh(); return autoAdvance(); } break;
    case 'cancelpath': if (u) u.path = null; break;
    case 'selunit': select({ kind: 'unit', id: Number(data.id) }); return;
    case 'close': select(null); return;
    case 'disband': {
      if (!u || u.civ !== p.id) return;
      const i = await choice('Dispensar unidade?', `${unitName(s, u)} será dispensada para sempre.`, [{ label: 'Dispensar' }, { label: 'Cancelar' }]);
      if (i === 0) { killUnit(s, u); app.sel = null; return afterAction(true); }
      return;
    }
    case 'build': {
      if (!city || city.civ !== p.id) return;
      const wasIdle = !city.queue;
      city.queue = { kind: data.kind, id: data.id };
      city.blocked = false;
      refresh();
      // como no Civ: escolheu a produção de uma cidade parada, vai para a próxima pendência
      if (wasIdle) {
        const a = pendingAction(s);
        if (a.kind === 'city') { select({ kind: 'city', id: a.city.id }); app.renderer.panTo(a.city.x, a.city.y); }
        else if (a.kind === 'unit') setTimeout(() => { select({ kind: 'unit', id: a.unit.id }); app.renderer.panTo(a.unit.x, a.unit.y); }, 500);
      }
      return;
    }
    case 'buy': if (city && city.queue) { if (!buyItem(s, p, city)) toast('Não foi possível comprar (ouro ou material insuficiente, ou cidade pequena demais para colonos).'); } break;
    case 'op': {
      if (!u || u.type !== 'agente' || u.mov <= 0) return;
      const c = cityById(s, Number(data.city));
      if (!c) return;
      const target = s.civs[c.civ];
      const res = secretOp(s, p, target, data.op, c, u);
      if (!u.dead) u.mov = 0;
      if (scenesEnabled()) await playSpy(s, { civ: p, target, op: data.op, city: c, res });
      else await info(res.ok ? 'Operação bem-sucedida' : 'Operação fracassou', `<p class="ev">${esc(res.msg)}</p>`);
      return afterAction(true);
    }
    case 'diplo': openDiplomacy(app); return;
    case 'resources': openResources(app); return;
    case 'improve': {
      if (!u || u.type !== 'trabalhador' || u.civ !== p.id) return;
      if (!improvementOptions(s, u).includes(data.imp)) return;
      if (u.mov <= 0) return toast('Sem movimento neste turno. Tente no próximo.');
      startImprovement(s, u, data.imp);
      refresh();
      return autoAdvance();
    }
    case 'cancelwork': if (u?.work) u.work = null; break;
    case 'pillage': if (u && canPillage(s, u)) { pillage(s, u); return afterAction(true); } return;
  }
  refresh();
}

function onResolveEvent(evId, i, ctx) {
  const s = app.s;
  resolveEvent(s, s.civs[s.playerId], evId, i, ctx);
  purgeDead(s);
  updateVisibility(s);
  computeMetrics(s, s.civs[s.playerId]);
}
function answerProposal(q, yes) {
  const s = app.s, p = s.civs[s.playerId], from = s.civs[q.from];
  if (yes) q.kind === 'tregua' ? makeTruce(s, from, p) : makePact(s, from, p);
  else from.rel[p.id] = clamp(from.rel[p.id] - 5, -100, 100);
  checkVictory(s);
}
async function diplomacy(kind, civId) {
  const s = app.s, p = s.civs[s.playerId], o = s.civs[civId];
  if (kind === 'guerra') {
    const st = p.diplo[civId];
    const i = await choice('Declarar Guerra?', `Declarar guerra a ${o.nome}?${st === 'pacto' || st === 'tregua' ? ' Quebrar um acordo é uma traição: todos os povos confiarão menos em vocês.' : ''}`,
      [{ label: 'Guerra!' }, { label: 'Cancelar' }]);
    if (i === 0) declareWar(s, p, o);
  } else if (kind === 'tregua') {
    if (aiAcceptsTruce(s, o, p)) { makeTruce(s, p, o); await info('Trégua aceita', `<p>${esc(o.nome)} aceitou uma trégua de 12 turnos.</p>`); }
    else await info('Trégua recusada', `<p>${esc(o.nome)} recusou. ${(o.warTurns[p.id] || 0) < 4 ? 'A guerra mal começou.' : 'Eles acham que estão vencendo.'}</p>`);
  } else if (kind === 'pacto') {
    if (aiAcceptsPact(s, o, p)) { makePact(s, p, o); await info('Pacto selado', `<p>${esc(o.nome)} aceitou um pacto de paz permanente.</p>`); }
    else await info('Pacto recusado', `<p>${esc(o.nome)} recusou. ${o.rel[p.id] < 50 ? 'Eles não confiam o bastante em vocês (precisa de relação Amigável).' : 'Suas ideologias são incompatíveis.'}</p>`);
  } else if (kind === 'presente') {
    if (giveGift(s, p, o, 30)) toast(`Presente enviado a ${o.nome}.`);
  }
  computeMetrics(s, p);
  checkVictory(s);
  refresh();
  if (s.over) gameOver();
}
function gameOver() {
  if (app.endShown) return;
  app.endShown = true;
  showEnd(app);
}

let toastTimer;
function toast(msg) {
  const t = $('toast');
  t.textContent = msg; t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), 2200);
}

loadAssets().then(setupScreen);
