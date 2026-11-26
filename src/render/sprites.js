// =====================================================================
//  SPRITES — sua pixel art (public/assets, câmera isométrica, 32x32) e,
//  enquanto um desenho não existe, arte provisória gerada por código.
//  O manifesto assets/manifest.json é gerado sozinho pelo Vite com todos
//  os PNGs da pasta. Nomes com sufixo _00, _01... viram variações.
// =====================================================================
import { TILE, RACES } from '../core/data.js';
import { hash2 } from '../core/rng.js';

const cache = new Map();
const external = new Map();
// grupos de variações: "terrain_planicie_00", "_01"... formam o grupo "terrain_planicie"
const groups = new Map();

export async function loadAssets() {
  try {
    const res = await fetch('assets/manifest.json', { cache: 'no-store' });
    if (!res.ok) return;
    const list = await res.json();
    // cada item é o caminho dentro de assets (ex.: "animais/lobo/unit_lobo_correr_se");
    // o nome do arquivo é a chave usada no jogo, a pasta é só organização
    const seqs = new Map(); // animações em quadros soltos: chave da tira -> [{ n, img }]
    await Promise.all(list.map(path => new Promise(ok => {
      const parts = path.split('/'), key = parts.pop();
      // quadro solto exportado pelo editor (ex.: unidades/aldeao/cortar/South-East_0003)
      const fm = FRAME.exec(key);
      const seqKey = fm && parts.length >= 2 ? `unit_${parts[parts.length - 2]}_${parts[parts.length - 1]}_${DIRK[fm[1].toLowerCase()]}` : null;
      const img = new Image();
      img.onload = () => {
        if (seqKey) { if (!seqs.has(seqKey)) seqs.set(seqKey, []); seqs.get(seqKey).push({ n: +fm[2], img }); }
        else external.set(key, img);
        ok();
      };
      img.onerror = () => { console.warn('Sprite não encontrado:', path); ok(); };
      img.src = `assets/${path}.png`;
    })));
    for (const [key, frames] of seqs) external.set(key, frameStrip(key, frames));
    for (const key of [...external.keys()].sort()) {
      if (key.startsWith('unit_')) continue;
      const m = /^(.*)_(\d+)$/.exec(key);
      if (!m) continue;
      if (!groups.has(m[1])) groups.set(m[1], []);
      groups.get(m[1]).push(external.get(key));
    }
  } catch { /* sem manifesto: usa só a arte provisória */ }
}
// ---------------------------------------------------------- animações em quadros soltos
// Basta soltar os quadros exportados (North_0001.png, South-East_0002.png...) numa pasta
// unidades/<unidade>/<animação>/ — o jogo monta a tira sozinho, com quadros quadrados
// (tamanhos diferentes são centralizados, com o pé embaixo).
const FRAME = /^(north|north-east|east|south-east|south|south-west|west|north-west)_(\d+)$/i;
const DIRK = { north: 'n', 'north-east': 'ne', east: 'e', 'south-east': 'se', south: 's', 'south-west': 'sw', west: 'w', 'north-west': 'nw' };
// unidades cuja roupa azul vira cor do time sozinha (o macacão do aldeão)
const TEAM_BLUE = new Set(['aldeao']);
function frameStrip(key, frames) {
  frames.sort((a, b) => a.n - b.n);
  const side = Math.max(...frames.map(f => Math.max(f.img.width, f.img.height)));
  const c = document.createElement('canvas'); c.width = side * frames.length; c.height = side;
  const g = c.getContext('2d');
  frames.forEach((f, k) => g.drawImage(f.img, k * side + Math.floor((side - f.img.width) / 2), side - f.img.height));
  const unit = key.split('_')[1];
  if (TEAM_BLUE.has(unit)) blueToTeam(g, c.width, c.height);
  return c;
}
// azul do macacão -> 4 tons de magenta (pelo brilho); o contorno quase preto fica como está
function blueToTeam(g, w, h) {
  const d = g.getImageData(0, 0, w, h), px = d.data;
  for (let i = 0; i < px.length; i += 4) {
    if (!px[i + 3]) continue;
    const r = px[i] / 255, gg = px[i + 1] / 255, b = px[i + 2] / 255, mx = Math.max(r, gg, b), mn = Math.min(r, gg, b), v = mx, sat = mx ? (mx - mn) / mx : 0;
    if (mx === mn || sat < 0.2 || v < 0.26) continue;
    let hue = mx === r ? (gg - b) / (mx - mn) : mx === gg ? 2 + (b - r) / (mx - mn) : 4 + (r - gg) / (mx - mn);
    hue = ((hue / 6) % 1 + 1) % 1;
    if (hue <= 0.56 || hue >= 0.72) continue;
    const t = v > 0.6 ? [255, 128, 255] : v > 0.52 ? [255, 0, 255] : v > 0.42 ? [176, 0, 176] : [96, 0, 96];
    px[i] = t[0]; px[i + 1] = t[1]; px[i + 2] = t[2];
  }
  g.putImageData(d, 0, 0);
}
/** Todas as variações de um grupo (ou null se você ainda não desenhou nenhuma). */
export function spriteGroup(name) {
  const g = groups.get(name);
  if (g) return g;
  return external.has(name) ? [external.get(name)] : null;
}
/** Uma variação escolhida de forma fixa pela posição (o mesmo tile sempre mostra a mesma). */
export function pickVariant(name, x, y, salt = 0) {
  const g = spriteGroup(name);
  if (!g) return null;
  return g[Math.floor(hash2(x, y, 7 + salt) * g.length)];
}

