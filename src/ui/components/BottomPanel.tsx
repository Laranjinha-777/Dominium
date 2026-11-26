// Painel inferior estilo Age of Empires: o que está selecionado (centro) e a
// grade de comandos com atalhos (direita). Passar o mouse num botão mostra o custo.
import { useState, type ReactNode } from 'react';
import { UNITS, BUILDINGS, TECHS, AGES, RES, RES_INFO } from '../data';
import {
  unitName, unitTypeName, unitStats, unitCost, availableBuildings, techAvailable, techCost, factionOf, marketPrice, buildReqMissing,
} from '../../rts/sim.js';
import { useUI } from '../store';
import {
  selected, setSel, train, research, cancelQueue, startPlacing, stopSel, attackMode, clearMode, deleteSel, marketTrade, taskText,
} from '../controller';
import { ResIcon, Y, UnitIcon, BldIcon, Bar, Cost, useGame } from './common';

type Tip = { title: string; cost?: Record<string, number>; desc?: string; warn?: string } | null;

export function BottomPanel() {
  const s = useGame();
  useUI(st => st.sel);
  const [tip, setTip] = useState<Tip>(null);
  const sel = selected();
  const p = s.players[s.playerId];
  return (
    <div id="bottom-panel">
      <div className="sel-info">{selInfo(s, sel, p)}</div>
      <div className="cmds">
        <div className="cmd-grid">{commands(s, sel, p, setTip)}</div>
        <div className="cmd-tip">{tip ? <>
          <b>{tip.title}</b> {tip.cost && <Cost c={tip.cost} p={p} />}
          {tip.desc && <small>{tip.desc}</small>}
          {tip.warn && <small className="warn">{tip.warn}</small>}
        </> : <small className="muted">Passe o mouse num comando para ver o custo. Atalho = letra no canto.</small>}</div>
      </div>
    </div>
  );
}

// ------------------------------------------------------------ informação da seleção
function selInfo(s: any, sel: any[], p: any): ReactNode {
  if (!sel.length) {
    const vs = s.units.filter((u: any) => u.owner === p.id && UNITS[u.type].villager);
    const by: Record<string, number> = { comida: 0, madeira: 0, ouro: 0, pedra: 0, ferro: 0 };
    let idle = 0, build = 0;
    for (const v of vs) {
      if (!v.order) idle++;
      else if (v.order.t === 'build') build++;
      else if (v.order.t === 'farm') by.comida++;
      else if ((v.order.t === 'gather' || v.order.t === 'return') && (v.order.res || v.order.resume?.res)) by[v.order.res || v.order.resume.res]++;
    }
    const army = s.units.filter((u: any) => u.owner === p.id && !UNITS[u.type].villager).length;
    return <div className="overview">
      <b>Seu povo</b>
      <div className="ov-row">{RES.map(k => <span key={k} title={`Aldeões em ${RES_INFO[k].nome}`}><ResIcon k={k} />{by[k]}</span>)}
        <span title="Construindo">🔨{build}</span><span className={idle ? 'warn' : ''} title="Parados">💤{idle}</span><span title="Exército"><Y id="str" />{army}</span></div>
      <small className="muted">Clique ou arraste para selecionar. <kbd>H</kbd> Centro da Vila · <kbd>.</kbd> aldeão parado · <kbd>Ctrl+1..9</kbd> grupos.</small>
    </div>;
  }
  if (sel.length > 1) {
    const groups = new Map<string, any[]>();
    for (const e of sel) { const k = e.kind === 'u' ? e.type : `b:${e.type}`; if (!groups.has(k)) groups.set(k, []); groups.get(k)!.push(e); }
    return <div className="multi">
      {[...groups.entries()].map(([k, list]) => {
        const e = list[0], o = s.players[e.owner];
        const hp = list.reduce((a, x) => a + x.hp, 0) / list.reduce((a, x) => a + x.maxhp, 0);
        return <button key={k} className="mchip" title={`${e.kind === 'u' ? unitName(s, e) : BUILDINGS[e.type].nome} — clique para selecionar só estes`} onClick={() => setSel(list.map(x => x.id))}>
          {e.kind === 'u' ? <UnitIcon type={e.type} p={o} className="" /> : <BldIcon type={e.type} p={o} className="" />}
          <i>{list.length}</i><Bar v={hp * 100} color={hp > 0.5 ? '#5d5' : '#e44'} />
        </button>;
      })}
    </div>;
  }
  const e = sel[0], o = s.players[e.owner];
  if (e.kind === 'u') {
    const st = unitStats(s, e.owner, e.type, e), U = UNITS[e.type];
    return <div className="single">
      <div className="portrait" style={{ borderColor: o.color }}><UnitIcon type={e.type} p={o} className="" /></div>
      <div>
        <b>{unitName(s, e)}</b> <small className="muted">{e.owner === p.id ? '' : o.nome}</small>
        <div className="hpline"><Bar v={e.hp / e.maxhp * 100} color={e.hp / e.maxhp > 0.5 ? '#5d5' : '#e44'} /> {Math.ceil(e.hp)}/{e.maxhp}</div>
        <div className="stats">
          <span title="Ataque"><Y id="str" />{st.atk.toFixed(0)}{U.bonus ? '*' : ''}</span>
          <span title="Armadura corpo a corpo / perfuração">🛡{st.arm[0]}/{st.arm[1]}</span>
          {st.range > 1 && <span title="Alcance">🎯{st.range}</span>}
          <span title="Velocidade"><Y id="mov" />{U.speed}</span>
        </div>
        {U.bonus && <small className="muted">Forte contra: {Object.keys(U.bonus).map(c => ({ cav: 'cavalaria', inf: 'infantaria', arq: 'arqueiros', predio: 'prédios' } as any)[c]).join(', ')}</small>}
        {e.owner === p.id && <small className="task">{taskText(e)}{e.carry?.a > 0.5 && <> · carregando <ResIcon k={e.carry.r} />{Math.floor(e.carry.a)}</>}</small>}
      </div>
    </div>;
  }
  const B = BUILDINGS[e.type];
  return <div className="single">
    <div className="portrait" style={{ borderColor: o.color }}><BldIcon type={e.type} p={o} className="" /></div>
    <div className="grow1">
      <b>{B.nome}</b> <small className="muted">{e.owner === p.id ? '' : o.nome}</small>
      <div className="hpline">{e.built < 1 ? <><Bar v={e.built * 100} color="#e6b422" /> construindo {Math.floor(e.built * 100)}%</>
        : <><Bar v={e.hp / e.maxhp * 100} color={e.hp / e.maxhp > 0.5 ? '#5d5' : '#e44'} /> {Math.ceil(e.hp)}/{e.maxhp}</>}</div>
      {B.type === 'fazenda' || B.farm ? <small>Comida restante: {Math.floor(e.farmAmt)}</small> : <small className="muted">{B.desc}</small>}
      {e.owner === p.id && e.queue.length > 0 && <div className="queue-row">
        {e.queue.map((q: any, i: number) => (
          <button key={i} className="qitem" title="Clique para cancelar (devolve os recursos)" onClick={() => cancelQueue(e, i)}>
            {q.kind === 'unit' ? <UnitIcon type={q.id} p={o} className="" /> : <span className="qtech">{q.id === 'idade' ? '⬆' : '⚗'}</span>}
            {i === 0 && <Bar v={q.t / q.total * 100} color="#5aa0e0" />}
          </button>
        ))}
        {e.owner === p.id && p.pop >= p.popCap && e.queue[0]?.kind === 'unit' && <small className="warn">População cheia: construa Casas!</small>}
      </div>}
    </div>
  </div>;
}

