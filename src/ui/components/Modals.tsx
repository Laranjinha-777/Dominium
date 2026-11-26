// Janelas do jogo. O controller abre com openModal(tipo) e espera a resposta.
// Enquanto alguma está aberta, o tempo do jogo fica parado.
import { RACES, FACTIONS, AXES } from '../data';
import { AGES, UNITS } from '../data';
import { factionOf, factionScores, leaderTitle, clock, armyPower } from '../../rts/sim.js';
import { topDeeds } from '../../rts/deeds.js';
import { useUI, type ModalSpec } from '../store';
import { diplomacy } from '../controller';
import { Window, Bar, Html, ResIcon, useGame } from './common';

const STATUS: Record<string, string> = { guerra: 'Guerra', tregua: 'Trégua', paz: 'Paz', pacto: 'Pacto de Paz' };
const relLabel = (v: number) => (v <= -50 ? 'Hostil' : v <= -15 ? 'Desconfiado' : v < 20 ? 'Neutro' : v < 50 ? 'Cordial' : 'Amigável');

export function ModalHost() {
  const modals = useUI(st => st.modals);
  return <>{modals.map(m => <OneModal key={m.id} m={m} />)}</>;
}
function OneModal({ m }: { m: ModalSpec }) {
  const close = () => m.resolve(undefined);
  switch (m.kind) {
    case 'choice': return <ChoiceModal m={m} />;
    case 'info': return <Window title={m.props.title} onClose={close}><Html html={m.props.body} /><div className="opts"><button className="primary" onClick={close}>Continuar</button></div></Window>;
    case 'faction': return <FactionModal m={m} />;
    case 'era': return <Window title={`Nova idade: ${AGES[m.props.era].nome}`} onClose={close}><p className="ev">{AGES[m.props.era].desc}</p><div className="opts"><button className="primary" onClick={close}>Continuar</button></div></Window>;
    case 'contact': return <ContactModal m={m} />;
    case 'help': return <HelpModal close={close} />;
    case 'society': return <SocietyModal close={close} />;
    case 'diplomacy': return <DiplomacyModal close={close} />;
    case 'chronicle': return <ChronicleModal close={close} />;
    case 'end': return <EndModal close={close} />;
  }
}

function ChoiceModal({ m }: { m: ModalSpec }) {
  const { title, text, options, subtitle } = m.props;
  return <Window title={title}>
    {subtitle && <p className="muted">{subtitle}</p>}
    <p className="ev">{text}</p>
    <div className="opts">{options.map((o: any, i: number) => (
      <button key={i} onClick={() => m.resolve(i)}>{o.label}
        {o.chips?.length > 0 && <small>{o.chips.map((c: any, j: number) => <span key={j} style={{ color: c.color }}>{j ? ' · ' : ''}{c.text}</span>)}</small>}
      </button>))}
    </div>
  </Window>;
}

