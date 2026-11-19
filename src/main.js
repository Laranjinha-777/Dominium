// Ponto de entrada: tela inicial, entrada do jogador e cola entre regras e interface.
import { RACES, MAP_SIZES, UNITS } from './data.js';
import {
  createGame, unitsAt, unitsOf, citiesOf, cityAt, cityById, tileAt, dist, isMilitary, reachable, findPath, stepAlong,
  attack, attackTargetCiv, canFound, foundCity, killUnit, purgeDead, checkElimination, updateVisibility, checkVictory,
  resolveEvent, declareWar, makeTruce, makePact, aiAcceptsTruce, aiAcceptsPact, giveGift, secretOp, buyItem,
  cityYields, previewAttack, unitName, N8, clamp, STATUS_LABEL, computeMetrics, moveCost,
  tradeMat, startImprovement, pillage, canPillage, improvementOptions,
} from './game.js';
import { endTurn } from './turn.js';
import { Renderer } from './render.js';
import { loadAssets, unitSprite } from './sprites.js';
import {
  renderTop, renderSide, renderFeed, renderAdvisor, processQueue, openSociety, openResources, openDiplomacy, openChronicle, showEnd,
  modal, modalOpen, choice, info, esc,
} from './ui.js';
import { playBattle, playSpy, scenesEnabled, setScenesEnabled } from './scenes.js';

const sceneOpen = () => !!document.querySelector('.scene-back');
const mouse = { x: 0, y: 0 };

const $ = id => document.getElementById(id);

// ------------------------------------------------------------ tela inicial
function setupScreen() {
  const races = Object.entries(RACES);
  let race = 'humanos';
  const el = $('setup');
  el.innerHTML = `<div class="setup-box">
    <h1>DOMINIUM</h1><p class="sub">Da tribo à metrópole. Ninguém escolhe sua ideologia — ela nasce das suas escolhas.</p>
    <div class="races">${races.map(([id, R]) => `<button class="race ${id === race ? 'on' : ''}" data-race="${id}">
      <canvas width="16" height="16" data-sprite="${id}"></canvas><b>${R.nome}</b><small>${esc(R.traco)}</small></button>`).join('')}</div>
    <p class="race-desc" id="race-desc"></p>
    <div class="form">
      <label>Nome do povo <input id="f-nome" maxlength="28" placeholder="(automático)"></label>
      <label>Mapa <select id="f-size">${Object.entries(MAP_SIZES).map(([k, v]) => `<option value="${k}" ${k === 'medio' ? 'selected' : ''}>${v.nome} (${v.w}x${v.h})</option>`).join('')}</select></label>
      <label>Rivais <select id="f-opp">${[1, 2, 3, 4, 5].map(n => `<option ${n === 4 ? 'selected' : ''}>${n}</option>`).join('')}</select></label>
      <label>Semente <input id="f-seed" placeholder="aleatória"></label>
    </div>
    <button class="start" id="f-start">Começar</button>
    <p class="muted small">Protótipo · arte provisória gerada por código (substituível pela sua pixel art em /assets)</p></div>`;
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
    s, renderer, sel: null, overlay: {}, confirmedIdleTurn: -1,
    refresh, action, resolveEvent: onResolveEvent, answerProposal, diplomacy, gameOver, advisor, toast,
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
  info('O Começo', `<p class="ev">Seu povo, <b>${esc(p.nome)}</b>, não passa de um bando de ${RACES[p.race].nome.toLowerCase()} ao redor de uma fogueira.</p>
    <p>Funde sua primeira cidade com os <b>colonos</b> (tecla <kbd>B</kbd>). Explore, cresça e enfrente os eventos: cada escolha empurra sua sociedade para um caminho — fé, razão, sangue, comércio... ou o Caos.</p>
    <p class="muted">Vitória: derrotar todos os outros povos, ou firmar Pactos de Paz com todos os que restarem.</p>
    <p class="muted">Perdido? O <b>Conselheiro</b> no canto superior esquerdo mostra o próximo passo, e o botão <b>?</b> explica tudo.</p>`);
  requestAnimationFrame(loop);
}