// ------------------------------------------------------------ grade de comandos
function Cmd({ k, onClick, children, disabled, tip, setTip, cls = '' }: { k?: string; onClick: () => void; children: ReactNode; disabled?: boolean; tip: Tip; setTip: (t: Tip) => void; cls?: string }) {
  return <button className={`cmd ${cls}`} data-key={k?.toLowerCase()} disabled={disabled} onClick={onClick}
    onMouseEnter={() => setTip(tip)} onMouseLeave={() => setTip(null)}>
    {children}{k && <kbd>{k}</kbd>}
  </button>;
}
const afford = (p: any, c: any) => Object.entries<number>(c || {}).every(([k, v]) => p.res[k] >= v);

function commands(s: any, sel: any[], p: any, setTip: (t: Tip) => void): ReactNode {
  const mine = sel.filter(e => e.owner === p.id);
  if (!mine.length) return null;
  const units = mine.filter(e => e.kind === 'u');
  const out: ReactNode[] = [];
  if (units.length) {
    const vill = units.some(u => UNITS[u.type].villager);
    if (vill) {
      const avail = availableBuildings(s, p);
      const all = Object.keys(BUILDINGS).filter(id => !BUILDINGS[id].raca || BUILDINGS[id].raca === p.race).filter(id => !BUILDINGS[id].cond || BUILDINGS[id].cond(p) || avail.includes(id));
      for (const id of all) {
        const B = BUILDINGS[id];
        const locked = !avail.includes(id);
        const miss = buildReqMissing(s, p.id, id);
        out.push(<Cmd key={id} k={locked ? undefined : B.hotkey} disabled={locked || !afford(p, B.custo) || !!miss} onClick={() => startPlacing(id)} setTip={setTip}
          tip={{ title: B.nome, cost: B.custo, desc: B.desc, warn: locked ? `Requer idade ${AGES[B.age].nome}` : miss ? `Precisa de ${miss} pronto` : !afford(p, B.custo) ? 'Recursos insuficientes' : undefined }}>
          <BldIcon type={id} p={p} className="" />
        </Cmd>);
      }
    } else {
      out.push(<Cmd key="am" k="A" onClick={attackMode} setTip={setTip} tip={{ title: 'Atacar-andando', desc: 'Clique no mapa: as tropas avançam e atacam tudo pelo caminho.' }} cls="txt">⚔</Cmd>);
    }
    if (vill) out.push(<Cmd key="clear" k="V" onClick={clearMode} setTip={setTip} tip={{ title: 'Limpar vegetação', desc: 'Clique num mato: os aldeões arrancam a vegetação (e a vizinha), liberando o chão para construir. Dá um pouco de madeira. Shift mantém o modo.' }} cls="txt">🌿</Cmd>);
    out.push(<Cmd key="stop" k={vill ? undefined : 'S'} onClick={stopSel} setTip={setTip} tip={{ title: 'Parar', desc: 'Cancela as ordens atuais.' }} cls="txt">✋</Cmd>);
    out.push(<Cmd key="del" onClick={deleteSel} setTip={setTip} tip={{ title: 'Dispensar (Del)', desc: 'Remove as unidades selecionadas.' }} cls="txt danger">🗑</Cmd>);
    return out;
  }
  if (mine.length !== 1) return null;
  const b = mine[0], B = BUILDINGS[b.type];
  if (b.built < 1) return [<Cmd key="del" onClick={deleteSel} setTip={setTip} tip={{ title: 'Cancelar construção', desc: 'Devolve os recursos.' }} cls="txt danger">✖</Cmd>];
  const keysU = ['Q', 'W', 'E', 'R', 'T'], keysT = ['A', 'S', 'D', 'F', 'G'];
  (B.treina || []).forEach((id: string, i: number) => {
    const U = UNITS[id];
    const locked = U.age > p.age || (id === 'elite' && !p.faction);
    const c = unitCost(p, id);
    out.push(<Cmd key={id} k={locked ? undefined : keysU[i]} disabled={locked || !afford(p, c) || b.queue.length >= 5} onClick={() => train(b, id)} setTip={setTip}
      tip={{ title: unitTypeName(p, id), cost: c, desc: `Vida ${U.hp} · ataque ${U.atk}${U.range > 1 ? ` · alcance ${U.range}` : ''} · ${U.tempo}s${U.bonus ? ` · bônus contra ${Object.keys(U.bonus).join(', ')}` : ''}`,
        warn: id === 'elite' && !p.faction ? 'Sua sociedade ainda não tem facção' : U.age > p.age ? `Requer idade ${AGES[U.age].nome}` : undefined }}>
      <UnitIcon type={id === 'elite' && p.faction ? 'elite' : id} p={p} className="" />
    </Cmd>);
  });
  let ti = 0;
  for (const id of B.pesquisa || []) {
    if (id === 'idade') {
      const next = AGES[p.age + 1];
      if (!next) continue;
      const ok = techAvailable(s, p, b, 'idade');
      out.push(<Cmd key="idade" k={ok ? keysT[ti] : undefined} disabled={!ok || !afford(p, next.custo)} onClick={() => research(b, 'idade')} setTip={setTip} cls="txt age"
        tip={{ title: `Avançar para ${next.nome}`, cost: next.custo, desc: `${next.desc} (${next.tempo}s)`, warn: !ok ? 'Já em andamento' : undefined }}>⬆</Cmd>);
      ti++; continue;
    }
    const T = TECHS[id];
    if (p.ups.has(id)) continue;
    const ok = techAvailable(s, p, b, id);
    const c = techCost(p, id);
    out.push(<Cmd key={id} k={ok ? keysT[ti] : undefined} disabled={!ok || !afford(p, c)} onClick={() => research(b, id)} setTip={setTip} cls="txt"
      tip={{ title: T.nome, cost: c, desc: `${T.desc} (${T.tempo}s)`, warn: T.age > p.age ? `Requer idade ${AGES[T.age].nome}` : T.req && !p.ups.has(T.req) ? `Requer ${TECHS[T.req].nome}` : undefined }}>⚗</Cmd>);
    ti++;
  }
  if (B.mercado) for (const r of ['comida', 'madeira', 'pedra', 'ferro']) {
    out.push(<Cmd key={'c' + r} onClick={() => marketTrade(r, true)} setTip={setTip} tip={{ title: `Comprar 100 de ${RES_INFO[r].nome}`, cost: { ouro: marketPrice(p, r, true) } }} cls="txt"><ResIcon k={r} />+</Cmd>);
    out.push(<Cmd key={'v' + r} onClick={() => marketTrade(r, false)} setTip={setTip} tip={{ title: `Vender 100 de ${RES_INFO[r].nome}`, desc: `Recebe ${marketPrice(p, r, false)} de ouro` }} cls="txt"><ResIcon k={r} />−</Cmd>);
  }
  if (B.treina) out.push(<div key="rally" className="cmd-note">Clique direito no mapa: ponto de encontro</div>);
  void factionOf;
  return out;
}
