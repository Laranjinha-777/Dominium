// Pathfinding A* na grade de tiles + grade espacial para buscas de vizinhos.
import { TERRAINS } from '../core/data.js';

const N8 = [[-1, -1, 1.414], [0, -1, 1], [1, -1, 1.414], [-1, 0, 1], [1, 0, 1], [-1, 1, 1.414], [0, 1, 1], [1, 1, 1.414]];

// grade de passagem pré-calculada (1 = dá para andar); atualizada quando prédios surgem/caem
export function rebuildPass(s) {
  s.pass = s.pass || new Uint8Array(s.w * s.h);
  for (let i = 0; i < s.tiles.length; i++) updatePass(s, i);
}
export function updatePass(s, i) {
  const t = s.tiles[i];
  // floresta é obstáculo: ninguém atravessa árvores (nem troncos caídos) — é preciso cortar
  s.pass[i] = TERRAINS[t.t].passavel && t.t !== 'floresta' && (t.bld === -1 || s.ents.get(t.bld)?.walk) ? 1 : 0;
}
export function walkable(s, x, y) {
  if (x < 0 || y < 0 || x >= s.w || y >= s.h) return false;
  return s.pass[y * s.w + x] === 1;
}
// linha reta livre entre dois pontos? (evita A* em distâncias curtas)
export function clearLine(s, x0, y0, x1, y1) {
  const d = Math.hypot(x1 - x0, y1 - y0), n = Math.ceil(d / 0.4);
  for (let i = 1; i <= n; i++) {
    const x = x0 + (x1 - x0) * i / n, y = y0 + (y1 - y0) * i / n;
    if (!walkable(s, Math.floor(x), Math.floor(y))) return false;
  }
  return true;
}
const stepCost = t => (t.t === 'floresta' || t.t === 'pantano' || t.t === 'colina' ? 1.6 : t.veg ? 1.3 : 1);

class Heap {
  constructor() { this.a = []; }
  get size() { return this.a.length; }
  push(v, p) { const a = this.a; a.push([p, v]); let i = a.length - 1; while (i > 0) { const j = (i - 1) >> 1; if (a[j][0] <= a[i][0]) break; [a[i], a[j]] = [a[j], a[i]]; i = j; } }
  pop() {
    const a = this.a, top = a[0], last = a.pop();
    if (a.length) {
      a[0] = last; let i = 0;
      for (;;) { const l = i * 2 + 1, r = l + 1; let m = i; if (l < a.length && a[l][0] < a[m][0]) m = l; if (r < a.length && a[r][0] < a[m][0]) m = r; if (m === i) break; [a[i], a[m]] = [a[m], a[i]]; i = m; }
    }
    return top[1];
  }
}

// goal = retângulo {x, y, w, h} em tiles. Chega quando entra no retângulo
// (se dá para pisar) ou fica adjacente a ele. Devolve lista de pontos [x, y]
// (centros de tile). Se não achar, devolve o caminho até o ponto mais próximo.
let G = null, CAME = null, STAMP = null, stampN = 0;
export function findPath(s, sx, sy, goal, maxNodes = 2500) {
  const W = s.w, N = s.w * s.h;
  if (!G || G.length !== N) { G = new Float32Array(N); CAME = new Int32Array(N); STAMP = new Uint32Array(N); }
  stampN++;
  sx = Math.max(0, Math.min(W - 1, Math.floor(sx))); sy = Math.max(0, Math.min(s.h - 1, Math.floor(sy)));
  const gx0 = goal.x, gy0 = goal.y, gx1 = goal.x + (goal.w || 1) - 1, gy1 = goal.y + (goal.h || 1) - 1;
  const dGoal = (x, y) => Math.max(Math.max(gx0 - x, 0, x - gx1), Math.max(gy0 - y, 0, y - gy1));
  const reached = (x, y) => dGoal(x, y) <= 1;
  const start = sy * W + sx;
  if (reached(sx, sy)) return [];
  const heap = new Heap();
  STAMP[start] = stampN; G[start] = 0; CAME[start] = -1;
  heap.push(start, dGoal(sx, sy));
  let best = start, bestH = dGoal(sx, sy), n = 0, found = -1;
  while (heap.size) {
    const cur = heap.pop();
    const cx = cur % W, cy = (cur / W) | 0;
    if (reached(cx, cy)) { found = cur; break; }
    if (++n > maxNodes) break;
    for (const [dx, dy, c] of N8) {
      const nx = cx + dx, ny = cy + dy;
      if (!walkable(s, nx, ny)) continue;
      // não corta quina entre dois bloqueios
      if (dx && dy && (!walkable(s, cx + dx, cy) || !walkable(s, cx, cy + dy))) continue;
      const ni = ny * W + nx;
      const ng = G[cur] + c * stepCost(s.tiles[ni]);
      if (STAMP[ni] === stampN && G[ni] <= ng) continue;
      STAMP[ni] = stampN; G[ni] = ng; CAME[ni] = cur;
      const h = dGoal(nx, ny);
      if (h < bestH) { bestH = h; best = ni; }
      heap.push(ni, ng + h * 1.05);
    }
  }
  let c = found >= 0 ? found : best;
  const out = [];
  while (c !== -1 && c !== start) { out.push([c % W + 0.5, ((c / W) | 0) + 0.5]); c = CAME[c]; }
  return out.reverse();
}

// grade espacial: buckets de 4x4 tiles
export const CELL = 4;
export function buildGrid(s) {
  const cw = Math.ceil(s.w / CELL), ch = Math.ceil(s.h / CELL);
  const g = s.grid && s.grid.cw === cw ? s.grid : { cw, ch, cells: Array.from({ length: cw * ch }, () => []) };
  for (const c of g.cells) c.length = 0;
  for (const u of s.units) {
    const cx = Math.min(cw - 1, Math.max(0, (u.x / CELL) | 0)), cy = Math.min(ch - 1, Math.max(0, (u.y / CELL) | 0));
    g.cells[cy * cw + cx].push(u);
  }
  s.grid = g;
}
// unidades num raio (aproximado pela grade)
export function unitsNear(s, x, y, r, out = []) {
  const g = s.grid;
  out.length = 0;
  const x0 = Math.max(0, ((x - r) / CELL) | 0), x1 = Math.min(g.cw - 1, ((x + r) / CELL) | 0);
  const y0 = Math.max(0, ((y - r) / CELL) | 0), y1 = Math.min(g.ch - 1, ((y + r) / CELL) | 0);
  const r2 = r * r;
  for (let cy = y0; cy <= y1; cy++) for (let cx = x0; cx <= x1; cx++) {
    for (const u of g.cells[cy * g.cw + cx]) { const dx = u.x - x, dy = u.y - y; if (dx * dx + dy * dy <= r2) out.push(u); }
  }
  return out;
}