function loop() {
  const s = app.s, r = app.renderer;
  const sp = 12 + r.cam.zoom * 3;
  if (!modalOpen() && !isTyping()) {
    if (keys.has('a') || keys.has('arrowleft')) r.cam.x -= sp;
    if (keys.has('d') || keys.has('arrowright')) r.cam.x += sp;
    if (keys.has('w') || keys.has('arrowup')) r.cam.y -= sp;
    if (keys.has('s') || keys.has('arrowdown')) r.cam.y += sp;
  }
  r.draw(s, app.overlay);
  requestAnimationFrame(loop);
}
const isTyping = () => ['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement?.tagName);

function selUnit() {
  if (app.sel?.kind !== 'unit') return null;
  return app.s.units.find(u => u.id === app.sel.id && !u.dead) || null;
}
function select(sel) { app.sel = sel; refresh(); }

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
  app.overlay = ov;
  $('tip').style.display = 'none';
  renderTop(app); renderSide(app); renderFeed(app); renderAdvisor(app);
  document.documentElement.style.setProperty('--top', `${$('topbar').offsetHeight + 8}px`);
  $('btn-scenes').textContent = `Cenas: ${scenesEnabled() ? 'ligadas' : 'desligadas'}`;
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
      if (dragged) { r.cam.x = down.cx - dx; r.cam.y = down.cy - dy; }
    }
    if (e.target === cv) {
      const [tx, ty] = r.screenToTile(e.clientX, e.clientY);
      if (!r.hover || r.hover[0] !== tx || r.hover[1] !== ty) { r.hover = [tx, ty]; onHover(tx, ty); }
    }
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
  cv.addEventListener('wheel', e => { e.preventDefault(); r.setZoom(r.cam.zoom + (e.deltaY < 0 ? 1 : -1), e.clientX, e.clientY); }, { passive: false });
  $('minimap').addEventListener('click', e => {
    const rect = e.target.getBoundingClientRect();
    const sc = r.mmScale || 2;
    r.centerOn((e.clientX - rect.left) / sc, (e.clientY - rect.top) / sc);
  });
  window.addEventListener('keydown', e => {
    if (isTyping()) return;
    const k = e.key.toLowerCase();
    keys.add(k);
    if (sceneOpen()) return;
    if (modalOpen()) { if (k === 'escape') { const x = document.querySelector('.modal .x'); x && x.click(); } return; }
    if (k === 'enter') onEndTurn();
    else if (k === 'n') nextUnit();
    else if (k === 'b') action('found');
    else if (k === 'f') action('fortify');
    else if (k === 'escape') select(null);
    else if (k === 'f9') { app.overlay.revealAll = !app.overlay.revealAll; refresh(); }
    else if (k === '+' || k === '=') r.setZoom(r.cam.zoom + 1);
    else if (k === '-') r.setZoom(r.cam.zoom - 1);
  });
  window.addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));
  window.addEventListener('blur', () => keys.clear());
  $('btn-end').addEventListener('click', onEndTurn);
  $('btn-diplo').addEventListener('click', () => openDiplomacy(app));
  $('btn-soc').addEventListener('click', () => openSociety(app));
  $('btn-log').addEventListener('click', () => openChronicle(app));
  $('btn-next').addEventListener('click', () => nextUnit());
  $('btn-scenes').addEventListener('click', () => { setScenesEnabled(!scenesEnabled()); refresh(); });
  $('btn-help').addEventListener('click', showHelp);
  $('btn-res').addEventListener('click', () => openResources(app));
}

function showHelp() {
  info('Como jogar', `
    <ol class="help">
      <li><b>Funde cidades.</b> Selecione os Colonos e aperte <kbd>B</kbd>.</li>
      <li><b>Escolha a produção.</b> Clique numa cidade: treine unidades ou construa prédios. Cidades paradas mostram um <b style="color:#ffcc00">!</b>.</li>
      <li><b>Mova com o clique direito.</b> A área clara mostra até onde a unidade vai neste turno; o cursor diz quantos turnos leva.</li>
      <li><b>Ataque com o clique direito</b> num inimigo. O cursor mostra se a luta é vantajosa, equilibrada ou arriscada. A batalha aparece como uma cena.</li>
      <li><b>Responda aos eventos.</b> Cada escolha empurra sua sociedade para um caminho (Fé, Razão, Sangue, Caos...). Alguns viram <b>duelos</b> que você luta de verdade: golpe forte vence finta, finta vence defesa, defesa vence golpe forte. Observe o que o inimigo faz antes — mas ele pode blefar.</li>
      <li><b>Junte materiais.</b> Madeira, pedra e ferro pagam prédios e tropas. Treine <b>Trabalhadores</b> e construa serrarias, pedreiras e minas. Falta algo? Compre no painel <b>Recursos</b>.</li>
      <li><b>Espione</b> com Agentes (era Chefatura): leve-os perto de uma cidade estrangeira para assassinar, sabotar ou incitar revolta.</li>
      <li><b>Aperte Enter</b> para passar o turno. O <b>Conselheiro</b> (canto superior esquerdo) sempre diz o próximo passo.</li>
    </ol>
    <p class="muted">Vitória: derrotar todos os povos, ou ter Pacto de Paz com todos os que restarem (botão Diplomacia).</p>`);
}

function advisor(a) {
  const s = app.s;
  if (!a) return;
  const [kind, id] = a.split(':');
  if (kind === 'unit' || kind === 'city') {
    const obj = kind === 'unit' ? s.units.find(u => u.id === Number(id)) : cityById(s, Number(id));
    if (!obj) return;
    select({ kind, id: obj.id });
    app.renderer.centerOn(obj.x, obj.y);
  } else if (kind === 'next') nextUnit();
  else if (kind === 'soc') openSociety(app);
  else if (kind === 'res') openResources(app);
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
  if (mine.length) {
    if (cur && mine.includes(cur)) {
      const c = cityAt(s, x, y);
      const i = mine.indexOf(cur);
      if (i === mine.length - 1 && c && c.civ === s.playerId) return select({ kind: 'city', id: c.id });
      return select({ kind: 'unit', id: mine[(i + 1) % mine.length].id });
    }
    const pick = mine.find(u => u.mov > 0 && !u.fortified) || mine[0];
    return select({ kind: 'unit', id: pick.id });
  }
  const c = cityAt(s, x, y);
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
      // aproxima-se e ataca se sobrar movimento
      const path = findPath(s, u, x, y, true);
      if (!path) return toast('Sem caminho até o alvo.');
      path.pop();
      u.path = path; stepAlong(s, u); u.path = null;
      if (dist(u.x, u.y, x, y) > 1 || u.mov <= 0) return afterAction();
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
    return afterAction();
  }
  const path = findPath(s, u, x, y);
  if (!path) return toast('Não há caminho até lá.');
  u.path = path; u.fortified = false;
  stepAlong(s, u);
  afterAction();
}

