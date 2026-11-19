// Elementos sobre o mapa: notificações clicáveis, botão de aldeão parado e
// "objetivos" que guiam o jogador iniciante (como os tutoriais dos RTS).
import type { ReactNode } from 'react';
import { UNITS, BUILDINGS, AGES } from '../data';
import { canAfford, hasBuilt } from '../../rts/sim.js';
import { useUI } from '../store';
import { goTo, idleVillager, selectTC } from '../controller';
import { useGame } from './common';

export function Notifications() {
  const s = useGame();
  const notes = s.feed.filter((f: any) => s.time - f.t < 25).slice(-6);
  return <div id="notifs">
    {notes.map((f: any, i: number) => (
      <div key={`${f.t}-${i}`} className={`nt ${f.tipo} ${f.at ? 'go' : ''}`} onClick={f.at ? () => goTo(f.at[0], f.at[1]) : undefined}>{f.msg}</div>
    ))}
  </div>;
}

export function IdleButton() {
  const s = useGame();
  const n = s.units.filter((u: any) => u.owner === s.playerId && UNITS[u.type].villager && !u.order).length;
  return <button id="idle-btn" className={n ? 'has' : ''} onClick={idleVillager} title="Aldeão parado (.)">💤 {n}</button>;
}

// objetivos: sempre o próximo passo que um bom jogador de RTS daria
export function Objectives() {
  const s = useGame();
  const open = useUI(st => st.advisorOpen);
  const p = s.players[s.playerId];
  const mine = s.units.filter((u: any) => u.owner === p.id);
  const vills = mine.filter((u: any) => UNITS[u.type].villager);
  const army = mine.length - vills.length;
  const blds = s.buildings.filter((b: any) => b.owner === p.id);
  const has = (t: string) => blds.some((b: any) => b.type === t);
  const tc = blds.find((b: any) => b.type === 'centro');
  const tips: { t: ReactNode; go?: () => void; done?: boolean }[] = [];
  const idle = vills.filter((u: any) => !u.order).length;
  if (idle) tips.push({ t: <><b>{idle} aldeão(ões) parado(s).</b> Aperte <kbd>.</kbd> e clique direito num recurso.</>, go: idleVillager });
  if (tc && !tc.queue.some((q: any) => q.id === 'aldeao') && vills.length < 25 + p.age * 8) tips.push({ t: <>O Centro da Vila está parado: <b>treine aldeões</b> sem parar (<kbd>H</kbd> depois <kbd>Q</kbd>).</>, go: selectTC });
  if (p.popCap - p.pop <= 2 && p.popCap < 200 && !blds.some((b: any) => b.type === 'casa' && b.built < 1)) tips.push({ t: <>População quase no limite ({p.pop}/{p.popCap}): <b>construa uma Casa</b> (aldeão, <kbd>E</kbd>).</> });
  if (vills.length >= 6 && !has('serraria')) tips.push({ t: <>Construa uma <b>Serraria</b> perto de um bosque: os lenhadores andam menos.</> });
  if (vills.length >= 8 && !has('mineracao')) tips.push({ t: <>Construa um <b>Acampamento de Mineração</b> perto do ouro ou da pedra.</> });
  if (vills.length >= 9 && !has('quartel')) tips.push({ t: <>Hora de um <b>Quartel</b>: ninguém está a salvo por muito tempo.</> });
  if (!hasBuilt(s, p.id, 'moinho') && s.time > 300) tips.push({ t: <>As frutas acabam: construa um <b>Moinho</b> e depois <b>Fazendas</b>.</> });
  const next = AGES[p.age + 1];
  if (next && tc && !s.buildings.some((b: any) => b.owner === p.id && b.queue.some((q: any) => q.id === 'idade'))) {
    tips.push({ t: canAfford(p, next.custo) ? <><b>Você pode avançar para {next.nome}!</b> No Centro da Vila: ⬆.</> : <>Próxima idade: <b>{next.nome}</b> ({Object.entries<number>(next.custo).map(([k, v]) => `${v} ${k}`).join(', ')}).</>, go: selectTC });
  }
  if (army < 5 && s.time > 420) tips.push({ t: <>Seu exército é pequeno ({army}). Os inimigos costumam atacar por volta dos 8 minutos.</> });
  const wars = s.players.filter((o: any) => o.alive && o.id !== p.id && p.diplo[o.id] === 'guerra' && p.met.has(o.id));
  if (!p.met.size && s.time > 240) tips.push({ t: <>Explore com uma unidade militar para achar os outros povos.</> });
  if (!tips.length) return null;
  void wars; void BUILDINGS;
  return <div id="objectives" className={open ? '' : 'closed'}>
    <div className="adv-h" onClick={() => useUI.setState({ advisorOpen: !open })}>Objetivos <span>{open ? '▾' : '▸'}</span></div>
    {open && tips.slice(0, 3).map((x, i) => <div key={i} className={`adv ${x.go ? 'click' : ''}`} onClick={x.go}>{x.t}</div>)}
  </div>;
}
