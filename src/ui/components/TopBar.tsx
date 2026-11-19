// Barra superior: recursos, população, idade, relógio, velocidade e menus.
import { RACES } from '../data';
import { RES, AGES } from '../data';
import { factionOf, clock } from '../../rts/sim.js';
import { useUI } from '../store';
import { setSpeed, togglePause, openPanel, toggleScenes } from '../controller';
import { ResIcon, Y, useGame } from './common';

export function TopBar() {
  const s = useGame();
  const speed = useUI(st => st.speed), paused = useUI(st => st.paused), scenes = useUI(st => st.scenes);
  const p = s.players[s.playerId], F = factionOf(p);
  const aging = s.buildings.find((b: any) => b.owner === p.id && b.queue[0]?.id === 'idade');
  const q = aging?.queue[0];
  const popFull = p.pop >= p.popCap;
  return (
    <div id="topbar">
      <div className="t-res">
        {RES.map(k => <span key={k} className="ts" title={k}><ResIcon k={k} /><b>{Math.floor(p.res[k])}</b></span>)}
        <span className={`ts pop ${popFull ? 'warn' : p.popCap - p.pop <= 3 ? 'soon' : ''}`} title="População / limite (casas aumentam o limite)"><Y id="pop" /><b>{p.pop}/{p.popCap}</b></span>
      </div>
      <div className="t-mid">
        <span className="t-age" title={AGES[p.age].desc}>{AGES[p.age].nome}</span>
        {q && <span className="t-aging">→ {AGES[p.age + 1].nome} {Math.floor(q.t / q.total * 100)}%</span>}
        <span className="t-civ"><span className="emblem" style={{ background: p.color }} />{p.nome} <small>{RACES[p.race].nome}{F ? ` · ${F.nome}` : ''}</small></span>
      </div>
      <div className="t-right">
        <span className="t-clock">{clock(s.time)}</span>
        <div className="speed">
          <button className={paused ? 'on' : ''} onClick={togglePause} title="Pausar (P)">❚❚</button>
          {[1, 2, 3].map(v => <button key={v} className={!paused && speed === v ? 'on' : ''} onClick={() => setSpeed(v)} title={`Velocidade ${v}x (+/-)`}>{v}x</button>)}
        </div>
        <button onClick={() => openPanel('society')} title="Ideologia e facção do seu povo">Sociedade</button>
        <button onClick={() => openPanel('diplomacy')} title="Guerra, trégua, pactos e tributos">Diplomacia</button>
        <button onClick={() => openPanel('chronicle')} title="História do seu povo">Crônica</button>
        <button onClick={toggleScenes} title={`Cenas de duelo: ${scenes ? 'ligadas' : 'desligadas'}`}>{scenes ? '🎬' : '🎬✖'}</button>
        <button onClick={() => openPanel('help')} title="Como jogar">?</button>
      </div>
    </div>
  );
}