async function afterAction() {
  const s = app.s;
  purgeDead(s);
  for (const c of s.civs) checkElimination(s, c, null);
  updateVisibility(s);
  computeMetrics(s, s.civs[s.playerId]);
  checkVictory(s);
  if (app.sel?.kind === 'unit' && !selUnit()) app.sel = null;
  refresh();
  await processQueue(app);
}

function nextUnit(quiet = false) {
  const s = app.s;
  const list = unitsOf(s, s.playerId).filter(u => u.mov > 0 && !u.fortified && !u.path);
  if (!list.length) { if (!quiet) toast('Nenhuma unidade aguardando ordens.'); else refresh(); return; }
  const cur = selUnit();
  const i = cur ? list.indexOf(cur) : -1;
  const u = list[(i + 1) % list.length];
  select({ kind: 'unit', id: u.id });
  app.renderer.centerOn(u.x, u.y);
}

async function onEndTurn() {
  const s = app.s;
  if (modalOpen() || sceneOpen() || s.over) return;
  const idle = citiesOf(s, s.playerId).filter(c => !c.queue);
  if (idle.length && app.confirmedIdleTurn !== s.turn) {
    const i = await choice('Cidades ociosas', `${idle.map(c => c.nome).join(', ')} não está(ão) produzindo nada (a produção vira só 50% em ouro).`,
      [{ label: 'Escolher produção' }, { label: 'Encerrar turno mesmo assim' }]);
    if (i === 0) { select({ kind: 'city', id: idle[0].id }); app.renderer.centerOn(idle[0].x, idle[0].y); return; }
    app.confirmedIdleTurn = s.turn;
  }
  $('btn-end').disabled = true;
  await new Promise(r => setTimeout(r, 10));
  endTurn(s);
  $('btn-end').disabled = false;
  if (app.sel?.kind === 'unit' && !selUnit()) app.sel = null;
  refresh();
  await processQueue(app);
  if (s.over) gameOver();
}

// ------------------------------------------------------------ ações do painel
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
      select({ kind: 'city', id: c.id });
      return afterAction();
    }
    case 'fortify': if (u && u.civ === p.id && isMilitary(u)) { u.fortified = !u.fortified; if (u.fortified) u.path = null; } break;
    case 'skip': if (u && u.civ === p.id) { u.mov = 0; nextUnit(); } break;
    case 'cancelpath': if (u) u.path = null; break;
    case 'selunit': select({ kind: 'unit', id: Number(data.id) }); return;
    case 'disband': {
      if (!u || u.civ !== p.id) return;
      const i = await choice('Dispensar unidade?', `${unitName(s, u)} será dispensada para sempre.`, [{ label: 'Dispensar' }, { label: 'Cancelar' }]);
      if (i === 0) { killUnit(s, u); app.sel = null; return afterAction(); }
      return;
    }
    case 'build': if (city && city.civ === p.id) city.queue = { kind: data.kind, id: data.id }; break;
    case 'buy': if (city && city.queue) { if (!buyItem(s, p, city)) toast('Não foi possível comprar (ouro insuficiente ou cidade pequena demais para colonos).'); } break;
    case 'op': {
      if (!u || u.type !== 'agente' || u.mov <= 0) return;
      const c = cityById(s, Number(data.city));
      if (!c) return;
      const target = s.civs[c.civ];
      const res = secretOp(s, p, target, data.op, c, u);
      if (!u.dead) u.mov = 0;
      if (scenesEnabled()) await playSpy(s, { civ: p, target, op: data.op, city: c, res });
      else await info(res.ok ? 'Operação bem-sucedida' : 'Operação fracassou', `<p class="ev">${esc(res.msg)}</p>`);
      return afterAction();
    }
    case 'diplo': openDiplomacy(app); return;
    case 'resources': openResources(app); return;
    case 'improve': {
      if (!u || u.type !== 'trabalhador' || u.civ !== p.id) return;
      if (!improvementOptions(s, u).includes(data.imp)) return;
      if (u.mov <= 0) return toast('Sem movimento neste turno. Tente no próximo.');
      startImprovement(s, u, data.imp);
      nextUnit(true);
      break;
    }
    case 'cancelwork': if (u?.work) u.work = null; break;
    case 'pillage': if (u && canPillage(s, u)) { pillage(s, u); return afterAction(); } return;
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
