// =====================================================================
//  CENAS — momentos visuais em pixel art: batalhas, duelos, espionagem.
//  Palco interno de 320x180 ampliado (pixel perfeito). Usa os mesmos
//  sprites do mapa (ou a sua arte, se estiver em /assets).
// =====================================================================
import { TERRAINS, RACES } from '../core/data.js';
import { unitSprite, citySprite } from './sprites.js';
import { leaderTitle, duelOdds } from '../rts/sim.js';

const W = 320, H = 180, GROUND = 150;
const KEY = 'dominium.cenas';
export function scenesEnabled() { try { return localStorage.getItem(KEY) !== '0'; } catch { return true; } }
export function setScenesEnabled(v) { try { localStorage.setItem(KEY, v ? '1' : '0'); } catch { /* sem storage */ } }

const esc = v => String(v).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const ease = { out: p => 1 - (1 - p) ** 3, in: p => p * p * p, lin: p => p };

// ------------------------------------------------------------ fundo
function background(terrain, night) {
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d');
  const sky = night ? ['#07071a', '#100c2a', '#1a1438', '#26204a'] : terrain === 'deserto' ? ['#e8a860', '#f0c080', '#f6d8a0', '#fae8c0'] : ['#4a7ab8', '#6a9ad0', '#8ab4e0', '#b0d0ec'];
  for (let i = 0; i < 4; i++) { g.fillStyle = sky[i]; g.fillRect(0, i * 26, W, 26); }
  g.fillStyle = sky[3]; g.fillRect(0, 104, W, 50);
  if (night) {
    for (let i = 0; i < 40; i++) { g.fillStyle = i % 5 ? '#c8c8e8' : '#ffffff'; g.fillRect((i * 97) % W, (i * 53) % 90, 1, 1); }
    g.fillStyle = '#e8e4d0'; g.fillRect(170, 36, 14, 14); g.fillRect(168, 38, 18, 10); g.fillStyle = '#c8c4b0'; g.fillRect(174, 40, 3, 3);
  } else {
    g.fillStyle = '#fff6c0'; g.fillRect(170, 36, 12, 12); g.fillRect(168, 38, 16, 8);
    g.fillStyle = 'rgba(255,255,255,.8)'; g.fillRect(40, 30, 30, 5); g.fillRect(46, 26, 16, 5); g.fillRect(160, 44, 26, 4);
  }
  const base = TERRAINS[terrain]?.cor && terrain !== 'agua' && terrain !== 'montanha' ? TERRAINS[terrain].cor : TERRAINS.planicie.cor;
  // montanhas distantes
  g.fillStyle = night ? '#1c1830' : '#7088a8';
  for (let x = 0; x < W; x++) { const h = 18 + Math.sin(x * 0.05) * 10 + Math.sin(x * 0.13) * 5; g.fillRect(x, 120 - h, 1, h + 10); }
  g.fillStyle = night ? '#141024' : shadeHex(base, -0.35);
  for (let x = 0; x < W; x++) { const h = 8 + Math.sin(x * 0.09 + 2) * 5 + Math.sin(x * 0.21) * 2; g.fillRect(x, 132 - h, 1, h + 4); }
  // chão
  g.fillStyle = night ? shadeHex(base, -0.5) : base; g.fillRect(0, 134, W, H - 134);
  for (let i = 0; i < 260; i++) {
    const x = (i * 131) % W, y = 134 + ((i * 47) % (H - 134));
    g.fillStyle = shadeHex(base, i % 2 ? 0.15 : -0.2 - (night ? 0.4 : 0));
    g.fillRect(x, y, 2, 1);
  }
  g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, 134, W, 2);
  return c;
}
function shadeHex(hex, f) {
  const n = parseInt(hex.slice(1), 16);
  let r = (n >> 16) & 255, gg = (n >> 8) & 255, b = n & 255;
  if (f < 0) { r *= 1 + f; gg *= 1 + f; b *= 1 + f; } else { r += (255 - r) * f; gg += (255 - gg) * f; b += (255 - b) * f; }
  return `rgb(${Math.max(0, r) | 0},${Math.max(0, gg) | 0},${Math.max(0, b) | 0})`;
}
const silCache = new WeakMap();
function silhouette(img) {
  if (silCache.has(img)) return silCache.get(img);
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
  const g = c.getContext('2d'); g.drawImage(img, 0, 0);
  g.globalCompositeOperation = 'source-in'; g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
  silCache.set(img, c);
  return c;
}

