// Renderizador do RTS em câmera ISOMÉTRICA: terreno (sua arte 32x32), recursos,
// prédios, unidades (interpoladas), flechas, névoa, seleção, fantasma e minimapa.
//
// Geometria (medida das suas sprites): tile 32x32, face de cima em losango de 32x16
// (y 8..24 da imagem). O ponto (wx, wy) do mundo vai para a tela em
//   sx = (wx - wy) * 16 * zoom,   sy = (wx + wy) * 8 * zoom
// A simulação continua numa grade normal; só o desenho e o mouse são isométricos.
import { TERRAINS, RESOURCES } from '../core/data.js';
import { BUILDINGS, NODES, RES_INFO, UNITS } from '../rts/defs.js';
import { nodeOf, unitName, MUDA_TEMPO } from '../rts/sim.js';
import { hash2 } from '../core/rng.js';
import { resourceSprite, unitSprite, rtsBuildingSprite, pickVariant, spriteGroup, isoBlock, darkened, tinted, isExternal, unitDirSprite, outlined, teamColored, resourceIcon, bldFrame } from './sprites.js';

// Tamanho das unidades: a arte é desenhada com ~28 px de altura (como o aldeão).
// 1 = tamanho cheio (padrão escolhido); 0.5 = metade, do tamanho das provisórias.
const UNIT_SCALE = 1;
// morte das unidades: a tira 'morrer' toca a 12 quadros/s, o corpo fica no chão até BODY_STAYS s
// e some com a tira 'sumir' em BODY_FADE s. A sombra dessas tiras desce DEATH_SHADOW px abaixo
// dos pés, então o pé de verdade fica essa quantidade acima da última linha da tira.
const DEATH_FPS = 12, BODY_STAYS = 8, BODY_FADE = 0.6, DEATH_SHADOW = 2;
const BLD_FPS = 8; // prédios animados (moinho girando, fumaça, estandartes)
// animação de cada trabalho (nome da pasta em unidades/<unidade>/)
// ferramenta que fica na mão depois de cada trabalho (pasta andar_<ferramenta>, se existir)
const TOOL_OF = { pedra: 'picareta', ouro: 'picareta', ferro: 'picareta', madeira: null };
const WORK_ANIM = { madeira: 'cortar', pedra: 'minerar', ouro: 'minerar', ferro: 'minerar', comida: 'coletar', fazenda: 'cultivar', build: 'construir' };
const TREE_AX = 36, TREE_AY = 55; // base do tronco dentro do quadro 64x64 da árvore
// tamanho das árvores (1 = tamanho da arte): 2 = imponentes (no zoom padrão, 4 px de tela por pixel)
const TREE_SCALE = 2;
const OBJ_UP = 10;          // objetos (minérios, rochas, flores) sobem 10 px: a base fica no meio do losango
const MM_W = 256, MM_H = 168; // minimapa (losango)
const DIRS = ['e', 'se', 's', 'sw', 'w', 'nw', 'n', 'ne'];
// direção na TELA para um deslocamento (dx, dy) no mundo
function screenDir(dx, dy) {
  const a = Math.atan2((dx + dy) / 2, dx - dy);
  return DIRS[(Math.round(a / (Math.PI / 4)) + 8) % 8];
}

export class RTSRenderer {
  constructor(canvas, minimap) {
    this.c = canvas; this.g = canvas.getContext('2d');
    this.mm = minimap; this.mg = minimap.getContext('2d');
    this.cam = { x: 0, y: 0, zoom: 2 };
    this.camTarget = null;
    this.hits = [];
    this.dirs = new Map(); // id da unidade -> direção que ela olha
    this.deathDir = new WeakMap(); // efeito de morte -> direção que a unidade olhava ao morrer
    this.fade = new Set(); // prédios meio transparentes neste quadro
    this.fadeTrees = new Set(); // árvores (índice do tile) meio transparentes
    this.fadeA = new Map(); // opacidade atual de cada prédio/árvore (vai suavemente até 40%)
    this.hpPrev = new Map(); // vida no quadro anterior (para detectar ataques)
    this.alerts = []; // alertas de ataque no minimapa
    this.resize();
  }
  get HW() { return 16 * this.cam.zoom; }
  get HH() { return 8 * this.cam.zoom; }
  resize() { this.c.width = window.innerWidth; this.c.height = window.innerHeight; this.g.imageSmoothingEnabled = false; }
  /** mundo -> tela */
  toScreen(wx, wy) { return [(wx - wy) * this.HW - this.cam.x, (wx + wy) * this.HH - this.cam.y]; }
  /** tela -> mundo (no nível do chão) */
  toWorld(sx, sy) {
    const a = (sx + this.cam.x) / this.HW, b = (sy + this.cam.y) / this.HH;
    return [(a + b) / 2, (b - a) / 2];
  }
  camFor(x, y) { return { x: (x - y) * this.HW - this.c.width / 2, y: (x + y) * this.HH - this.c.height / 2 + 60 }; }
  centerOn(x, y) { this.camTarget = null; Object.assign(this.cam, this.camFor(x, y)); }
  panTo(x, y) { this.camTarget = this.camFor(x, y); }
  setZoom(z, sx = this.c.width / 2, sy = this.c.height / 2) {
    z = Math.max(1, Math.min(4, z));
    if (z === this.cam.zoom) return;
    const [wx, wy] = this.toWorld(sx, sy);
    this.cam.zoom = z;
    this.cam.x = (wx - wy) * this.HW - sx; this.cam.y = (wx + wy) * this.HH - sy;
    this.camTarget = null;
  }
  clamp(s) {
    const t = this.camTarget;
    if (t) { this.cam.x += (t.x - this.cam.x) * 0.2; this.cam.y += (t.y - this.cam.y) * 0.2; if (Math.abs(t.x - this.cam.x) + Math.abs(t.y - this.cam.y) < 2) this.camTarget = null; }
    // o centro da tela não sai do losango do mapa
    const cx = this.c.width / 2, cy = this.c.height / 2;
    const [wx, wy] = this.toWorld(cx, cy);
    const nx = Math.max(0, Math.min(s.w, wx)), ny = Math.max(0, Math.min(s.h, wy));
    if (nx !== wx || ny !== wy) { this.cam.x = (nx - ny) * this.HW - cx; this.cam.y = (nx + ny) * this.HH - cy; }
  }

