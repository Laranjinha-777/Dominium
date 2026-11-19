// Renderização do mapa em Canvas (pixel art sem suavização).
import { TILE, TERRAINS } from './data.js';
import { terrainSprite, resourceSprite, citySprite, unitSprite, improvementSprite, yieldSprite, materialSprite, buildingIcon } from './sprites.js';
import { isMilitary, cityById, tileYield, tilesInRadius } from './game.js';
import { BUILDINGS } from './data.js';

export class Renderer {
  constructor(canvas, minimap) {
    this.c = canvas; this.g = canvas.getContext('2d');
    this.mm = minimap; this.mg = minimap.getContext('2d');
    this.cam = { x: 0, y: 0, zoom: 3 };
    this.hover = null;
    this.fx = [];
    this.resize();
  }
  get ts() { return TILE * this.cam.zoom; }
  resize() {
    const dpr = 1; // pixel art: 1:1 com CSS
    this.c.width = Math.floor(window.innerWidth * dpr);
    this.c.height = Math.floor(window.innerHeight * dpr);
    this.g.imageSmoothingEnabled = false;
  }
  centerOn(x, y) {
    this.camTarget = null;
    this.cam.x = x * this.ts + this.ts / 2 - this.c.width / 2;
    this.cam.y = y * this.ts + this.ts / 2 - this.c.height / 2;
  }
  // desliza a câmera até o tile (como o Civ faz ao trocar de unidade)
  panTo(x, y) {
    this.camTarget = { x: x * this.ts + this.ts / 2 - this.c.width / 2, y: y * this.ts + this.ts / 2 - this.c.height / 2 };
  }
  stepCamera() {
    const t = this.camTarget;
    if (!t) return;
    const dx = t.x - this.cam.x, dy = t.y - this.cam.y;
    if (Math.abs(dx) + Math.abs(dy) < 2) { this.cam.x = t.x; this.cam.y = t.y; this.camTarget = null; return; }
    this.cam.x += dx * 0.18; this.cam.y += dy * 0.18;
  }
  screenToTile(sx, sy) {
    return [Math.floor((sx + this.cam.x) / this.ts), Math.floor((sy + this.cam.y) / this.ts)];
  }
  setZoom(z, sx = this.c.width / 2, sy = this.c.height / 2) {
    z = Math.max(1, Math.min(5, z));
    if (z === this.cam.zoom) return;
    const wx = (sx + this.cam.x) / this.ts, wy = (sy + this.cam.y) / this.ts;
    this.cam.zoom = z;
    this.cam.x = wx * this.ts - sx; this.cam.y = wy * this.ts - sy;
  }
  clampCam(s) {
    const maxX = s.w * this.ts - this.c.width + 200, maxY = s.h * this.ts - this.c.height + 200;
    this.cam.x = Math.max(-200, Math.min(maxX, this.cam.x));
    this.cam.y = Math.max(-200, Math.min(maxY, this.cam.y));
  }

