// Renderizador do RTS: terreno, recursos, prédios, unidades (interpoladas),
// flechas, névoa, seleção, fantasma de construção e minimapa.
import { TILE, TERRAINS } from '../core/data.js';
import { UNITS, BUILDINGS, NODES, RES_INFO } from '../rts/defs.js';
import { nodeOf } from '../rts/sim.js';
import { terrainSprite, resourceSprite, unitSprite, rtsBuildingSprite } from './sprites.js';

export class RTSRenderer {
  constructor(canvas, minimap) {
    this.c = canvas; this.g = canvas.getContext('2d');
    this.mm = minimap; this.mg = minimap.getContext('2d');
    this.cam = { x: 0, y: 0, zoom: 2 };
    this.camTarget = null;
    this.resize();
  }
  get ts() { return TILE * this.cam.zoom; }
  resize() { this.c.width = window.innerWidth; this.c.height = window.innerHeight; this.g.imageSmoothingEnabled = false; }
  centerOn(x, y) { this.camTarget = null; this.cam.x = x * this.ts - this.c.width / 2; this.cam.y = y * this.ts - this.c.height / 2 + 60; }
  panTo(x, y) { this.camTarget = { x: x * this.ts - this.c.width / 2, y: y * this.ts - this.c.height / 2 + 60 }; }
  toWorld(sx, sy) { return [(sx + this.cam.x) / this.ts, (sy + this.cam.y) / this.ts]; }
  setZoom(z, sx = this.c.width / 2, sy = this.c.height / 2) {
    z = Math.max(1, Math.min(4, z));
    if (z === this.cam.zoom) return;
    const [wx, wy] = this.toWorld(sx, sy);
    this.cam.zoom = z;
    this.cam.x = wx * this.ts - sx; this.cam.y = wy * this.ts - sy;
    this.camTarget = null;
  }
  clamp(s) {
    const t = this.camTarget;
    if (t) { this.cam.x += (t.x - this.cam.x) * 0.2; this.cam.y += (t.y - this.cam.y) * 0.2; if (Math.abs(t.x - this.cam.x) + Math.abs(t.y - this.cam.y) < 2) this.camTarget = null; }
    this.cam.x = Math.max(-200, Math.min(s.w * this.ts - this.c.width + 200, this.cam.x));
    this.cam.y = Math.max(-120, Math.min(s.h * this.ts - this.c.height + 260, this.cam.y));
  }