// ------------------------------------------------------------ isométrico (provisório)
// Bloco no formato da sua arte: 32x32, face de cima em losango (y 8..24), laterais até y 31.
export function isoBlock(top, depth = 8) {
  return get('p_iso_' + top + '_' + depth, () => {
    const c = document.createElement('canvas'); c.width = 32; c.height = 32;
    const g = c.getContext('2d');
    const poly = (pts, col) => { g.fillStyle = col; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill(); };
    poly([[0, 16], [16, 24], [16, 24 + depth], [0, 16 + depth]], shade(top, -0.35));
    poly([[32, 16], [16, 24], [16, 24 + depth], [32, 16 + depth]], shade(top, -0.5));
    poly([[16, 8], [32, 16], [16, 24], [0, 16]], top);
    g.fillStyle = shade(top, 0.15);
    for (let i = 0; i < 6; i++) g.fillRect(8 + Math.floor(hash2(i, top.length, 3) * 14), 13 + Math.floor(hash2(i, 2, 5) * 6), 2, 1);
    return c;
  });
}
/** Versão escurecida (área explorada mas fora da visão). */
const darkCache = new WeakMap();
export function darkened(img) {
  let d = darkCache.get(img);
  if (!d) {
    d = document.createElement('canvas'); d.width = img.width; d.height = img.height;
    const g = d.getContext('2d');
    g.drawImage(img, 0, 0);
    g.globalCompositeOperation = 'source-atop';
    g.fillStyle = 'rgba(6,6,14,0.55)'; g.fillRect(0, 0, d.width, d.height);
    darkCache.set(img, d);
  }
  return d;
}
/** Versão tingida de uma imagem (ex.: colinas = grama mais seca). */
const tintCache = new Map();
export function tinted(img, color) {
  let m = tintCache.get(color); if (!m) tintCache.set(color, m = new WeakMap());
  let d = m.get(img);
  if (!d) {
    d = document.createElement('canvas'); d.width = img.width; d.height = img.height;
    const g = d.getContext('2d');
    g.drawImage(img, 0, 0);
    g.globalCompositeOperation = 'source-atop';
    g.fillStyle = color; g.fillRect(0, 0, d.width, d.height);
    m.set(img, d);
  }
  return d;
}
/** Contorno de 1 pixel da arte em volta da imagem (imagem 2 px maior, desenhar 1 px antes). */
const outlineCache = new Map();
export function outlined(img, color = '#ffffff') {
  let m = outlineCache.get(color); if (!m) outlineCache.set(color, m = new WeakMap());
  let d = m.get(img);
  if (!d) {
    const sil = tinted(img, color);
    d = document.createElement('canvas'); d.width = img.width + 2; d.height = img.height + 2;
    const g = d.getContext('2d');
    for (const [x, y] of [[0, 1], [2, 1], [1, 0], [1, 2]]) g.drawImage(sil, x, y);
    g.globalCompositeOperation = 'destination-out';
    g.drawImage(img, 1, 1);
    m.set(img, d);
  }
  return d;
}
export const isExternal = img => typeof HTMLImageElement !== 'undefined' && img instanceof HTMLImageElement;

function canvas16(draw) {
  const c = document.createElement('canvas');
  c.width = TILE; c.height = TILE;
  const g = c.getContext('2d');
  const px = (x, y, col, w = 1, h = 1) => { g.fillStyle = col; g.fillRect(x, y, w, h); };
  draw(px, g);
  return c;
}
function get(key, make) {
  if (external.has(key)) return external.get(key);
  if (!cache.has(key)) cache.set(key, make());
  return cache.get(key);
}
// primeira chave existente no manifesto, senão a provisória
function getAny(keys, make) {
  for (const k of keys) if (external.has(k)) return external.get(k);
  return get(keys[keys.length - 1], make);
}

function shade(hex, f) {
  const n = parseInt(hex.slice(1), 16);
  let r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
  if (f < 0) { r *= 1 + f; g *= 1 + f; b *= 1 + f; } else { r += (255 - r) * f; g += (255 - g) * f; b += (255 - b) * f; }
  return `rgb(${r | 0},${g | 0},${b | 0})`;
}

// ------------------------------------------------------------ terreno
const TERRAIN_DRAW = {
  agua(px, v) {
    px(0, 0, '#2a5585', 16, 16);
    for (let i = 0; i < 5; i++) {
      const x = (hash2(i, v, 7) * 13) | 0, y = (hash2(v, i, 9) * 14) | 0;
      px(x, y, '#3d70a8', 3, 1); px(x + 1, y - 1 < 0 ? 0 : y - 1, '#5588c0', 1, 1);
    }
  },
  planicie(px, v) {
    px(0, 0, '#5f8f3a', 16, 16);
    for (let i = 0; i < 18; i++) px((hash2(i, v, 1) * 16) | 0, (hash2(v, i, 2) * 16) | 0, i % 3 ? '#6fa046' : '#4f7d30');
    if (v % 2) px((hash2(v, 3, 3) * 14) | 0, (hash2(3, v, 4) * 14) | 0, '#e8d36a');
  },
  floresta(px, v) {
    px(0, 0, '#3f6e2f', 16, 16);
    const trees = [[3, 4], [10, 2], [7, 9], [12, 10], [1, 11]].slice(0, 3 + (v % 3));
    for (const [x, y] of trees) {
      px(x + 1, y + 4, '#5a3a1a', 1, 2);
      px(x, y + 1, '#1f4d24', 3, 3); px(x + 1, y, '#1f4d24', 1, 1);
      px(x, y + 1, '#2f6b34', 1, 1); px(x + 1, y + 1, '#2f6b34', 1, 1);
    }
  },
  colina(px, v) {
    px(0, 0, '#6b8f3e', 16, 16);
    px(2, 7, '#8a7a4a', 12, 6); px(4, 5, '#8a7a4a', 8, 2); px(6, 4, '#8a7a4a', 4, 1);
    px(5, 5, '#a99a62', 3, 1); px(3, 7, '#a99a62', 3, 1);
    px(9, 9, '#6a5a32', 5, 4); px(2, 12, '#6a5a32', 12, 1);
    if (v % 2) { px(11, 2, '#8a7a4a', 4, 3); px(12, 1, '#a99a62', 2, 1); }
  },
  montanha(px, v) {
    px(0, 0, '#5c5a52', 16, 16);
    for (let y = 2; y < 15; y++) { const w = (y - 2) + 1; px(8 - (w >> 1), y, '#7d7a74', w >> 1, 1); px(8, y, '#57544e', w >> 1, 1); }
    px(7, 2, '#e8eef2', 2, 1); px(6, 3, '#e8eef2', 4, 1); px(6, 4, '#cfd8dc', 2, 1);
    if (v % 2) { px(1, 9, '#7d7a74', 3, 6); px(2, 8, '#e8eef2', 1, 1); }
  },
  deserto(px, v) {
    px(0, 0, '#d2b56e', 16, 16);
    for (let i = 0; i < 3; i++) { const y = 3 + i * 5 + (v % 2); px(1 + i * 2, y, '#c4a45c', 8, 1); px(3 + i * 2, y - 1, '#e3cc8a', 4, 1); }
    for (let i = 0; i < 6; i++) px((hash2(i, v, 5) * 16) | 0, (hash2(v, i, 6) * 16) | 0, '#bfa058');
  },
  pantano(px, v) {
    px(0, 0, '#4c5b3a', 16, 16);
    px(2, 4, '#3a5a5a', 5, 2); px(9, 9, '#3a5a5a', 5, 3); px(3, 12, '#3a5a5a', 4, 2);
    for (const [x, y] of [[8, 3], [12, 5], [2, 9], [7, 13]]) { px(x, y, '#7a8a3a', 1, 3); px(x + 1, y + 1, '#6b7a3a', 1, 2); }
    if (v % 2) px(10, 9, '#5a7a7a', 2, 1);
  },
};
export function terrainSprite(t, v) {
  return getAny([`terrain_${t}_${v}`, `terrain_${t}`, `p_terrain_${t}_${v}`], () => canvas16(px => TERRAIN_DRAW[t](px, v)));
}