function describeBonus(b: any) {
  const out: string[] = [];
  const m = (k: string, label: string) => { if (b[k] && b[k] !== 1) out.push(`${label} ${b[k] > 1 ? '+' : ''}${Math.round((b[k] - 1) * 100)}%`); };
  m('military', 'Ataque e vida das tropas'); m('prod', 'Velocidade de construção e treino'); m('gold', 'Coleta de ouro'); m('edu', 'Velocidade de pesquisa'); m('growth', 'Coleta de comida');
  if (b.happy) out.push(`Coleta ${b.happy > 0 ? '+' : ''}${Math.round(b.happy / 2)}% (ânimo)`);
  if (b.security) out.push(`Prédios ${b.security > 0 ? '+' : ''}${b.security * 2}% de vida`);
  if (b.praga) out.push('Inimigos perto dos seus prédios adoecem');
  if (b.infighting) out.push('Brigas internas ferem suas tropas às vezes');
  return out;
}
function FactionCard({ F, p, prev }: { F: any; p: any; prev?: string }) {
  return <>
    {prev && <p className="muted">{prev} deu lugar a...</p>}
    <div className="faccard">
      <h3>{F.nome}</h3><p className="lema">“{F.lema}”</p><p>{F.desc}</p>
      <p><b>Líder:</b> {F.lider} {p.commander.nome}<br /><b>Unidade de elite (Fortaleza):</b> {F.elite.nome}</p>
      <ul>{describeBonus(F.bonus).map(b => <li key={b}>{b}</li>)}</ul>
      {F.placeholder && <p className="muted small">Facção provisória: ainda não está no documento de design.</p>}
    </div>
  </>;
}
function FactionModal({ m }: { m: ModalSpec }) {
  const s = useGame();
  return <Window title={m.props.revolucao ? 'Revolução!' : 'A Sociedade Toma Forma'} onClose={() => m.resolve(undefined)}>
    <FactionCard F={FACTIONS[m.props.id]} p={s.players[s.playerId]} prev={m.props.prev} />
    <div className="opts"><button className="primary" onClick={() => m.resolve(undefined)}>Continuar</button></div>
  </Window>;
}
function ContactModal({ m }: { m: ModalSpec }) {
  const s = useGame();
  const o = s.players[m.props.civ], p = s.players[s.playerId];
  return <Window title="Primeiro Contato" onClose={() => m.resolve(undefined)}>
    <p className="ev"><span className="sw" style={{ background: o.color }} /><b>{o.nome}</b> — {RACES[o.race].nome}</p>
    <p>{RACES[o.race].desc}</p>
    <p className="muted">Sociedade: {factionOf(o)?.nome || 'ainda sem forma definida'} · Relação: {relLabel(p.rel[o.id])} · Situação: {STATUS[p.diplo[o.id]]}</p>
    <div className="opts"><button className="primary" onClick={() => m.resolve(undefined)}>Continuar</button></div>
  </Window>;
}

function HelpModal({ close }: { close: () => void }) {
  return <Window title="Como jogar" onClose={close} wide>
    <div className="cols">
      <div>
        <h4>Economia</h4>
        <ul className="help">
          <li><b>Aldeões</b> coletam: clique direito em frutas/caça (comida), árvores (madeira), ouro, pedra e ferro. Eles levam tudo ao depósito mais próximo.</li>
          <li><b>Depósitos</b>: Centro da Vila (tudo), Serraria (madeira), Acampamento de Mineração (pedra/ouro/ferro), Moinho (comida). Construa perto dos recursos.</li>
          <li><b>Casas</b> aumentam a população (+5 cada). Treine aldeões sem parar no Centro da Vila.</li>
          <li><b>Fazendas</b> (depois do Moinho) dão comida quando as frutas acabam.</li>
          <li><b>Idades</b>: avance no Centro da Vila para liberar unidades e prédios.</li>
        </ul>
      </div>
      <div>
        <h4>Guerra</h4>
        <ul className="help">
          <li><b>Arraste</b> uma caixa para selecionar várias unidades. <b>Duplo clique</b> seleciona todas do mesmo tipo na tela.</li>
          <li><b>Clique direito</b> move, ataca, coleta ou constrói, conforme o alvo. <kbd>A</kbd> + clique = atacar-andando.</li>
          <li><b>Contra-ataques</b>: lanceiros vencem cavalaria, cavalaria vence arqueiros, arqueiros vencem infantaria, aríetes derrubam prédios.</li>
          <li><kbd>Ctrl+1..9</kbd> cria grupos; <kbd>1..9</kbd> seleciona (duas vezes centraliza).</li>
          <li>Prédio selecionado + clique direito = <b>ponto de encontro</b>.</li>
        </ul>
        <h4>Sua sociedade</h4>
        <p className="small">Os prédios que você escolhe (templos, bibliotecas, ferrarias, altares...) e as decisões dos <b>eventos</b> empurram a ideologia. Na Chefatura ela vira uma facção, que dá bônus e libera uma <b>unidade de elite</b> na Fortaleza.</p>
      </div>
    </div>
    <p className="muted"><kbd>P</kbd> pausa · <kbd>+</kbd>/<kbd>-</kbd> velocidade · <kbd>H</kbd> Centro da Vila · <kbd>.</kbd> aldeão parado · <kbd>Espaço</kbd> centraliza a seleção · <kbd>Del</kbd> dispensa · <kbd>Alt</kbd> (segurar) mostra vidas e tarefas · <kbd>G</kbd> grade · <kbd>Backspace</kbd> vai até o último ataque · bordas da tela/setas/botão do meio movem a câmera.</p>
  </Window>;
}

