// Estado da interface (Zustand). O estado da partida é o objeto mutável do
// motor (src/rts/sim.js); a UI guarda uma referência e um contador `version`
// que sobe algumas vezes por segundo para os componentes redesenharem.
import { create } from 'zustand';

export type Game = any;
export type Ent = any;

export type ModalKind =
  | 'choice' | 'info' | 'faction' | 'era' | 'contact' | 'help'
  | 'society' | 'diplomacy' | 'chronicle' | 'end';

export interface ModalSpec { id: number; kind: ModalKind; props: any; resolve: (v: any) => void }
export interface Choice { label: string; chips?: { text: string; color?: string }[] }

export interface DevTool { kind: 'b' | 'u'; type: string; n?: number; owner: number }

interface UIState {
  version: number;
  s: Game | null;
  sel: number[];          // ids das entidades selecionadas
  placing: string | null; // prédio sendo posicionado
  mode: 'attack' | 'clear' | null;  // próximo clique = atacar-andando / limpar vegetação
  speed: number;
  paused: boolean;
  modals: ModalSpec[];
  toast: string | null;
  scenes: boolean;
  advisorOpen: boolean;
  devOpen: boolean;        // painel do modo dev aberto
  devTool: DevTool | null; // modo dev: próximo clique cria isto no mapa
}

export const useUI = create<UIState>(() => ({
  version: 0, s: null, sel: [], placing: null, mode: null, speed: 1, paused: false,
  modals: [], toast: null, scenes: readScenes(), advisorOpen: true, devOpen: true, devTool: null,
}));

function readScenes() { try { return localStorage.getItem('dominium.cenas') !== '0'; } catch { return true; } }

export const bump = () => useUI.setState(st => ({ version: st.version + 1 }));
export const getS = (): Game => useUI.getState().s;

let modalSeq = 0;
export function openModal<T = void>(kind: ModalKind, props: any = {}): Promise<T> {
  return new Promise<T>(resolve => {
    const id = ++modalSeq;
    const spec: ModalSpec = { id, kind, props, resolve: (v: any) => { useUI.setState(st => ({ modals: st.modals.filter(m => m.id !== id) })); resolve(v); } };
    useUI.setState(st => ({ modals: [...st.modals, spec] }));
  });
}
export const modalOpen = () => useUI.getState().modals.length > 0;
export const ask = (title: string, text: string, options: Choice[], subtitle = '') => openModal<number>('choice', { title, text, options, subtitle });
export const inform = (title: string, body: string) => openModal<void>('info', { title, body });

let toastTimer: ReturnType<typeof setTimeout> | undefined;
export function toast(msg: string) {
  useUI.setState({ toast: msg });
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => useUI.setState({ toast: null }), 2200);
}
