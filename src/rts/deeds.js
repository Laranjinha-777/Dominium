// =====================================================================
//  FEITOS — a sociedade é moldada pelo que o povo FAZ durante a partida,
//  não só pelas escolhas dos eventos. Cada feito empurra alguns eixos
//  ideológicos; repetir o mesmo feito vira hábito (aparece na crônica e no
//  painel Sociedade como "o que moldou seu povo").
//  Vale para todos: jogador e IA.
// =====================================================================

import { AXES } from '../core/data.js';

// axes: quanto cada vez empurra (por unidade de "quantidade" do feito)
export const DEEDS = {
  // guerra entre sociedades
  matar_soldado: { nome: 'Matar soldados inimigos', axes: { guerra: 0.15 }, marcos: [10, 50, 150], cron: 'Nossos guerreiros já abateram {n} inimigos.' },
  matar_aldeao: { nome: 'Massacrar aldeões inimigos', axes: { carnificina: 0.35, guerra: 0.1, xenofobia: 0.1 }, marcos: [5, 20, 60], cron: 'Já massacramos {n} camponeses de outros povos.' },
  destruir_predio: { nome: 'Arrasar construções inimigas', axes: { guerra: 0.4, carnificina: 0.15 }, marcos: [3, 15, 40], cron: '{n} construções inimigas viraram cinzas.' },
  perder_povo: { nome: 'Ter o povo atacado', axes: { xenofobia: 0.2, ordem: 0.05 }, marcos: [5, 20, 60], cron: 'Estrangeiros já mataram {n} dos nossos aldeões. Não esqueceremos.' },
  perder_soldado: { nome: 'Perder soldados em batalha', axes: { ordem: 0.05, xenofobia: 0.05 }, marcos: [10, 50, 150], cron: '{n} dos nossos caíram em batalha.' },
  declarar_guerra: { nome: 'Declarar guerras', axes: { guerra: 2, xenofobia: 1 }, marcos: [1, 3, 6], cron: 'Já declaramos {n} guerras.' },
  trair_pacto: { nome: 'Trair tréguas e pactos', axes: { sussurros: 2.5, decadencia: 1, guerra: 1 }, marcos: [1, 2, 4], cron: 'Quebramos nossa palavra {n} vez(es).' },
  fazer_paz: { nome: 'Fazer tréguas e pactos', axes: { integracao: 1.5, comercio: 0.5 }, marcos: [1, 3, 6], cron: 'Selamos a paz {n} vez(es).' },
  viver_em_paz: { nome: 'Manter pactos de paz', axes: { integracao: 0.06, liberdade: 0.02 }, marcos: [10, 30, 60] },
  dar_tributo: { nome: 'Pagar tributos', axes: { comercio: 0.5, integracao: 0.4 }, marcos: [1, 5, 15], cron: 'Enviamos tributos {n} vez(es).' },
  receber_tributo: { nome: 'Receber tributos', axes: { ordem: 0.4, desejo: 0.2 }, marcos: [1, 5, 15], cron: 'Outros povos já nos pagaram tributo {n} vez(es).' },
  // vida no dia a dia
  cacar_lobo: { nome: 'Caçar lobos', axes: { feral: 0.3, guerra: 0.05 }, marcos: [3, 10, 30], cron: 'Nossos caçadores abateram {n} lobos.' },
  cacar_cervo: { nome: 'Caçar cervos', axes: { feral: 0.12 }, marcos: [3, 10, 30] },
  cultivar: { nome: 'Cultivar a terra', axes: { ordem: 0.0006, liberdade: 0.0002 }, marcos: [500, 3000, 10000], unid: 'comida' },
  minerar_ouro: { nome: 'Minerar ouro', axes: { comercio: 0.0008, desejo: 0.0002 }, marcos: [300, 1500, 5000], unid: 'ouro' },
  colher_veu: { nome: 'Colher o Véu', axes: { decadencia: 0.004, carnificina: 0.004, sussurros: 0.004, desejo: 0.004 }, marcos: [100, 500, 1500], unid: 'ouro do Véu' },
  derrubar_mata: { nome: 'Derrubar florestas', axes: { liberdade: 0.0004, feral: -0.0003 }, marcos: [500, 3000, 10000], unid: 'madeira' },
  pesquisar: { nome: 'Pesquisar', axes: { razao: 0.6 }, marcos: [3, 8, 14], cron: 'Já dominamos {n} conhecimentos novos.' },
  // hábitos medidos a cada segundo
  militarizar: { nome: 'Viver armado (exército grande)', axes: { guerra: 0.03, ordem: 0.01 }, marcos: [60, 300, 900] },
  ociosidade: { nome: 'Deixar aldeões parados', axes: { decadencia: 0.004 }, marcos: [300, 1500, 5000] },
  acumular: { nome: 'Acumular riquezas', axes: { desejo: 0.012, comercio: 0.006 }, marcos: [60, 300, 900] },
};

/** Registra um feito: empurra a ideologia, conta o hábito e marca momentos na crônica. */
export function deed(s, p, key, qty = 1, gainAxes, chron, feed) {
  if (!p || p.gaia || !p.alive || qty <= 0) return;
  const D = DEEDS[key];
  if (!D) return;
  for (const [k, v] of Object.entries(D.axes)) gainAxes(p, k, v * qty);
  p.deeds = p.deeds || {};
  const before = p.deeds[key] || 0, after = before + qty;
  p.deeds[key] = after;
  // marcos: vira parte da história do povo
  for (const m of D.marcos || []) {
    if (before < m && after >= m) {
      const txt = (D.cron || `Hábito: ${D.nome.toLowerCase()} ({n}${D.unid ? ' de ' + D.unid : ''}).`).replace('{n}', Math.floor(after));
      chron(s, p, txt, m === D.marcos[D.marcos.length - 1]);
      if (p.id === s.playerId) {
        const ax = Object.entries(D.axes).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).map(([k]) => k);
        feed(s, p.id, `${txt} Isso molda o seu povo (${ax.slice(0, 2).map(k => AXES[k]?.nome || k).join(', ')}).`, 'info');
      }
    }
  }
}

/** Hábitos medidos a cada segundo (chamado pela simulação). */
export function habitsTick(s, p, units, h) {
  const mine = units.filter(u => u.owner === p.id);
  const vills = mine.filter(u => h.isVillager(u));
  const army = mine.length - vills.length;
  if (army >= 6 && army >= vills.length * 0.6) h.deed(p, 'militarizar', 1);
  const idle = vills.filter(u => !u.order).length;
  if (idle >= 3) h.deed(p, 'ociosidade', idle);
  const wealth = Object.values(p.res).reduce((a, b) => a + b, 0);
  if (wealth > 4000) h.deed(p, 'acumular', 1);
  for (const o of s.players) if (o !== p && o.alive && p.diplo[o.id] === 'pacto' && s.tickN % 1200 === 0) h.deed(p, 'viver_em_paz', 1);
}

/** Lista para o painel Sociedade: os feitos que mais pesaram, com os eixos que puxam. */
export function topDeeds(p, n = 6) {
  const out = [];
  for (const [k, q] of Object.entries(p.deeds || {})) {
    const D = DEEDS[k];
    if (!D) continue;
    const peso = Object.values(D.axes).reduce((a, v) => a + Math.max(0, v), 0) * q;
    out.push({ key: k, nome: D.nome, qtd: q, unid: D.unid, peso, axes: Object.entries(D.axes).filter(([, v]) => v > 0).map(([a]) => a) });
  }
  return out.sort((a, b) => b.peso - a.peso).slice(0, n);
}
