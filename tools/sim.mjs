// Simulação sem navegador: todas as civs jogam como IA. Útil para balancear.
// Uso: node tools/sim.mjs [turnos] [semente] [oponentes]
import { createGame, citiesOf, unitsOf, factionOf, eraName } from '../src/game.js';
import { endTurn } from '../src/turn.js';
import { RACES } from '../src/data.js';

const turns = Number(process.argv[2] || 200);
const seed = process.argv[3] || 'teste';
const opp = Number(process.argv[4] || 4);
const s = createGame({ race: 'humanos', nome: 'Teste', seed, size: 'medio', opponents: opp, allAI: true });
const t0 = Date.now();
const report = () => {
  for (const c of s.civs) {
    console.log(`  ${c.alive ? ' ' : '†'} ${c.nome.padEnd(24)} ${RACES[c.race].nome.padEnd(9)} era=${eraName(c).padEnd(9)} fac=${(factionOf(c)?.nome || '-').padEnd(22)} cid=${citiesOf(s, c.id).length} pop=${c.metrics.populacao} un=${unitsOf(s, c.id).length} ouro=${Math.round(c.gold)} fel=${Math.round(c.metrics.felicidade)} poder=${Math.round(c.metrics.poder)}`);
  }
};
for (let i = 0; i < turns && !s.over; i++) {
  endTurn(s);
  if (s.turn % 50 === 0) { console.log(`--- turno ${s.turn}`); report(); }
}
console.log(`fim no turno ${s.turn} (${Date.now() - t0}ms) over=${JSON.stringify(s.over)}`);
const wars = s.civs.flatMap(c => c.chronicle.filter(e => /guerra|Conquistou|cristalizou|Caos|Revolu|era:|extintos|Pacto|Trégua|assassinado/i.test(e.msg)).map(e => `${e.turn} ${c.nome}: ${e.msg}`));
console.log(wars.slice(0, 60).join('\n'));
