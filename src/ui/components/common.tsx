// Peças pequenas reutilizadas pela interface: ícones de pixel, barras, janela.
import type { ReactNode } from 'react';
import { RES_INFO } from '../data';
import { yieldIconURL, materialIconURL, unitIconURL, rtsBuildingIconURL, hasSprite } from '../../render/sprites.js';
import { useUI } from '../store';

const RES_ICON: Record<string, () => string> = {
  // sua arte (assets/materiais/mat_<recurso>.png) quando existir; senão o ícone provisório
  comida: () => hasSprite('mat_comida') ? materialIconURL('comida') : yieldIconURL('food'),
  ouro: () => hasSprite('mat_ouro') ? materialIconURL('ouro') : yieldIconURL('gold'),
  madeira: () => materialIconURL('madeira'), pedra: () => materialIconURL('pedra'), ferro: () => materialIconURL('ferro'),
};
export const ResIcon = ({ k }: { k: string }) => <img className="yi" src={RES_ICON[k]()} alt="" title={(RES_INFO as any)[k].nome} />;
export const Y = ({ id, title }: { id: string; title?: string }) => <img className="yi" src={yieldIconURL(id)} alt="" title={title} />;
export const UnitIcon = ({ type, p, className = 'ico' }: { type: string; p: any; className?: string }) =>
  <img className={className} src={unitIconURL(type, p.color, p.race)} alt="" />;
export const BldIcon = ({ type, p, className = 'ico' }: { type: string; p: any; className?: string }) =>
  <img className={className} src={rtsBuildingIconURL(type, p.color, p.age, p.race, p.faction)} alt="" />;

export function Bar({ v, color, className = '' }: { v: number; color: string; className?: string }) {
  return <span className={`bar ${className}`}><span style={{ width: `${Math.max(0, Math.min(100, v))}%`, background: color }} /></span>;
}
export function Cost({ c, p }: { c?: Record<string, number>; p: any }) {
  return <>{Object.entries(c || {}).map(([k, v]) => <span key={k} className={`mc ${p.res[k] < v ? 'miss' : ''}`}><ResIcon k={k} />{v}</span>)}</>;
}

// assina as mudanças do jogo: o componente redesenha a cada `bump()`
export function useGame() {
  useUI(st => st.version);
  return useUI.getState().s;
}

export function Window({ title, wide, children, onClose, className = '' }: { title?: ReactNode; wide?: boolean; children: ReactNode; onClose?: () => void; className?: string }) {
  return (
    <div className="modal-back" onMouseDown={e => { if (e.target === e.currentTarget && onClose) onClose(); }}>
      <div className={`modal ${wide ? 'wide' : ''} ${className}`}>
        {onClose && <button className="x" onClick={onClose}>×</button>}
        {title && <h2>{title}</h2>}
        {children}
      </div>
    </div>
  );
}
export const Html = ({ html, className }: { html: string; className?: string }) => <div className={className} dangerouslySetInnerHTML={{ __html: html }} />;
