// =====================================================================
//  SPRITES — arte provisória gerada por código (16x16).
//  Para usar a SUA pixel art: coloque PNGs 16x16 em /assets e liste os
//  nomes em assets/manifest.json (veja assets/README.md). Qualquer chave
//  presente no manifesto substitui o sprite provisório automaticamente.
// =====================================================================
import { TILE, RACES } from './data.js';
import { hash2 } from './rng.js';

const cache = new Map();
const external = new Map();

export async function loadAssets() {
  try {
    const res = await fetch('assets/manifest.json', { cache: 'no-store' });
    if (!res.ok) return;
    const list = await res.json();
    await Promise.all(list.map(key => new Promise(ok => {
      const img = new Image();
      img.onload = () => { external.set(key, img); ok(); };
      img.onerror = () => { console.warn('Sprite não encontrado:', key); ok(); };
      img.src = `assets/${key}.png`;
    })));
  } catch { /* sem manifesto: usa só a arte provisória */ }
}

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
  if (!urlCache.has(key)) urlCache.set(key, make().toDataURL());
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
function drawUnit(px, type, color, race) {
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
    case 'agente': px(5, 2 + by, '#1a1a2a', 6, 3); px(5, 7 + by, '#1a1a2a', 6, 6); px(7, 4 + by, '#e0e0e0', 1, 1); px(9, 4 + by, '#e0e0e0', 1, 1); px(11, 9 + by, '#c0c0c0', 2, 1); break;
  }
}
export function unitSprite(type, color, race) {
  return getAny([`unit_${race}_${type}`, `unit_${type}`, `p_unit_${type}_${color}_${race}`], () => canvas16(px => drawUnit(px, type, color, race)));
}
// a arte externa de unidade não é recolorida: o círculo/bandeira da civ indica o dono
export const isExternal = key => external.has(key);
