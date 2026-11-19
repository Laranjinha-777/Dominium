// Simulação RTS sem navegador: todas as civs são IA. Uso: node tools/rts-sim.mjs [minutos] [semente] [IAs] [mapa]
import { createRTS, step, clock, factionOf } from '../src/rts/sim.js';
import { aiTick } from '../src/rts/ai.js';
import { AGES, UNITS } from '../src/rts/defs.js';
import { RACES } from '../src/core/data.js';

const minutes = Number(process.argv[2] || 25), seed = process.argv[3] || 'rts', opp = Number(process.argv[4] || 3), size = process.argv[5] || 'medio';
const s = createRTS({ race: 'humanos', nome: 'Teste', seed, size, opponents: opp, allAI: true });
const t0 = Date.now();
const report = () => {
  console.log(`--- ${clock(s.time)} (${((Date.now() - t0) / 1000).toFixed(1)}s reais)`);
  for (const p of s.players) {
    const us = s.units.filter(u => u.owner === p.id), v = us.filter(u => UNITS[u.type].villager).length;
    const bs = s.buildings.filter(b => b.owner === p.id);
    console.log(`  ${p.alive ? ' ' : '†'} ${p.nome.slice(0, 18).padEnd(18)} ${RACES[p.race].nome.padEnd(9)} ${AGES[p.age].nome.padEnd(9)} ${(factionOf(p)?.nome || '-').slice(0, 18).padEnd(18)} aldeões=${v} exército=${us.length - v} prédios=${bs.length} pop=${p.pop}/${p.popCap} res=${Object.entries(p.res).map(([k, x]) => k[0] + Math.round(x)).join(' ')} mortos=${p.stats.mortos} perdidos=${p.stats.perdidos}`);
  }
};
const ticks = minutes * 60 * 20;
for (let i = 0; i < ticks && !s.over; i++) {
  step(s, aiTick);
  if (s.tickN % (20 * 60 * 5) === 0) report();
  s.queue.length = 0;
}
report();
console.log('fim', clock(s.time), JSON.stringify(s.over));
