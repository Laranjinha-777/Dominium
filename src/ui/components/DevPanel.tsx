// Painel do modo dev (só aparece quando o povo foi criado com o nome secreto; veja src/rts/dev.js).
import { useState } from 'react';
import { RACES, FACTIONS, UNITS, BUILDINGS, AGES } from '../data';
import { unitTypeName } from '../../rts/sim.js';
import {
  devFactions, devSetRace, devSetAge, devSetFaction, devShowcase, devRemove, devDiplomacy, devEvents, devEvent, devUnits,
} from '../../rts/dev.js';
import { useUI, toast, bump } from '../store';
import { setSpeed, goTo, selected, setSel, devView, viewCenter, setDevTool, toggleReveal, toggleGrid } from '../controller';
import { useGame } from './common';

const EVENTOS: { id: string; titulo: string }[] = devEvents();
const CHEATS: [string, string, string][] = [
  ['infinito', 'Recursos infinitos', 'Seus recursos nunca ficam abaixo de 9999'],
  ['instantaneo', 'Tudo na hora', 'Construir, treinar e pesquisar terminam no mesmo instante, sem limite de casas'],
  ['invencivel', 'Invencível', 'Suas unidades e prédios não perdem vida em combate'],
  ['iaParada', 'IA parada', 'Os outros povos não dão novas ordens'],
];

export function DevPanel() {
  const s = useGame();
  const open = useUI(st => st.devOpen), tool = useUI(st => st.devTool), speed = useUI(st => st.speed);
  const [alvo, setAlvo] = useState<number>(s.playerId);
  const [unit, setUnit] = useState('guerreiro');
  const [qtd, setQtd] = useState(5);
  const [bld, setBld] = useState('centro');
  const [evento, setEvento] = useState(EVENTOS[0].id);
  if (!s.dev) return null;
  const p = s.players[alvo], view = devView();
  // o <select> solta o foco depois da escolha: com foco nele, os atalhos do jogo não funcionam
  const pick = (fn: (v: string) => void) => (e: any) => { fn(e.target.value); e.target.blur(); bump(); };
  const run = (fn: () => void) => () => { fn(); bump(); };
  const on = (v: boolean) => (v ? 'on' : '');

  return <div id="dev" className={open ? '' : 'closed'}>
    <div className="adv-h" onClick={() => useUI.setState({ devOpen: !open })} title="F8 abre e fecha">Modo dev <span>{open ? '▾' : '▸'}</span></div>
    {open && <div className="dev-body">
      <label>Povo
        <select value={alvo} onChange={pick(v => { setAlvo(Number(v)); if (tool) setDevTool({ ...tool, owner: Number(v) }); })}>
          {s.players.filter((o: any) => o.alive || o.id === alvo).map((o: any) => <option key={o.id} value={o.id}>{o.id === s.playerId ? 'Você' : o.nome}</option>)}
        </select>
      </label>
      <label>Raça
        <select value={p.race} onChange={pick(v => devSetRace(p, v))}>
          {Object.entries(RACES).map(([id, R]) => <option key={id} value={id}>{R.nome}</option>)}
        </select>
      </label>
      <label>Idade
        <select value={p.age} onChange={pick(v => devSetAge(p, Number(v)))}>
          {AGES.map((A, i) => <option key={A.nome} value={i}>{A.nome}</option>)}
        </select>
      </label>
      <div className="dev-t">Facção</div>
      <div className="dev-row">
        <button className={on(!p.faction)} onClick={run(() => devSetFaction(s, p, null))}>Nenhuma</button>
        {devFactions(p.race).map(id => <button key={id} className={on(p.faction === id)} onClick={run(() => devSetFaction(s, p, id))}>{FACTIONS[id].nome}</button>)}
      </div>

      <div className="dev-t">Criar no mapa</div>
      <div className="dev-row">
        <select value={bld} onChange={pick(v => { setBld(v); if (tool?.kind === 'b') setDevTool({ kind: 'b', type: v, owner: alvo }); })}>
          {Object.entries(BUILDINGS).map(([id, B]) => <option key={id} value={id}>{B.nome}</option>)}
        </select>
        <button className={on(tool?.kind === 'b')} onClick={() => setDevTool(tool?.kind === 'b' ? null : { kind: 'b', type: bld, owner: alvo })}>Prédio</button>
      </div>
      <div className="dev-row">
        <select value={unit} onChange={pick(v => { setUnit(v); if (tool?.kind === 'u') setDevTool({ ...tool, type: v }); })}>
          {devUnits().map(id => <option key={id} value={id}>{unitTypeName(p, id) || UNITS[id].nome}</option>)}
        </select>
        <select className="qtd" value={qtd} onChange={pick(v => { setQtd(Number(v)); if (tool?.kind === 'u') setDevTool({ ...tool, n: Number(v) }); })}>
          {[1, 5, 10, 25].map(n => <option key={n} value={n}>{n}x</option>)}
        </select>
        <button className={on(tool?.kind === 'u')} onClick={() => setDevTool(tool?.kind === 'u' ? null : { kind: 'u', type: unit, n: qtd, owner: alvo })}>Unidade</button>
      </div>
      <div className="dev-row">
        <button className="grow1" title="Aplaina o chão no centro da tela e ergue um prédio de cada tipo" onClick={run(() => {
          const r = devShowcase(s, alvo, ...viewCenter());
          goTo(r.cx, r.cy); toast(`${r.made} de ${r.total} prédios erguidos.`);
        })}>Erguer todos os prédios</button>
        <button className="danger" title="Apaga o que estiver selecionado, de qualquer povo" onClick={run(() => { devRemove(s, selected()); setSel([]); })}>Apagar seleção</button>
      </div>

      <div className="dev-t">Trapaças</div>
      {CHEATS.map(([k, nome, dica]) => <label key={k} className="chk" title={dica}>
        <input type="checkbox" checked={s.dev[k]} onChange={e => { s.dev[k] = e.target.checked; e.target.blur(); bump(); }} /> {nome}
      </label>)}
      <label className="chk" title="F9"><input type="checkbox" checked={view.reveal} onChange={e => { toggleReveal(); e.target.blur(); }} /> Mapa revelado</label>
      <label className="chk" title="G"><input type="checkbox" checked={view.grid} onChange={e => { toggleGrid(); e.target.blur(); }} /> Grade dos tiles</label>

      <div className="dev-t">Partida</div>
      <div className="dev-row">
        {[1, 3, 5, 10].map(v => <button key={v} className={on(speed === v)} onClick={() => setSpeed(v)}>{v}x</button>)}
        <button onClick={run(() => { devDiplomacy(s, true); toast('Trégua com todos os povos.'); })}>Paz</button>
        <button onClick={run(() => { devDiplomacy(s, false); toast('Guerra contra todos os povos.'); })}>Guerra</button>
      </div>
      <div className="dev-row">
        <select value={evento} onChange={pick(setEvento)}>
          {EVENTOS.map(e => <option key={e.id} value={e.id}>{e.titulo}</option>)}
        </select>
        <button onClick={run(() => { const err = devEvent(s, evento); if (err) toast(err); })}>Evento</button>
      </div>
    </div>}
  </div>;
}