// ------------------------------------------------------------ recursos (ícone 7x7 no canto)
const RES_DRAW = {
  trigo: px => { px(2, 0, '#e8d36a', 1, 6); px(4, 1, '#e8d36a', 1, 5); px(1, 1, '#c9a93a', 1, 2); px(5, 2, '#c9a93a', 1, 2); },
  caca: px => { px(1, 2, '#a0522d', 4, 3); px(4, 1, '#a0522d', 2, 2); px(5, 0, '#5a3a1a', 1, 1); px(1, 5, '#5a3a1a', 1, 1); px(4, 5, '#5a3a1a', 1, 1); },
  madeira: px => { px(0, 2, '#7a4a22', 6, 3); px(0, 2, '#a0703a', 1, 3); px(1, 3, '#5a3a1a', 4, 1); },
  pedra: px => { px(1, 2, '#bdbdbd', 4, 3); px(2, 1, '#d5d5d5', 2, 1); px(4, 3, '#8a8a8a', 1, 2); },
  peixe: px => { px(1, 2, '#9fd3ff', 4, 2); px(5, 1, '#9fd3ff', 1, 1); px(5, 4, '#9fd3ff', 1, 1); px(1, 2, '#1a1a1a', 1, 1); },
  ferro: px => { px(1, 1, '#7d8ea8', 4, 4); px(1, 1, '#b0c0d8', 2, 1); px(4, 3, '#4a5a70', 1, 2); },
  cavalos: px => { px(1, 2, '#c08850', 4, 2); px(4, 0, '#c08850', 2, 3); px(1, 4, '#5a3a1a', 1, 2); px(4, 4, '#5a3a1a', 1, 2); },
  ouro: px => { px(1, 2, '#ffd700', 4, 3); px(2, 1, '#fff07a', 2, 1); px(4, 3, '#b8960a', 1, 2); },
  cristal: px => { px(2, 0, '#7fe0ff', 2, 6); px(1, 2, '#7fe0ff', 4, 2); px(2, 1, '#e0faff', 1, 2); },
  obsidiana: px => { px(1, 1, '#3b2a4a', 4, 5); px(2, 0, '#5a4070', 2, 1); px(2, 2, '#8a60b0', 1, 2); },
  veu: px => { px(2, 0, '#d03cff', 2, 6); px(1, 2, '#ff7aff', 1, 2); px(4, 2, '#7a00b0', 1, 2); px(2, 3, '#ffffff', 1, 1); },
};
export function resourceSprite(id) {
  return getAny([`res_${id}`, `p_res_${id}`], () => {
    const c = document.createElement('canvas'); c.width = 7; c.height = 7;
    const g = c.getContext('2d');
    RES_DRAW[id]((x, y, col, w = 1, h = 1) => { g.fillStyle = col; g.fillRect(x, y, w, h); });
    return c;
  });
}

// ------------------------------------------------------------ melhorias de terreno (sobrepostas ao tile)
const IMP_DRAW = {
  fazenda: px => { for (let y = 3; y < 15; y += 3) { px(1, y, '#8a6a30', 14, 1); px(1, y + 1, '#d8c060', 14, 1); } px(0, 2, '#6a4a20', 1, 14); px(15, 2, '#6a4a20', 1, 14); },
  serraria: px => { px(2, 11, '#7a4a22', 9, 2); px(3, 9, '#a0703a', 7, 2); px(2, 9, '#d0a060', 1, 2); px(10, 9, '#d0a060', 1, 2); px(12, 8, '#5a3a1a', 2, 6); px(11, 7, '#c0c0c0', 4, 1); },
  pedreira: px => { px(2, 9, '#9a9a9a', 5, 4); px(8, 10, '#b8b8b8', 4, 3); px(4, 7, '#c8c8c8', 4, 2); px(2, 9, '#d8d8d8', 5, 1); px(12, 6, '#5a3a1a', 1, 7); px(11, 6, '#8a8a8a', 3, 1); },
  mina: px => { px(4, 6, '#5a3a1a', 8, 1); px(4, 6, '#5a3a1a', 1, 8); px(11, 6, '#5a3a1a', 1, 8); px(5, 7, '#141010', 6, 7); px(6, 12, '#7a7a7a', 4, 1); px(13, 12, '#7a5030', 2, 2); },
  pasto: px => { for (let x = 1; x < 15; x += 4) px(x, 9, '#8a6030', 1, 5); px(1, 10, '#b08040', 14, 1); px(1, 12, '#b08040', 14, 1); },
  fenda: px => { px(6, 6, '#3a1a4a', 4, 8); px(7, 4, '#3a1a4a', 2, 2); px(7, 7, '#e050ff', 2, 5); px(7, 9, '#ffffff', 1, 1); px(4, 13, '#5a3a6a', 8, 1); },
};
export function improvementSprite(id) {
  return getAny([`imp_${id}`, `p_imp_${id}`], () => canvas16(px => IMP_DRAW[id](px)));
}