  draw(s, ui) {
    const g = this.g, ts = this.ts;
    g.imageSmoothingEnabled = false;
    g.fillStyle = '#0b0b10';
    g.fillRect(0, 0, this.c.width, this.c.height);
    this.stepCamera();
    this.clampCam(s);
    const x0 = Math.max(0, Math.floor(this.cam.x / ts)), y0 = Math.max(0, Math.floor(this.cam.y / ts));
    const x1 = Math.min(s.w - 1, Math.ceil((this.cam.x + this.c.width) / ts)), y1 = Math.min(s.h - 1, Math.ceil((this.cam.y + this.c.height) / ts));
    const ox = -this.cam.x, oy = -this.cam.y;
    const vis = s.vis;
    const civs = s.civs;
    const reveal = ui.revealAll;

    // terreno + recursos
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const i = y * s.w + x, t = s.tiles[i];
      if (!vis[i] && !reveal) continue;
      const px = ox + x * ts, py = oy + y * ts;
      g.drawImage(terrainSprite(t.t, t.v), px, py, ts, ts);
      if (t.t === 'agua') this.coast(s, x, y, px, py, ts);
      if (t.imp) g.drawImage(improvementSprite(t.imp), px, py, ts, ts);
      if (t.res) {
        const r = resourceSprite(t.res);
        const sc = this.cam.zoom;
        g.fillStyle = 'rgba(0,0,0,0.45)';
        g.fillRect(px + ts - 9 * sc, py + ts - 9 * sc, 9 * sc, 9 * sc);
        g.drawImage(r, px + ts - 8 * sc, py + ts - 8 * sc, 7 * sc, 7 * sc);
      }
    }
    // território: tinta + bordas
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const i = y * s.w + x, t = s.tiles[i];
      if ((!vis[i] && !reveal) || t.owner < 0) continue;
      const col = civs[t.owner].color;
      const px = ox + x * ts, py = oy + y * ts;
      g.globalAlpha = 0.13; g.fillStyle = col; g.fillRect(px, py, ts, ts); g.globalAlpha = 1;
      g.fillStyle = col;
      const bw = Math.max(2, this.cam.zoom);
      const own = (xx, yy) => xx >= 0 && yy >= 0 && xx < s.w && yy < s.h && s.tiles[yy * s.w + xx].owner === t.owner;
      if (!own(x, y - 1)) g.fillRect(px, py, ts, bw);
      if (!own(x, y + 1)) g.fillRect(px, py + ts - bw, ts, bw);
      if (!own(x - 1, y)) g.fillRect(px, py, bw, ts);
      if (!own(x + 1, y)) g.fillRect(px + ts - bw, py, bw, ts);
    }
    // cidade selecionada: rendimento de cada tile (como no Civ) e tiles trabalhados
    if (ui.selCity && ui.workedTiles) {
      const c = cityById(s, ui.selCity);
      if (c) this.drawYields(s, c, ui.workedTiles, ox, oy, ts);
    }
    // alcance da unidade selecionada
    if (ui.reach) {
      g.fillStyle = 'rgba(255,255,255,0.14)';
      for (const idx of ui.reach.keys()) {
        const x = idx % s.w, y = (idx / s.w) | 0;
        g.fillRect(ox + x * ts, oy + y * ts, ts, ts);
      }
    }
    if (ui.attackables) {
      g.strokeStyle = '#ff4040'; g.lineWidth = 3;
      for (const [x, y] of ui.attackables) g.strokeRect(ox + x * ts + 2, oy + y * ts + 2, ts - 4, ts - 4);
    }
    // caminho em preview
    if (ui.path && ui.path.length) {
      g.fillStyle = '#ffe14a';
      const d = Math.max(4, ts / 6);
      for (const [x, y] of ui.path) g.fillRect(ox + x * ts + ts / 2 - d / 2, oy + y * ts + ts / 2 - d / 2, d, d);
    }

    // cidades
    const fs = Math.max(11, 4 * this.cam.zoom + 2);
    for (const c of s.cities) {
      if (c.x < x0 || c.x > x1 || c.y < y0 || c.y > y1) continue;
      if (!vis[c.y * s.w + c.x] && !reveal) continue;
      const civ = civs[c.civ];
      const px = ox + c.x * ts, py = oy + c.y * ts;
      g.drawImage(citySprite(civ.era, civ.color, civ.race), px, py, ts, ts);
    }

    // unidades (pilhas mostram a mais forte)
    const stacks = new Map();
    for (const u of s.units) {
      if (u.dead) continue;
      if (!reveal && vis[u.y * s.w + u.x] !== 2) continue;
      const k = u.y * s.w + u.x;
      if (!stacks.has(k)) stacks.set(k, []);
      stacks.get(k).push(u);
    }
    const sel = ui.selUnit;
    const now = performance.now();
    for (const [k, list] of stacks) {
      const x = k % s.w, y = (k / s.w) | 0;
      if (x < x0 - 3 || x > x1 + 3 || y < y0 - 3 || y > y1 + 3) {
        for (const v of list) { v.trail = null; v.trailT0 = null; } // fora da tela: não anima depois
        continue;
      }
      let u = list.find(v => v === sel) || list.find(isMilitary) || list[0];
      const civ = civs[u.civ];
      // animação de movimento: interpola ao longo da trilha percorrida
      const mover = list.find(v => v.trail);
      const ap = mover ? this.animPos(mover, now) : null;
      if (ap) u = mover;
      for (const v of list) if (v !== mover && v.trail) { v.trail = null; v.trailT0 = null; }
      const px = ox + (ap ? ap[0] : x) * ts, py = oy + (ap ? ap[1] : y) * ts;
      const onCity = s.tiles[k].city !== -1;
      const sc = onCity ? 0.62 : 0.9;
      const w = ts * sc;
      const ux = onCity ? px - ts * 0.08 : px + (ts - w) / 2, uy = onCity ? py - ts * 0.15 : py + (ts - w) / 2 - ts * 0.04;
      // base com a cor da civ
      g.fillStyle = 'rgba(0,0,0,0.4)';
      g.beginPath(); g.ellipse(ux + w / 2, uy + w * 0.95, w * 0.35, w * 0.12, 0, 0, Math.PI * 2); g.fill();
      g.strokeStyle = civ.color; g.lineWidth = 2;
      g.beginPath(); g.ellipse(ux + w / 2, uy + w * 0.95, w * 0.35, w * 0.12, 0, 0, Math.PI * 2); g.stroke();
      g.drawImage(unitSprite(u.type, civ.color, civ.race), ux, uy, w, w);
      // hp
      if (u.hp < 100) { g.fillStyle = '#300'; g.fillRect(ux + 2, uy + w + 1, w - 4, 3); g.fillStyle = u.hp > 50 ? '#5d5' : u.hp > 25 ? '#dd5' : '#e44'; g.fillRect(ux + 2, uy + w + 1, (w - 4) * u.hp / 100, 3); }
      if (list.length > 1) {
        g.font = `${Math.max(10, fs - 2)}px "Silkscreen", monospace`;
        g.fillStyle = 'rgba(0,0,0,0.75)'; g.fillRect(ux, uy, fs, fs);
        g.fillStyle = '#fff'; g.fillText(String(list.length), ux + 2, uy + fs - 2);
      }
      if (u.civ === s.playerId && list.some(v => v.mov > 0 && !v.fortified)) { g.fillStyle = '#7dff7a'; g.fillRect(ux + w - 5, uy + 1, 4, 4); }
      // obra em andamento: fantasma da melhoria + barra de progresso
      const worker = list.find(v => v.work);
      if (worker && !ap) {
        const wk = worker.work;
        const bw = ts - 8, done = (wk.total - wk.left) / wk.total;
        g.fillStyle = '#1a1208'; g.fillRect(px + 4, py + ts - 7, bw, 5);
        g.fillStyle = '#e6b422'; g.fillRect(px + 4, py + ts - 7, Math.max(2, bw * done), 5);
        g.font = `${Math.max(10, fs - 3)}px "Silkscreen", monospace`;
        g.fillStyle = '#ffe9b0'; g.fillText(`${wk.left}t`, px + 3, py + ts - 9);
      }
      if (sel && list.includes(sel)) { g.strokeStyle = '#fff'; g.lineWidth = 2; g.strokeRect(px + 1, py + 1, ts - 2, ts - 2); }
    }

    // números de dano / textos flutuantes no mapa
    if (s.fx && s.fx.length) { for (const f of s.fx) this.fx.push({ ...f, t0: now }); s.fx.length = 0; }
    this.fx = this.fx.filter(f => now - f.t0 < 1300);
    g.textAlign = 'center';
    for (const f of this.fx) {
      if (!reveal && vis[f.y * s.w + f.x] !== 2) continue;
      const p = (now - f.t0) / 1300;
      const fsz = Math.max(12, 5 * this.cam.zoom);
      g.font = `${fsz}px "Silkscreen", monospace`;
      g.globalAlpha = 1 - p * p;
      const tx = ox + f.x * ts + ts / 2, ty = oy + f.y * ts + ts * 0.3 - p * ts * 0.8;
      g.fillStyle = '#000'; g.fillText(f.text, tx + 2, ty + 2);
      g.fillStyle = f.color; g.fillText(f.text, tx, ty);
      g.globalAlpha = 1;
    }
    g.textAlign = 'left';

    // névoa: explorado mas não visível
    if (!reveal) {
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
        const v = vis[y * s.w + x];
        if (v === 1) { g.fillStyle = 'rgba(8,8,14,0.5)'; g.fillRect(ox + x * ts, oy + y * ts, ts, ts); }
      }
    }
    if (ui.selCity) {
      const c = cityById(s, ui.selCity);
      if (c) { g.strokeStyle = '#ffe14a'; g.lineWidth = 2; g.strokeRect(ox + c.x * ts + 1, oy + c.y * ts + 1, ts - 2, ts - 2); }
    }
    // banners das cidades por cima de tudo (estilo Civ)
    for (const c of s.cities) {
      if (c.x < x0 - 2 || c.x > x1 + 2 || c.y < y0 - 1 || c.y > y1 + 1) continue;
      if (!vis[c.y * s.w + c.x] && !reveal) continue;
      this.drawBanner(s, c, ox + c.x * ts, oy + c.y * ts, ts, ui.banners?.get(c.id), ui.selCity === c.id);
    }
    if (this.hover) {
      const [hx, hy] = this.hover;
      g.strokeStyle = 'rgba(255,255,255,0.5)'; g.lineWidth = 1;
      g.strokeRect(ox + hx * ts + 0.5, oy + hy * ts + 0.5, ts - 1, ts - 1);
    }
    this.drawMinimap(s, reveal);
  }

  animPos(u, now) {
    if (!u.trail || u.trail.length < 2) { u.trail = null; return null; }
    if (!u.trailT0) u.trailT0 = now;
    const per = 110, steps = u.trail.length - 1;
    const p = (now - u.trailT0) / per;
    if (p >= steps) { u.trail = null; u.trailT0 = null; return null; }
    const i = Math.floor(p), f = p - i;
    const [ax, ay] = u.trail[i], [bx, by] = u.trail[i + 1];
    return [ax + (bx - ax) * f, ay + (by - ay) * f - Math.sin(f * Math.PI) * 0.12];
  }

  // [pop] Nome [ícone da produção + turnos]  com barras de crescimento e produção
  drawBanner(s, c, px, py, ts, info, selected) {
    const g = this.g, civ = s.civs[c.civ];
    const fs = Math.max(11, 3 * this.cam.zoom + 4);
    const h = fs + 8;
    g.font = `${fs}px "Silkscreen", monospace`;
    const name = `${c.capital ? '★' : ''}${c.nome}`;
    const nw = g.measureText(name).width;
    const mine = !!info;
    const right = mine ? h + 4 + g.measureText(info.turns).width : 0;
    const w = h + 8 + nw + 8 + right;
    const bx = Math.round(px + ts / 2 - w / 2), by = Math.round(py - h - 4);
    g.fillStyle = 'rgba(12,10,18,0.9)'; g.fillRect(bx, by, w, h);
    g.strokeStyle = selected ? '#ffe14a' : civ.color; g.lineWidth = 2; g.strokeRect(bx + 1, by + 1, w - 2, h - 2);
    g.fillStyle = civ.color; g.fillRect(bx, by, h, h);
    g.fillStyle = '#000'; g.textAlign = 'center'; g.fillText(String(c.pop), bx + h / 2 + 1, by + fs + 2);
    g.fillStyle = '#fff'; g.fillText(String(c.pop), bx + h / 2, by + fs + 1);
    g.textAlign = 'left';
    g.fillStyle = '#fff'; g.fillText(name, bx + h + 8, by + fs + 1);
    if (mine) {
      const ix = bx + h + 8 + nw + 8;
      if (info.icon) g.drawImage(info.icon, ix, by + 2, h - 4, h - 4);
      else { g.fillStyle = '#ffcc00'; g.fillText('!', ix + 4, by + fs + 1); }
      g.fillStyle = info.idle ? '#ffcc00' : '#ffe9b0'; g.fillText(info.turns, ix + h - 2, by + fs + 1);
      // barras: crescimento (verde) e produção (laranja)
      g.fillStyle = '#111'; g.fillRect(bx, by + h, w, 6);
      g.fillStyle = '#6ad06a'; g.fillRect(bx, by + h, w * Math.min(1, info.grow), 3);
      g.fillStyle = '#e6a422'; g.fillRect(bx, by + h + 3, w * Math.min(1, info.prod), 3);
    }
    if (c.hp < 100) { g.fillStyle = '#300'; g.fillRect(bx, by - 4, w, 3); g.fillStyle = '#e44'; g.fillRect(bx, by - 4, w * Math.max(0, c.hp) / 100, 3); }
  }

  drawYields(s, c, worked, ox, oy, ts) {
    const g = this.g;
    const isW = new Set(worked.map(t => t.y * s.w + t.x));
    const z = Math.max(1, this.cam.zoom - 1);
    const ic = 7 * z;
    g.font = `${Math.max(9, 3 * z + 6)}px "Silkscreen", monospace`;
    for (const t of tilesInRadius(s, c.x, c.y, c.radius)) {
      if (t.owner !== c.civ || t.city !== -1) continue;
      const px = ox + t.x * ts, py = oy + t.y * ts;
      const y = tileYield(t);
      const items = [];
      if (y.f) items.push([yieldSprite('food'), y.f]);
      if (y.p) items.push([yieldSprite('prod'), y.p]);
      if (y.g) items.push([yieldSprite('gold'), y.g]);
      for (const [k, v] of Object.entries(y.mat)) if (v) items.push([materialSprite(k), v]);
      const worked = isW.has(t.y * s.w + t.x);
      g.fillStyle = worked ? 'rgba(40,30,0,0.55)' : 'rgba(0,0,0,0.35)';
      g.fillRect(px + 1, py + 1, ts - 2, ts - 2);
      if (worked) { g.strokeStyle = '#ffe14a'; g.lineWidth = 2; g.strokeRect(px + 2, py + 2, ts - 4, ts - 4); }
      // ícones em grade 2 colunas
      items.slice(0, 4).forEach(([img, v], i) => {
        const cx = px + 3 + (i % 2) * (ts / 2), cy = py + 3 + Math.floor(i / 2) * (ic + 3);
        g.drawImage(img, cx, cy, ic, ic);
        if (v > 1) { g.fillStyle = '#000'; g.fillText(String(v), cx + ic + 2, cy + ic); g.fillStyle = '#fff'; g.fillText(String(v), cx + ic + 1, cy + ic - 1); }
      });
    }
  }

  coast(s, x, y, px, py, ts) {
    const g = this.g, sc = this.cam.zoom;
    const land = (xx, yy) => xx >= 0 && yy >= 0 && xx < s.w && yy < s.h && s.tiles[yy * s.w + xx].t !== 'agua';
    g.fillStyle = '#d8c890';
    if (land(x, y - 1)) g.fillRect(px, py, ts, sc);
    if (land(x, y + 1)) g.fillRect(px, py + ts - sc, ts, sc);
    if (land(x - 1, y)) g.fillRect(px, py, sc, ts);
    if (land(x + 1, y)) g.fillRect(px + ts - sc, py, sc, ts);
  }

  drawMinimap(s, reveal) {
    const mm = this.mm, g = this.mg;
    const scale = Math.max(2, Math.floor(260 / s.w));
    if (mm.width !== s.w * scale) { mm.width = s.w * scale; mm.height = s.h * scale; }
    // o mapa em si só é redesenhado a cada 400ms (mapas enormes têm 10 mil tiles)
    const now = performance.now();
    if (!this.mmCache || now - (this.mmT || 0) > 400) {
      this.mmT = now;
      const c = this.mmCache || (this.mmCache = document.createElement('canvas'));
      c.width = mm.width; c.height = mm.height;
      const cg = c.getContext('2d');
      cg.fillStyle = '#000'; cg.fillRect(0, 0, c.width, c.height);
      for (let i = 0; i < s.tiles.length; i++) {
        if (!s.vis[i] && !reveal) continue;
        const t = s.tiles[i];
        cg.fillStyle = t.owner >= 0 ? s.civs[t.owner].color : TERRAINS[t.t].cor;
        cg.fillRect(t.x * scale, t.y * scale, scale, scale);
      }
      for (const cc of s.cities) if (s.vis[cc.y * s.w + cc.x] || reveal) { cg.fillStyle = '#fff'; cg.fillRect(cc.x * scale - 1, cc.y * scale - 1, scale + 2, scale + 2); }
    }
    g.drawImage(this.mmCache, 0, 0);
    const ts = this.ts;
    g.strokeStyle = '#fff'; g.lineWidth = 1;
    g.strokeRect(this.cam.x / ts * scale, this.cam.y / ts * scale, this.c.width / ts * scale, this.c.height / ts * scale);
    this.mmScale = scale;
  }
}