  // profundidade da água (1 = beira, 2 = normal, 3+ = funda), calculada uma vez por mapa
  waterDepth(s) {
    if (this.depthFor === s) return this.depth;
    const d = new Uint8Array(s.w * s.h), q = [];
    for (let i = 0; i < d.length; i++) if (s.tiles[i].t !== 'agua') { d[i] = 0; q.push(i); } else d[i] = 255;
    for (let k = 0; k < q.length; k++) {
      const i = q[k], x = i % s.w, y = (i / s.w) | 0;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]]) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= s.w || ny >= s.h) continue;
        const j = ny * s.w + nx;
        if (d[j] > d[i] + 1) { d[j] = d[i] + 1; q.push(j); }
      }
    }
    this.depthFor = s; this.depth = d;
    return d;
  }
  terrainImg(s, t, i) {
    const x = t.x, y = t.y, P = (name, fb) => pickVariant(name, x, y) || fb;
    if (t.quarry && t.t !== 'agua') return P('terrain_pedra', isoBlock('#8a8a84')); // chão de pedreira
    if (t.veg) return P('terrain_floresta', isoBlock('#3f6e2e')); // vegetação densa (mato)
    switch (t.t) {
      case 'planicie': return P('terrain_planicie', isoBlock(TERRAINS.planicie.cor));
      case 'floresta': return spriteGroup('arvore_balanco_a') ? P('terrain_planicie', isoBlock(TERRAINS.planicie.cor)) : P('terrain_floresta', isoBlock(TERRAINS.floresta.cor));
      case 'deserto': return hash2(x, y, 31) < 0.18 && spriteGroup('terrain_deserto_rachado') ? pickVariant('terrain_deserto_rachado', x, y) : P('terrain_deserto', isoBlock(TERRAINS.deserto.cor));
      case 'colina': { const gr = pickVariant('terrain_planicie', x, y); return gr ? tinted(gr, 'rgba(150,110,40,0.32)') : isoBlock(TERRAINS.colina.cor); }
      case 'montanha': return P('terrain_pedra', isoBlock(TERRAINS.montanha.cor, 12));
      case 'agua': {
        const d = this.waterDepth(s)[i];
        if (d >= 3 && hash2(x, y, 41) < 0.025 && spriteGroup('decor_rocha_agua')) return pickVariant('decor_rocha_agua', x, y);
        const name = d <= 1 ? 'terrain_agua_rasa' : d === 2 ? 'terrain_agua' : 'terrain_agua_funda';
        return pickVariant(name, x, y) || pickVariant('terrain_agua', x, y) || isoBlock(TERRAINS.agua.cor, 4);
      }
      default: return isoBlock(TERRAINS[t.t]?.cor || '#555');
    }
  }

  // ui: { sel:Set de ids, box, ghost, reveal, alpha, markers }
  draw(s, ui) {
    const g = this.g, z = this.cam.zoom, HW = this.HW, HH = this.HH, W = this.c.width, H = this.c.height;
    const T = 32 * z; // tamanho da imagem de um tile na tela
    g.imageSmoothingEnabled = false;
    g.fillStyle = '#0b0b10'; g.fillRect(0, 0, W, H);
    this.clamp(s);
    const camx = this.cam.x, camy = this.cam.y;
    const vis = s.vis, reveal = ui.reveal;
    const seen = i => reveal || vis[i] > 0, visible = i => reveal || vis[i] === 2;
    const now = s.time;
    const objs = []; // [profundidade, desenhar]
    this.hits = [];
    this.carryIcons = [];
    this.treeRects = [];
    this.lastPid = s.playerId;
    this.ui = ui;
    const hov = ui.hover && !ui.box ? ui.hover : null;
    const gw = hov ? this.toWorld(hov.x, hov.y) : null; // ponto do chão sob o cursor

    // ---------------- terreno (por diagonais: de trás para a frente)
    const d0 = Math.floor(camy / HH) - 3, d1 = Math.ceil((camy + H) / HH) + 6;
    const e0 = Math.floor(camx / HW) - 2, e1 = Math.ceil((camx + W) / HW) + 2;
    const farmSoil = spriteGroup('bld_fazenda_solo');
    const sparkle = spriteGroup('fx_brilho_agua');
    for (let d = Math.max(0, d0); d <= Math.min(s.w + s.h - 2, d1); d++) {
      for (let e = e0; e <= e1; e++) {
        if ((d + e) & 1) continue;
        const x = (d + e) >> 1, y = (d - e) >> 1;
        if (x < 0 || y < 0 || x >= s.w || y >= s.h) continue;
        const i = y * s.w + x, t = s.tiles[i];
        if (!seen(i)) continue;
        const lit = visible(i), L = img => lit ? img : darkened(img);
        const cx = (x - y) * HW - camx, cy = (x + y + 1) * HH - camy; // centro da face de cima
        const ix = cx - 16 * z, iy = cy - 16 * z;
        // fazenda: a terra arada substitui o chão
        const fb = t.bld !== -1 ? s.ents.get(t.bld) : null;
        if (fb && fb.type === 'fazenda') {
          let img;
          if (farmSoil) {
            const k = fb.built < 1 ? 0 : Math.max(1, Math.ceil(fb.farmAmt / NODES.fazenda.amt * (farmSoil.length - 1)));
            img = farmSoil[Math.min(farmSoil.length - 1, k)];
          } else img = isoBlock(fb.built < 1 ? '#7a5a32' : '#9a8a3a');
          g.drawImage(L(img), ix, iy, T, T);
          if (ui.grid) this.tileGrid(cx, cy);
          continue;
        }
        g.drawImage(L(this.terrainImg(s, t, i)), ix, iy, T, T);
        if (ui.grid) this.tileGrid(cx, cy);
        // brilho animado na água
        if (t.t === 'agua' && sparkle && lit && hash2(x, y, 53) < 0.12) {
          const f = (Math.floor(performance.now() / 160) + Math.floor(hash2(x, y, 59) * 64)) % (sparkle.length * 3);
          if (f < sparkle.length) g.drawImage(sparkle[f], ix, iy, T, T);
        }
        // objetos sobre o tile
        const depth = x + y + 1;
        if (t.t === 'floresta' && spriteGroup('arvore_balanco_a')) {
          if (!t.felled) {
            const k = z * (this.treeScale ?? TREE_SCALE), [bx0, bx1, by0] = t.res === 'madeira' ? [15, 58, 16] : [29, 50, 24];
            this.treeRects.push({ i, depth, x0: cx + (bx0 - TREE_AX) * k, x1: cx + (bx1 - TREE_AX) * k, y0: cy + 2 * z + (by0 - TREE_AY) * k, y1: cy + 2 * z + (56 - TREE_AY) * k });
          }
          objs.push([depth, () => this.tree(t, cx, cy, lit, now, i)]);
        } else if (t.muda && spriteGroup('arvore_crescer')) {
          // muda crescendo: avança pelos quadros de crescimento até virar árvore
          const key = t.muda.oak ? 'arvore_carvalho_crescer' : 'arvore_crescer', img = spriteGroup(key)?.[0];
          const n = img ? Math.floor(img.width / img.height) : 1, f = Math.min(n - 2, Math.floor((s.time - t.muda.t0) / MUDA_TEMPO * (n - 1)));
          objs.push([depth, () => this.treeFrame(key, Math.max(0, f), cx, cy, 1, !lit)]);
        } else if (t.res === 'carne' && t.amt > 0) {
          if (t.carc && lit) objs.push([t.carc.x + t.carc.y, () => this.carcass(s, t.carc, now, null, t.amt / (UNITS[t.carc.type]?.carne || NODES.carne.amt))]);
        } else if (t.t !== 'floresta' && t.res && t.amt > 0 && NODES[t.res]) {
          const art = pickVariant('res_' + t.res, x, y);
          if (art) {
            objs.push([depth, () => g.drawImage(L(art), ix, iy - OBJ_UP * z, T, T)]);
            this.hits.push({ kind: 'res', x, y, x0: ix + 6 * z, y0: iy - OBJ_UP * z + 4 * z, x1: ix + 26 * z, y1: cy + 6 * z, depth });
          } else {
            const r = resourceSprite(t.res), w = 14 * z;
            objs.push([depth, () => g.drawImage(L(r), cx - w / 2, cy - w * 0.75, w, w)]);
          }
        } else if (t.t === 'montanha') {
          const rock = pickVariant('decor_rocha_alta', x, y);
          if (rock) objs.push([depth, () => g.drawImage(L(rock), ix, iy - OBJ_UP * z, T, T)]);
        } else if ((t.t === 'planicie' || t.veg) && t.bld === -1 && !t.res) {
          const h = hash2(x, y, 71);
          const name = t.veg ? (h < 0.3 ? 'decor_arbusto' : h < 0.42 ? 'decor_flor' : null) : h < 0.05 ? 'decor_flor' : h < 0.08 ? 'decor_arbusto' : null;
          const art = name && pickVariant(name, x, y);
          if (art) objs.push([depth, () => g.drawImage(L(art), ix, iy - OBJ_UP * z * 0.6, T, T)]);
        }
      }
    }
    // losango do tile sob o cursor (onde o clique vai cair)
    if (gw && !ui.ghost) {
      const tx = Math.floor(gw[0]), ty = Math.floor(gw[1]);
      if (tx >= 0 && ty >= 0 && tx < s.w && ty < s.h && seen(ty * s.w + tx)) this.diamond(tx, ty, 1, 'rgba(255,255,255,0.07)', 'rgba(255,255,255,0.5)', 1);
    }
    // ruínas
    for (const f of s.fx) {
      if (f.kind === 'ruina' && now - f.t < 20) this.diamond(f.x - f.size / 2, f.y - f.size / 2, f.size, 'rgba(30,22,14,0.55)');
    }

    // ---------------- prédios
    const sel = ui.sel;
    for (const b of s.buildings) {
      if (!seen(b.y * s.w + b.x)) continue;
      const n = b.size, [bx, by] = this.toScreen(b.x + n, b.y + n); // ponta de baixo do losango
      const [ccx] = this.toScreen(b.x + n / 2, b.y + n / 2);
      if (ccx < -n * HW * 2 || ccx > W + n * HW * 2 || by < -20 || by - Math.max(n * 4, 8) * HW > H) continue; // 8: a torre é 1x1 mas bem alta
      const p = s.players[b.owner];
      const lit = visible(b.y * s.w + b.x) || visible((b.y + n - 1) * s.w + b.x + n - 1);
      const depth = b.x + b.y + n;
      const mine = b.owner === s.playerId;
      // contorno no chão: cor do dono / seleção
      objs.push([-1, () => {
        if (sel.has(b.id)) this.diamond(b.x, b.y, n, null, mine ? '#7dff7a' : '#ff6a5a', 2);
        else this.diamond(b.x, b.y, n, b.type === 'fazenda' ? null : 'rgba(0,0,0,0.28)', p.color + 'aa', 1);
      }]);
      if (b.type === 'fazenda') {
        this.hits.push({ kind: 'b', id: b.id, x0: ccx - n * HW, y0: by - n * 2 * HH, x1: ccx + n * HW, y1: by, depth: depth - n, diamond: b });
        objs.push([depth, () => this.bldOverlay(b, p, sel, ccx, by - n * HH * 1.6, n * HW * 1.2)]);
        continue;
      }
      // arte em tira = prédio animado (BLD_FPS quadros/s, cada prédio numa fase); só anima pronto
      const img = bldFrame(rtsBuildingSprite(b.type, p.color, p.age, p.race, p.faction), n, b.built < 1 ? 0 : now * BLD_FPS + b.id * 1.7);
      let w, h;
      if (isExternal(img)) { w = n * 2 * HW; h = img.height * (w / img.width); }
      else { w = n * 2 * HW * 0.8; h = w; }
      const top = isExternal(img) ? by - h : by - n * HH * 0.45 - h;
      this.hits.push({ kind: 'b', id: b.id, x0: ccx - w / 2, y0: top, x1: ccx + w / 2, y1: by, depth, img, w, h, b });
      objs.push([depth, () => {
        const im = lit ? img : darkened(img);
        const fa = this.fadeAlpha('b' + b.id, this.fade.has(b.id));
        if (b.built < 1) {
          g.globalAlpha = (0.35 + b.built * 0.6) * fa; g.drawImage(im, ccx - w / 2, top, w, h); g.globalAlpha = 1;
          // andaimes
          g.strokeStyle = '#8a6a3a'; g.lineWidth = Math.max(1, z);
          for (let k = 0; k <= 2; k++) { const xx = ccx - w / 2 + w * (0.15 + k * 0.35); g.beginPath(); g.moveTo(xx, by - n * HH); g.lineTo(xx, top + h * 0.25); g.stroke(); }
        } else { g.globalAlpha = fa; g.drawImage(im, ccx - w / 2, top, w, h); g.globalAlpha = 1; }
        this.bldOverlay(b, p, sel, ccx, top, w * 0.8);
      }]);
    }

    // ---------------- unidades (interpoladas entre os passos da simulação)
    const a = ui.alpha ?? 1;
    const us = 18 * z;
    if (this.dirs.size > s.units.length * 2 + 50) this.dirs.clear();
    for (const u of s.units) {
      if (!visible(Math.floor(u.y) * s.w + Math.floor(u.x))) continue;
      const ix = (u.px ?? u.x) + (u.x - (u.px ?? u.x)) * a, iy = (u.py ?? u.y) + (u.y - (u.py ?? u.y)) * a;
      const [cx, cy] = this.toScreen(ix, iy);
      if (cx < -us || cx > W + us || cy < -us || cy > H + us * 2) continue;
      const race = s.players[u.owner].race, dir = this.facing(s, u);
      const moving = u.px != null && (u.x !== u.px || u.y !== u.py);
      // andando: tira de animação (10 quadros/s, cada unidade numa fase); parado: pose
      const art = this.pickArt(s, u, race, dir, moving);
      if (art) art.img = teamColored(art.img, s.players[u.owner].color); // magenta -> cor do povo
      if (art) this.hits.push({ kind: 'u', id: u.id, cx, cy: cy - 15 * z * UNIT_SCALE, r: 13 * z * UNIT_SCALE, depth: ix + iy, u, fx: cx, fy: cy });
      else this.hits.push({ kind: 'u', id: u.id, cx, cy: cy - us * 0.45, r: us * 0.55, depth: ix + iy, u, fx: cx, fy: cy });
      u._art = art;
      objs.push([ix + iy, () => this.unit(s, u, cx, cy, us, sel, now)]);
    }
    // tronco retirado e carcaça acabando: somem aos poucos
    for (const f of s.fx) {
      if (f.kind === 'toco' && now - f.t < 0.6 && visible(f.y * s.w + f.x)) {
        const [tx, ty] = this.toScreen(f.x + 0.5, f.y + 0.5);
        objs.push([f.x + f.y + 1, () => this.treeFrame(f.oak ? 'arvore_carvalho_tronco' : 'arvore_tronco', 4 + Math.min(3, Math.floor((now - f.t) / 0.15)), tx, ty, 1 - (now - f.t) / 0.6)]);
      } else if (f.kind === 'sumir' && now - f.t < 0.6 && visible(Math.floor(f.y) * s.w + Math.floor(f.x))) {
        objs.push([f.x + f.y, () => this.carcass(s, { ...f, t: -999 }, now, f.t)]);
      }
    }
    // corpos: com arte de morte (unidades/<tipo>/morrer) a unidade cai na direção em que olhava,
    // o corpo fica no chão um tempo e depois some (tira 'sumir'); sem arte, o efeito antigo
    for (const f of s.fx) {
      if (f.kind !== 'morte') continue;
      if (!visible(Math.floor(f.y) * s.w + Math.floor(f.x))) continue;
      const p = s.players[f.owner], e = now - f.t;
      let dir = this.deathDir.get(f);
      if (!dir) { dir = (f.id != null && this.dirs.get(f.id)) || 's'; this.deathDir.set(f, dir); }
      const die = unitDirSprite(f.type, p.race, dir, 'morrer', 0);
      if (die) {
        const n = Math.floor(die.img.width / die.fw), end = Math.max(n / DEATH_FPS, BODY_STAYS);
        if (e > end + BODY_FADE) continue;
        let art = die, frame = Math.min(n - 1, Math.floor(e * DEATH_FPS)), alpha = 1;
        if (e > end) {
          const gone = unitDirSprite(f.type, p.race, dir, 'sumir', 0);
          if (gone) { art = gone; frame = Math.floor((e - end) / BODY_FADE * Math.floor(gone.img.width / gone.fw)); }
          else { frame = n - 1; alpha = 1 - (e - end) / BODY_FADE; }
        }
        const [cx, cy] = this.toScreen(f.x, f.y);
        objs.push([f.x + f.y - 0.01, () => this.deathFrame(art, frame, cx, cy, p.color, alpha)]);
        continue;
      }
      if (e > 1.5) continue;
      const [cx, cy] = this.toScreen(f.x, f.y);
      objs.push([f.x + f.y - 0.01, () => {
        g.globalAlpha = 1 - (now - f.t) / 1.5;
        g.save(); g.translate(cx, cy - us * 0.2); g.rotate(1.4);
        g.drawImage(unitSprite(f.type, p.color, p.race), -us / 2, -us / 2, us, us);
        g.restore(); g.globalAlpha = 1;
      }]);
    }

    // ---------------- quem passa atrás de um prédio ou de uma árvore: o que está na frente fica a 40%
    const bh = this.hits.filter(h => h.kind === 'b' && h.img);
    const inRect = (h, x, y) => x > h.x0 && x < h.x1 && y > h.y0 && y < h.y1;
    const onFoot = (b, x, y) => x >= b.x && y >= b.y && x <= b.x + b.size && y <= b.y + b.size;
    this.fade = new Set();
    this.fadeTrees = new Set();
    for (const h of this.hits) {
      if (h.kind !== 'u') continue;
      // testa o corpo inteiro (pés, meio e cabeça), não só um ponto
      const pts = [[h.cx, h.cy], [h.cx, h.fy - 2], [h.cx, h.cy - h.r * 0.8]];
      for (const b of bh) if (h.depth < b.depth && pts.some(([px, py]) => inRect(b, px, py))) this.fade.add(b.id);
      for (const tr of this.treeRects) if (h.depth < tr.depth && pts.some(([px, py]) => inRect(tr, px, py))) this.fadeTrees.add(tr.i);
    }
    // com unidades suas selecionadas, apontar para o chão atrás de um prédio deixa ele transparente
    // (e a ordem vai para o chão); sem seleção, passar o mouse no prédio só o destaca
    this.cursorFade = new Set();
    const aiming = [...sel].some(id => { const e = s.ents.get(id); return e?.kind === 'u' && e.owner === s.playerId; });
    if (gw && aiming) for (const b of bh)
      if (inRect(b, hov.x, hov.y) && gw[0] + gw[1] < b.depth && !onFoot(b.b, gw[0], gw[1])) { this.fade.add(b.id); this.cursorFade.add(b.id); }

    // ---------------- tudo o que fica em pé, de trás para a frente
    objs.sort((p, q) => p[0] - q[0]);
    for (const o of objs) o[1]();

    // o que cada aldeão está carregando (por cima de tudo, para nunca sumir atrás de nada)
    for (const [u, cx, cy, us2] of this.carryIcons) this.carryIcon(u, cx, cy, us2, now);
    // destaque do que está sob o cursor
    if (hov && !ui.ghost) this.hoverInfo(s, hov, gw, us, seen);

    // flechas (com arco)
    g.strokeStyle = '#e8e0c0'; g.lineWidth = Math.max(1, z * 0.8);
    for (const pr of s.proj) {
      const k = Math.min(1, pr.t / pr.dur), k2 = Math.max(0, k - 0.08);
      const x = pr.x + (pr.tx - pr.x) * k, y = pr.y + (pr.ty - pr.y) * k;
      if (!visible(Math.floor(y) * s.w + Math.floor(x))) continue;
      const x2 = pr.x + (pr.tx - pr.x) * k2, y2 = pr.y + (pr.ty - pr.y) * k2;
      const [ax, ay] = this.toScreen(x, y), [bx2, by2] = this.toScreen(x2, y2);
      const lift = 10 * z, arc = 18 * z;
      g.beginPath(); g.moveTo(bx2, by2 - lift - Math.sin(k2 * Math.PI) * arc); g.lineTo(ax, ay - lift - Math.sin(k * Math.PI) * arc); g.stroke();
    }
    // marcadores de ordem (clique direito)
    for (const m of ui.markers || []) {
      const k = (performance.now() - m.t0) / 500;
      if (k > 1) continue;
      const [mx, my] = this.toScreen(m.x, m.y);
      g.strokeStyle = m.color; g.lineWidth = 2;
      g.beginPath(); g.ellipse(mx, my, HW * 0.7 * (1 - k * 0.5), HH * 0.7 * (1 - k * 0.5), 0, 0, 7); g.stroke();
    }
    // fantasma de construção
    if (ui.ghost) {
      const { type, x, y, ok } = ui.ghost, B = BUILDINGS[type], p = s.players[ui.ghost.owner ?? s.playerId], n = B.size;
      this.diamond(x, y, n, ok ? 'rgba(80,255,120,0.25)' : 'rgba(255,60,60,0.35)', ok ? '#7dff7a' : '#ff5a4a', 2);
      if (type !== 'fazenda') {
        const img = bldFrame(rtsBuildingSprite(type, p.color, p.age, p.race, p.faction), n, 0);
        const [bx, by] = this.toScreen(x + n, y + n), [ccx] = this.toScreen(x + n / 2, y + n / 2);
        let w, h;
        if (isExternal(img)) { w = n * 2 * HW; h = img.height * (w / img.width); } else { w = n * 2 * HW * 0.8; h = w; }
        const top = isExternal(img) ? by - h : by - n * HH * 0.45 - h;
        g.globalAlpha = 0.6; g.drawImage(img, ccx - w / 2, top, w, h); g.globalAlpha = 1;
      }
      if (B.tiro) {
        const [cx, cy] = this.toScreen(x + n / 2, y + n / 2), r = (B.tiro.range + n / 2) * Math.SQRT2;
        g.strokeStyle = 'rgba(255,255,255,0.3)'; g.lineWidth = 1;
        g.beginPath(); g.ellipse(cx, cy, r * HW, r * HH, 0, 0, 7); g.stroke();
      }
    }
    // caixa de seleção
    if (ui.box) {
      const { x0: bx0, y0: by0, x1: bx1, y1: by1 } = ui.box;
      g.fillStyle = 'rgba(125,255,122,0.08)'; g.fillRect(Math.min(bx0, bx1), Math.min(by0, by1), Math.abs(bx1 - bx0), Math.abs(by1 - by0));
      g.strokeStyle = '#7dff7a'; g.lineWidth = 1; g.strokeRect(Math.min(bx0, bx1) + 0.5, Math.min(by0, by1) + 0.5, Math.abs(bx1 - bx0), Math.abs(by1 - by0));
    }
    this.trackAttacks(s, ui);
    this.minimap(s, reveal);
  }

  unit(s, u, cx, cy, us, sel, now) {
    const g = this.g, z = this.cam.zoom, p = s.players[u.owner];
    const working = u.working && (u.order?.t === 'gather' || u.order?.t === 'farm' || u.order?.t === 'build');
    const bob = working && !u._art ? Math.abs(Math.sin(now * 8 + u.id)) * z * 1.5 : 0;
    // sombra / anel (elipse 2:1 = círculo no chão isométrico)
    g.fillStyle = 'rgba(0,0,0,0.35)';
    g.beginPath(); g.ellipse(cx, cy, us * 0.32, us * 0.16, 0, 0, 7); g.fill();
    if (sel.has(u.id)) { g.strokeStyle = u.owner === s.playerId ? '#7dff7a' : '#ff6a5a'; g.lineWidth = 2; g.beginPath(); g.ellipse(cx, cy, us * 0.4, us * 0.2, 0, 0, 7); g.stroke(); }
    else { g.strokeStyle = p.color; g.lineWidth = 1.5; g.beginPath(); g.ellipse(cx, cy, us * 0.32, us * 0.16, 0, 0, 7); g.stroke(); }
    this.unitBody(s, u, cx, cy, us, null, bob);
    if (u._art) us = 30 * z * UNIT_SCALE; // barras e marcas acima da cabeça
    if (u.carry && u.carry.a > 0.5) this.carryIcons.push([u, cx, cy, us]); // desenhado depois, por cima de tudo
    const alt = this.ui?.alt, mine = u.owner === s.playerId;
    if (sel.has(u.id) || u.hp < u.maxhp || alt) this.bar(cx - us * 0.3, cy - us * 1.05, us * 0.6, u.hp / u.maxhp);
    if (u.hitT && now - u.hitT < 0.15) { g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(cx - us * 0.3, cy - us * 0.85, us * 0.6, us * 0.8); }
    // aldeão parado: "!" piscando; com Alt, ícone do que cada um está fazendo
    if (mine && UNITS[u.type].villager && !u.order) {
      if (Math.floor(performance.now() / 400) % 2 === 0 || alt) this.bang(cx, cy - us * 1.05 - 6 * z);
    } else if (alt && mine) this.taskIcon(u, cx, cy - us * 1.05 - 5 * z);
  }
  /** Desenha só o corpo da unidade. tint: cor da silhueta, 'outline' = contorno branco. */
  unitBody(s, u, cx, cy, us, tint = null, bob = 0) {
    const g = this.g, z = this.cam.zoom, p = s.players[u.owner];
    const map = img => tint === 'outline' ? outlined(img) : tint ? tinted(img, tint) : img;
    const o = tint === 'outline' ? 1 : 0; // o contorno é 1 px maior de cada lado
    const art = u._art;
    if (art) { // sua arte: o pé (última linha com pixel) fica no ponto da unidade
      const k = z * UNIT_SCALE;
      g.save();
      g.translate(cx, cy - bob);
      if (art.flip) g.scale(-1, 1);
      g.drawImage(map(art.img), art.sx, 0, art.fw + 2 * o, art.fw + 2 * o, (-art.fw / 2 - o) * k, (-art.foot - o) * k, (art.fw + 2 * o) * k, (art.fw + 2 * o) * k);
      g.restore();
    } else {
      const spr = unitSprite(u.type, p.color, p.race), k = us / spr.width;
      g.save();
      g.translate(cx, cy - us * 0.9 - bob);
      if (u.face < 0) g.scale(-1, 1);
      const im = map(spr);
      g.drawImage(im, (-spr.width / 2 - o) * k, -o * k, im.width * k, im.height * k);
      g.restore();
    }
  }
  /** Ícone do recurso carregado: num medalhão escuro ao lado da cabeça, com um anel que enche
   *  conforme a carga (cheio = hora de voltar ao depósito). Balança de leve. */
  carryIcon(u, cx, cy, us, now) {
    const g = this.g, z = this.cam.zoom, r = u.carry.r;
    const cap = UNITS[u.type].carry || 10, full = Math.min(1, u.carry.a / cap);
    const side = u.face < 0 ? -1 : 1;
    const x = cx + side * us * 0.5, y = cy - us * 1.02 + Math.sin(now * 3 + u.id) * z * 0.6;
    const R = 8 * z;
    g.fillStyle = 'rgba(16,12,8,0.82)';
    g.beginPath(); g.arc(x, y, R, 0, 7); g.fill();
    // anel da carga
    g.lineWidth = Math.max(1.5, z * 1.2);
    g.strokeStyle = 'rgba(255,255,255,0.15)';
    g.beginPath(); g.arc(x, y, R, 0, 7); g.stroke();
    g.strokeStyle = full >= 1 ? '#7dff7a' : RES_INFO[r]?.cor || '#ddd';
    g.beginPath(); g.arc(x, y, R, -Math.PI / 2, -Math.PI / 2 + full * Math.PI * 2); g.stroke();
    const icon = resourceIcon(r), w = 13 * z;
    g.drawImage(icon, x - w / 2, y - w / 2, w, w);
  }
  /** "!" amarelo (aldeão sem nada para fazer) */
  bang(x, y) {
    const g = this.g, z = this.cam.zoom;
    g.fillStyle = '#1a1208'; g.fillRect(x - 2 * z, y - 6 * z, 4 * z, 9 * z);
    g.fillStyle = '#ffd04a'; g.fillRect(x - z, y - 5 * z, 2 * z, 4 * z); g.fillRect(x - z, y + 0.5 * z, 2 * z, 1.5 * z);
  }
  /** Ícone pequeno da tarefa (com Alt) */
  taskIcon(u, x, y) {
    const g = this.g, z = this.cam.zoom, o = u.order;
    if (!o) return;
    const r = 3 * z;
    g.fillStyle = 'rgba(10,8,6,0.75)'; g.fillRect(x - r - z, y - r - z, 2 * r + 2 * z, 2 * r + 2 * z);
    if (o.t === 'gather' || o.t === 'farm' || o.t === 'return') {
      const res = o.t === 'farm' ? 'comida' : o.res || u.carry?.r;
      g.fillStyle = RES_INFO[res]?.cor || '#ccc';
      g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r, y); g.lineTo(x, y + r); g.lineTo(x - r, y); g.closePath(); g.fill();
    } else if (o.t === 'build') { // martelo
      g.fillStyle = '#9a6a3a'; g.fillRect(x - z * 0.5, y - r * 0.4, z, r * 1.4);
      g.fillStyle = '#c8c8d0'; g.fillRect(x - r * 0.8, y - r, r * 1.6, r * 0.7);
    } else if (o.t === 'attack' || o.t === 'amove') { // espada
      g.strokeStyle = '#ff6a5a'; g.lineWidth = z;
      g.beginPath(); g.moveTo(x - r, y + r); g.lineTo(x + r, y - r); g.moveTo(x - r * 0.9, y - r * 0.1); g.lineTo(x + r * 0.1, y + r * 0.9); g.stroke();
    } else { // andando
      g.fillStyle = '#e8e8e8';
      g.beginPath(); g.moveTo(x + r, y); g.lineTo(x - r * 0.6, y - r * 0.8); g.lineTo(x - r * 0.6, y + r * 0.8); g.closePath(); g.fill();
    }
  }
  /** Contorno + etiqueta do que está sob o cursor. */
  hoverInfo(s, hov, gw, us, seen) {
    const g = this.g;
    let h = this.pick(hov.x, hov.y);
    if (h?.kind === 'b' && this.cursorFade?.has(h.id)) h = null; // apontando para trás do prédio
    let title = null, info = '';
    const own = id => id === s.playerId ? '' : ' — ' + s.players[id].nome;
    if (h?.kind === 'u') {
      const u = h.u;
      this.unitBody(s, u, h.fx, h.fy, us, 'outline');
      this.unitBody(s, u, h.fx, h.fy, us);
      title = unitName(s, u) + own(u.owner);
      info = 'Vida ' + Math.ceil(u.hp) + '/' + u.maxhp;
    } else if (h?.kind === 'b') {
      const b = s.ents.get(h.id);
      if (!b) return;
      if (h.img) {
        const sc = h.w / h.img.width, fa = this.fadeA.get('b' + b.id) ?? 1;
        g.drawImage(outlined(h.img), h.x0 - sc, h.y0 - sc, h.w + 2 * sc, h.h + 2 * sc);
        g.globalAlpha = fa * (b.built < 1 ? 0.35 + b.built * 0.6 : 1); g.drawImage(h.img, h.x0, h.y0, h.w, h.h); g.globalAlpha = 1;
      }
      this.diamond(b.x, b.y, b.size, null, 'rgba(255,255,255,0.8)', 1);
      title = BUILDINGS[b.type].nome + own(b.owner);
      info = b.built < 1 ? 'Construindo ' + Math.floor(b.built * 100) + '%' : b.type === 'fazenda' ? Math.floor(b.farmAmt) + ' de comida' : 'Vida ' + Math.ceil(b.hp) + '/' + b.maxhp;
    } else {
      // recurso: jazida (h.kind === 'res') ou tile sob o cursor (floresta, frutas, caça...)
      const tx = h?.kind === 'res' ? h.x : Math.floor(gw[0]), ty = h?.kind === 'res' ? h.y : Math.floor(gw[1]);
      if (tx < 0 || ty < 0 || tx >= s.w || ty >= s.h) return;
      const t = s.tiles[ty * s.w + tx];
      if (t && seen(ty * s.w + tx) && t.muda && !t.res) { // muda crescendo
        this.diamond(tx, ty, 1, 'rgba(255,255,255,0.1)', '#ffffff', 1);
        const left = Math.max(0, MUDA_TEMPO - (s.time - t.muda.t0));
        title = t.muda.oak ? 'Muda de carvalho' : 'Muda de árvore'; info = left > 0 ? 'Vira árvore em ' + Math.ceil(left / 60) + ' min' : 'Vai virar árvore assim que o chão ficar livre';
      } else {
      if (!t || !seen(ty * s.w + tx) || !(t.amt > 0) || !(t.t === 'floresta' || t.res || t.veg)) return;
      this.diamond(tx, ty, 1, 'rgba(255,255,255,0.1)', '#ffffff', 1);
      if (t.veg) { title = 'Vegetação'; info = 'Impede construir · clique direito com aldeões para limpar'; }
      else {
      title = t.t === 'floresta' ? 'Floresta' : RESOURCES[t.res]?.nome || NODES[t.res]?.nome || t.res;
      const n = nodeOf(t);
      info = Math.floor(t.amt) + ' de ' + (RES_INFO[n?.res]?.nome?.toLowerCase() || 'recurso');
      }
      }
    }
    if (!title) return;
    // etiqueta perto do cursor
    g.font = 'bold 12px sans-serif';
    const tw = g.measureText(title).width;
    g.font = '11px sans-serif';
    const w = Math.max(tw, g.measureText(info).width) + 12;
    let x = hov.x + 16, y = hov.y + 18;
    if (x + w > this.c.width) x = hov.x - w - 8;
    if (y + 34 > this.c.height) y = hov.y - 40;
    g.fillStyle = 'rgba(20,14,8,0.88)'; g.fillRect(x, y, w, 34);
    g.strokeStyle = '#6a5434'; g.lineWidth = 1; g.strokeRect(x + 0.5, y + 0.5, w - 1, 33);
    g.font = 'bold 12px sans-serif'; g.fillStyle = '#f0e0b8'; g.fillText(title, x + 6, y + 14);
    g.font = '11px sans-serif'; g.fillStyle = '#c8b890'; g.fillText(info, x + 6, y + 28);
  }
  /** grade isométrica (tecla G) */
  tileGrid(cx, cy) {
    const g = this.g, z = this.cam.zoom;
    g.strokeStyle = 'rgba(0,0,0,0.4)'; g.lineWidth = 1;
    g.beginPath(); g.moveTo(cx, cy - 8 * z); g.lineTo(cx + 16 * z, cy); g.lineTo(cx, cy + 8 * z); g.lineTo(cx - 16 * z, cy); g.closePath(); g.stroke();
  }
  /** Vida das suas coisas caiu? Alerta no minimapa (no máximo 1 a cada 6 s por região). */
  trackAttacks(s, ui) {
    const now = performance.now(), next = new Map();
    const check = (e, x, y) => {
      const prev = this.hpPrev.get(e.id);
      next.set(e.id, e.hp);
      if (prev == null || e.hp >= prev - 0.01) return;
      if (this.alerts.some(a => now - a.t < 6000 && Math.hypot(a.x - x, a.y - y) < 12)) return;
      this.alerts.push({ x, y, t: now });
      ui.onAlert?.(x, y);
    };
    for (const u of s.units) if (u.owner === s.playerId) check(u, u.x, u.y);
    for (const b of s.buildings) if (b.owner === s.playerId && b.built >= 1) check(b, b.x + b.size / 2, b.y + b.size / 2);
    this.hpPrev = next;
    this.alerts = this.alerts.filter(a => now - a.t < 6000);
  }
  /** Escolhe a animação: correndo, andando, atacando ou parado (com o que existir de arte). */
  pickArt(s, u, race, dir, moving) {
    const t = s.time + u.id * 0.37;
    const A = (anim, fps) => unitDirSprite(u.type, race, dir, anim, t * fps);
    // a ferramenta na mão segue o último trabalho: depois de minerar ele anda com a picareta;
    // depois de cortar árvore (ou no começo), com o machado
    if (u.working && u.working in TOOL_OF) u._tool = TOOL_OF[u.working];
    if (moving) return (u.run && A('correr', 12)) || (u._tool && A('andar_' + u._tool, 10)) || A('andar', 10) || A('correr', 10) || unitDirSprite(u.type, race, dir);
    // trabalhando: cortar árvore/mato, minerar, coletar, plantar, construir (se houver a arte)
    if (u.working) {
      // carne de caça: o aldeão agachado corta a carcaça (a carcaça vai mudando de etapa enquanto isso)
      const o = u.order, meat = u.working === 'comida' && o?.t === 'gather' && s.tiles[o.y * s.w + o.x]?.res === 'carne';
      const a = (meat && A('carnear', 10)) || A(WORK_ANIM[u.working] || 'trabalhar', 10) || A('trabalhar', 10);
      if (a) return a;
    }
    // atacando: o golpe acompanha o tempo entre ataques (o quadro do meio cai no acerto)
    if (u.order?.t === 'attack') {
      const a0 = unitDirSprite(u.type, race, dir, 'atacar', 0);
      if (a0) { const n = Math.floor(a0.img.width / a0.fw), rof = UNITS[u.type].rof || 1; return unitDirSprite(u.type, race, dir, 'atacar', Math.min(n - 1, (1 - Math.max(0, u.cd) / rof) * n)); }
    }
    return A('parado', 6) || unitDirSprite(u.type, race, dir) || A('parado', 0) || A('andar', 0);
  }
  /** Um quadro de uma tira de árvore (64x64), com a base do tronco no ponto (x, y) da tela. */
  treeFrame(key, frame, x, y, alpha = 1, dark = false) {
    const img = typeof key === 'string' ? spriteGroup(key)?.[0] : key; // nome do sprite ou a própria imagem
    if (!img) return;
    const g = this.g, z = this.cam.zoom, fw = img.height, n = Math.floor(img.width / fw);
    const src = dark ? darkened(img) : img;
    if (alpha < 1) g.globalAlpha = Math.max(0, alpha);
    const k = z * (this.treeScale ?? TREE_SCALE), pad = (fw - 64) / 2; // quadros maiores (carvalho caído) mantêm a base no centro
    g.drawImage(src, (Math.min(frame, n - 1) % n) * fw, 0, fw, fw, x - (TREE_AX + pad) * k, y + 2 * z - (TREE_AY + pad) * k, fw * k, fw * k);
    g.globalAlpha = 1;
  }
  /** Árvore em pé balançando; levando golpes enquanto é cortada; caindo; tronco no chão. */
  tree(t, cx, cy, lit, now, i) {
    const h = hash2(t.x, t.y, 91);
    const a = this.fadeAlpha('t' + i, this.fadeTrees.has(i));
    const oak = t.res === 'madeira' && spriteGroup('arvore_carvalho_balanco'); // madeira nobre = carvalho
    const pre = oak ? 'arvore_carvalho_' : 'arvore_';
    if (t.felled) {
      const e = now - (t.fallT ?? -99);
      if (e < 0.9) this.treeFrame(pre + 'queda', Math.floor(e / 0.11), cx, cy, 1, !lit);
      else this.treeFrame(pre + 'tronco', 2, cx, cy, 1, !lit);
      return;
    }
    if (t.chopT != null && now - t.chopT < 0.45) {
      const hits = spriteGroup(pre + 'golpe');
      if (hits) { this.treeFrame(hits[Math.floor(h * hits.length)], Math.floor(now * 16) % 8, cx, cy, a, !lit); return; }
    }
    this.treeFrame(oak ? 'arvore_carvalho_balanco' : h < 0.5 ? 'arvore_balanco_a' : 'arvore_balanco_b', Math.floor(now * 5 + h * 8) % 8, cx, cy, a, !lit);
  }
  /** Opacidade de um prédio/árvore: desce suave até 40% quando alguém está atrás, volta a 100% depois. */
  fadeAlpha(key, faded) {
    // prédios ficam com 60% de opacidade, árvores com 40% (copas grandes escondem mais)
    const cur = this.fadeA.get(key) ?? 1, want = faded ? (key[0] === 'b' ? 0.6 : 0.4) : 1;
    const a = Math.abs(want - cur) < 0.02 ? want : cur + (want - cur) * 0.25;
    if (a === 1) this.fadeA.delete(key); else this.fadeA.set(key, a);
    return a;
  }
  /** Um quadro da morte de uma unidade (tira 'morrer' ou 'sumir'), com a cor do dono. */
  deathFrame(art, frame, cx, cy, color, alpha = 1) {
    const g = this.g, k = this.cam.zoom * UNIT_SCALE, n = Math.floor(art.img.width / art.fw);
    if (frame >= n || alpha <= 0) return;
    g.save(); g.translate(cx, cy); if (art.flip) g.scale(-1, 1);
    g.globalAlpha = Math.min(1, alpha);
    g.drawImage(teamColored(art.img, color), Math.max(0, frame) * art.fw, 0, art.fw, art.fw,
      -art.fw / 2 * k, -(art.foot - DEATH_SHADOW) * k, art.fw * k, art.fw * k);
    g.restore(); g.globalAlpha = 1;
  }
  /** Animal morto: toca a animação de morte e fica no chão. Enquanto os aldeões tiram a carne, mostra
   *  a etapa do abate pela carne que resta (tira 'carcaca': inteiro -> ossada); acabou, a ossada some. */
  carcass(s, c, now, fadeFrom = null, frac = 1) {
    const g = this.g, z = this.cam.zoom * UNIT_SCALE;
    c.dir = c.dir || this.dirs.get(c.id) || 'se';
    const dying = fadeFrom == null;
    const die = unitDirSprite(c.type, 'humanos', c.dir, 'morrer', 0);
    const cut = unitDirSprite(c.type, 'humanos', c.dir, 'carcaca', 0);
    let art, frame, alpha = 1;
    if (!dying && cut) {                                   // carne acabou: a ossada some aos poucos
      art = cut; frame = Math.floor(cut.img.width / cut.fw) - 1; alpha = 1 - (now - fadeFrom) / 0.6;
    } else if (!dying && (art = unitDirSprite(c.type, 'humanos', c.dir, 'sumir', 0))) {
      frame = Math.floor((now - fadeFrom) / 0.15);
    } else {
      art = die;
      if (!art) return;
      const n = Math.floor(art.img.width / art.fw);
      frame = dying ? Math.floor((now - c.t) * 12) : n - 1;
      if (!dying) alpha = 1 - (now - fadeFrom) / 0.6;
      // morte já tocada e alguém tirou carne: etapa do abate (0 = inteiro ... última = ossada)
      if (cut && dying && frame >= n - 1 && frac < 0.999) {
        const m = Math.floor(cut.img.width / cut.fw);
        art = cut; frame = Math.min(m - 1, 1 + Math.floor((1 - Math.max(0, frac)) * (m - 1)));
      }
    }
    const n = Math.floor(art.img.width / art.fw);
    const foot = art === cut && die ? die.foot : art.foot;   // a poça de sangue não mexe no ponto do pé
    const [x, y] = this.toScreen(c.x, c.y);
    g.save(); g.translate(x, y); if (art.flip) g.scale(-1, 1);
    g.globalAlpha = Math.max(0, alpha);
    g.drawImage(art.img, Math.min(frame, n - 1) * art.fw, 0, art.fw, art.fw, -art.fw / 2 * z, -foot * z, art.fw * z, art.fw * z);
    g.restore(); g.globalAlpha = 1;
  }
  /** Para onde a unidade olha: para o alvo enquanto trabalha/luta, senão para onde anda. */
  facing(s, u) {
    let dx = u.x - (u.px ?? u.x), dy = u.y - (u.py ?? u.y);
    const o = u.order;
    if (dx * dx + dy * dy < 1e-6 && o) {
      let tx = null, ty = null;
      if (o.t === 'gather' && o.x != null) { tx = o.x + 0.5; ty = o.y + 0.5; }
      else if (o.id != null) { const e = s.ents.get(o.id); if (e) { if (e.kind === 'u') { tx = e.x; ty = e.y; } else { tx = e.x + e.size / 2; ty = e.y + e.size / 2; } } }
      if (tx != null && Math.hypot(tx - u.x, ty - u.y) < 3) { dx = tx - u.x; dy = ty - u.y; }
    }
    if (dx * dx + dy * dy > 1e-6) this.dirs.set(u.id, screenDir(dx, dy));
    return this.dirs.get(u.id) || 's';
  }
  bldOverlay(b, p, sel, cx, top, bw) {
    const g = this.g;
    if (sel.has(b.id) && b.rally && b.owner === this.lastPid) { const [fx, fy] = this.toScreen(b.rally[0], b.rally[1]); this.flag(fx, fy, p.color); }
    if (sel.has(b.id) || b.hp < b.maxhp || b.built < 1 || this.ui?.alt) this.bar(cx - bw / 2, top - 6, bw, b.built < 1 ? b.built : b.hp / b.maxhp, b.built < 1 ? '#e6b422' : null);
    if (b.queue.length && b.owner === this.lastPid) {
      const q = b.queue[0];
      g.fillStyle = '#5aa0e0'; g.fillRect(cx - bw / 2, top - 1, bw * Math.min(1, q.t / q.total), 3);
    }
  }
  /** losango no chão cobrindo n x n tiles a partir de (x, y) */
  diamond(x, y, n, fill, stroke, lw = 1) {
    const g = this.g;
    const pts = [this.toScreen(x, y), this.toScreen(x + n, y), this.toScreen(x + n, y + n), this.toScreen(x, y + n)];
    g.beginPath(); pts.forEach(([px, py], i) => i ? g.lineTo(px, py) : g.moveTo(px, py)); g.closePath();
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); }
  }
  bar(x, y, w, f, col = null) {
    const g = this.g, h = Math.max(3, this.cam.zoom * 1.5);
    g.fillStyle = '#200'; g.fillRect(x, y, w, h);
    g.fillStyle = col || (f > 0.5 ? '#5d5' : f > 0.25 ? '#dd5' : '#e44');
    g.fillRect(x, y, w * Math.max(0, Math.min(1, f)), h);
  }
  flag(x, y, color) {
    const g = this.g, z = this.cam.zoom;
    g.fillStyle = '#3a2a1a'; g.fillRect(x, y - 10 * z, z, 10 * z);
    g.fillStyle = color; g.fillRect(x + z, y - 10 * z, 5 * z, 3 * z);
  }

  /** O que está sob o cursor (na tela): unidade, prédio ou recurso — o da frente ganha. */
  pick(sx, sy, filter = null) {
    let best = null, bd = Infinity;
    for (const h of this.hits) {
      if (h.kind !== 'u' || (filter && !filter(h))) continue;
      const d = Math.hypot(h.cx - sx, h.cy - sy);
      if (d < h.r && d < bd) { bd = d; best = h; }
    }
    if (best) return best;
    for (const h of this.hits) {
      if (h.kind === 'u' || (filter && !filter(h))) continue;
      if (sx < h.x0 || sx > h.x1 || sy < h.y0 || sy > h.y1) continue;
      if (h.diamond) { const [wx, wy] = this.toWorld(sx, sy), b = h.diamond; if (wx < b.x || wy < b.y || wx > b.x + b.size || wy > b.y + b.size) continue; }
      if (!best || h.depth > best.depth) best = h;
    }
    return best;
  }

  // ---------------- minimapa em losango
  mmGeom(s) {
    const a = Math.min(MM_W / (s.w + s.h), 2 * MM_H / (s.w + s.h));
    return { a, ox: (MM_W - (s.w + s.h) * a) / 2 + s.h * a, oy: (MM_H - (s.w + s.h) * a / 2) / 2 };
  }
  /** pixel do minimapa -> mundo */
  mmToWorld(s, px, py) {
    const { a, ox, oy } = this.mmGeom(s);
    const u = (px - ox) / a, v = (py - oy) * 2 / a;
    return [(u + v) / 2, (v - u) / 2];
  }
  minimap(s, reveal) {
    const mm = this.mm, g = this.mg;
    this.lastPid = s.playerId;
    if (mm.width !== MM_W || mm.height !== MM_H) { mm.width = MM_W; mm.height = MM_H; }
    const now = performance.now();
    if (!this.mmBase || this.mmBase.width !== s.w || now - this.mmT > 700) {
      this.mmT = now;
      const c = this.mmBase || (this.mmBase = document.createElement('canvas'));
      c.width = s.w; c.height = s.h;
      const cg = c.getContext('2d');
      cg.fillStyle = '#000'; cg.fillRect(0, 0, s.w, s.h);
      for (let i = 0; i < s.tiles.length; i++) {
        if (!reveal && !s.vis[i]) continue;
        const t = s.tiles[i];
        const n = t.amt > 0 && t.t !== 'floresta' ? nodeOf(t) : null;
        cg.fillStyle = t.veg ? '#3d6a2c' : n ? RES_INFO[n.res].cor : TERRAINS[t.t].cor;
        cg.fillRect(t.x, t.y, 1, 1);
        if (s.vis[i] === 1 && !reveal) { cg.fillStyle = 'rgba(0,0,0,0.35)'; cg.fillRect(t.x, t.y, 1, 1); }
      }
    }
    const { a, ox, oy } = this.mmGeom(s);
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.fillStyle = '#000'; g.fillRect(0, 0, MM_W, MM_H);
    g.imageSmoothingEnabled = false;
    g.setTransform(a, a / 2, -a, a / 2, ox, oy); // (x, y) do mundo -> losango
    g.drawImage(this.mmBase, 0, 0);
    for (const b of s.buildings) {
      if (!reveal && !s.vis[b.y * s.w + b.x]) continue;
      g.fillStyle = s.players[b.owner].color; g.fillRect(b.x, b.y, b.size, b.size);
    }
    const us = Math.max(1.5, 2 / a);
    for (const u of s.units) {
      if (!reveal && s.vis[Math.floor(u.y) * s.w + Math.floor(u.x)] !== 2) continue;
      g.fillStyle = s.players[u.owner].color; g.fillRect(u.x - us / 2, u.y - us / 2, us, us);
    }
    g.setTransform(1, 0, 0, 1, 0, 0);
    // alertas de ataque: círculos vermelhos pulsando
    const nowA = performance.now();
    for (const al of this.alerts) {
      const k = ((nowA - al.t) % 900) / 900, mx = ox + (al.x - al.y) * a, my = oy + (al.x + al.y) * a / 2;
      g.strokeStyle = 'rgba(255,60,50,' + (1 - k) + ')'; g.lineWidth = 2;
      g.beginPath(); g.arc(mx, my, 3 + k * 12, 0, 7); g.stroke();
    }
    // a tela é um retângulo também no minimapa
    const W = this.c.width, H = this.c.height;
    const toMM = (sx, sy) => { const [wx, wy] = this.toWorld(sx, sy); return [ox + (wx - wy) * a, oy + (wx + wy) * a / 2]; };
    const [x0, y0] = toMM(0, 0), [x1, y1] = toMM(W, H);
    g.strokeStyle = '#fff'; g.lineWidth = 1;
    g.strokeRect(Math.round(x0) + 0.5, Math.round(y0) + 0.5, x1 - x0, y1 - y0);
  }
}