// ------------------------------------------------------------ materiais (ícone 7x7, também para o HTML)
const MAT_DRAW = {
  madeira: px => { px(0, 2, '#7a4a22', 7, 3); px(0, 2, '#d0a060', 1, 3); px(6, 2, '#d0a060', 1, 3); px(1, 3, '#5a3a1a', 5, 1); },
  pedra: px => { px(1, 2, '#9a9a9a', 5, 4); px(2, 1, '#c8c8c8', 3, 1); px(1, 2, '#d8d8d8', 2, 1); px(5, 4, '#6a6a6a', 1, 2); },
  ferro: px => { px(0, 3, '#5a6a80', 7, 3); px(1, 2, '#8ea0c0', 5, 1); px(1, 3, '#c0d0e8', 2, 1); },
  cristal: px => { px(3, 0, '#7fe0ff', 1, 7); px(2, 1, '#7fe0ff', 3, 5); px(1, 3, '#4ab0e0', 5, 2); px(3, 1, '#e0faff', 1, 2); },
  obsidiana: px => { px(1, 1, '#2a1a3a', 5, 5); px(2, 0, '#5a4070', 3, 1); px(2, 2, '#8a60b0', 1, 2); },
  essencia: px => { px(2, 1, '#e050ff', 3, 5); px(1, 2, '#a020d0', 1, 3); px(5, 2, '#a020d0', 1, 3); px(3, 2, '#ffffff', 1, 1); px(3, 0, '#ff9aff', 1, 1); },
};
export function materialSprite(id) {
  return get(`mat_${id}`, () => {
    const c = document.createElement('canvas'); c.width = 7; c.height = 7;
    const g = c.getContext('2d');
    MAT_DRAW[id]((x, y, col, w = 1, h = 1) => { g.fillStyle = col; g.fillRect(x, y, w, h); });
    return c;
  });
}
const matUrls = new Map();
export function materialIconURL(id) {
  if (!matUrls.has(id)) matUrls.set(id, materialSprite(id).toDataURL());
  return matUrls.get(id);
}

// ------------------------------------------------------------ ícones de rendimento (7x7)
const YIELD_DRAW = {
  food: px => { px(1, 1, '#e8c060', 5, 4); px(0, 2, '#e8c060', 7, 2); px(1, 1, '#fff0b0', 2, 1); px(1, 5, '#a07020', 5, 1); },
  prod: px => { px(0, 1, '#9aa0a8', 5, 2); px(3, 0, '#9aa0a8', 2, 1); px(2, 3, '#8a5a2a', 2, 4); px(0, 1, '#d0d6dc', 2, 1); },
  gold: px => { px(1, 0, '#ffd700', 5, 7); px(0, 1, '#ffd700', 7, 5); px(2, 1, '#fff07a', 2, 2); px(3, 2, '#b8960a', 1, 3); },
  pop: px => { px(2, 0, '#e0b48a', 3, 3); px(1, 3, '#c8a050', 5, 3); px(1, 6, '#5a4030', 2, 1); px(4, 6, '#5a4030', 2, 1); },
  str: px => { px(5, 0, '#d0d6dc', 2, 2); px(4, 1, '#d0d6dc', 2, 2); px(3, 2, '#d0d6dc', 2, 2); px(2, 3, '#d0d6dc', 2, 2); px(0, 4, '#8a5a2a', 3, 1); px(1, 5, '#8a5a2a', 1, 2); },
  mov: px => { px(0, 3, '#7ad07a', 5, 1); px(3, 1, '#7ad07a', 1, 5); px(4, 2, '#7ad07a', 1, 3); px(5, 3, '#7ad07a', 1, 1); },
  hp: px => { px(1, 1, '#e8303a', 2, 1); px(4, 1, '#e8303a', 2, 1); px(0, 2, '#e8303a', 7, 2); px(1, 4, '#e8303a', 5, 1); px(2, 5, '#e8303a', 3, 1); px(3, 6, '#e8303a', 1, 1); },
  edu: px => { px(0, 1, '#b07ae0', 3, 5); px(4, 1, '#b07ae0', 3, 5); px(3, 1, '#5a3a7a', 1, 5); px(1, 2, '#e0d0f0', 1, 2); },
  happy: px => { px(1, 0, '#5ad06a', 5, 7); px(0, 1, '#5ad06a', 7, 5); px(2, 2, '#103010', 1, 1); px(4, 2, '#103010', 1, 1); px(2, 4, '#103010', 3, 1); },
  sec: px => { px(1, 0, '#5aa0e0', 5, 5); px(2, 5, '#5aa0e0', 3, 1); px(3, 6, '#5aa0e0', 1, 1); px(2, 1, '#b0d8ff', 1, 3); },
  turn: px => { px(1, 0, '#e8e2d4', 5, 1); px(1, 6, '#e8e2d4', 5, 1); px(2, 1, '#e8c060', 3, 2); px(3, 3, '#e8c060', 1, 1); px(2, 4, '#e8c060', 3, 2); },
};
export function yieldSprite(id) {
  return get(`yield_${id}`, () => {
    const c = document.createElement('canvas'); c.width = 7; c.height = 7;
    const g = c.getContext('2d');
    YIELD_DRAW[id]((x, y, col, w = 1, h = 1) => { g.fillStyle = col; g.fillRect(x, y, w, h); });
    return c;
  });
}
const urlCache = new Map();
export function spriteURL(key, make) {
  if (!urlCache.has(key)) {
    let img = make();
    if (!img.toDataURL) { const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; c.getContext('2d').drawImage(img, 0, 0); img = c; }
    urlCache.set(key, img.toDataURL());
  }
  return urlCache.get(key);
}
export const yieldIconURL = id => spriteURL(`y_${id}`, () => yieldSprite(id));
export const unitIconURL = (type, color, race) => spriteURL(`u_${type}_${color}_${race}`, () => unitSprite(type, color, race));