// ------------------------------------------------------------ palco
class Stage {
  constructor({ title, terrain = 'planicie', night = false }) {
    this.root = document.createElement('div');
    this.root.className = 'scene-back';
    this.root.innerHTML = `<div class="scene"><div class="scene-title">${title}</div>
      <canvas width="${W}" height="${H}"></canvas>
      <div class="scene-cap"></div><div class="scene-btns"></div>
      <button class="scene-skip" title="Espaço">Pular ▶▶</button></div>`;
    document.body.appendChild(this.root);
    this.cv = this.root.querySelector('canvas');
    this.g = this.cv.getContext('2d');
    this.g.imageSmoothingEnabled = false;
    this.capEl = this.root.querySelector('.scene-cap');
    this.btnEl = this.root.querySelector('.scene-btns');
    this.bg = background(terrain, night);
    this.actors = []; this.texts = []; this.parts = []; this.shapes = []; this.tweens = []; this.waits = [];
    this.shakeT = 0; this.skip = false; this.alive = true; this.choosing = false;
    this.root.querySelector('.scene-skip').addEventListener('click', () => this.doSkip());
    this.onKey = e => { if ((e.key === ' ' || e.key === 'Escape') && !this.choosing) { e.preventDefault(); this.doSkip(); } };
    window.addEventListener('keydown', this.onKey);
    this.last = performance.now();
    this.tick();
  }
  doSkip() { this.skip = true; }
  tick() {
    if (!this.alive) return;
    const now = performance.now();
    const dt = Math.min(50, now - this.last); this.last = now;
    this.update(now, dt);
    this.draw();
    setTimeout(() => this.tick(), 16);
  }
  update(now, dt) {
    for (const tw of this.tweens.slice()) {
      const p = this.skip ? 1 : Math.min(1, (now - tw.t0) / tw.ms);
      const e = tw.ease(p);
      for (const k in tw.to) tw.obj[k] = tw.from[k] + (tw.to[k] - tw.from[k]) * e;
      if (p >= 1) { this.tweens.splice(this.tweens.indexOf(tw), 1); tw.resolve(); }
    }
    for (const w of this.waits.slice()) if (this.skip || now >= w.until) { this.waits.splice(this.waits.indexOf(w), 1); w.resolve(); }
    for (const a of this.actors) if (a.flash > 0) a.flash = Math.max(0, a.flash - dt / 180);
    for (const t of this.texts) { t.y += t.vy * dt / 16; t.vy *= 0.96; t.life -= dt; }
    this.texts = this.texts.filter(t => t.life > 0);
    for (const p of this.parts) { p.x += p.vx * dt / 16; p.y += p.vy * dt / 16; p.vy += 0.15 * dt / 16; p.life -= dt; }
    this.parts = this.parts.filter(p => p.life > 0);
    this.shakeT = Math.max(0, this.shakeT - dt);
  }
  draw() {
    const g = this.g;
    g.save();
    if (this.shakeT > 0) g.translate(Math.round((Math.random() - 0.5) * 6), Math.round((Math.random() - 0.5) * 4));
    g.drawImage(this.bg, 0, 0);
    for (const a of this.actors) this.drawActor(a);
    for (const sh of this.shapes) { g.fillStyle = sh.color; g.fillRect(Math.round(sh.x), Math.round(sh.y), sh.w, sh.h); }
    for (const p of this.parts) { g.globalAlpha = Math.min(1, p.life / 200); g.fillStyle = p.color; g.fillRect(Math.round(p.x), Math.round(p.y), p.size, p.size); }
    g.globalAlpha = 1;
    g.font = '8px "Silkscreen", monospace';
    g.textAlign = 'center';
    for (const t of this.texts) {
      g.globalAlpha = Math.min(1, t.life / 300);
      g.font = `${t.size || 8}px "Silkscreen", monospace`;
      g.fillStyle = '#000'; g.fillText(t.txt, Math.round(t.x) + 1, Math.round(t.y) + 1);
      g.fillStyle = t.color; g.fillText(t.txt, Math.round(t.x), Math.round(t.y));
    }
    g.globalAlpha = 1;
    g.restore();
    this.drawHud();
  }
  drawActor(a) {
    const g = this.g;
    const w = a.img.width * a.scale, h = a.img.height * a.scale;
    g.save();
    g.globalAlpha = a.alpha;
    g.translate(Math.round(a.x), Math.round(a.y + a.dy));
    // sombra
    g.fillStyle = 'rgba(0,0,0,.3)'; g.fillRect(-w * 0.3, -2, w * 0.6, 3);
    g.rotate(a.rot);
    if (a.flip) g.scale(-1, 1);
    g.drawImage(a.img, -w / 2, -h, w, h);
    if (a.flash > 0) { g.globalAlpha = a.alpha * a.flash; g.drawImage(silhouette(a.img), -w / 2, -h, w, h); }
    g.restore();
    if (a.flagColor) {
      g.fillStyle = '#3a2a1a'; g.fillRect(Math.round(a.x) - 1, Math.round(a.y - h - 26), 2, 28);
      g.fillStyle = a.flagColor; g.fillRect(Math.round(a.x) + 1, Math.round(a.y - h - 26 + a.flagY), 14, 9);
    }
  }
  drawHud() {
    const g = this.g;
    g.font = '8px "Silkscreen", monospace';
    for (const a of this.actors) {
      if (!a.hud) continue;
      const left = a.hud === 'left';
      const x = left ? 6 : W - 6 - 110;
      g.fillStyle = 'rgba(8,8,14,.75)'; g.fillRect(x, 5, 110, a.hearts != null ? 20 : 22);
      g.fillStyle = a.color; g.fillRect(left ? x : x + 107, 5, 3, a.hearts != null ? 20 : 22);
      g.textAlign = left ? 'left' : 'right';
      g.fillStyle = '#fff';
      g.fillText(a.name.slice(0, 22), left ? x + 6 : x + 104, 14);
      if (a.hearts != null) {
        for (let i = 0; i < a.heartsMax; i++) drawHeart(g, (left ? x + 6 : x + 104 - (a.heartsMax - i) * 10 + 1) + (left ? i * 10 : 0), 16, i < a.hearts);
      } else {
        const bx = x + 6, bw = 98;
        g.fillStyle = '#300'; g.fillRect(bx, 18, bw, 5);
        g.fillStyle = a.hp > 50 ? '#5d5' : a.hp > 25 ? '#dd5' : '#e44';
        g.fillRect(left ? bx : bx + bw - bw * a.hp / 100, 18, bw * Math.max(0, a.hp) / 100, 5);
      }
    }
  }
  // ---- API
  actor(img, x, y, o = {}) {
    const a = { img, x, y, dy: 0, scale: o.scale || 6, flip: !!o.flip, alpha: 1, rot: 0, flash: 0, hud: o.hud, name: o.name || '', color: o.color || '#fff', hp: o.hp ?? 100, hearts: o.hearts, heartsMax: o.hearts, flagColor: null, flagY: 16 };
    this.actors.push(a);
    return a;
  }
  tween(obj, to, ms, e = 'out') {
    return new Promise(resolve => {
      const from = {}; for (const k in to) from[k] = obj[k];
      this.tweens.push({ obj, from, to, ms, t0: performance.now(), ease: ease[e], resolve });
    });
  }
  wait(ms) { return new Promise(resolve => this.waits.push({ until: performance.now() + ms, resolve })); }
  float(txt, x, y, color = '#fff', size = 8) { this.texts.push({ txt, x, y, vy: -1.2, life: 1100, color, size }); }
  burst(x, y, color, n = 14, spread = 3) {
    for (let i = 0; i < n; i++) this.parts.push({ x, y, vx: (Math.random() - 0.5) * spread * 2, vy: -Math.random() * spread - 0.5, life: 400 + Math.random() * 400, color, size: Math.random() < 0.3 ? 2 : 1 });
  }
  hit(a, dmg, color = '#ff5a4a') {
    a.flash = 1; this.shakeT = 180;
    const h = a.img.height * a.scale;
    this.burst(a.x, a.y - h * 0.5, '#c81818', 12);
    this.burst(a.x, a.y - h * 0.5, '#ffe9a0', 5, 2);
    if (dmg != null) this.float(`-${dmg}`, a.x, a.y - h - 4, color, 10);
    if (a.hearts == null && dmg != null) a.hp = Math.max(0, a.hp - dmg);
  }
  async fall(a, dir = 1) {
    this.float('DERROTADO', a.x, a.y - a.img.height * a.scale - 10, '#ff6a5a');
    await this.tween(a, { rot: 1.45 * dir, alpha: 0.55, dy: 0 }, 500, 'in');
  }
  async projectile(x0, y0, x1, y1, color) {
    const sh = { x: x0, y: y0, w: 3, h: 2, color };
    this.shapes.push(sh);
    await this.tween(sh, { x: x1, y: y1 }, 260, 'lin');
    this.shapes.splice(this.shapes.indexOf(sh), 1);
  }
  caption(html) { this.capEl.innerHTML = html; }
  // botões; resolve com o índice
  buttons(list) {
    this.choosing = true;
    return new Promise(resolve => {
      this.btnEl.innerHTML = list.map((b, i) => `<button data-i="${i}" class="${b.cls || ''}">${b.label}${b.hint ? `<small>${b.hint}</small>` : ''}</button>`).join('');
      const pick = i => { this.btnEl.innerHTML = ''; this.choosing = false; window.removeEventListener('keydown', key); resolve(i); };
      const key = e => {
        const n = Number(e.key);
        if (n >= 1 && n <= list.length) pick(n - 1);
        else if (list.length === 1 && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); pick(0); }
      };
      window.addEventListener('keydown', key);
      this.btnEl.querySelectorAll('[data-i]').forEach(b => b.addEventListener('click', () => pick(Number(b.dataset.i))));
      this.btnEl.querySelector('button')?.focus();
    });
  }
  close() {
    this.alive = false;
    window.removeEventListener('keydown', this.onKey);
    this.root.remove();
  }
}
function drawHeart(g, x, y, full) {
  const c = full ? '#e8303a' : '#3a2a30';
  g.fillStyle = c;
  g.fillRect(x + 1, y, 2, 1); g.fillRect(x + 5, y, 2, 1);
  g.fillRect(x, y + 1, 8, 2); g.fillRect(x + 1, y + 3, 6, 1); g.fillRect(x + 2, y + 4, 4, 1); g.fillRect(x + 3, y + 5, 2, 1);
  if (full) { g.fillStyle = '#ff9aa0'; g.fillRect(x + 1, y + 1, 1, 1); }
}

