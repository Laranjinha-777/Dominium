// Simulação sem navegador: todas as civs jogam como IA. Útil para balancear.
// Uso: node tools/sim.mjs [turnos] [semente] [oponentes]
import { createGame, citiesOf, unitsOf, factionOf, eraName } from '../src/game.js';
import { endTurn } from '../src/turn.js';
import { RACES, BUILDINGS } from '../src/data.js';

const turns = Number(process.argv[2] || 200);
const seed = process.argv[3] || 'teste';
const opp = Number(process.argv[4] || 4);
const size = process.argv[5] || 'medio';
const s = createGame({ race: 'humanos', nome: 'Teste', seed, size, opponents: opp, allAI: true });
const t0 = Date.now();
const report = () => {
  for (const c of s.civs) {
    const blds = citiesOf(s, c.id).reduce((a, cc) => a + cc.buildings.length, 0);
    const imps = s.tiles.filter(t => t.owner === c.id && t.imp).length;
    const blocked = citiesOf(s, c.id).filter(cc => cc.blocked).length;
    const m = c.mat;
    console.log(`  ${c.alive ? ' ' : '†'} ${c.nome.slice(0, 20).padEnd(20)} ${RACES[c.race].nome.padEnd(9)} ${eraName(c).padEnd(9)} ${(factionOf(c)?.nome || '-').slice(0, 18).padEnd(18)} cid=${citiesOf(s, c.id).length} pop=${c.metrics.populacao} un=${unitsOf(s, c.id).length} ouro=${Math.round(c.gold)} prédios=${blds} melhorias=${imps} parados=${blocked} | mad=${Math.round(m.madeira)} ped=${Math.round(m.pedra)} fer=${Math.round(m.ferro)} cri=${Math.round(m.cristal)} obs=${Math.round(m.obsidiana)} ess=${Math.round(m.essencia)}`);
  }
};
for (let i = 0; i < turns && !s.over; i++) {
  endTurn(s);
  if (s.turn % 50 === 0) { console.log(`--- turno ${s.turn}`); report(); }
}
console.log(`fim no turno ${s.turn} (${Date.now() - t0}ms) over=${JSON.stringify(s.over)}`);