// ícone de prédio: uma construção com o telhado na cor do que ele "puxa"
const BLD_COLORS = { fe: '#f1c40f', razao: '#3498db', ordem: '#a0aab0', comercio: '#e67e22', guerra: '#e74c3c', integracao: '#2ecc71', sangue: '#b0203a', feral: '#8d6e63', caos: '#d03cff' };
export const buildingIconURL = (id, B) => spriteURL(`b_${id}`, () => buildingIcon(id, B));
export function buildingIcon(id, B) {
  return get(`bi_${id}`, () => canvas16(px => {
    const ax = Object.keys(B.axes || {});
    const roof = B.mat?.essencia || ax.includes('decadencia') ? BLD_COLORS.caos : BLD_COLORS[ax[0]] || (B.food ? '#c8a040' : B.prod ? '#8a8a8a' : B.gold ? '#ffd700' : B.edu ? '#b07ae0' : '#a0703a');
    const wall = B.mat?.pedra ? '#a8a8a8' : '#a07850';
    px(2, 7, wall, 12, 8); px(1, 6, roof, 14, 2); px(3, 4, roof, 10, 2); px(5, 2, roof, 6, 2); px(7, 1, roof, 2, 1);
    px(7, 11, '#3a2a1a', 2, 4); px(4, 9, '#2a2a3a', 2, 2); px(10, 9, '#2a2a3a', 2, 2);
    if (B.security || B.muralha) { px(0, 8, '#8a8a8a', 2, 7); px(14, 8, '#8a8a8a', 2, 7); }
    if (B.edu) { px(10, 9, '#ffe9a0', 2, 2); px(4, 9, '#ffe9a0', 2, 2); }
  }));
}

// ------------------------------------------------------------ cidades (por era)
const CITY_DRAW = [
  (px, c) => { // tribal: tendas e fogueira
    px(2, 8, '#8a6a4a', 6, 6); px(3, 7, '#8a6a4a', 4, 1); px(4, 6, '#8a6a4a', 2, 1); px(4, 10, '#3a2a1a', 2, 4); px(2, 9, c, 6, 1);
    px(9, 10, '#a08060', 5, 4); px(10, 9, '#a08060', 3, 1); px(11, 8, '#a08060', 1, 1); px(11, 12, '#3a2a1a', 1, 2);
    px(7, 13, '#ff9a2a', 2, 1); px(7, 12, '#ffd04a', 1, 1);
  },
  (px, c) => { // chefatura: cabanas
    for (const [x, y] of [[1, 8], [8, 6], [6, 11]]) {
      px(x, y + 2, '#a08060', 6, 4); px(x - 1, y + 1, c, 8, 1); px(x, y, c, 6, 1); px(x + 2, y - 1, shade(c, -0.3), 2, 1); px(x + 2, y + 4, '#3a2a1a', 2, 2);
    }
  },
  (px, c) => { // reino: torre de pedra + casas
    px(6, 2, '#9a9a9a', 5, 12); px(6, 1, '#9a9a9a', 1, 1); px(8, 1, '#9a9a9a', 1, 1); px(10, 1, '#9a9a9a', 1, 1);
    px(8, 5, '#2a2a2a', 1, 2); px(7, 10, '#3a2a1a', 3, 4); px(6, 2, '#b8b8b8', 1, 12);
    px(1, 9, '#a08060', 4, 5); px(0, 8, c, 6, 1); px(12, 10, '#a08060', 4, 4); px(11, 9, c, 5, 1);
    px(8, 0, c, 3, 1);
  },
  (px, c) => { // império: castelo
    px(1, 7, '#8a8a8a', 14, 8); px(1, 6, '#8a8a8a', 1, 1); px(4, 6, '#8a8a8a', 1, 1); px(11, 6, '#8a8a8a', 1, 1); px(14, 6, '#8a8a8a', 1, 1);
    px(1, 3, '#a0a0a0', 3, 12); px(12, 3, '#a0a0a0', 3, 12); px(1, 2, c, 3, 1); px(12, 2, c, 3, 1);
    px(6, 4, '#b0b0b0', 4, 11); px(6, 3, c, 4, 1); px(7, 1, shade(c, -0.3), 2, 2);
    px(7, 11, '#3a2a1a', 2, 4); px(2, 6, '#2a2a2a', 1, 2); px(13, 6, '#2a2a2a', 1, 2);
  },
  (px, c) => { // metrópole: horizonte de torres
    const towers = [[0, 6, 3], [3, 3, 3], [6, 1, 4], [10, 4, 3], [13, 7, 3]];
    for (const [x, y, w] of towers) {
      px(x, y, '#9aa0a8', w, 15 - y); px(x, y, c, w, 1);
      for (let yy = y + 2; yy < 14; yy += 2) px(x + 1, yy, '#ffe9a0', 1, 1);
    }
    px(0, 14, '#5a5a5a', 16, 2);
  },
];
export function citySprite(era, color, race) {
  return getAny([`city_${race}_${era}`, `city_${era}`, `p_city_${era}_${color}`], () => canvas16(px => CITY_DRAW[era](px, color)));
}