// ------------------------------------------------------------ BATALHA
export async function playBattle(s, b) {
  if (!b || !b.d) return;
  const A = s.civs[b.a.civ], D = s.civs[b.d.civ];
  const night = A.race === 'vampiros' || D.race === 'vampiros';
  const st = new Stage({ title: `<span style="color:${A.color}">${esc(A.nome)}</span> ⚔ <span style="color:${D.color}">${esc(D.nome)}</span>`, terrain: b.terrain, night });
  const a = st.actor(unitSprite(b.a.type, A.color, A.race), -40, GROUND, { scale: 6, hud: 'left', name: b.a.name, color: A.color, hp: b.a.hp0 });
  const isCity = b.d.kind === 'city';
  const d = isCity
    ? st.actor(citySprite(D.era, D.color, D.race), 380, GROUND, { scale: 7, hud: 'right', name: `${b.d.name} (muralhas)`, color: D.color, hp: b.d.hp0 })
    : st.actor(unitSprite(b.d.type, D.color, D.race), 380, GROUND, { scale: 6, flip: true, hud: 'right', name: b.d.name, color: D.color, hp: b.d.hp0 });
  const ratio = b.a.str / Math.max(0.1, b.d.str);
  st.caption(`<b>${esc(b.a.name)}</b> <small>força ${b.a.str.toFixed(1)}</small> ataca <b>${esc(b.d.name)}</b> <small>força ${b.d.str.toFixed(1)}</small>
    — ${ratio >= 1.3 ? '<span class="good">vantagem nossa</span>' : ratio >= 0.85 ? 'luta equilibrada' : '<span class="bad">luta arriscada</span>'}`);
  await Promise.all([st.tween(a, { x: 80 }, 550), st.tween(d, { x: isCity ? 250 : 240 }, 550)]);
  await st.wait(250);

  const dmgD = Math.max(0, b.d.hp0 - b.d.hp1), dmgA = Math.max(0, b.a.hp0 - b.a.hp1);
  const parts = [0.45, 0.35, 0.2];
  const rounds = b.d.kind === 'civis' ? 1 : 3;
  for (let i = 0; i < rounds; i++) {
    await st.tween(a, { x: d.x - (isCity ? 70 : 52), dy: -6 }, 170, 'in');
    a.dy = 0;
    st.hit(d, Math.round(dmgD * parts[i] + (i === rounds - 1 && rounds === 1 ? dmgD * 0.55 : 0)));
    await st.tween(a, { x: 80 }, 230);
    if (i === rounds - 1 && b.morreuD) break;
    if (b.d.kind === 'civis') break;
    if (isCity) await st.projectile(d.x - 24, GROUND - 70, a.x + 8, GROUND - 50, '#ffd04a');
    else await st.tween(d, { x: a.x + 52, dy: -6 }, 170, 'in');
    d.dy = 0;
    st.hit(a, Math.round(dmgA * parts[i]), '#ffb04a');
    if (!isCity) await st.tween(d, { x: 240 }, 230);
    await st.wait(140);
  }
  a.hp = b.a.hp1; d.hp = b.d.hp1;
  let result;
  if (b.morreuD && b.d.kind !== 'city') { await st.fall(d, -1); result = `<b class="good">Vitória!</b> ${esc(b.d.name)} foi destruído.`; }
  if (b.morreuA) { await st.fall(a); result = `<b class="bad">${esc(b.a.name)} tombou em combate.</b>`; }
  if (b.capturou) {
    st.burst(d.x, GROUND - 60, '#ff9a2a', 30, 4);
    d.flagColor = A.color;
    await st.tween(d, { flagY: 0 }, 600);
    st.float('CIDADE TOMADA!', d.x, GROUND - 100, '#ffe14a', 10);
    result = `<b class="good">${esc(b.d.name)} caiu!</b>`;
  }
  if (!result) result = isCity ? `${esc(b.d.name)} resiste — muralhas em ${Math.round(b.d.hp1)}%. Continue atacando para tomá-la.` : `Os dois lados recuam feridos. ${esc(b.d.name)}: ${Math.round(b.d.hp1)}% de vida.`;
  st.skip = false;
  st.caption(result);
  await st.buttons([{ label: 'Continuar', cls: 'primary' }]);
  st.close();
}

