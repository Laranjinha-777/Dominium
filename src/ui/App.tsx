// Raiz da interface: tela inicial e, depois, o mapa (canvas) com o HUD por cima.
import { useEffect, useRef, useState } from 'react';
import { RACES } from './data';
import { RTS_MAPS, MAX_AI } from './data';
import { unitIconURL } from '../render/sprites.js';
import { useUI } from './store';
import { startGame, type StartOpts } from './controller';
import { TopBar } from './components/TopBar';
import { BottomPanel } from './components/BottomPanel';
import { Notifications, IdleButton, Objectives } from './components/Overlay';
import { DevPanel } from './components/DevPanel';
import { ModalHost } from './components/Modals';

export function App() {
  const [opts, setOpts] = useState<StartOpts | null>(null);
  const started = useUI(st => !!st.s);
  const placing = useUI(st => st.placing), dev = useUI(st => st.devTool), mode = useUI(st => st.mode), paused = useUI(st => st.paused);
  const map = useRef<HTMLCanvasElement>(null);
  const mini = useRef<HTMLCanvasElement>(null);
  const toastMsg = useUI(st => st.toast);
  useEffect(() => { if (opts && map.current && mini.current) startGame(opts, map.current, mini.current); }, [opts]);
  return <>
    <canvas id="map" ref={map} className={placing || dev ? 'placing' : mode ? 'attacking' : ''} />
    {!opts && <Setup onStart={setOpts} />}
    {started && <><TopBar /><Objectives /><DevPanel /><Notifications /><BottomPanel /><IdleButton /></>}
    {started && paused && <div id="paused">PAUSADO <small>(P para continuar)</small></div>}
    {started && (placing || mode || dev) && <div id="modehint">{dev ? 'Modo dev: clique no mapa para criar · botão direito/Esc solta' : placing ? 'Clique no mapa para construir · Shift mantém · botão direito/Esc cancela' : mode === 'clear' ? 'Clique num mato para os aldeões limparem · Shift mantém · botão direito/Esc cancela' : 'Clique no mapa: atacar-andando · botão direito/Esc cancela'}</div>}
    <canvas id="minimap" ref={mini} title="Clique para ir até lá · botão direito para mandar a seleção" style={{ display: started ? undefined : 'none' }} />
    <div id="tip" />
    <div id="toast" className={toastMsg ? 'show' : ''}>{toastMsg}</div>
    <ModalHost />
  </>;
}

function Setup({ onStart }: { onStart: (o: StartOpts) => void }) {
  const [race, setRace] = useState('humanos');
  const [size, setSize] = useState('medio');
  const [opp, setOpp] = useState(RTS_MAPS.medio.civs);
  const [nome, setNome] = useState('');
  const [seed, setSeed] = useState('');
  const [todas, setTodas] = useState(false);
  return (
    <div id="setup">
      <div className="setup-box">
        <h1>DOMINIUM</h1>
        <p className="sub">Estratégia em tempo real. Ninguém escolhe sua ideologia — ela nasce do que você constrói e decide.</p>
        <div className="races">
          {Object.entries<any>(RACES).map(([id, R]) => (
            <button key={id} className={`race ${id === race ? 'on' : ''}`} onClick={() => setRace(id)}>
              <img src={unitIconURL('guerreiro', '#e0b040', id)} alt="" className="race-ic" /><b>{R.nome}</b><small>{R.traco}</small>
            </button>
          ))}
        </div>
        <p className="race-desc">{RACES[race].desc}</p>
        <div className="form">
          <label>Nome do povo <input value={nome} maxLength={28} placeholder="(automático)" onChange={e => setNome(e.target.value)} /></label>
          <label>Mapa <select value={size} onChange={e => { setSize(e.target.value); setOpp((RTS_MAPS as any)[e.target.value].civs); }}>
            {Object.entries<any>(RTS_MAPS).map(([k, v]) => <option key={k} value={k}>{v.nome} ({v.w}x{v.h})</option>)}
          </select></label>
          <label className="chk"><input type="checkbox" checked={todas} onChange={e => { setTodas(e.target.checked); if (e.target.checked) setSize('continente'); }} /> Mundo vivo: uma vila para cada sociedade (15 povos, mapa Continente)</label>
          <label>Inimigos <select value={opp} disabled={todas} onChange={e => setOpp(Number(e.target.value))}>
            {Array.from({ length: MAX_AI }, (_, i) => i + 1).map(n => <option key={n} value={n}>{n}</option>)}
          </select></label>
          <label>Semente <input value={seed} placeholder="aleatória" onChange={e => setSeed(e.target.value)} /></label>
        </div>
        <button className="start" onClick={() => onStart({ race, nome, size: todas ? 'continente' : size, opponents: opp, seed, todas })}>Começar</button>
        <p className="muted small">Arte provisória gerada por código (substituível pela sua pixel art em /public/assets)</p>
      </div>
    </div>
  );
}