// ------------------------------------------------------------ unidades
// tipos do RTS reaproveitam o desenho dos tipos antigos
const UNIT_ALIAS = { aldeao: 'trabalhador', campeao: 'veterano', batedor: 'cavaleiro' };
function drawUnit(px, rawType, color, race) {
  if (rawType === 'ariete') { // aríete: tronco com rodas e telhado na cor do dono
    px(1, 5, color, 14, 2); px(2, 4, shade(color, -0.3), 12, 1);
    px(1, 7, '#7a5030', 14, 4); px(0, 8, '#5a3a1a', 2, 2); px(14, 8, '#a0a0a0', 2, 2);
    px(2, 11, '#3a2a1a', 3, 3); px(11, 11, '#3a2a1a', 3, 3); px(3, 12, '#8a7a5a', 1, 1); px(12, 12, '#8a7a5a', 1, 1);
    return;
  }
  const type = UNIT_ALIAS[rawType] || rawType;
  const skin = RACES[race].pele;
  const dark = shade(color, -0.45);
  const cape = race === 'vampiros' ? '#5a0a1a' : null;
  if (type === 'cavaleiro') { px(2, 10, '#7a5030', 10, 3); px(11, 8, '#7a5030', 3, 3); px(2, 13, '#4a3020', 1, 3); px(10, 13, '#4a3020', 1, 3); }
  const by = type === 'cavaleiro' ? -3 : 0;
  if (cape) px(5, 7 + by, cape, 6, 6);
  px(6, 3 + by, skin, 4, 4);
  px(7, 4 + by, '#1a1a1a', 1, 1); px(9, 4 + by, '#1a1a1a', 1, 1);
  if (race === 'vampiros') { px(7, 4 + by, '#ff2a2a', 1, 1); px(9, 4 + by, '#ff2a2a', 1, 1); }
  if (race === 'demonios') { px(5, 1 + by, '#e0d0b0', 1, 2); px(10, 1 + by, '#e0d0b0', 1, 2); }
  if (race === 'bestiais') { px(5, 2 + by, '#5a4030', 1, 2); px(10, 2 + by, '#5a4030', 1, 2); px(7, 6 + by, '#e0e0e0', 2, 1); }
  if (race === 'goblins') { px(4, 4 + by, skin, 2, 1); px(10, 4 + by, skin, 2, 1); }
  px(6, 7 + by, color, 4, 5); px(6, 7 + by, shade(color, 0.25), 1, 5);
  if (type !== 'cavaleiro') { px(6, 12, dark, 1, 3); px(9, 12, dark, 1, 3); }
  switch (type) {
    case 'guerreiro': px(11, 4 + by, '#7a5030', 1, 6); px(11, 3 + by, '#5a3a1a', 2, 2); break;
    case 'lanceiro': px(12, 0 + by, '#c0c0c0', 1, 2); px(12, 2 + by, '#7a5030', 1, 11); break;
    case 'soldado': px(11, 3 + by, '#d0d0d0', 1, 7); px(10, 8 + by, '#7a5030', 3, 1); px(3, 7 + by, '#8a6a3a', 3, 4); break;
    case 'cavaleiro': px(13, 0, '#c0c0c0', 1, 9); px(6, 2 + by, '#a0a0a0', 4, 1); break;
    case 'veterano': px(6, 2 + by, '#a0a0a0', 4, 2); px(11, 3 + by, '#d0d0d0', 1, 7); px(3, 6 + by, '#a0a0a0', 3, 5); break;
    case 'legiao': px(12, 0, '#5a3a1a', 1, 14); px(13, 0, color, 3, 3); px(6, 2 + by, '#c0a040', 4, 1); px(3, 7, '#a0a0a0', 3, 5); break;
    case 'elite': px(5, 1 + by, '#ffd700', 6, 1); px(6, 0 + by, '#ffd700', 1, 1); px(9, 0 + by, '#ffd700', 1, 1); px(11, 2 + by, '#ffe9a0', 1, 9); px(3, 6 + by, '#ffd700', 3, 6); break;
    case 'trabalhador': px(6, 2 + by, '#c8a050', 4, 1); px(5, 3 + by, '#c8a050', 6, 1); px(11, 5, '#7a5030', 1, 8); px(10, 4, '#a0a0a0', 4, 1); px(13, 5, '#a0a0a0', 1, 1); px(9, 4, '#a0a0a0', 1, 1); break;
    case 'colono': px(2, 7, '#b08040', 4, 4); px(3, 6, '#8a6030', 2, 1); px(12, 2, '#5a3a1a', 1, 12); px(13, 2, '#f0f0f0', 3, 2); break;
    case 'arqueiro': px(11, 2 + by, '#7a5030', 1, 1); px(12, 3 + by, '#7a5030', 1, 6); px(11, 9 + by, '#7a5030', 1, 1); px(11, 3 + by, '#e0e0e0', 1, 6); px(3, 6 + by, '#8a6030', 2, 5); px(3, 5 + by, '#e0d0b0', 1, 1); break;
    case 'besteiro': px(9, 7 + by, '#7a5030', 5, 1); px(13, 5 + by, '#5a5a5a', 1, 5); px(6, 2 + by, '#8a8a8a', 4, 1); break;
    case 'agente': px(5, 2 + by, '#1a1a2a', 6, 3); px(5, 7 + by, '#1a1a2a', 6, 6); px(7, 4 + by, '#e0e0e0', 1, 1); px(9, 4 + by, '#e0e0e0', 1, 1); px(11, 9 + by, '#c0c0c0', 2, 1); break;
  }
}
// Unidade em 8 direções (sua arte 32x32, pé na linha 29): unit_<tipo>_<n|ne|e|se|s|sw|w|nw>.
// Se faltar uma direção, usa a espelhada (ne<->nw, e<->w, se<->sw).
const NEAR = { n: ['ne', 'nw'], s: ['se', 'sw'], e: ['se', 'ne'], w: ['sw', 'nw'] };
const MIRROR = { n: 'n', s: 's', ne: 'nw', nw: 'ne', e: 'w', w: 'e', se: 'sw', sw: 'se' };
// Linha do pé (última linha com pixel) de cada imagem, medida uma vez.
const footCache = new WeakMap();
function footRow(img, fw) {
  let r = footCache.get(img);
  if (r == null) {
    r = fw - 3;
    try {
      const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
      const g = c.getContext('2d'); g.drawImage(img, 0, 0);
      const d = g.getImageData(0, 0, img.width, img.height).data;
      for (let y = img.height - 1; y >= 0 && r === fw - 3; y--)
        for (let x = 0; x < img.width; x++) if (d[(y * img.width + x) * 4 + 3] > 0) { r = y; break; }
    } catch { /* imagem de outra origem: usa o padrão */ }
    footCache.set(img, r);
  }
  return r;
}
/**
 * Arte da unidade para uma direção. Com anim (ex.: 'andar'), procura a tira
 * unit_<tipo>_<anim>_<dir>.png (quadros quadrados lado a lado) e escolhe o quadro
 * pelo tempo t (em quadros). Sem anim, a pose parada unit_<tipo>_<dir>.png.
 * Retorna { img, sx, fw, foot, flip } ou null.
 */