// ------------------------------------------------------------ DUELO (interativo)
const MOVES = {
  forte: { nome: 'Golpe forte', icon: '⚔', vence: 'finta', dano: 2, tell: 'ergue a arma bem alto e respira fundo...' },
  defesa: { nome: 'Defender', icon: '🛡', vence: 'forte', dano: 1, tell: 'recua um passo e fecha a guarda...' },
  finta: { nome: 'Finta', icon: '↯', vence: 'defesa', dano: 1, tell: 'balança o corpo de um lado para o outro...' },
};
const MOVE_IDS = ['forte', 'defesa', 'finta'];

// devolve true se o jogador vencer
export async function playDuel(s, { civ, foe = null }) {
  const odds = duelOdds(civ);
  if (!scenesEnabled()) return Math.random() < odds;
  const night = civ.race === 'vampiros' || foe?.race === 'vampiros';
  const lider = `${leaderTitle(civ)} ${civ.commander.nome}`;
  const st = new Stage({ title: foe ? `Duelo de Campeões — contra ${esc(foe.nome)}` : 'O Desafio do Campeão', terrain: 'planicie', night });
  const meName = foe ? 'Seu campeão' : lider;
  const opName = foe ? `Campeão de ${foe.nome}` : 'O Desafiante';
  const me = st.actor(unitSprite(foe ? 'veterano' : 'elite', civ.color, civ.race), -40, GROUND, { scale: 6, hud: 'left', name: meName, color: civ.color, hearts: 3 });
  const op = st.actor(unitSprite(foe ? 'veterano' : 'soldado', foe ? foe.color : '#8a2a2a', foe ? foe.race : civ.race), 380, GROUND, { scale: 6, flip: true, hud: 'right', name: opName, color: foe ? foe.color : '#8a2a2a', hearts: 3 });
  st.caption(foe ? `O campeão inimigo avança. Os dois exércitos param para assistir.` : `Um guerreiro desafia ${esc(lider)} pelo direito de governar. Se perder, ${esc(lider)} morre e o desafiante assume.`);
  await Promise.all([st.tween(me, { x: 90 }, 600), st.tween(op, { x: 230 }, 600)]);
  st.skip = false;
  let round = 1;
  while (me.hearts > 0 && op.hearts > 0) {
    const foeMove = MOVE_IDS[Math.floor(Math.random() * 3)];
    const honest = Math.random() < 0.65;
    const tellMove = honest ? foeMove : MOVE_IDS.filter(m => m !== foeMove)[Math.floor(Math.random() * 2)];
    st.caption(`<b>Rodada ${round}.</b> ${esc(opName)} ${MOVES[tellMove].tell} <small class="muted">(nem sempre o inimigo é sincero)</small>`);
    const pick = await st.buttons([
      ...MOVE_IDS.map(id => ({ label: `${MOVES[id].icon} ${MOVES[id].nome}`, hint: `vence ${MOVES[MOVES[id].vence].nome}${MOVES[id].dano > 1 ? ' · dano 2' : ''}` })),
      { label: '🎲 Deixar ao acaso', hint: `${Math.round(odds * 100)}% de vencer`, cls: 'dim' },
    ]);
    if (pick === 3) {
      const win = Math.random() < odds;
      await st.tween(me, { x: 150 }, 200, 'in'); await st.tween(op, { x: 170 }, 1, 'lin');
      st.burst(160, GROUND - 50, '#ffe9a0', 20, 3); st.shakeT = 300;
      if (win) { op.hearts = 0; st.hit(op, null); } else { me.hearts = 0; st.hit(me, null); }
      await Promise.all([st.tween(me, { x: 90 }, 300), st.tween(op, { x: 230 }, 300)]);
      break;
    }
    const myMove = MOVE_IDS[pick];
    st.float(MOVES[myMove].nome.toUpperCase() + '!', me.x, GROUND - 110, '#9ad0ff');
    st.float(MOVES[foeMove].nome.toUpperCase() + '!', op.x, GROUND - 110, '#ffb0a0');
    await st.wait(350);
    let winner;
    if (MOVES[myMove].vence === foeMove) winner = 'me';
    else if (MOVES[foeMove].vence === myMove) winner = 'op';
    else winner = null;
    // animação dos golpes
    const lunge = (who, m) => {
      const dir = who === me ? 1 : -1;
      if (m === 'forte') return st.tween(who, { x: 160 - dir * 18, dy: -12 }, 220, 'in');
      if (m === 'finta') return st.tween(who, { x: 160 - dir * 26, dy: -4 }, 140, 'out');
      return st.tween(who, { x: who.x - dir * 6 }, 160, 'out');
    };
    await Promise.all([lunge(me, myMove), lunge(op, foeMove)]);
    me.dy = 0; op.dy = 0;
    if (myMove === 'defesa') st.burst(me.x + 18, GROUND - 50, '#9ad0ff', 10, 2);
    if (foeMove === 'defesa') st.burst(op.x - 18, GROUND - 50, '#9ad0ff', 10, 2);
    if (!winner) {
      st.burst(160, GROUND - 55, '#ffe9a0', 18, 3); st.shakeT = 150;
      st.float('CHOQUE!', 160, GROUND - 80, '#ffe14a');
      await st.wait(300);
      winner = Math.random() < odds ? 'me' : 'op';
    }
    const loser = winner === 'me' ? op : me;
    const dmg = MOVES[winner === 'me' ? myMove : foeMove].dano;
    loser.hearts = Math.max(0, loser.hearts - dmg);
    st.hit(loser, dmg, winner === 'me' ? '#ff5a4a' : '#ffb04a');
    await st.wait(250);
    await Promise.all([st.tween(me, { x: 90 }, 300), st.tween(op, { x: 230 }, 300)]);
    round++;
    st.skip = false;
  }
  const won = me.hearts > 0;
  const winnerA = won ? me : op, loserA = won ? op : me;
  await st.fall(loserA, won ? -1 : 1);
  await st.tween(winnerA, { dy: -16 }, 200, 'out'); await st.tween(winnerA, { dy: 0 }, 200, 'in');
  st.burst(winnerA.x, GROUND - 100, won ? '#ffe14a' : '#ff5a4a', 24, 3);
  st.skip = false;
  st.caption(won
    ? `<b class="good">Vitória!</b> ${foe ? `O campeão de ${esc(foe.nome)} caiu. Nossas tropas rugem.` : `${esc(lider)} provou sua força. Ninguém mais ousa desafiá-lo.`}`
    : `<b class="bad">Derrota.</b> ${foe ? 'Nosso campeão caiu diante dos dois exércitos.' : `${esc(lider)} está morto. O desafiante agora governa.`}`);
  await st.buttons([{ label: 'Continuar', cls: 'primary' }]);
  st.close();
  return won;
}