function SocietyModal({ close }: { close: () => void }) {
  const s = useGame();
  const p = s.players[s.playerId];
  const F = factionOf(p);
  const max = Math.max(20, ...Object.values<number>(p.axes));
  const axes = Object.entries<number>(p.axes).sort((a, b) => b[1] - a[1]);
  return <Window title="Sociedade" wide onClose={close}>
    <div className="cols">
      <div>
        {F ? <FactionCard F={F} p={p} /> : <div className="faccard"><h3>Sem forma definida</h3><p>Seu povo ainda não se cristalizou numa ideologia. Tudo o que ele faz vai empurrá-lo para algum caminho: guerras e massacres, pactos e traições, caça, fazendas, ouro, pesquisas, os prédios e as escolhas dos eventos. A partir da Chefatura, ele pode virar uma facção.</p></div>}
        <p className="small"><b>{leaderTitle(p)}:</b> {p.commander.nome}</p>
        {p.mods.length > 0 && <p className="small"><b>Efeitos ativos:</b> {p.mods.map((m: any) => m.src).join(', ')}</p>}
        <h4>Caminhos possíveis</h4>
        {factionScores(p).slice(0, 6).map((f: any) => {
          const FF = FACTIONS[f.id];
          return <div key={f.id} className={`path ${p.faction === f.id ? 'cur' : ''}`}><span>{FF.nome}</span>
            <Bar v={(f.score / f.limiar) * 100} color={FF.tags.includes('caos') ? '#c0306a' : '#6aa0e0'} />
            <small>{f.eraOk ? '' : `requer ${AGES[f.minEra].nome}`}</small></div>;
        })}
      </div>
      <div>
        <h4>Eixos ideológicos</h4>
        {axes.map(([k, v]) => <div key={k} className="axis"><span>{AXES[k].nome}</span><Bar v={v / max * 100} color={AXES[k].cor} /><i>{v.toFixed(1)}</i></div>)}
        <h4>O que moldou seu povo</h4>
        {topDeeds(p).length ? topDeeds(p).map((d: any) => <div key={d.key} className="small deed"><b>{d.nome}</b> <span className="muted">({Math.floor(d.qtd)}{d.unid ? ' de ' + d.unid : 'x'})</span> → {d.axes.map((a: string) => AXES[a]?.nome).filter(Boolean).join(', ')}</div>)
          : <p className="muted small">Ainda nada marcante. Tudo conta: guerras, massacres, pactos, traições, tributos, caça, fazendas, ouro, pesquisas, exército grande, riqueza parada, aldeões ociosos.</p>}
        <p className="muted small">Também puxam: os prédios (templo → Fé, biblioteca → Razão, quartel → Belicismo, mercado → Comércio, altar → Caos) e as escolhas dos eventos.</p>
      </div>
    </div>
  </Window>;
}

