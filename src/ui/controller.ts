// =====================================================================
//  CONTROLLER DO RTS — laço em tempo real, mouse e teclado no estilo
//  Age of Empires/StarCraft, comandos da interface e fila de eventos.
// =====================================================================
import { RACES, AXES, EVENT_BY_ID } from './data';
import { UNITS, BUILDINGS } from './data';
import {
  createRTS, step, DT, smartCommand, cmdMove, cmdStop, cmdBuild, cmdTrain, cmdResearch, cmdCancel, cmdRally, cmdDelete,
  canPlace, buildReqMissing, eventOptions, resolveEvent, fillText, duelOdds, declareWar, makeTruce, aiAcceptsTruce, aiAcceptsPact,
  tribute, trade, center, tileAt, cmdGather,
} from '../rts/sim.js';
import { aiTick } from '../rts/ai.js';
import { isDevName, enableDev, devTick, devCanPlace, devBuild, devSpawn } from '../rts/dev.js';
import { RTSRenderer } from '../render/rtsRender.js';
import { playDuel, setScenesEnabled } from '../render/scenes.js';
import { useUI, bump, getS, openModal, modalOpen, ask, inform, toast, type Choice, type Ent, type DevTool } from './store';

export const esc = (v: unknown) => String(v).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]!));
const sceneOpen = () => !!document.querySelector('.scene-back');
const isTyping = () => ['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement?.tagName || '');

let R: any = null;
let acc = 0, last = 0, lastBump = 0;
let reveal = false;
let grid = false; // grade isométrica (G)
let lastAlertToast = 0;
let lastAlert: [number, number] | null = null;
// alguém atacou suas coisas: aviso (no máximo um a cada 15 s); o minimapa pisca no lugar
const onAlert = (x: number, y: number) => {
  lastAlert = [x, y];
  const now = performance.now();
  if (now - lastAlertToast < 15000) return;
  lastAlertToast = now;
  toast('Você está sendo atacado! Aperte Backspace para ir até lá.');
};
let box: any = null;
let busyQueue = false;
let endShown = false;
const markers: any[] = [];
const groups: Record<string, number[]> = {};
const mouse = { x: 0, y: 0, wx: 0, wy: 0, inMap: false };
const keys = new Set<string>();

export interface StartOpts { race: string; nome: string; size: string; opponents: number; seed: string; todas?: boolean }

// ------------------------------------------------------------ início
export function startGame(opts: StartOpts, canvas: HTMLCanvasElement, minimap: HTMLCanvasElement) {
  // nome secreto no "Nome do povo": a partida começa no modo dev (e o povo ganha um nome automático)
  const dev = isDevName(opts.nome);
  const s: any = createRTS(dev ? { ...opts, nome: '' } : opts);
  if (dev) enableDev(s);
  (window as any).__dominium = s; // útil para depurar no console (F12)
  R = new RTSRenderer(canvas, minimap);
  (window as any).__R = R;
  useUI.setState({ s, sel: [] });
  const p = s.players[s.playerId];
  R.centerOn(p.start[0] + 0.5, p.start[1] + 0.5);
  bindInput(canvas, minimap);
  last = performance.now();
  requestAnimationFrame(loop);
  if (dev) { toast('Modo dev ligado (F8 abre e fecha o painel).'); return; }
  inform('O Começo', `<p class="ev">Seu povo, <b>${esc(p.nome)}</b> (${RACES[p.race].nome}), acaba de erguer seu primeiro Centro da Vila. Há ${s.players.length - 1} outro(s) povo(s) neste mundo — e todos já estão em guerra.</p>
    <ol class="help">
      <li><b>Selecione aldeões</b> (clique ou arraste uma caixa) e <b>clique direito</b> em frutas, árvores, ouro ou pedra para coletar.</li>
      <li>Clique no <b>Centro da Vila</b> (<kbd>H</kbd>) e treine aldeões (<kbd>Q</kbd>). Construa <b>Casas</b> para aumentar a população.</li>
      <li>Com aldeões selecionados, os <b>prédios</b> aparecem no painel de baixo, à direita. Escolha um e clique no mapa para posicionar.</li>
      <li>Avance de <b>idade</b> no Centro da Vila para liberar exércitos melhores. Monte um exército e destrua os inimigos.</li>
    </ol>
    <p class="muted">O jogo pausa enquanto há janelas abertas. <kbd>P</kbd> pausa, <kbd>+</kbd>/<kbd>-</kbd> mudam a velocidade, <kbd>.</kbd> acha aldeão parado, <kbd>Ctrl+1..9</kbd> cria grupos.</p>`);
}

function loop(now: number) {
  const s = getS();
  const st = useUI.getState();
  const dt = Math.min(0.25, (now - last) / 1000);
  last = now;
  const frozen = st.paused || modalOpen() || sceneOpen() || !!s.over;
  if (!frozen) {
    acc += dt * st.speed;
    let n = 0;
    while (acc >= DT && n < 12) { step(s, s.dev?.iaParada ? null : aiTick); if (s.dev) devTick(s); acc -= DT; n++; }
    if (n >= 12) acc = 0;
    if (s.queue.length && !busyQueue) processQueue();
  }
  if (s.over && !endShown) { endShown = true; openModal('end'); }
  edgePan(dt);
  const ghost = !mouse.inMap ? null : st.placing ? ghostAt(st.placing) : st.devTool?.kind === 'b' ? devGhost(st.devTool) : null;
  R.draw(s, { sel: new Set(st.sel), box, ghost, reveal, alpha: frozen ? 1 : acc / DT, markers, hover: mouse.inMap ? { x: mouse.x, y: mouse.y } : null, alt: keys.has('alt'), grid, onAlert });
  if (now - lastBump > 150) { lastBump = now; pruneSel(); bump(); }
  requestAnimationFrame(loop);
}

function ghostAt(type: string) {
  const s = getS(), B = BUILDINGS[type];
  const x = Math.floor(mouse.wx - B.size / 2 + 0.5), y = Math.floor(mouse.wy - B.size / 2 + 0.5);
  return { type, x, y, ok: !canPlace(s, s.playerId, type, x, y) };
}

// ------------------------------------------------------------ modo dev (src/rts/dev.js)
function devGhost(tool: DevTool) {
  const B = BUILDINGS[tool.type];
  const x = Math.floor(mouse.wx - B.size / 2 + 0.5), y = Math.floor(mouse.wy - B.size / 2 + 0.5);
  return { type: tool.type, x, y, ok: !devCanPlace(getS(), tool.type, x, y), owner: tool.owner };
}
// clique com a ferramenta na mão: cria e continua com ela (botão direito ou Esc solta)
function devDrop(tool: DevTool) {
  const s = getS(), g = tool.kind === 'b' ? devGhost(tool) : null;
  const r = g ? devBuild(s, tool.owner, tool.type, g.x, g.y) : devSpawn(s, tool.owner, tool.type, tool.n || 1, mouse.wx, mouse.wy);
  if (typeof r === 'string') toast(r);
  bump();
}
export function setDevTool(devTool: DevTool | null) { useUI.setState({ devTool, placing: null, mode: null }); }
export const devView = () => ({ reveal, grid });
// centro da parte do mapa que as barras não cobrem
export const viewCenter = (): [number, number] => R.toWorld(R.c.width / 2, (R.c.height - 120) / 2);
export function toggleReveal() { reveal = !reveal; bump(); }
export function toggleGrid() { grid = !grid; toast(grid ? 'Grade ligada (G)' : 'Grade desligada (G)'); bump(); }

function edgePan(dt: number) {
  if (modalOpen() || isTyping()) return;
  const sp = 900 * dt;
  let dx = 0, dy = 0;
  if (keys.has('arrowleft')) dx -= sp;
  if (keys.has('arrowright')) dx += sp;
  if (keys.has('arrowup')) dy -= sp;
  if (keys.has('arrowdown')) dy += sp;
  if (mouse.inMap && document.hasFocus()) {
    if (mouse.x < 6) dx -= sp;
    if (mouse.x > window.innerWidth - 6) dx += sp;
    if (mouse.y < 4) dy -= sp;
    if (mouse.y > window.innerHeight - 4) dy += sp;
  }
  if (dx || dy) { R.camTarget = null; R.cam.x += dx; R.cam.y += dy; }
}

// ------------------------------------------------------------ seleção
export const selected = (): Ent[] => { const s = getS(); return useUI.getState().sel.map(id => s.ents.get(id)).filter(Boolean); };
const myUnits = (): Ent[] => selected().filter(e => e.kind === 'u' && e.owner === getS().playerId);
function pruneSel() {
  const s = getS();
  const sel = useUI.getState().sel;
  if (sel.some(id => !s.ents.has(id))) useUI.setState({ sel: sel.filter(id => s.ents.has(id)) });
}
export function setSel(ids: number[]) { useUI.setState({ sel: ids, placing: null, mode: null }); bump(); }
export function goTo(x: number, y: number) { R.panTo(x, y); }
export function focusSel() { const e = selected()[0]; if (e) { const [x, y] = center(e); R.panTo(x, y); } }

// o que está sob o cursor (coordenadas de TELA): o renderizador sabe onde desenhou cada coisa
function entityAt(sx: number, sy: number): Ent | null {
  const s = getS();
  const h = R.pick(sx, sy, (h: any) => h.kind !== 'res');
  if (h) return s.ents.get(h.id) || null;
  const [wx, wy] = R.toWorld(sx, sy);
  const t = tileAt(s, Math.floor(wx), Math.floor(wy));
  if (t && t.bld !== -1 && (reveal || s.vis[t.y * s.w + t.x])) return s.ents.get(t.bld);
  return null;
}
// ponto do mundo para uma ordem: se o cursor está sobre algo alto (unidade, prédio, minério), mira nele
function orderPoint(sx: number, sy: number): [number, number] {
  const s = getS(), h = R.pick(sx, sy);
  if (h?.kind === 'res') return [h.x + 0.5, h.y + 0.5];
  // prédio transparente = o cursor aponta para o chão atrás dele: a ordem vai para o chão
  if (h && !(h.kind === 'b' && R.cursorFade?.has(h.id))) { const e = s.ents.get(h.id); if (e) return e.kind === 'u' ? [e.x, e.y] : center(e) as [number, number]; }
  return R.toWorld(sx, sy);
}
const onScreen = (u: Ent, x0 = 0, y0 = 0, x1 = window.innerWidth, y1 = window.innerHeight) => {
  const [sx, sy] = R.toScreen(u.x, u.y);
  const cy = sy - 8 * R.cam.zoom; // meio do corpo
  return sx >= x0 && sx <= x1 && cy >= y0 && cy <= y1;
};
let lastClick = { t: 0, id: -1 };
function clickSelect(sx: number, sy: number, shift: boolean) {
  const s = getS();
  const e = entityAt(sx, sy);
  const st = useUI.getState();
  if (!e) { if (!shift) setSel([]); return; }
  const now = performance.now();
  // duplo clique: todos do mesmo tipo visíveis na tela
  if (lastClick.id === e.id && now - lastClick.t < 350 && e.kind === 'u' && e.owner === s.playerId) {
    setSel(s.units.filter((u: Ent) => u.owner === s.playerId && u.type === e.type && onScreen(u)).map((u: Ent) => u.id));
    return;
  }
  lastClick = { t: now, id: e.id };
  if (shift && e.kind === 'u' && e.owner === s.playerId) setSel(st.sel.includes(e.id) ? st.sel.filter(i => i !== e.id) : [...st.sel, e.id]);
  else setSel([e.id]);
}
function boxSelect(b: any, shift: boolean) {
  const s = getS();
  const x0 = Math.min(b.x0, b.x1), x1 = Math.max(b.x0, b.x1), y0 = Math.min(b.y0, b.y1), y1 = Math.max(b.y0, b.y1);
  let ids: number[] = s.units.filter((u: Ent) => u.owner === s.playerId && (reveal || s.vis[Math.floor(u.y) * s.w + Math.floor(u.x)] === 2) && onScreen(u, x0, y0, x1, y1)).map((u: Ent) => u.id);
  // soldados e aldeões juntos: fica só com os soldados (como no AoE II)
  const mil = ids.filter(id => !UNITS[s.ents.get(id).type].villager);
  if (mil.length && mil.length < ids.length) ids = mil;
  if (shift) ids = [...new Set([...useUI.getState().sel, ...ids])];
  if (ids.length || !shift) setSel(ids);
}

// ------------------------------------------------------------ comandos
function order(wx: number, wy: number) {
  const s = getS();
  const mine = selected().filter(e => e.owner === s.playerId);
  if (!mine.length) return;
  const b = mine.find(e => e.kind === 'b');
  if (b && mine.length === 1) { // prédio selecionado: ponto de encontro
    if (BUILDINGS[b.type].treina) { cmdRally(s, b, wx, wy); marker(wx, wy, '#ffd04a'); }
    return;
  }
  const r = smartCommand(s, s.playerId, mine.filter(e => e.kind === 'u'), wx, wy);
  marker(wx, wy, r?.kind === 'attack' ? '#ff5a4a' : r?.kind === 'gather' ? '#ffd04a' : '#7dff7a');
}
function marker(x: number, y: number, color: string) { markers.push({ x, y, color, t0: performance.now() }); if (markers.length > 8) markers.shift(); }

export function startPlacing(type: string) {
  const s = getS(), p = s.players[s.playerId];
  const miss = buildReqMissing(s, s.playerId, type);
  if (miss) return toast(`Precisa de ${miss} pronto.`);
  if (!Object.entries<number>(BUILDINGS[type].custo).every(([k, v]) => p.res[k] >= v)) return toast('Recursos insuficientes.');
  useUI.setState({ placing: type, mode: null, devTool: null });
}
function place(shift: boolean) {
  const s = getS(), type = useUI.getState().placing!;
  const g = ghostAt(type);
  const vills = myUnits().filter(u => UNITS[u.type].villager);
  if (!vills.length) { useUI.setState({ placing: null }); return; }
  const r = cmdBuild(s, s.playerId, vills, type, g.x, g.y);
  if (typeof r === 'string') return toast(r);
  marker(g.x + BUILDINGS[type].size / 2, g.y + BUILDINGS[type].size / 2, '#ffd04a');
  if (!shift) useUI.setState({ placing: null });
}
export function train(b: Ent, type: string) { const err = cmdTrain(getS(), b, type); if (err) toast(err); bump(); }
export function research(b: Ent, id: string) { const err = cmdResearch(getS(), b, id); if (err) toast(err); bump(); }
export function cancelQueue(b: Ent, i: number) { cmdCancel(getS(), b, i); bump(); }
export function stopSel() { cmdStop(getS(), myUnits()); }
export function clearMode() { if (myUnits().some(u => UNITS[u.type].villager)) useUI.setState({ mode: 'clear', placing: null }); }
// manda os aldeões limparem o mato no tile clicado (e no mato colado nele)
function clearAt(wx: number, wy: number) {
  const s = getS(), x = Math.floor(wx), y = Math.floor(wy), t = tileAt(s, x, y);
  const vills = myUnits().filter(u => UNITS[u.type].villager);
  if (!t?.veg) { toast('Clique num tile com vegetação.'); return false; }
  cmdGather(s, vills, x, y);
  marker(x + 0.5, y + 0.5, '#7dff7a');
  return true;
}
export function attackMode() { if (myUnits().some(u => !UNITS[u.type].villager)) useUI.setState({ mode: 'attack', placing: null }); }
export function deleteSel() {
  const s = getS();
  for (const e of selected()) if (e.owner === s.playerId) cmdDelete(s, e);
  setSel([]);
}
export function idleVillager() {
  const s = getS();
  const idle = s.units.filter((u: Ent) => u.owner === s.playerId && UNITS[u.type].villager && !u.order);
  if (!idle.length) return toast('Nenhum aldeão parado.');
  const cur = useUI.getState().sel[0];
  const i = idle.findIndex((u: Ent) => u.id === cur);
  const u = idle[(i + 1) % idle.length];
  setSel([u.id]); R.panTo(u.x, u.y);
}
export function selectTC() {
  const s = getS();
  const tcs = s.buildings.filter((b: Ent) => b.owner === s.playerId && b.type === 'centro');
  if (!tcs.length) return;
  const cur = useUI.getState().sel[0];
  const i = tcs.findIndex((b: Ent) => b.id === cur);
  const b = tcs[(i + 1) % tcs.length];
  setSel([b.id]); R.panTo(b.x + b.size / 2, b.y + b.size / 2);
}
export function setSpeed(v: number) { useUI.setState({ speed: v, paused: false }); bump(); }
export function togglePause() { useUI.setState(st => ({ paused: !st.paused })); bump(); }
export function toggleScenes() { const v = !useUI.getState().scenes; setScenesEnabled(v); useUI.setState({ scenes: v }); toast(`Cenas de duelo ${v ? 'ligadas' : 'desligadas'}.`); }
export function marketTrade(res: string, buy: boolean) { const s = getS(); const err = trade(s, s.players[s.playerId], res, buy); if (err) toast(err); bump(); }
export const openPanel = (k: 'society' | 'diplomacy' | 'chronicle' | 'help') => openModal(k);

// ------------------------------------------------------------ diplomacia
export async function diplomacy(kind: string, id: number) {
  const s = getS(), p = s.players[s.playerId], o = s.players[id];
  if (kind === 'guerra') {
    const i = await ask('Declarar Guerra?', `Declarar guerra a ${o.nome}? Romper um acordo é uma traição que todos verão.`, [{ label: 'Guerra!' }, { label: 'Cancelar' }]);
    if (i === 0) declareWar(s, p, o);
  } else if (kind === 'tregua') {
    if (aiAcceptsTruce(s, o, p)) { makeTruce(s, p, o); await inform('Trégua aceita', `<p>${esc(o.nome)} aceitou parar a guerra.</p>`); }
    else await inform('Trégua recusada', `<p>${esc(o.nome)} recusou. Mostre força (ou mande tributos) e tente de novo mais tarde.</p>`);
  } else if (kind === 'pacto') {
    if (aiAcceptsPact(s, o, p)) { makeTruce(s, p, o, 'pacto'); await inform('Pacto selado', `<p>${esc(o.nome)} aceitou um pacto de paz permanente.</p>`); }
    else await inform('Pacto recusado', `<p>${esc(o.nome)} recusou. Precisam confiar em vocês (relação Amigável) e ter ideologias compatíveis.</p>`);
  } else if (kind.startsWith('tributo:')) {
    const res = kind.split(':')[1];
    if (tribute(s, p, o, res, 100)) toast(`Tributo de 100 de ${res} enviado a ${o.nome}.`); else toast('Recursos insuficientes.');
  }
  bump();
}

// ------------------------------------------------------------ eventos (pausam o jogo)
function effectChips(ef: any, p: any) {
  const out: { text: string; color?: string }[] = [];
  if (ef.duelo) out.push({ text: `⚔ duelo: você luta (${Math.round(duelOdds(p) * 100)}% de base)`, color: '#ffb070' });
  for (const [k, v] of Object.entries<number>(ef.axes || {})) out.push({ text: `${v > 0 ? '+' : ''}${v} ${AXES[k].nome}`, color: AXES[k].cor });
  if (ef.gold) out.push({ text: `${ef.gold > 0 ? '+' : ''}${ef.gold} ouro` });
  if (ef.mat) for (const [k, v] of Object.entries<number>(ef.mat)) out.push({ text: `+${v} ${k}` });
  if (ef.happy) out.push({ text: ef.happy[0] > 0 ? 'coleta mais rápida por um tempo' : 'coleta mais lenta por um tempo' });
  if (ef.pop) out.push({ text: ef.pop > 0 ? '+1 aldeão' : '-1 aldeão' });
  if (ef.unit) out.push({ text: '+1 guerreiro' });
  if (ef.progresso) out.push({ text: `+${ef.progresso} ouro` });
  return out;
}
async function processQueue() {
  busyQueue = true;
  const s = getS();
  try {
    while (s.queue.length && !s.over) {
      const q = s.queue.shift();
      const p = s.players[s.playerId];
      if (q.type === 'event') {
        const ev = EVENT_BY_ID[q.eventId];
        const opts = eventOptions(s, p, ev, q.ctx);
        if (!opts.length) continue;
        const choices: Choice[] = opts.map((o: any) => ({ label: o.texto, chips: effectChips(o.ef, p) }));
        const i = await ask(ev.titulo, fillText(s, p, ev.texto, q.ctx), choices, 'Suas escolhas moldam que sociedade vocês se tornarão.');
        if (opts[i].ef.duelo) q.ctx.duelResult = await playDuel(s, { civ: p, foe: q.ctx.enemy != null ? s.players[q.ctx.enemy] : null });
        resolveEvent(s, p, q.eventId, opts[i].i, q.ctx);
      } else if (q.type === 'proposta') {
        const from = s.players[q.from];
        if (!from.alive) continue;
        const isTruce = q.kind === 'tregua';
        const i = await ask(isTruce ? 'Proposta de Trégua' : 'Proposta de Pacto de Paz',
          isTruce ? `${from.nome} (${RACES[from.race].nome}) propõe parar a guerra.` : `${from.nome} (${RACES[from.race].nome}) propõe um pacto de paz permanente. Pactos com todos os povos restantes dão a vitória.`,
          [{ label: 'Aceitar' }, { label: 'Recusar' }]);
        if (i === 0) makeTruce(s, from, p, isTruce ? 'tregua' : 'pacto');
        else from.rel[p.id] -= 5;
      } else if (q.type === 'faccao') await openModal('faction', { id: q.id, revolucao: q.revolucao, prev: q.prev });
      else if (q.type === 'era') await openModal('era', { era: q.era });
      else if (q.type === 'contato') await openModal('contact', { civ: q.civ });
      bump();
    }
  } finally { busyQueue = false; }
}

// ------------------------------------------------------------ entrada
function bindInput(cv: HTMLCanvasElement, minimap: HTMLCanvasElement) {
  let drag: any = null;
  window.addEventListener('resize', () => R.resize());
  cv.addEventListener('contextmenu', e => e.preventDefault());
  cv.addEventListener('mousedown', e => {
    const [wx, wy] = R.toWorld(e.clientX, e.clientY);
    const st = useUI.getState();
    if (e.button === 1) { drag = { pan: true, x: e.clientX, y: e.clientY, cx: R.cam.x, cy: R.cam.y }; e.preventDefault(); return; }
    if (e.button === 2) {
      if (st.placing || st.mode || st.devTool) { useUI.setState({ placing: null, mode: null, devTool: null }); return; }
      const [ox, oy] = orderPoint(e.clientX, e.clientY);
      order(ox, oy); return;
    }
    if (st.devTool) { [mouse.wx, mouse.wy] = [wx, wy]; devDrop(st.devTool); return; }
    if (st.placing) { place(e.shiftKey); return; }
    if (st.mode === 'attack') { cmdMove(getS(), myUnits(), wx, wy, true); marker(wx, wy, '#ff5a4a'); useUI.setState({ mode: null }); return; }
    if (st.mode === 'clear') { if (clearAt(wx, wy) && !e.shiftKey) useUI.setState({ mode: null }); return; }
    drag = { x: e.clientX, y: e.clientY, shift: e.shiftKey };
  });
  window.addEventListener('mousemove', e => {
    mouse.x = e.clientX; mouse.y = e.clientY;
    mouse.inMap = e.target === cv;
    [mouse.wx, mouse.wy] = R.toWorld(e.clientX, e.clientY);
    if (drag?.pan) { R.camTarget = null; R.cam.x = drag.cx - (e.clientX - drag.x); R.cam.y = drag.cy - (e.clientY - drag.y); return; }
    if (drag && Math.abs(e.clientX - drag.x) + Math.abs(e.clientY - drag.y) > 6) box = { x0: drag.x, y0: drag.y, x1: e.clientX, y1: e.clientY };
  });
  window.addEventListener('mouseup', e => {
    if (!drag) return;
    if (!drag.pan) {
      if (box) boxSelect(box, drag.shift);
      else if (e.target === cv) clickSelect(e.clientX, e.clientY, drag.shift);
    }
    drag = null; box = null;
  });
  cv.addEventListener('mouseleave', () => { mouse.inMap = false; });
  cv.addEventListener('wheel', e => { e.preventDefault(); R.setZoom(R.cam.zoom + (e.deltaY < 0 ? 1 : -1), e.clientX, e.clientY); }, { passive: false });
  const mmGo = (e: MouseEvent) => {
    const r = minimap.getBoundingClientRect();
    const px = (e.clientX - r.left - minimap.clientLeft) * minimap.width / minimap.clientWidth;
    const py = (e.clientY - r.top - minimap.clientTop) * minimap.height / minimap.clientHeight;
    const s = getS(), [wx, wy] = R.mmToWorld(s, px, py);
    const x = Math.max(0, Math.min(s.w - 0.01, wx)), y = Math.max(0, Math.min(s.h - 0.01, wy));
    if (e.button === 2) { order(x, y); return; }
    R.panTo(x, y);
  };
  minimap.addEventListener('mousedown', mmGo);
  minimap.addEventListener('contextmenu', e => e.preventDefault());
  window.addEventListener('keydown', e => {
    if (isTyping()) return;
    const k = e.key.toLowerCase();
    keys.add(k);
    if (k === 'alt') e.preventDefault(); // Alt mostra vidas e tarefas (sem abrir o menu do navegador)
    if (sceneOpen() || modalOpen()) return;
    if (/^[0-9]$/.test(k)) { // grupos de controle
      if (e.ctrlKey) { groups[k] = useUI.getState().sel.slice(); toast(`Grupo ${k} definido.`); e.preventDefault(); return; }
      const g = (groups[k] || []).filter(id => getS().ents.has(id));
      if (g.length) {
        const again = JSON.stringify(g) === JSON.stringify(useUI.getState().sel);
        setSel(g);
        if (again) focusSel();
      }
      return;
    }
    if (k === 'escape') { const st = useUI.getState(); if (st.placing || st.mode || st.devTool) useUI.setState({ placing: null, mode: null, devTool: null }); else setSel([]); return; }
    if (k === 'p' || k === 'f3' || k === 'pause') { togglePause(); return; }
    if (k === '+' || k === '=') { setSpeed(Math.min(3, useUI.getState().speed + 1)); return; }
    if (k === '-') { setSpeed(Math.max(1, useUI.getState().speed - 1)); return; }
    if (k === '.' || k === ',') { idleVillager(); return; }
    if (k === 'h') { selectTC(); return; }
    if (k === 'delete') { deleteSel(); return; }
    if (k === 'f8' && getS().dev) { useUI.setState(st => ({ devOpen: !st.devOpen })); return; }
    if (k === 'f9') { toggleReveal(); return; }
    if (k === 'g') { toggleGrid(); return; }
    if (k === 'backspace') { if (lastAlert) R.panTo(lastAlert[0], lastAlert[1]); e.preventDefault(); return; }
    if (k === ' ') { focusSel(); e.preventDefault(); return; }
    // atalhos do painel de comandos (letras mostradas em cada botão)
    const btn = document.querySelector(`.cmd[data-key="${k}"]:not(:disabled)`) as HTMLButtonElement | null;
    if (btn) { btn.click(); e.preventDefault(); }
  });
  window.addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));
  window.addEventListener('blur', () => keys.clear());
}

// ------------------------------------------------------------ textos para a UI
export function taskText(u: Ent): string {
  const s = getS();
  const o = u.order;
  if (!o) return UNITS[u.type].villager ? 'Parado — clique direito num recurso' : 'Aguardando ordens';
  if (o.t === 'gather') return `Coletando ${o.res || 'recurso'}`;
  if (o.t === 'farm') return 'Trabalhando na fazenda';
  if (o.t === 'return') return 'Levando recursos ao depósito';
  if (o.t === 'build') { const b = s.ents.get(o.id); return b ? `${b.built < 1 ? 'Construindo' : 'Consertando'} ${BUILDINGS[b.type].nome}` : 'Construindo'; }
  if (o.t === 'attack') { const t = s.ents.get(o.id); return t ? `Atacando ${t.kind === 'b' ? BUILDINGS[t.type].nome : 'inimigo'}` : 'Atacando'; }
  if (o.t === 'amove') return 'Avançando e atacando';
  return 'Andando';
}