// ------------------------------------------------------------ ESPIONAGEM
const OP_NOMES = { assassinar: 'Assassinato', sabotar: 'Sabotagem', revolta: 'Incitar revolta' };
export async function playSpy(s, { civ, target, op, city, res }) {
  const st = new Stage({ title: `${OP_NOMES[op]} em ${esc(city?.nome || target.nome)}`, terrain: 'planicie', night: true });
  const cityA = st.actor(citySprite(target.era, target.color, target.race), 282, GROUND - 4, { scale: 6 });
  const guard = st.actor(unitSprite('guerreiro', target.color, target.race), 196, GROUND, { scale: 4, flip: true });
  const leader = op === 'assassinar' ? st.actor(unitSprite('elite', target.color, target.race), 232, GROUND, { scale: 4, flip: true }) : null;
  const ag = st.actor(unitSprite('agente', civ.color, civ.race), -20, GROUND, { scale: 4 });
  st.caption(`Sob a noite, nosso agente se aproxima de ${esc(city?.nome || target.nome)}...`);
  for (const x of [30, 70, 110, 150]) {
    await st.tween(ag, { x, dy: -5 }, 220, 'out'); await st.tween(ag, { dy: 0 }, 120, 'in');
    await st.wait(160);
  }
  if (res.ok) {
    await st.tween(ag, { x: (leader ? leader.x : 230) - 20 }, 200, 'in');
    if (op === 'assassinar') { st.hit(leader, null); st.burst(leader.x, GROUND - 30, '#c81818', 25, 3); await st.fall(leader, -1); }
    else if (op === 'sabotar') { cityA.flash = 1; for (let i = 0; i < 4; i++) { st.burst(250 + i * 10, GROUND - 40, i % 2 ? '#ff9a2a' : '#ffd04a', 14, 3); await st.wait(120); } }
    else { for (let i = 0; i < 6; i++) { st.float('!', 230 + Math.random() * 70, GROUND - 60 - Math.random() * 20, '#ff5a4a', 12); await st.wait(90); } }
    st.burst(ag.x, GROUND - 20, '#7a4aa0', 20, 2);
    await st.tween(ag, { x: -30, alpha: 0.4 }, 500, 'in');
  } else {
    guard.flip = false;
    st.float('!', guard.x, GROUND - 76, '#ff3a3a', 14);
    await st.wait(300);
    await st.tween(guard, { x: ag.x + 30 }, 250, 'in');
    st.hit(ag, null);
    await st.fall(ag);
  }
  if (res.found && res.ok) { guard.flip = false; st.float('!', guard.x, GROUND - 76, '#ff3a3a', 14); }
  st.skip = false;
  st.caption(`${res.ok ? '<b class="good">Sucesso.</b>' : '<b class="bad">Fracasso.</b>'} ${esc(res.msg)}`);
  await st.buttons([{ label: 'Continuar', cls: 'primary' }]);
  st.close();
}