function DiplomacyModal({ close }: { close: () => void }) {
  const s = useGame();
  const p = s.players[s.playerId];
  const known = s.players.filter((o: any) => o.id !== p.id && p.met.has(o.id));
  const unknown = s.players.filter((o: any) => o.id !== p.id && !p.met.has(o.id) && o.alive).length;
  const myPw = armyPower(s, p.id);
  return <Window title="Diplomacia" wide onClose={close}>
    <p className="muted small">Vitória: destrua todos os povos <b>ou</b> tenha um Pacto de Paz com todos os que restarem. Tributos melhoram a relação.</p>
    {known.length ? <table className="diplo"><thead><tr><th>Povo</th><th>Sociedade</th><th>Idade</th><th>Exército</th><th>Situação</th><th>Relação</th><th /></tr></thead><tbody>
      {known.map((o: any) => {
        if (!o.alive) return <tr key={o.id} className="dead"><td><span className="sw" style={{ background: o.color }} />{o.nome}</td><td colSpan={6}>Extinto</td></tr>;
        const st = p.diplo[o.id];
        const r = armyPower(s, o.id) / Math.max(1, myPw);
        return <tr key={o.id}>
          <td><span className="sw" style={{ background: o.color }} />{o.nome}<br /><small>{RACES[o.race].nome}</small></td>
          <td>{factionOf(o)?.nome || <span className="muted">—</span>}</td><td>{AGES[o.age].nome}</td>
          <td>{r > 1.3 ? 'Muito maior' : r > 1.05 ? 'Maior' : r > 0.8 ? 'Parecido' : 'Menor'}</td>
          <td className={`st-${st}`}>{STATUS[st]}</td>
          <td>{relLabel(p.rel[o.id])}<br /><small>{Math.round(o.rel[p.id])} deles</small></td>
          <td className="acts">
            {st === 'guerra' ? <button onClick={() => diplomacy('tregua', o.id)}>Propor trégua</button> : <button className="danger" onClick={() => diplomacy('guerra', o.id)}>Guerra</button>}
            {st !== 'guerra' && st !== 'pacto' && <button onClick={() => diplomacy('pacto', o.id)}>Propor pacto</button>}
            {['ouro', 'comida', 'madeira'].map(k => <button key={k} disabled={p.res[k] < 100} onClick={() => diplomacy(`tributo:${k}`, o.id)} title={`Enviar 100 de ${k}`}>+100<ResIcon k={k} /></button>)}
          </td>
        </tr>;
      })}
    </tbody></table> : <p>Vocês ainda não encontraram outros povos. Explore!</p>}
    {unknown > 0 && <p className="muted">{unknown} povo(s) ainda desconhecido(s).</p>}
  </Window>;
}

function ChronicleModal({ close }: { close: () => void }) {
  const s = useGame();
  const p = s.players[s.playerId];
  return <Window title={`Crônica de ${p.nome}`} wide onClose={close}>
    <div className="chron">{p.chronicle.length ? p.chronicle.slice().reverse().map((e: any, i: number) => <div key={i} className={e.importante ? 'imp' : ''}><b>{clock(e.t)}</b> {e.msg}</div>) : <p className="muted">Nada ainda.</p>}</div>
  </Window>;
}

function EndModal({ close }: { close: () => void }) {
  const s = useGame();
  const p = s.players[s.playerId];
  const F = factionOf(p);
  const tipo = s.over.tipo;
  const top = Object.entries<number>(p.axes).sort((a, b) => b[1] - a[1]).slice(0, 3).filter(([, v]) => v > 3);
  const titulo = tipo === 'conquista' ? 'Vitória por Conquista' : tipo === 'paz' ? 'Vitória pela Paz' : 'Sua Civilização Caiu';
  const visao = F ? (tipo === 'derrota' ? 'Seu nome será lembrado apenas nas crônicas dos vencedores.' : F.visao[tipo === 'paz' ? 'paz' : 'conquista'])
    : tipo === 'derrota' ? 'Nem chegaram a descobrir quem queriam ser.' : 'Um povo sem ideologia dominante, que venceu pela simples teimosia de sobreviver.';
  const st = p.stats;
  return <Window wide onClose={close} className="end">
    <h1>{titulo}</h1>
    <p className="big"><span className="sw" style={{ background: p.color }} />{p.nome} — {RACES[p.race].nome}, idade {AGES[p.age].nome}, {clock(s.time)} de partida</p>
    <h3>{F ? `Tornaram-se: ${F.nome}` : 'Nunca abraçaram uma ideologia'}</h3>
    {F && <p className="lema">“{F.lema}”</p>}
    {p.factionHistory.length > 0 && <p className="muted">Caminho: {p.factionHistory.map((h: any) => FACTIONS[h.id].nome).join(' → ')}</p>}
    {top.length > 0 && <p><b>O que pregavam:</b> {top.map(([k]) => AXES[k].frase).join('; ')}.</p>}
    <h3>Como o mundo será marcado</h3><p className="ev">{visao}</p>
    <p className="small">Inimigos mortos {st.mortos} · unidades perdidas {st.perdidos} · prédios erguidos {st.construidos} · prédios destruídos {st.destruidos} · recursos coletados {Math.round(st.coletado)} · aldeões no fim {s.units.filter((u: any) => u.owner === p.id && UNITS[u.type].villager).length}</p>
    <div className="opts"><button className="primary" onClick={() => location.reload()}>Novo mundo</button><button onClick={close}>Ver o mapa</button></div>
  </Window>;
}