  // ui: { sel:Set de ids, box, ghost, reveal, alpha, hover }
  draw(s, ui) {
    const g = this.g, ts = this.ts, z = this.cam.zoom;
    g.imageSmoothingEnabled = false;
    g.fillStyle = '#0b0b10'; g.fillRect(0, 0, this.c.width, this.c.height);
    this.clamp(s);
    const ox = -this.cam.x, oy = -this.cam.y;
    const x0 = Math.max(0, Math.floor(this.cam.x / ts)), y0 = Math.max(0, Math.floor(this.cam.y / ts));
    const x1 = Math.min(s.w - 1, Math.ceil((this.cam.x + this.c.width) / ts)), y1 = Math.min(s.h - 1, Math.ceil((this.cam.y + this.c.height) / ts));
    const vis = s.vis, reveal = ui.reveal;
    const seen = i => reveal || vis[i] > 0, visible = i => reveal || vis[i] === 2;

    // terreno e recursos
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const i = y * s.w + x, t = s.tiles[i];
      if (!seen(i)) continue;
      const px = ox + x * ts, py = oy + y * ts;
      g.drawImage(terrainSprite(t.t, t.v), px, py, ts, ts);
      if (t.t !== 'floresta' && t.res && t.amt > 0 && NODES[t.res]) {
        const r = resourceSprite(t.res === 'trigo' ? 'trigo' : t.res);
        const w = ts * 0.75;
        g.drawImage(r, px + (ts - w) / 2, py + (ts - w) / 2, w, w);
      }
    }
    // marcas de ordens, ruínas, corpos
    const now = s.time;
    for (const f of s.fx) {
      if (f.kind === 'ruina' && now - f.t < 20) { g.fillStyle = 'rgba(40,30,20,0.6)'; const w = f.size * ts; g.fillRect(ox + (f.x - f.size / 2) * ts, oy + (f.y - f.size / 2) * ts, w, w); }
    }
    // prédios
    const sel = ui.sel;
    for (const b of s.buildings) {
      if (b.x + b.size < x0 || b.x > x1 + 1 || b.y + b.size < y0 || b.y > y1 + 1) continue;
      if (!seen(b.y * s.w + b.x)) continue;
      const p = s.players[b.owner];
      const px = ox + b.x * ts, py = oy + b.y * ts, w = b.size * ts;
      g.fillStyle = 'rgba(0,0,0,0.3)'; g.fillRect(px + 3, py + w - 4, w - 2, 4);
      if (b.built < 1) {
        g.globalAlpha = 0.35 + b.built * 0.6;
        g.drawImage(rtsBuildingSprite(b.type, p.color, p.age, p.race), px, py, w, w);
        g.globalAlpha = 1;
        g.strokeStyle = '#8a6a3a'; g.lineWidth = Math.max(1, z);
        for (let k = 0; k <= b.size; k++) { g.beginPath(); g.moveTo(px + k * ts, py); g.lineTo(px + k * ts, py + w); g.stroke(); }
        g.beginPath(); g.moveTo(px, py + w / 2); g.lineTo(px + w, py + w / 2); g.stroke();
      } else g.drawImage(rtsBuildingSprite(b.type, p.color, p.age, p.race), px, py, w, w);
      if (b.type === 'fazenda' && b.built >= 1) { g.fillStyle = 'rgba(0,0,0,0.35)'; g.fillRect(px, py + w * (b.farmAmt / NODES.fazenda.amt), w, w * (1 - b.farmAmt / NODES.fazenda.amt)); }
      // faixa da cor do dono
      g.fillStyle = p.color; g.fillRect(px, py + w - 3, Math.min(w, 6 * z), 3);
      if (sel.has(b.id)) {
        g.strokeStyle = b.owner === s.playerId ? '#7dff7a' : '#ff6a5a'; g.lineWidth = 2; g.strokeRect(px + 1, py + 1, w - 2, w - 2);
        if (b.rally && b.owner === s.playerId) this.flag(ox + b.rally[0] * ts, oy + b.rally[1] * ts, p.color);
      }
      if (sel.has(b.id) || b.hp < b.maxhp || b.built < 1) this.bar(px + 2, py - 6, w - 4, b.built < 1 ? b.built : b.hp / b.maxhp, b.built < 1 ? '#e6b422' : null);
      if (b.queue.length && b.owner === s.playerId) {
        const q = b.queue[0];
        g.fillStyle = '#5aa0e0'; g.fillRect(px + 2, py + w - 7, (w - 4) * Math.min(1, q.t / q.total), 3);
      }
    }
    // unidades (interpoladas entre os passos da simulação)
    const a = ui.alpha ?? 1;
    const order = [];
    for (const u of s.units) {
      if (u.x < x0 - 1 || u.x > x1 + 2 || u.y < y0 - 1 || u.y > y1 + 2) continue;
      if (!visible(Math.floor(u.y) * s.w + Math.floor(u.x))) continue;
      order.push(u);
    }
    order.sort((p, q) => p.y - q.y);
    const us = ts * 0.95;
    for (const u of order) {
      const p = s.players[u.owner];
      const ix = (u.px ?? u.x) + (u.x - (u.px ?? u.x)) * a, iy = (u.py ?? u.y) + (u.y - (u.py ?? u.y)) * a;
      const cx = ox + ix * ts, cy = oy + iy * ts;
      const working = u.working && (u.order?.t === 'gather' || u.order?.t === 'farm' || u.order?.t === 'build');
      const bob = working ? Math.abs(Math.sin(now * 8 + u.id)) * z * 1.5 : 0;
      // sombra/anel
      g.fillStyle = 'rgba(0,0,0,0.35)';
      g.beginPath(); g.ellipse(cx, cy + us * 0.08, us * 0.3, us * 0.1, 0, 0, 7); g.fill();
      if (sel.has(u.id)) { g.strokeStyle = u.owner === s.playerId ? '#7dff7a' : '#ff6a5a'; g.lineWidth = 2; g.beginPath(); g.ellipse(cx, cy + us * 0.08, us * 0.36, us * 0.13, 0, 0, 7); g.stroke(); }
      else { g.strokeStyle = p.color; g.lineWidth = 1.5; g.beginPath(); g.ellipse(cx, cy + us * 0.08, us * 0.3, us * 0.1, 0, 0, 7); g.stroke(); }
      const spr = unitSprite(u.type, p.color, p.race);
      g.save();
      g.translate(cx, cy - us * 0.82 - bob);
      if (u.face < 0) g.scale(-1, 1);
      g.drawImage(spr, -us / 2, 0, us, us);
      g.restore();
      if (u.carry && u.carry.a > 0.5) { g.fillStyle = RES_INFO[u.carry.r].cor; g.fillRect(cx - us * 0.32 * u.face - z * 2, cy - us * 0.55, z * 4, z * 4); }
      if (sel.has(u.id) || u.hp < u.maxhp) this.bar(cx - us * 0.3, cy - us * 0.95, us * 0.6, u.hp / u.maxhp);
      if (u.hitT && now - u.hitT < 0.15) { g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(cx - us * 0.3, cy - us * 0.8, us * 0.6, us * 0.8); }
    }
    // corpos que somem
    for (const f of s.fx) {
      if (f.kind !== 'morte' || now - f.t > 1.5) continue;
      if (!visible(Math.floor(f.y) * s.w + Math.floor(f.x))) continue;
      const p = s.players[f.owner];
      g.globalAlpha = 1 - (now - f.t) / 1.5;
      g.save(); g.translate(ox + f.x * ts, oy + f.y * ts - us * 0.2); g.rotate(1.4);
      g.drawImage(unitSprite(f.type, p.color, p.race), -us / 2, -us / 2, us, us);
      g.restore(); g.globalAlpha = 1;
    }
    // flechas
    g.strokeStyle = '#e8e0c0'; g.lineWidth = Math.max(1, z * 0.8);
    for (const pr of s.proj) {
      const k = Math.min(1, pr.t / pr.dur);
      const x = pr.x + (pr.tx - pr.x) * k, y = pr.y + (pr.ty - pr.y) * k - Math.sin(k * Math.PI) * 0.8;
      const k2 = Math.max(0, k - 0.08);
      const x2 = pr.x + (pr.tx - pr.x) * k2, y2 = pr.y + (pr.ty - pr.y) * k2 - Math.sin(k2 * Math.PI) * 0.8;
      if (!visible(Math.floor(y) * s.w + Math.floor(x))) continue;
      g.beginPath(); g.moveTo(ox + x2 * ts, oy + y2 * ts); g.lineTo(ox + x * ts, oy + y * ts); g.stroke();
    }
    // névoa
    if (!reveal) for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const v = vis[y * s.w + x];
      if (v === 0) { g.fillStyle = '#0b0b10'; g.fillRect(ox + x * ts, oy + y * ts, ts + 1, ts + 1); }
      else if (v === 1) { g.fillStyle = 'rgba(8,8,14,0.5)'; g.fillRect(ox + x * ts, oy + y * ts, ts, ts); }
    }
    // marcadores de ordem (clique direito)
    for (const m of ui.markers || []) {
      const k = (performance.now() - m.t0) / 500;
      if (k > 1) continue;
      g.strokeStyle = m.color; g.lineWidth = 2;
      g.beginPath(); g.ellipse(ox + m.x * ts, oy + m.y * ts, ts * 0.45 * (1 - k * 0.5), ts * 0.2 * (1 - k * 0.5), 0, 0, 7); g.stroke();
    }
    // fantasma de construção
    if (ui.ghost) {
      const { type, x, y, ok } = ui.ghost, B = BUILDINGS[type], p = s.players[s.playerId];
      const px = ox + x * ts, py = oy + y * ts, w = B.size * ts;
      g.globalAlpha = 0.6; g.drawImage(rtsBuildingSprite(type, p.color, p.age, p.race), px, py, w, w); g.globalAlpha = 1;
      g.fillStyle = ok ? 'rgba(80,255,120,0.25)' : 'rgba(255,60,60,0.35)'; g.fillRect(px, py, w, w);
      g.strokeStyle = ok ? '#7dff7a' : '#ff5a4a'; g.lineWidth = 2; g.strokeRect(px, py, w, w);
      if (B.tiro) { g.strokeStyle = 'rgba(255,255,255,0.25)'; g.beginPath(); g.arc(px + w / 2, py + w / 2, (B.tiro.range + B.size / 2) * ts, 0, 7); g.stroke(); }
    }
    // caixa de seleção
    if (ui.box) {
      const { x0: bx0, y0: by0, x1: bx1, y1: by1 } = ui.box;
      g.fillStyle = 'rgba(125,255,122,0.08)'; g.fillRect(Math.min(bx0, bx1), Math.min(by0, by1), Math.abs(bx1 - bx0), Math.abs(by1 - by0));
      g.strokeStyle = '#7dff7a'; g.lineWidth = 1; g.strokeRect(Math.min(bx0, bx1) + 0.5, Math.min(by0, by1) + 0.5, Math.abs(bx1 - bx0), Math.abs(by1 - by0));
    }
    this.minimap(s, reveal);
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

  minimap(s, reveal) {
    const mm = this.mm, g = this.mg;
    const sc = Math.max(1, Math.floor(180 / Math.max(s.w, s.h)));
    if (mm.width !== s.w * sc) { mm.width = s.w * sc; mm.height = s.h * sc; }
    const now = performance.now();
    if (!this.mmBase || now - this.mmT > 700) {
      this.mmT = now;
      const c = this.mmBase || (this.mmBase = document.createElement('canvas'));
      c.width = mm.width; c.height = mm.height;
      const cg = c.getContext('2d');
      cg.fillStyle = '#000'; cg.fillRect(0, 0, c.width, c.height);
      for (let i = 0; i < s.tiles.length; i++) {
        if (!reveal && !s.vis[i]) continue;
        const t = s.tiles[i];
        const n = t.amt > 0 && t.t !== 'floresta' ? nodeOf(t) : null;
        cg.fillStyle = n ? RES_INFO[n.res].cor : TERRAINS[t.t].cor;
        cg.fillRect(t.x * sc, t.y * sc, sc, sc);
        if (s.vis[i] === 1 && !reveal) { cg.fillStyle = 'rgba(0,0,0,0.35)'; cg.fillRect(t.x * sc, t.y * sc, sc, sc); }
      }
    }
    g.drawImage(this.mmBase, 0, 0);
    for (const b of s.buildings) {
      if (!reveal && !s.vis[b.y * s.w + b.x]) continue;
      g.fillStyle = s.players[b.owner].color; g.fillRect(b.x * sc, b.y * sc, b.size * sc, b.size * sc);
    }
    for (const u of s.units) {
      if (!reveal && s.vis[Math.floor(u.y) * s.w + Math.floor(u.x)] !== 2) continue;
      g.fillStyle = s.players[u.owner].color; g.fillRect(u.x * sc - 1, u.y * sc - 1, Math.max(2, sc), Math.max(2, sc));
    }
    const ts = this.ts;
    g.strokeStyle = '#fff'; g.lineWidth = 1;
    g.strokeRect(this.cam.x / ts * sc, this.cam.y / ts * sc, this.c.width / ts * sc, this.c.height / ts * sc);
    this.mmScale = sc;
  }
}
