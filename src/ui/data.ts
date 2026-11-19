// Fachada tipada dos dados para a UI: o núcleo é JS puro, então aqui os
// catálogos são expostos como dicionários indexáveis por texto.
import * as D from '../core/data.js';
import * as R from '../rts/defs.js';

type Dict = Record<string, any>;
export const RACES: Dict = D.RACES;
export const FACTIONS: Dict = D.FACTIONS;
export const AXES: Dict = D.AXES;
export const EVENT_BY_ID: Dict = D.EVENT_BY_ID;
export const UNITS: Dict = R.UNITS;
export const BUILDINGS: Dict = R.BUILDINGS;
export const TECHS: Dict = R.TECHS;
export const AGES: any[] = R.AGES;
export const RES: string[] = R.RES;
export const RES_INFO: Dict = R.RES_INFO;
export const RTS_MAPS: Dict = R.RTS_MAPS;
export const MAX_AI: number = R.MAX_AI;