export function unitDirSprite(type, race, dir, anim = null, t = 0) {
  const pre = anim ? `_${anim}` : '';
  for (const k of [`${race}_${type}`, type]) {
    for (const [d, flip] of [[dir, false], [MIRROR[dir], true], ...(NEAR[dir] || []).flatMap(n => [[n, false], [MIRROR[n], true]])]) {
      const img = external.get(`unit_${k}${pre}_${d}`);
      if (!img) continue;
      const fw = img.height, n = Math.max(1, Math.floor(img.width / fw));
      return { img, sx: (Math.floor(t) % n) * fw, fw, foot: footRow(img, fw), flip };
    }
  }
  return null;
}
// ------------------------------------------------------------ cor do time
// Na sua arte, as partes em magenta viram a cor do dono:
//   #FF80FF luz · #FF00FF base · #B000B0 sombra · #600060 sombra funda
const TEAM_TONES = [[0xff, 0x80, 0xff, 0.45], [0xff, 0x00, 0xff, 0], [0xb0, 0x00, 0xb0, -0.3], [0x60, 0x00, 0x60, -0.6]];
const teamCache = new Map();
function rgbOf(str) { const m = str.match(/[0-9]+/g); return m ? m.map(Number) : [0, 0, 0]; }
/** Cópia da imagem com o magenta trocado pelos tons da cor do jogador (guardada em cache). */
export function teamColored(img, color) {
  if (!color) return img;
  let m = teamCache.get(color); if (!m) teamCache.set(color, m = new WeakMap());
  let d = m.get(img);
  if (!d) {
    d = document.createElement('canvas'); d.width = img.width; d.height = img.height;
    const g = d.getContext('2d');
    g.drawImage(img, 0, 0);
    try {
      const data = g.getImageData(0, 0, d.width, d.height), px = data.data;
      const tones = TEAM_TONES.map(([r, gg, b, f]) => [r, gg, b, rgbOf(shade(color, f))]);
      let changed = false;
      for (let i = 0; i < px.length; i += 4) {
        if (!px[i + 3] || px[i] < 80 || px[i + 1] > px[i] - 60) continue; // magenta: muito vermelho/azul, pouco verde
        for (const [r, gg, b, to] of tones) {
          if (Math.abs(px[i] - r) + Math.abs(px[i + 1] - gg) + Math.abs(px[i + 2] - b) <= 24) { px[i] = to[0]; px[i + 1] = to[1]; px[i + 2] = to[2]; changed = true; break; }
        }
      }
      if (changed) g.putImageData(data, 0, 0); else d = img; // sem magenta: usa a original
    } catch { d = img; }
    m.set(img, d);
  }
  return d;
}
export function unitSprite(type, color, race) {
  const img = unitSpriteRaw(type, color, race);
  return isExternal(img) ? teamColored(img, color) : img;
}
function unitSpriteRaw(type, color, race) {
  return getAny([`unit_${race}_${type}`, `unit_${type}`, `unit_${race}_${type}_s`, `unit_${type}_s`, `p_unit_${type}_${color}_${race}`], () => canvas16(px => drawUnit(px, type, color, race)));
}
// ------------------------------------------------------------ prédios do RTS (16 px por tile)
const BLD_SIZE = { centro: 3, quartel: 3, arquearia: 3, estabulo: 3, mercado: 3, oficina: 3, fortaleza: 4, torre: 1 };
export function rtsBuildingSprite(type, color, age, race) {
  const img = rtsBuildingRaw(type, color, age, race);
  return isExternal(img) ? teamColored(img, color) : img;
}
function rtsBuildingRaw(type, color, age, race) {
  return getAny(['bld_' + race + '_' + type, 'bld_' + type, 'p_bld_' + type + '_' + color + '_' + Math.min(age, 2)], () => {
    const size = BLD_SIZE[type] || 2;
    const W = 16 * size;
    const c = document.createElement('canvas'); c.width = W; c.height = W;
    const g = c.getContext('2d');
    const px = (x, y, col, w = 1, h = 1) => { g.fillStyle = col; g.fillRect(x, y, w, h); };
    drawBuilding(px, type, color, age, W);
    return c;
  });
}
function house(px, x, y, w, h, wall, roof) {
  const rh = Math.floor(h * 0.45);
  px(x, y + rh, wall, w, h - rh);
  for (let i = 0; i < rh; i++) { const half = Math.round((i + 1) * (w / 2) / rh); px(x + Math.floor(w / 2) - half, y + i, roof, half * 2, 1); }
  px(x, y + rh - 1, shade(roof, -0.3), w, 1);
  px(x + Math.floor(w / 2) - 1, y + h - Math.ceil(h * 0.25), '#2a1a10', 3, Math.ceil(h * 0.25));
}
function drawBuilding(px, type, color, age, W) {
  const stone = age >= 2 ? '#a8a8a8' : '#a07850', dark = shade(color, -0.35);
  switch (type) {
    case 'centro': {
      if (age <= 0) { house(px, 4, 14, 20, 20, '#8a6a4a', color); house(px, 24, 18, 18, 18, '#8a6a4a', dark); px(18, 38, '#ff9a2a', 6, 3); px(20, 36, '#ffd04a', 2, 2); }
      else if (age === 1) { house(px, 2, 10, 22, 24, '#a07850', color); house(px, 22, 14, 22, 24, '#a07850', dark); px(10, 40, '#7a5a3a', 28, 4); }
      else { px(4, 14, stone, 40, 28); px(4, 10, stone, 8, 6); px(36, 10, stone, 8, 6); px(18, 4, '#b8b8b8', 12, 14); px(18, 2, color, 12, 3); px(22, 30, '#2a1a10', 4, 12); px(4, 9, color, 8, 2); px(36, 9, color, 8, 2); for (let x = 8; x < 40; x += 6) px(x, 20, '#2a2a3a', 2, 3); }
      px(23, 0, '#5a3a1a', 1, 8); px(24, 0, color, 6, 4);
      break;
    }
    case 'casa': house(px, 3, 4, 26, 26, '#a07850', color); px(8, 20, '#ffe9a0', 3, 3); px(21, 20, '#ffe9a0', 3, 3); break;
    case 'serraria': house(px, 2, 2, 18, 20, '#8a6a4a', color); for (let i = 0; i < 3; i++) { px(18, 22 + i * 3, '#7a4a22', 12, 3); px(18, 22 + i * 3, '#d0a060', 1, 3); px(29, 22 + i * 3, '#d0a060', 1, 3); } break;
    case 'mineracao': house(px, 2, 2, 18, 20, '#8a7a6a', color); px(18, 24, '#5a5a5a', 12, 5); px(19, 22, '#ffd700', 4, 2); px(24, 22, '#b8b8b8', 4, 2); px(19, 29, '#2a2a2a', 3, 3); px(26, 29, '#2a2a2a', 3, 3); break;
    case 'moinho': px(10, 12, '#c0a070', 12, 20); px(12, 8, color, 8, 5); px(15, 2, '#e0d0b0', 2, 14); px(8, 8, '#e0d0b0', 16, 2); px(14, 26, '#2a1a10', 4, 6); break;
    case 'fazenda': for (let y = 2; y < 32; y += 4) { px(1, y, '#8a6a30', 30, 2); px(1, y + 2, '#c8c050', 30, 2); } px(0, 0, '#6a4a20', 32, 1); px(0, 31, '#6a4a20', 32, 1); break;
    case 'quartel': house(px, 2, 6, 44, 36, stone, color); px(4, 2, '#5a3a1a', 1, 14); px(5, 2, color, 8, 5); px(30, 32, '#c0c0c0', 2, 10); px(34, 32, '#c0c0c0', 2, 10); break;
    case 'arquearia': house(px, 2, 6, 44, 36, '#8a6a4a', color); px(32, 30, '#e8e0d0', 10, 10); px(34, 32, '#c83a2a', 6, 6); px(36, 34, '#e8e0d0', 2, 2); break;
    case 'estabulo': house(px, 2, 8, 44, 34, '#8a6a4a', color); px(30, 30, '#7a5030', 10, 6); px(38, 26, '#7a5030', 4, 6); px(31, 36, '#4a3020', 2, 4); px(37, 36, '#4a3020', 2, 4); break;
    case 'torre': px(4, 2, '#a8a8a8', 8, 14); px(3, 1, '#a8a8a8', 2, 2); px(7, 1, '#a8a8a8', 2, 2); px(11, 1, '#a8a8a8', 2, 2); px(7, 6, '#2a2a3a', 2, 3); px(7, 0, color, 2, 1); break;
    case 'templo': px(4, 14, '#e0d8c0', 24, 16); px(8, 6, '#f0e8d0', 16, 8); px(12, 2, '#f1c40f', 8, 5); for (let x = 6; x < 28; x += 5) px(x, 16, '#c8c0a8', 2, 14); px(14, 22, '#2a1a10', 4, 8); break;
    case 'ferraria': house(px, 2, 6, 26, 24, stone, color); px(22, 0, '#5a5a5a', 4, 10); px(22, 0, '#8a8a8a', 4, 2); px(6, 26, '#3a3a3a', 8, 3); px(8, 24, '#3a3a3a', 4, 2); break;
    case 'biblioteca': house(px, 2, 4, 28, 26, stone, '#3a5a9a'); px(6, 20, '#c83a2a', 2, 6); px(9, 20, '#3a8a3a', 2, 6); px(12, 20, '#e0b040', 2, 6); px(20, 20, '#ffe9a0', 6, 4); break;
    case 'mercado': for (let i = 0; i < 3; i++) { const x = 3 + i * 15; px(x, 18, '#a07850', 12, 14); for (let k = 0; k < 12; k += 4) px(x + k, 12, k % 8 ? color : '#f0f0f0', 4, 6); } px(4, 36, '#ffd700', 4, 3); px(20, 36, '#e8c060', 4, 3); px(36, 36, '#b07a3a', 4, 3); break;
    case 'oficina': house(px, 2, 6, 44, 36, '#8a6a4a', color); px(10, 32, '#7a5030', 24, 5); px(10, 37, '#3a2a1a', 4, 4); px(28, 37, '#3a2a1a', 4, 4); break;
    case 'fortaleza': px(4, 16, '#9a9a9a', 56, 44); for (let x = 4; x < 60; x += 8) px(x, 12, '#9a9a9a', 5, 5); px(2, 8, '#b0b0b0', 12, 52); px(50, 8, '#b0b0b0', 12, 52); px(24, 4, '#c0c0c0', 16, 24); px(24, 2, color, 16, 3); px(28, 44, '#2a1a10', 8, 16); px(2, 6, color, 12, 3); px(50, 6, color, 12, 3); break;
    case 'altar': px(12, 4, '#3a1a4a', 8, 24); px(10, 26, '#5a3a6a', 12, 4); px(14, 8, '#d03cff', 4, 10); px(15, 10, '#ffffff', 2, 2); px(4, 28, '#5a3a6a', 24, 3); break;
    case 'camara': house(px, 2, 4, 28, 26, '#4a2a2a', '#8a1020'); px(12, 20, '#c81818', 8, 4); px(14, 18, '#ff4a4a', 4, 2); break;
    default: house(px, 2, 4, W - 4, W - 6, stone, color);
  }
}
const rtsIconUrls = new Map();
export function rtsBuildingIconURL(type, color, age, race) {
  const k = type + color + age + race;
  if (!rtsIconUrls.has(k)) rtsIconUrls.set(k, rtsBuildingSprite(type, color, age, race).toDataURL());
  return rtsIconUrls.get(k);
}

// a arte externa de unidade não é recolorida: o círculo/bandeira da civ indica o dono
