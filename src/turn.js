// Orquestra a passagem de turno: jogador -> IAs -> mundo.
import { UNITS } from './data.js';
import {
  processCivTurn, progressWork, updateContacts, updateRelations, computePowerRatios, updateVisibility, checkVictory,
  checkElimination, purgeDead, stepAlong, citiesOf, cityAt, tileAt, isMilitary,
} from './game.js';
import { runAI } from './ai.js';

export function endTurn(s) {
  // animações do turno anterior já passaram: as trilhas novas são só deste turno
  for (const u of s.units) { u.trail = null; u.trailT0 = null; }
  if (s.fx.length > 200) s.fx.splice(0, s.fx.length - 200);
  for (const civ of s.civs) {
    if (!civ.alive) continue;
    if (!civ.isPlayer) runAI(s, civ);
    purgeDead(s);
    processCivTurn(s, civ);
  }
  for (const civ of s.civs) checkElimination(s, civ);
  purgeDead(s);
  updateContacts(s);
  updateRelations(s);
  computePowerRatios(s);
  progressWork(s);
  s.turn++;
  newTurnUnits(s);
  updateVisibility(s);
  checkVictory(s);
}

function newTurnUnits(s) {
  for (const c of s.cities) c.hp = Math.min(100, c.hp + 10);
  for (const u of s.units) {
    const civ = s.civs[u.civ];
    if (!u.moved) {
      const t = tileAt(s, u.x, u.y);
      const home = t.owner === u.civ;
      const inCity = cityAt(s, u.x, u.y)?.civ === u.civ;
      let heal = inCity ? 25 : home ? 15 : 8;
      if (civ.race === 'vampiros') heal += 10; // imortais
      u.hp = Math.min(100, u.hp + heal);
    }
    u.mov = u.work ? 0 : UNITS[u.type].mov;
    u.moved = false;
  }
  // ordens de movimento de vários turnos do jogador continuam sozinhas
  for (const u of s.units) if (u.civ === s.playerId && u.path) stepAlong(s, u);
}

// usado nos testes / modo espectador: todos jogam como IA
export function endTurnAllAI(s) {
  for (const civ of s.civs) civ.isPlayer = false;
  endTurn(s);
}
