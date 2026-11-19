// =====================================================================
//  DADOS DO JOGO — tudo que é "conteúdo" mora aqui (raças, facções,
//  eventos, unidades, construções). Para balancear ou adicionar coisas,
//  edite este arquivo: o resto do código lê daqui.
// =====================================================================

export const TILE = 16; // tamanho do tile em pixels da arte (16x16)

// civs: número padrão de rivais para o tamanho
export const MAP_SIZES = {
  pequeno: { w: 56, h: 36, nome: 'Pequeno', civs: 4 },
  medio: { w: 80, h: 50, nome: 'Médio', civs: 6 },
  grande: { w: 104, h: 64, nome: 'Grande', civs: 8 },
  enorme: { w: 128, h: 80, nome: 'Enorme', civs: 11 },
};
export const MAX_RIVALS = 11;

export const CIV_COLORS = ['#e0b040', '#c8382c', '#8e44ad', '#2e86c1', '#27ae60', '#e67e22', '#d0d6dc', '#16a085',
  '#e84393', '#6c5ce7', '#00b8d4', '#a0522d'];

// ----------------------------------------------------------- TERRENOS
export const TERRAINS = {
  agua: { nome: 'Água', cor: '#2a5585', food: 1, prod: 0, gold: 1, custo: Infinity, defesa: 0, passavel: false },
  planicie: { nome: 'Planície', cor: '#5f8f3a', food: 2, prod: 1, gold: 0, custo: 1, defesa: 0, passavel: true },
  floresta: { nome: 'Floresta', cor: '#2f6b34', food: 1, prod: 2, gold: 0, custo: 2, defesa: 0.25, passavel: true },
  colina: { nome: 'Colina', cor: '#8a7a4a', food: 1, prod: 2, gold: 1, custo: 2, defesa: 0.3, passavel: true },
  montanha: { nome: 'Montanha', cor: '#6e6a66', food: 0, prod: 0, gold: 0, custo: Infinity, defesa: 0, passavel: false },
  deserto: { nome: 'Deserto', cor: '#d2b56e', food: 0, prod: 1, gold: 1, custo: 1, defesa: 0, passavel: true },
  pantano: { nome: 'Pântano', cor: '#4c5b3a', food: 1, prod: 0, gold: 0, custo: 2, defesa: -0.1, passavel: true },
};

// ----------------------------------------------------------- RECURSOS
// tier: base (sempre perto do início), avancado, endgame (longe, mas pode nascer perto com sorte)
export const RESOURCES = {
  trigo: { nome: 'Trigo', tier: 'base', food: 2, terrenos: ['planicie'], cor: '#e8d36a' },
  caca: { nome: 'Caça', tier: 'base', food: 1, prod: 1, terrenos: ['floresta', 'planicie'], cor: '#a0522d' },
  madeira: { nome: 'Madeira Nobre', tier: 'base', prod: 2, terrenos: ['floresta'], cor: '#7a4a22' },
  pedra: { nome: 'Pedra', tier: 'base', prod: 2, terrenos: ['colina', 'planicie', 'deserto'], cor: '#bdbdbd' },
  peixe: { nome: 'Peixe', tier: 'base', food: 2, terrenos: ['agua'], cor: '#9fd3ff' },
  ferro: { nome: 'Ferro', tier: 'avancado', prod: 2, terrenos: ['colina', 'deserto', 'planicie'], cor: '#7d8ea8', efeito: '+15% força militar · precisa de Mina' },
  cavalos: { nome: 'Cavalos', tier: 'avancado', food: 1, prod: 1, terrenos: ['planicie'], cor: '#c08850', efeito: 'Libera cavalaria · precisa de Pasto' },
  ouro: { nome: 'Ouro', tier: 'avancado', gold: 3, terrenos: ['colina', 'deserto'], cor: '#ffd700' },
  cristal: { nome: 'Cristal Arcano', tier: 'endgame', gold: 1, terrenos: ['colina', 'pantano', 'deserto'], cor: '#7fe0ff', efeito: '+12 educação, +20% progresso · precisa de Mina' },
  obsidiana: { nome: 'Obsidiana Sombria', tier: 'endgame', prod: 3, terrenos: ['colina', 'deserto', 'planicie'], cor: '#3b2a4a', efeito: '+20% força das unidades de elite · precisa de Mina' },
  veu: { nome: 'Fragmento do Véu', tier: 'endgame', gold: 1, terrenos: ['pantano', 'deserto', 'planicie', 'floresta'], cor: '#d03cff', efeito: 'O Caos sussurra: puxa a sociedade para os Quatro Maiores' },
};

// ----------------------------------------------------------- EIXOS IDEOLÓGICOS
// A sociedade nunca é escolhida: ela acumula pontos nesses eixos através de
// decisões, construções e acontecimentos. As facções "cristalizam" a partir deles.
export const AXES = {
  fe: { nome: 'Fé', cor: '#f1c40f', frase: 'a fé era inquestionável e moldava cada lei' },
  razao: { nome: 'Razão', cor: '#3498db', frase: 'a razão e o estudo guiavam cada decisão' },
  ordem: { nome: 'Ordem', cor: '#a0aab0', frase: 'a hierarquia e a obediência mantinham tudo de pé' },
  liberdade: { nome: 'Liberdade', cor: '#1abc9c', frase: 'o indivíduo valia mais que o Estado' },
  guerra: { nome: 'Belicismo', cor: '#e74c3c', frase: 'a guerra era o caminho natural para a glória' },
  comercio: { nome: 'Comércio', cor: '#e67e22', frase: 'o ouro abria mais portas que a espada' },
  xenofobia: { nome: 'Xenofobia', cor: '#7f8c8d', frase: 'estrangeiros eram vistos como ameaça a ser contida' },
  integracao: { nome: 'Integração', cor: '#2ecc71', frase: 'povos diferentes eram absorvidos e somados' },
  sangue: { nome: 'Sangue', cor: '#b0203a', frase: 'linhagens de sangue decidiam quem governava e quem servia de gado' },
  feral: { nome: 'Selvageria', cor: '#8d6e63', frase: 'o instinto falava mais alto que qualquer lei' },
  decadencia: { nome: 'Decadência', cor: '#7cb342', frase: 'a podridão de Arnylke era celebrada como bênção', caos: true },
  carnificina: { nome: 'Carnificina', cor: '#d32f2f', frase: 'crânios eram ofertados ao Trono de Vastrak', caos: true },
  sussurros: { nome: 'Sussurros', cor: '#5c6bc0', frase: 'segredos e manipulações de Azkhem teciam a política', caos: true },
  desejo: { nome: 'Desejo', cor: '#d81b60', frase: 'o excesso de Ashaeloth era a medida de toda excelência', caos: true },
};
export const CHAOS_KEYS = ['decadencia', 'carnificina', 'sussurros', 'desejo'];
export const chaosTotal = a => a.decadencia + a.carnificina + a.sussurros + a.desejo;

// ----------------------------------------------------------- ERAS
export const ERAS = [
  { nome: 'Tribal', prog: 0, pop: 0, desc: 'Bandos e tendas. Sobreviver é tudo.' },
  { nome: 'Chefatura', prog: 70, pop: 5, desc: 'Aldeias se unem sob chefes. Surgem as primeiras crenças organizadas.' },
  { nome: 'Reino', prog: 260, pop: 14, desc: 'Fortalezas, leis e exércitos permanentes.' },
  { nome: 'Império', prog: 650, pop: 28, desc: 'Muitas cidades sob o mesmo estandarte.' },
  { nome: 'Metrópole', prog: 1350, pop: 50, desc: 'Grandes cidades, castas complexas e guerras totais.' },
];

// ----------------------------------------------------------- RAÇAS
export const RACES = {
  humanos: {
    nome: 'Humanos', povo: 'Tribo',
    desc: 'Versáteis e adaptáveis. Nenhum talento excepcional, mas podem se tornar praticamente qualquer coisa: Imperium, Tecnocracia, República...',
    traco: '+15% progresso · mais caminhos de facção',
    militar: 1.0, crescimento: 1.0, producao: 1.0, ouro: 1.0, educacao: 1.15, felicidade: 0, custoMilitar: 1.0,
    pele: '#e0b48a', titulo: 'Chefe',
    axesIniciais: {},
    afinidade: { fe: 1.1, razao: 1.1, ordem: 1.1, comercio: 1.1, liberdade: 1.1 },
    tendencia: { fe: 1, razao: 1, ordem: 1, comercio: 1, liberdade: 0.8, integracao: 0.7, guerra: 0.6 },
    cidades: ['Aldmar', 'Velbrook', 'Durnhal', 'Brenmoor', 'Ostavel', 'Lúmen', 'Carvanha', 'Héstia', 'Rocamora', 'Valtério', 'Santorém', 'Pedralva'],
    nomes: [['Al', 'Bel', 'Cas', 'Dor', 'Ed', 'Gar', 'Hal', 'Ivo', 'Lor', 'Mar', 'Ot', 'Ral', 'Ser', 'Tor', 'Val'], ['aric', 'beth', 'dor', 'mund', 'ric', 'win', 'ius', 'ard', 'ena', 'ilda']],
    unidades: { guerreiro: 'Guerreiro Tribal', lanceiro: 'Lanceiro', soldado: 'Soldado', cavaleiro: 'Cavaleiro', veterano: 'Veterano', legiao: 'Legião', colono: 'Colonos', trabalhador: 'Trabalhadores', agente: 'Espião' },
  },
  vampiros: {
    nome: 'Vampiros', povo: 'Ninho',
    desc: 'Imortais e fisicamente superiores, mas crescem devagar e vivem atormentados pela fome. Do estado feral podem se erguer em castas aristocráticas sob um Visconde.',
    traco: 'Unidades +35% · crescimento lento · sofrem com a Fome sem rebanho/caça',
    militar: 1.35, crescimento: 0.6, producao: 1.0, ouro: 1.0, educacao: 1.0, felicidade: 0, custoMilitar: 1.0,
    pele: '#d6d6e6', titulo: 'Ancião Feral',
    axesIniciais: { sangue: 4, feral: 8 },
    afinidade: { sangue: 1.5, feral: 1.3, fe: 0.6, liberdade: 0.7 },
    tendencia: { sangue: 2, ordem: 1, feral: 1.4, sussurros: 0.6, guerra: 0.8 },
    cidades: ['Noctúria', 'Sangrael', 'Umbravel', 'Morvaya', 'Velmorra', 'Cripta Rubra', 'Drakmar', 'Tenebra', 'Szalvár', 'Corvalis', 'Nyxhollow', 'Lúgubre'],
    nomes: [['Mor', 'Vla', 'Sze', 'Ny', 'Dra', 'Ka', 'Lu', 'Vre', 'Xa', 'Ze'], ['lak', 'kov', 'ra', 'thos', 'mir', 'gor', 'vain', 'lys', 'dra']],
    unidades: { guerreiro: 'Ghoul Faminto', lanceiro: 'Caçador Noturno', soldado: 'Cria de Sangue', cavaleiro: 'Cavaleiro Pálido', veterano: 'Senhor da Noite', legiao: 'Hoste Imortal', colono: 'Rebanho Errante', trabalhador: 'Servos Ghouls', agente: 'Sombra' },
  },
  demonios: {
    nome: 'Demônios', povo: 'Horda',
    desc: 'Entidades do mundo imaterial que atravessam o véu. Fortes e cruéis, puxam naturalmente para um dos Quatro Maiores — ou para o Caos Indivisível.',
    traco: 'Unidades +25% · economia fraca · afinidade com o Caos',
    militar: 1.25, crescimento: 0.85, producao: 1.0, ouro: 0.8, educacao: 0.95, felicidade: -2, custoMilitar: 1.0,
    pele: '#b83a3a', titulo: 'Arauto',
    axesIniciais: { decadencia: 3, carnificina: 3, sussurros: 3, desejo: 3, feral: 3 },
    afinidade: { decadencia: 1.5, carnificina: 1.5, sussurros: 1.5, desejo: 1.5, fe: 0.3, razao: 0.6, liberdade: 0.6 },
    tendencia: { decadencia: 1.3, carnificina: 1.3, sussurros: 1.3, desejo: 1.3, guerra: 1, feral: 0.6 },
    cidades: ['Fendarax', 'Gehroth', 'Abismo Rubro', 'Malgorath', 'Ul-Khazar', 'Pira Negra', 'Vórtex', 'Zhar-Moloch', 'Cinzal', 'Thrangor', 'Escarcéu', 'Nihilor'],
    nomes: [['Az', 'Bal', 'Ghor', 'Kha', 'Mal', 'Ur', 'Xar', 'Zag', 'Bel', 'Nar'], ['goth', 'zeth', 'rax', 'khul', 'moth', 'ziel', 'thar', 'gul']],
    unidades: { guerreiro: 'Diabrete', lanceiro: 'Possuído', soldado: 'Demônio Menor', cavaleiro: 'Montaria Infernal', veterano: 'Arauto do Véu', legiao: 'Hoste Infernal', colono: 'Cultistas Errantes', trabalhador: 'Escravos Possessos', agente: 'Sussurrador' },
  },
  bestiais: {
    nome: 'Bestiais', povo: 'Clã',
    desc: 'Mutantes meio-fera. Brutais, rápidos nas florestas, pouco afeitos aos livros.',
    traco: 'Unidades +20% · floresta custa 1 movimento · educação baixa',
    militar: 1.2, crescimento: 1.1, producao: 1.0, ouro: 0.9, educacao: 0.75, felicidade: 2, custoMilitar: 1.0,
    pele: '#8a6a4a', titulo: 'Alfa',
    axesIniciais: { feral: 8, guerra: 4 },
    afinidade: { feral: 1.4, guerra: 1.3, razao: 0.6 },
    tendencia: { feral: 1.5, guerra: 1.3, fe: 0.7, integracao: 0.5, carnificina: 0.5 },
    cidades: ['Garra Funda', 'Uivo Alto', 'Toca do Javali', 'Chifre Partido', 'Brejo Rugidor', 'Pedra Mordida', 'Gruta Funda', 'Presa Velha', 'Rocha Sangue', 'Trilha Selvagem', 'Covil Musgo', 'Monte Urro'],
    nomes: [['Gru', 'Kra', 'Ur', 'Tha', 'Bro', 'Gna', 'Rok', 'Vu', 'Hra', 'Mo'], ['ak', 'gor', 'nash', 'tusk', 'rok', 'gar', 'hul', 'mak']],
    unidades: { guerreiro: 'Bruto Mutante', lanceiro: 'Caçador Chifrudo', soldado: 'Guerreiro da Matilha', cavaleiro: 'Cavalgador de Feras', veterano: 'Alfa Mutante', legiao: 'Grande Matilha', colono: 'Clã Nômade', trabalhador: 'Coletores do Clã', agente: 'Rastreador' },
  },
  goblins: {
    nome: 'Goblins', povo: 'Bando',
    desc: 'Pequenos, numerosos e gananciosos. Exércitos baratos e fracos, mas sempre há mais de onde vieram.',
    traco: 'Crescimento +40% · ouro +20% · unidades 25% mais baratas e mais fracas',
    militar: 0.8, crescimento: 1.4, producao: 1.0, ouro: 1.2, educacao: 0.95, felicidade: 0, custoMilitar: 0.75,
    pele: '#6aa04a', titulo: 'Chefão',
    axesIniciais: { guerra: 4, comercio: 4, feral: 3 },
    afinidade: { comercio: 1.3, guerra: 1.2, ordem: 0.7 },
    tendencia: { comercio: 1.5, guerra: 1.2, razao: 0.8, feral: 0.7 },
    cidades: ['Zigzagópolis', 'Lixão Real', 'Grizzbag', 'Ferroveio', 'Trapaçal', 'Snikvila', 'Porca Torta', 'Buracão', 'Engrenópolis', 'Fumacinha', 'Ratazal', 'Morro Torto'],
    nomes: [['Sni', 'Gri', 'Zog', 'Nat', 'Bik', 'Skra', 'Wiz', 'Gob', 'Ruk', 'Fiz'], ['zit', 'bag', 'nob', 'gle', 'snik', 'wak', 'tik', 'gob']],
    unidades: { guerreiro: 'Goblin com Porrete', lanceiro: 'Goblin Lanceiro', soldado: 'Bando de Saque', cavaleiro: 'Montador de Lobo', veterano: 'Chefe Goblin', legiao: 'Turba Mecânica', colono: 'Caravana Goblin', trabalhador: 'Peões Goblins', agente: 'Ladrão Goblin' },
  },
};

// relação base entre raças (simétrica)
export const RACE_RELATIONS = {
  humanos: { humanos: 10, vampiros: -15, demonios: -30, bestiais: -10, goblins: -5 },
  vampiros: { vampiros: 5, demonios: -10, bestiais: -15, goblins: 0 },
  demonios: { demonios: 0, bestiais: -5, goblins: -10 },
  bestiais: { bestiais: 10, goblins: -10 },
  goblins: { goblins: 10 },
};
export function raceRelation(a, b) {
  return RACE_RELATIONS[a]?.[b] ?? RACE_RELATIONS[b]?.[a] ?? 0;
}

// ----------------------------------------------------------- UNIDADES
export const TIERS = ['guerreiro', 'lanceiro', 'soldado', 'veterano', 'legiao'];
// mat: materiais gastos quando a unidade fica pronta (além da produção)
export const UNITS = {
  guerreiro: { nome: 'Guerreiro', tipo: 'militar', str: 6, mov: 2, custo: 18, era: 0, mat: { madeira: 3 } },
  lanceiro: { nome: 'Lanceiro', tipo: 'militar', str: 10, mov: 2, custo: 28, era: 1, mat: { madeira: 6 } },
  soldado: { nome: 'Soldado', tipo: 'militar', str: 15, mov: 2, custo: 40, era: 2, mat: { ferro: 4, madeira: 2 } },
  cavaleiro: { nome: 'Cavaleiro', tipo: 'militar', str: 17, mov: 3, custo: 48, era: 2, recurso: 'cavalos', mat: { ferro: 3 } },
  veterano: { nome: 'Veterano', tipo: 'militar', str: 23, mov: 2, custo: 56, era: 3, mat: { ferro: 7 } },
  legiao: { nome: 'Legião', tipo: 'militar', str: 32, mov: 2, custo: 72, era: 4, mat: { ferro: 10, pedra: 4 } },
  elite: { nome: 'Elite', tipo: 'militar', str: 0, mov: 2, custo: 0, era: 1, mat: { ferro: 5 } }, // definida pela facção
  colono: { nome: 'Colonos', tipo: 'colono', str: 0, mov: 2, custo: 32, era: 0, pop: 1, mat: { madeira: 8 } },
  trabalhador: { nome: 'Trabalhadores', tipo: 'trabalhador', str: 0, mov: 2, custo: 20, era: 0 },
  agente: { nome: 'Agente', tipo: 'agente', str: 1, mov: 3, custo: 26, era: 1 },
};

// ----------------------------------------------------------- MATERIAIS
// Estoque do povo inteiro. Vêm dos tiles trabalhados pelas cidades — muito
// mais quando há uma melhoria (serraria, pedreira, mina...) feita por Trabalhadores.
// preco: ouro por unidade no mercado. raro: não se compra, só se extrai.
export const MATERIALS = {
  madeira: { nome: 'Madeira', cor: '#b07a3a', preco: 2, cap: 80 },
  pedra: { nome: 'Pedra', cor: '#b8b8b8', preco: 2, cap: 80 },
  ferro: { nome: 'Ferro', cor: '#8ea0c0', preco: 5, cap: 40 },
  cristal: { nome: 'Cristal Arcano', cor: '#7fe0ff', preco: 14, cap: 20, raro: true },
  obsidiana: { nome: 'Obsidiana', cor: '#8a60b0', preco: 14, cap: 20, raro: true },
  essencia: { nome: 'Essência do Véu', cor: '#e050ff', preco: 16, cap: 20, raro: true },
};

// ----------------------------------------------------------- MELHORIAS DE TERRENO
// Construídas por Trabalhadores no território do povo. ok(tile) diz onde cabem.
export const IMPROVEMENTS = {
  fazenda: {
    nome: 'Fazenda', turnos: 3, desc: '+1 comida (+2 no trigo)',
    ok: t => (t.t === 'planicie' || t.t === 'deserto') && (!t.res || t.res === 'trigo'),
    y: t => ({ f: t.res === 'trigo' ? 2 : 1 }),
  },
  serraria: {
    nome: 'Serraria', turnos: 3, desc: '+2 madeira (+3 na madeira nobre)',
    ok: t => t.t === 'floresta' && (!t.res || t.res === 'madeira'),
    y: t => ({ mat: { madeira: t.res === 'madeira' ? 3 : 2 } }),
  },
  pedreira: {
    nome: 'Pedreira', turnos: 4, desc: '+2 pedra, +1 produção (+3 pedra na jazida)',
    ok: t => (t.t === 'colina' && !t.res) || t.res === 'pedra',
    y: t => ({ p: 1, mat: { pedra: t.res === 'pedra' ? 3 : 2 } }),
  },
  mina: {
    nome: 'Mina', turnos: 5, desc: 'Extrai ferro, ouro, cristal ou obsidiana',
    ok: t => ['ferro', 'ouro', 'cristal', 'obsidiana'].includes(t.res),
    y: t => t.res === 'ferro' ? { p: 1, mat: { ferro: 2 } }
      : t.res === 'ouro' ? { p: 1, g: 2 }
        : t.res === 'cristal' ? { mat: { cristal: 1 } }
          : { p: 1, mat: { obsidiana: 1 } },
  },
  pasto: {
    nome: 'Pasto', turnos: 3, desc: '+1 comida, +1 produção · cavalos liberam cavalaria',
    ok: t => t.res === 'cavalos' || t.res === 'caca',
    y: () => ({ f: 1, p: 1 }),
  },
  fenda: {
    nome: 'Altar da Fenda', turnos: 5, desc: 'Colhe Essência do Véu · puxa para o Caos',
    ok: t => t.res === 'veu',
    y: () => ({ mat: { essencia: 1 } }),
  },
};
// recursos estratégicos só valem (bônus, unidades) se tiverem a melhoria certa
export const NEEDS_IMPROVEMENT = { ferro: 'mina', cavalos: 'pasto', cristal: 'mina', obsidiana: 'mina', ouro: 'mina', veu: 'fenda' };

// ----------------------------------------------------------- CONSTRUÇÕES
// axes: quanto a construção "puxa" a sociedade por turno em cada eixo.
export const BUILDINGS = {
  celeiro: { nome: 'Celeiro', custo: 24, era: 0, food: 2, mat: { madeira: 8 }, desc: '+2 comida' },
  oficina: { nome: 'Oficina', custo: 30, era: 0, prod: 2, mat: { madeira: 12 }, desc: '+2 produção' },
  armazem: { nome: 'Armazém', custo: 26, era: 0, armazem: true, mat: { madeira: 15 }, desc: '+40 de capacidade em cada material' },
  templo: { nome: 'Templo', custo: 34, era: 0, happy: 5, axes: { fe: 0.35 }, mat: { pedra: 12 }, desc: '+5 felicidade · puxa para a Fé' },
  fogueira: { nome: 'Fogueira Ancestral', custo: 20, era: 0, happy: 3, axes: { feral: 0.25 }, mat: { madeira: 5 }, desc: '+3 felicidade · puxa para a Selvageria' },
  mercado: { nome: 'Mercado', custo: 44, era: 1, gold: 3, axes: { comercio: 0.35 }, mercado: true, mat: { madeira: 12, pedra: 8 }, desc: '+3 ouro · preços melhores no comércio de materiais' },
  biblioteca: { nome: 'Biblioteca', custo: 44, era: 1, edu: 10, axes: { razao: 0.35 }, mat: { madeira: 10, pedra: 12 }, desc: '+10 educação · puxa para a Razão' },
  quartel: { nome: 'Quartel', custo: 38, era: 1, axes: { guerra: 0.3 }, veteranos: true, mat: { madeira: 18 }, desc: 'Unidades nascem veteranas (+10%) · puxa para o Belicismo' },
  muralha: { nome: 'Muralha', custo: 48, era: 1, security: 8, axes: { ordem: 0.15 }, mat: { pedra: 35 }, desc: 'Defesa da cidade +60% · +8 segurança' },
  tribunal: { nome: 'Tribunal', custo: 40, era: 1, security: 6, axes: { ordem: 0.35 }, mat: { pedra: 18 }, desc: '+6 segurança · puxa para a Ordem' },
  praca: { nome: 'Praça dos Povos', custo: 40, era: 1, happy: 3, axes: { integracao: 0.3, liberdade: 0.15 }, mat: { pedra: 14 }, desc: '+3 felicidade · puxa para Integração e Liberdade' },
  altar: { nome: 'Altar Profano', custo: 38, era: 1, happy: 3, axes: { decadencia: 0.15, carnificina: 0.15, sussurros: 0.15, desejo: 0.15 }, mat: { pedra: 10 }, desc: '+3 felicidade · abre as portas aos Quatro Maiores', cond: civ => civ.race === 'demonios' || chaosTotal(civ.axes) >= 10 },
  camara: { nome: 'Câmara de Sangue', custo: 40, era: 1, happy: 5, axes: { sangue: 0.4 }, raca: 'vampiros', mat: { pedra: 14 }, desc: '+5 felicidade · sacia a Fome · puxa para o Sangue' },
  arena: { nome: 'Arena', custo: 50, era: 2, happy: 4, axes: { guerra: 0.25, carnificina: 0.15 }, mat: { pedra: 30 }, desc: '+4 felicidade · puxa para o Belicismo (e Vastrak)' },
  forja: { nome: 'Forja', custo: 56, era: 2, prod: 4, mat: { pedra: 20, ferro: 8 }, desc: '+4 produção' },
  portal: { nome: 'Portal do Véu', custo: 60, era: 2, happy: 6, axes: { decadencia: 0.3, carnificina: 0.3, sussurros: 0.3, desejo: 0.3 }, mat: { pedra: 20, essencia: 3 }, desc: '+6 felicidade · o Caos jorra para dentro do povo', cond: civ => civ.race === 'demonios' || chaosTotal(civ.axes) >= 15 },
  universidade: { nome: 'Universidade', custo: 70, era: 3, edu: 18, axes: { razao: 0.5 }, mat: { pedra: 35, madeira: 20 }, desc: '+18 educação · puxa forte para a Razão' },
  catedral: { nome: 'Catedral', custo: 70, era: 3, happy: 9, axes: { fe: 0.5, ordem: 0.2 }, mat: { pedra: 55 }, desc: '+9 felicidade · puxa forte para a Fé' },
  cambio: { nome: 'Casa de Câmbio', custo: 70, era: 3, gold: 6, axes: { comercio: 0.5 }, mat: { pedra: 25, madeira: 20 }, desc: '+6 ouro · puxa forte para o Comércio' },
  torre: { nome: 'Torre Arcana', custo: 80, era: 3, edu: 25, axes: { razao: 0.3, sussurros: 0.2 }, mat: { pedra: 30, cristal: 4 }, desc: '+25 educação · exige Cristal Arcano' },
  forja_sombria: { nome: 'Forja Sombria', custo: 80, era: 3, prod: 3, sombria: true, mat: { pedra: 25, obsidiana: 4 }, desc: '+3 produção · unidades daqui nascem +25% mais fortes · exige Obsidiana' },
};

// ----------------------------------------------------------- FACÇÕES
// Cada facção tem uma função de afinidade (score) sobre os eixos. Quando a
// sociedade passa do limiar (e está na era mínima), ela "vira" essa facção.
// placeholder:true = ainda não descrita no documento de design.
export const FACTIONS = {
  reino: {
    nome: 'Reino dos Homens', racas: ['humanos'], minEra: 1, limiar: 14,
    score: a => a.ordem * 0.7 + a.guerra * 0.6 + a.fe * 0.3 - chaosTotal(a),
    lider: 'Rei', elite: { nome: 'Cavaleiros do Reino', mult: 1.35 },
    bonus: { security: 5, military: 1.05 }, reforco: { ordem: 0.1 },
    tags: ['ordem'], odeia: ['caos'],
    lema: 'A coroa protege, a espada sustenta.',
    desc: 'Um reino feudal clássico. Estável, sem grandes extremos — um ponto de partida para algo maior.',
    visao: { conquista: 'Bandeiras reais tremulam sobre todas as terras. Um só trono, uma só lei.', paz: 'O Reino firmou tratados e fronteiras. Uma era de cavaleiros e colheitas fartas.' },
  },
  imperium: {
    nome: 'Imperium', racas: ['humanos'], minEra: 2, limiar: 22,
    score: a => a.fe + a.ordem * 0.8 + a.xenofobia * 0.3 - a.razao * 0.3 - a.liberdade * 0.5 - chaosTotal(a),
    lider: 'Archonte Sacri', elite: { nome: 'Custodes Sancti', mult: 1.5 },
    bonus: { happy: 8, security: 10, edu: 0.85, military: 1.1 }, reforco: { fe: 0.2, ordem: 0.1 },
    tags: ['ordem', 'fe'], odeia: ['caos', 'tecnocracia'],
    lema: 'A fé é a maior virtude; a dúvida, o primeiro passo para a heresia.',
    desc: 'Teocracia fanática governada por sete Archontes Sacri e pelo Papa. Templos são tribunais, o Dízimo Imperial é sagrado e a Inquisição vigia tudo.',
    visao: { conquista: 'O mundo inteiro curvou-se diante da Igreja. Catedrais ergueram-se sobre as ruínas dos hereges, e cada sino passou a anunciar a mesma oração.', paz: 'Os outros povos foram tolerados — por ora. O Imperium vigia suas fronteiras, certo de que a conversão é apenas questão de tempo.' },
  },
  tecnocracia: {
    nome: 'Tecnocracia', racas: ['humanos'], minEra: 3, limiar: 22,
    score: a => a.razao + a.ordem * 0.6 + a.xenofobia * 0.5 - a.fe * 0.3 - chaosTotal(a) * 1.2,
    lider: 'Collegium Fabrorum', elite: { nome: 'Legio Rationalis', mult: 1.6 },
    bonus: { prod: 1.2, edu: 1.3, happy: -5 }, reforco: { razao: 0.2, xenofobia: 0.05 },
    tags: ['ordem', 'razao'], odeia: ['caos', 'imperium'],
    lema: 'Se o universo tem regras, elas podem ser compreendidas — e dominadas.',
    desc: 'Os Vox Silicii são venerados como deuses do Plano Material. Fabri Minores trabalham, Instrumenta Vocalia obedecem, a Legio Rationalis marcha sem hesitar.',
    visao: { conquista: 'A carne foi vencida pela máquina. Os Vox Silicii calculam o destino de cada ser vivo que restou.', paz: 'A Tecnocracia isolou-se atrás de seus muros de aço, desprezando povos "irracionais" enquanto aperfeiçoa a humanidade.' },
  },
  republica: {
    nome: 'República Mercantil', racas: ['humanos'], minEra: 2, limiar: 20,
    score: a => a.comercio + a.liberdade * 0.8 + a.integracao * 0.5 - a.ordem * 0.3 - chaosTotal(a),
    lider: 'Doge', elite: { nome: 'Guarda Mercenária', mult: 1.35 },
    bonus: { gold: 1.3, happy: 4 }, reforco: { comercio: 0.15, liberdade: 0.05 },
    tags: ['liberdade'], odeia: ['caos'], placeholder: true,
    lema: 'Tudo tem um preço — inclusive a paz.',
    desc: 'Conselhos de mercadores, rotas comerciais e exércitos pagos. (Facção provisória — ainda não está no documento.)',
    visao: { conquista: 'Cada cidade do mundo passou a pagar impostos à República. A guerra foi só mais um investimento.', paz: 'Rotas comerciais ligam todos os povos. Enquanto o ouro circular, ninguém ousa quebrar a paz.' },
  },
  corte_visconde: {
    nome: 'Corte do Visconde', racas: ['vampiros'], minEra: 2, limiar: 20,
    score: a => a.sangue + a.ordem * 0.8 - a.feral * 0.6 - a.fe * 0.5,
    lider: 'Visconde', elite: { nome: 'Cavaleiro da Corte', mult: 1.55 },
    bonus: { military: 1.1, spy: 0.15, gold: 1.15 }, reforco: { sangue: 0.15, ordem: 0.1 }, visconde: true,
    tags: ['ordem', 'sangue'], odeia: ['fe'],
    lema: 'Os homens são gado. A Corte decide quem bebe primeiro.',
    desc: 'Castas aristocráticas e neofeudais centralizadas no VISCONDE. Se ele morrer, a Corte se fragmenta em disputas e traições.',
    visao: { conquista: 'A noite tornou-se eterna. Os povos vivos tornaram-se rebanhos, servindo a uma hierarquia de sangue que jamais morre.', paz: 'A Corte negocia, manipula e espera. Imortais têm tempo — os tratados de hoje são apenas o jantar de amanhã.' },
  },
  ninhada: {
    nome: 'Ninhada Feral', racas: ['vampiros'], minEra: 1, limiar: 14,
    score: a => a.feral + a.sangue * 0.5 + a.guerra * 0.4 - a.ordem * 0.6,
    lider: 'Primogênito', elite: { nome: 'Abominação Sanguinária', mult: 1.4 },
    bonus: { military: 1.15, edu: 0.7, happy: -3 }, reforco: { feral: 0.1 },
    tags: ['feral', 'sangue'], odeia: ['fe'],
    lema: 'Fome. Só fome.',
    desc: 'Vampiros em estado feral: bestas insaciáveis guiadas pela fome e pela violência, incapazes de grandes planos.',
    visao: { conquista: 'Não restou ninguém para alimentar a fome. A Ninhada, enfim, começou a devorar a si mesma.', paz: 'Os outros povos aprenderam a trancar as portas ao anoitecer. A Ninhada ronda as fronteiras, faminta.' },
  },
  matilha: {
    nome: 'Grande Matilha', racas: ['bestiais'], minEra: 1, limiar: 14,
    score: a => a.feral + a.guerra * 0.8 - a.ordem * 0.3,
    lider: 'Grande Alfa', elite: { nome: 'Alfa Colossal', mult: 1.5 },
    bonus: { military: 1.2, edu: 0.7 }, reforco: { feral: 0.1 },
    tags: ['feral'], odeia: [], placeholder: true,
    lema: 'O forte caça. O fraco é caçado.',
    desc: 'Clãs unidos pelo uivo do mais forte. (Facção provisória — bestiais ainda não estão descritos no documento.)',
    visao: { conquista: 'As cidades viraram ruínas cobertas de mato, e a Matilha uiva sobre elas.', paz: 'A Matilha marcou seu território com sangue. Quem respeita as marcas, vive.' },
  },
  totem: {
    nome: 'Tribos Totêmicas', racas: ['bestiais'], minEra: 1, limiar: 16,
    score: a => a.fe + a.integracao * 0.7 + a.feral * 0.3 - a.guerra * 0.3,
    lider: 'Xamã Ancião', elite: { nome: 'Xamã-Fera', mult: 1.35 },
    bonus: { happy: 6, growth: 1.15 }, reforco: { fe: 0.1 },
    tags: ['fe'], odeia: ['caos'], placeholder: true,
    lema: 'Os espíritos da floresta falam a quem escuta.',
    desc: 'Bestiais que veneram espíritos ancestrais. (Facção provisória.)',
    visao: { conquista: 'Os totens foram erguidos em cada colina. Os espíritos reclamaram o mundo.', paz: 'As tribos vivem em comunhão com a floresta e com os vizinhos que a respeitam.' },
  },
  saqueadores: {
    nome: 'Bando Saqueador', racas: ['goblins'], minEra: 1, limiar: 14,
    score: a => a.guerra + a.comercio * 0.5 + a.feral * 0.4,
    lider: 'Chefão Supremo', elite: { nome: 'Chefão de Guerra', mult: 1.4 },
    bonus: { gold: 1.15, military: 1.1 }, reforco: { guerra: 0.05, comercio: 0.05 },
    tags: ['feral'], odeia: [], placeholder: true,
    lema: 'Se tá brilhando, é nosso.',
    desc: 'Goblins que vivem de pilhagem. (Facção provisória.)',
    visao: { conquista: 'Tudo foi saqueado. Literalmente tudo. Até as portas.', paz: 'Os goblins "comercializam" com os vizinhos. Ninguém sabe ao certo o que isso significa.' },
  },
  engenhocracia: {
    nome: 'Engenhocracia Goblin', racas: ['goblins'], minEra: 2, limiar: 18,
    score: a => a.razao + a.comercio * 0.8 - a.fe * 0.3,
    lider: 'Grão-Engenhoqueiro', elite: { nome: 'Tanque a Vapor', mult: 1.6 },
    bonus: { prod: 1.2, edu: 1.15 }, reforco: { razao: 0.1 },
    tags: ['razao'], odeia: [], placeholder: true,
    lema: 'Se explodir, foi um sucesso parcial.',
    desc: 'Goblins obcecados por engenhocas e vapor. (Facção provisória.)',
    visao: { conquista: 'Chaminés goblins cobrem o céu. O mundo virou uma grande oficina barulhenta.', paz: 'Os goblins vendem engenhocas para todos — e algumas até funcionam.' },
  },
  // ------------------------ O CAOS (qualquer raça pode ser corrompida)
  arnylke: {
    nome: 'Culto de Arnylke', racas: '*', minEra: 1, limiar: 18, racaBonus: { demonios: 1.25 },
    score: a => a.decadencia * 1.6 - a.sussurros * 0.6 - (a.carnificina + a.desejo) * 0.3 - a.fe * 0.4 - a.razao * 0.3,
    lider: 'Campeão de Arnylke', elite: { nome: 'Grande Praga', mult: 1.6 },
    bonus: { growth: 0.8, security: 5, praga: true }, reforco: { decadencia: 0.2 },
    tags: ['caos'], odeia: ['azkhem', 'ordem'],
    lema: 'Tudo apodrece. Nada termina.',
    desc: 'Senhor das pragas e da estagnação. Cidades tomadas por fungos; cultistas espalham doenças como devoção. Inimigos vizinhos adoecem.',
    visao: { conquista: 'O mundo inteiro adoeceu e jamais morreu. Nada prospera, nada termina: tudo apodrece em nome de Arnylke.', paz: 'A praga espera do outro lado da fronteira, paciente como só a podridão sabe ser.' },
  },
  vastrak: {
    nome: 'Hostes de Vastrak', racas: '*', minEra: 1, limiar: 18, racaBonus: { demonios: 1.25, bestiais: 1.1 },
    score: a => a.carnificina * 1.6 - a.sussurros * 0.6 - (a.decadencia + a.desejo) * 0.3 - a.fe * 0.3,
    lider: 'Campeão de Sangue', elite: { nome: 'Derramador de Sangue', mult: 1.8 },
    bonus: { military: 1.3, edu: 0.6, infighting: true }, reforco: { carnificina: 0.2, guerra: 0.1 },
    tags: ['caos'], odeia: ['azkhem', 'magia'],
    lema: 'Sangue para o Trono de Crânios!',
    desc: 'Senhor da guerra e da carnificina. Unidades brutais, desprezo pela magia, e lutas internas constantes: o líder é sempre o mais forte.',
    visao: { conquista: 'O Trono de Crânios foi alimentado com os crânios de todos os povos. Restou apenas a guerra — e nem ela tem mais inimigos.', paz: 'Uma paz que ninguém acredita. As Hostes de Vastrak afiam as armas e lutam entre si à espera da próxima guerra.' },
  },
  azkhem: {
    nome: 'Conclave de Azkhem', racas: '*', minEra: 1, limiar: 18, racaBonus: { demonios: 1.25, vampiros: 1.1 },
    score: a => a.sussurros * 1.6 - a.decadencia * 0.6 - (a.carnificina + a.desejo) * 0.3 - a.fe * 0.3,
    lider: 'Mestre dos Sussurros', elite: { nome: 'Ave do Destino', mult: 1.6 },
    bonus: { edu: 1.4, gold: 1.2, spy: 0.25 }, reforco: { sussurros: 0.2, razao: 0.05 },
    tags: ['caos', 'magia'], odeia: ['arnylke', 'vastrak'],
    lema: 'A verdade é só mais uma ferramenta nas mãos de quem conhece todas as mentiras.',
    desc: 'Senhor do conhecimento e da manipulação. Sociedades ricas e avançadas, cheias de conspirações. Mestres da guerra fria e da espionagem.',
    visao: { conquista: 'Todos os povos dançam ao som de fios invisíveis. Nada é o que parece, e cada verdade foi escrita por Azkhem.', paz: 'Os tratados foram assinados — e cada um deles esconde uma armadilha que só o Conclave conhece.' },
  },
  ashaeloth: {
    nome: 'Corte de Ashaeloth', racas: '*', minEra: 1, limiar: 18, racaBonus: { demonios: 1.25, vampiros: 1.1 },
    score: a => a.desejo * 1.6 - (a.decadencia + a.carnificina + a.sussurros) * 0.3 - a.fe * 0.3 - a.ordem * 0.2,
    lider: 'Mestre das Sensações', elite: { nome: 'Soberano dos Prazeres', mult: 1.65 },
    bonus: { happy: 15, gold: 0.85, prod: 0.9 }, reforco: { desejo: 0.2 },
    tags: ['caos'], odeia: ['ordem'],
    lema: 'Nada é suficiente. Nunca.',
    desc: 'Senhor dos desejos e do excesso. Felicidade altíssima, economia decadente que consome a si mesma.',
    visao: { conquista: 'O mundo virou um palco de excessos sobre as ruínas de civilizações melhores. E ainda assim, não basta.', paz: 'Os vizinhos foram seduzidos, não conquistados. Aos poucos, também eles começam a desejar mais.' },
  },
  indivisivel: {
    nome: 'Caos Indivisível', racas: '*', minEra: 1, limiar: 26, racaBonus: { demonios: 1.3 },
    score: a => { const v = [a.decadencia, a.carnificina, a.sussurros, a.desejo]; return chaosTotal(a) * 0.9 - (Math.max(...v) - Math.min(...v)) * 1.0 - a.fe * 0.3; },
    lider: 'Arauto do Caos', elite: { nome: 'Máquina Infernal', mult: 1.7 },
    bonus: { military: 1.2, happy: -5, edu: 0.9 }, reforco: { decadencia: 0.05, carnificina: 0.05, sussurros: 0.05, desejo: 0.05 },
    tags: ['caos'], odeia: ['ordem', 'fe'],
    lema: 'Dominar o mundo — ou apagá-lo.',
    desc: 'O Caos em sua forma mais pura, usando o poder dos Quatro sem servir a nenhum. Guerras diretas, brutais e incessantes.',
    visao: { conquista: 'O véu se rasgou por completo. O mundo material deixou de existir como era — agora é apenas mais uma província do Caos.', paz: 'Uma trégua com o Caos é apenas uma pausa entre gritos.' },
  },
};

// ----------------------------------------------------------- EVENTOS
// Pequenas escolhas que, somadas, decidem que sociedade você se torna.
// Efeitos: axes, gold, happy:[valor,turnos], security:[v,t], pop, unit,
// progresso, relacoes (todos), relacaoAlvo (inimigo do contexto), captura.
// cond(civ, ctx) ctx = { res:Set, atWar, cities }
export const EVENTS = [
  {
    id: 'estrangeiros', titulo: 'Estrangeiros na Fronteira', peso: 3,
    texto: 'Um grupo de refugiados de outra raça chega a {capital}, famintos e assustados, pedindo abrigo.',
    opcoes: [
      { texto: 'Acolhê-los e integrá-los ao povo', ef: { axes: { integracao: 6, liberdade: 2 }, pop: 1, happy: [-3, 5] } },
      { texto: 'Expulsá-los de nossas terras', ef: { axes: { xenofobia: 6, ordem: 2 } } },
      { texto: 'Escravizá-los como servos', ef: { axes: { ordem: 4, xenofobia: 3, sangue: 2 }, gold: 15 } },
      { texto: 'Torná-los rebanho de sangue', cond: c => c.race === 'vampiros', ef: { axes: { sangue: 7 }, happy: [6, 8] } },
      { texto: 'Massacrá-los em oferenda', ef: { axes: { carnificina: 5, guerra: 3 } } },
    ],
  },
  {
    id: 'profeta', titulo: 'O Profeta', peso: 3,
    texto: 'Um andarilho prega nas praças de {capital} sobre um deus único e verdadeiro, exigindo devoção absoluta e o fim das "crenças falsas".',
    opcoes: [
      { texto: 'Abraçar a pregação: nossa fé será uma só', ef: { axes: { fe: 8, ordem: 3, xenofobia: 1 } } },
      { texto: 'Permitir que pregue, sem apoiar', ef: { axes: { liberdade: 4, fe: 2 } } },
      { texto: 'Expulsá-lo e ridicularizar suas ideias', ef: { axes: { razao: 5, liberdade: 1 } } },
    ],
  },
  {
    id: 'mecanismo', titulo: 'O Mecanismo Antigo', peso: 2, cond: c => c.era >= 1,
    texto: 'Escavadores encontram uma engrenagem de metal desconhecido que ainda pulsa, como se pensasse.',
    opcoes: [
      { texto: 'Estudá-la a fundo', ef: { axes: { razao: 8 }, progresso: 20 } },
      { texto: 'Destruí-la como heresia', ef: { axes: { fe: 5, ordem: 2 } } },
      { texto: 'Derreter o metal', ef: { axes: { comercio: 3, guerra: 2 }, mat: { ferro: 10 } } },
      { texto: 'Vendê-la a mercadores', ef: { axes: { comercio: 6 }, gold: 40 } },
    ],
  },
  {
    id: 'sussurros', titulo: 'Sussurros na Escuridão', peso: 2,
    texto: 'Sacerdotes relatam vozes nos sonhos, oferecendo conhecimento proibido em troca de "pequenos favores".',
    opcoes: [
      { texto: 'Ouvir as vozes', ef: { axes: { sussurros: 7, razao: 2 }, progresso: 25 } },
      { texto: 'Banir os sonhadores', ef: { axes: { fe: 4, ordem: 3 } } },
      { texto: 'Selar um pacto completo com o que fala', ef: { axes: { sussurros: 5, decadencia: 2, carnificina: 2, desejo: 2 }, gold: 30 } },
    ],
  },
  {
    id: 'praga', titulo: 'Febre Apodrecida', peso: 2, cond: c => c.era >= 1,
    texto: 'Uma doença de feridas abertas se espalha por {capital}. Os curandeiros não sabem o que fazer.',
    opcoes: [
      { texto: 'Quarentena rigorosa', ef: { axes: { ordem: 4, razao: 4 }, happy: [-5, 5] } },
      { texto: 'Rezar por cura', ef: { axes: { fe: 6 }, pop: -1 } },
      { texto: 'Entregar os doentes a quem os deseja...', ef: { axes: { decadencia: 8 }, happy: [-2, 4] } },
    ],
  },
  {
    id: 'desafio', titulo: 'O Desafio do Campeão', peso: 2,
    texto: 'Um guerreiro brutal desafia {lider} pelo direito de governar, diante de todo o povo.',
    opcoes: [
      { texto: 'Aceitar o duelo até a morte', duelo: true, ef: { duelo: true, axes: { guerra: 5, carnificina: 3, feral: 2 } } },
      { texto: 'Exilar o desafiante', ef: { axes: { ordem: 5 } } },
      { texto: 'Convocar um conselho para decidir', ef: { axes: { liberdade: 5, ordem: 1 } } },
    ],
  },
  {
    id: 'duelo_campeoes', titulo: 'Duelo de Campeões', peso: 4, precisaInimigo: true, cond: (c, ctx) => ctx.atWar,
    texto: 'Diante dos dois exércitos, o campeão de {inimigo} avança sozinho e grita um desafio. Seus soldados olham para você.',
    opcoes: [
      { texto: 'Mandar nosso campeão lutar', duelo: true, ef: { duelo: true, axes: { guerra: 3, carnificina: 2 } } },
      { texto: 'Recusar e mandar os arqueiros', ef: { axes: { razao: 2, ordem: 2 }, happy: [-3, 4] } },
      { texto: 'Fingir aceitar e emboscá-lo', ef: { axes: { sussurros: 4, guerra: 1 }, relacaoAlvo: -10 } },
    ],
  },
  {
    id: 'floresta', titulo: 'A Floresta Antiga', peso: 2,
    texto: 'Lenhadores de {capital} chegam a um bosque de árvores milenares. Os mais velhos dizem que ali moram espíritos.',
    opcoes: [
      { texto: 'Derrubar tudo', ef: { mat: { madeira: 45 }, axes: { razao: 2, comercio: 2 } } },
      { texto: 'Cortar só o necessário', ef: { mat: { madeira: 15 }, axes: { ordem: 2 } } },
      { texto: 'Declarar o bosque sagrado', ef: { axes: { fe: 4, feral: 3 }, happy: [4, 5] } },
    ],
  },
  {
    id: 'veio', titulo: 'Veio Exposto', peso: 2, cond: c => c.era >= 1,
    texto: 'Um desmoronamento revela um veio de metal perto de {capital}. Vai acabar logo, mas é rico.',
    opcoes: [
      { texto: 'Arrancar tudo com trabalho forçado', ef: { mat: { ferro: 18, pedra: 15 }, axes: { ordem: 3, sangue: 2 }, happy: [-4, 5] } },
      { texto: 'Pagar mineiros', ef: { mat: { ferro: 12, pedra: 10 }, gold: -20, axes: { comercio: 3 } } },
      { texto: 'Oferecer o metal aos deuses', ef: { axes: { fe: 5 }, happy: [3, 4] } },
    ],
  },
  {
    id: 'festival', titulo: 'Festival de Excessos', peso: 2,
    texto: 'Uma colheita farta e o povo quer celebrar — dias e noites sem limites.',
    opcoes: [
      { texto: 'Celebrar sem limites', ef: { axes: { desejo: 7 }, happy: [12, 6] } },
      { texto: 'Celebrar com moderação', ef: { axes: { ordem: 3 }, happy: [4, 4] } },
      { texto: 'Transformar em culto religioso', ef: { axes: { fe: 4, ordem: 2 }, happy: [2, 4] } },
    ],
  },
  {
    id: 'mercadores', titulo: 'Caravana Estrangeira', peso: 3,
    texto: 'Mercadores de terras distantes chegam com especiarias, metais e ideias estranhas.',
    opcoes: [
      { texto: 'Abrir rotas comerciais', ef: { axes: { comercio: 7, integracao: 3 }, gold: 25 } },
      { texto: 'Taxar pesadamente', ef: { axes: { ordem: 3 }, gold: 45, relacoes: -4 } },
      { texto: 'Saquear a caravana', ef: { axes: { guerra: 5, feral: 2 }, gold: 70, relacoes: -12 } },
    ],
  },
  {
    id: 'sucessao', titulo: 'Sucessão', peso: 2, cond: c => c.era >= 1,
    texto: '{lider} envelhece. O povo quer saber: quem governará depois?',
    opcoes: [
      { texto: 'O herdeiro de sangue', ef: { axes: { ordem: 4, sangue: 4 } } },
      { texto: 'Eleição entre os anciãos', ef: { axes: { liberdade: 6, razao: 1 } } },
      { texto: 'Quem for mais forte', ef: { axes: { guerra: 4, feral: 3, carnificina: 2 } } },
      { texto: 'O mais devoto', ef: { axes: { fe: 6 } } },
    ],
  },
  {
    id: 'escolas', titulo: 'Os Jovens', peso: 2, cond: c => c.era >= 1,
    texto: 'Os anciãos discutem como os jovens devem ser educados.',
    opcoes: [
      { texto: 'Ensino religioso', ef: { axes: { fe: 6, ordem: 2 } } },
      { texto: 'Ensino técnico', ef: { axes: { razao: 7 }, progresso: 10 } },
      { texto: 'Treinamento militar', ef: { axes: { guerra: 6, ordem: 1 }, unit: 'guerreiro' } },
      { texto: 'Ensino livre', ef: { axes: { liberdade: 6, razao: 2 } } },
    ],
  },
  {
    id: 'linhagem', titulo: 'A Primeira Linhagem', peso: 4, cond: c => c.race === 'vampiros' && c.era >= 1,
    texto: 'Os mais antigos entre os seus começam a exigir títulos, terras e servos. A ninhada observa.',
    opcoes: [
      { texto: 'Estabelecer castas e títulos', ef: { axes: { sangue: 6, ordem: 6, feral: -5 } } },
      { texto: 'Deixar a fome guiar', ef: { axes: { feral: 8, guerra: 3 } } },
      { texto: 'Matar os ambiciosos', ef: { axes: { feral: 4, carnificina: 3 } } },
    ],
  },
  {
    id: 'fome', titulo: 'A Fome', peso: 3, cond: c => c.race === 'vampiros',
    texto: 'A sede de sangue cresce entre os seus. Logo será impossível controlá-los.',
    opcoes: [
      { texto: 'Caçar nas terras vizinhas', ef: { axes: { feral: 4, guerra: 3 }, relacoes: -10, happy: [8, 6] } },
      { texto: 'Criar rebanhos de mortais', ef: { axes: { sangue: 6, ordem: 3 }, happy: [4, 6] } },
      { texto: 'Resistir à fome', ef: { axes: { ordem: 4 }, happy: [-8, 6] } },
    ],
  },
  {
    id: 'veu', titulo: 'Fenda no Véu', peso: 3, cond: (c, ctx) => ctx.res.has('veu') || c.race === 'demonios' || chaosTotal(c.axes) >= 15,
    texto: 'A realidade se rasga perto de suas terras. Algo do outro lado observa... e oferece.',
    opcoes: [
      { texto: 'Abraçar o Caos Indivisível', ef: { axes: { decadencia: 4, carnificina: 4, sussurros: 4, desejo: 4 } } },
      { texto: 'Oferecer-se a Arnylke, o Pai da Praga', ef: { axes: { decadencia: 9 } } },
      { texto: 'Oferecer-se a Vastrak, o Rei dos Crânios', ef: { axes: { carnificina: 9 }, unit: 'guerreiro' } },
      { texto: 'Oferecer-se a Azkhem, o Tecelão de Ilusões', ef: { axes: { sussurros: 9 }, progresso: 15 } },
      { texto: 'Oferecer-se a Ashaeloth, o Senhor das Mil Faces', ef: { axes: { desejo: 9 }, happy: [8, 5] } },
      { texto: 'Selar a fenda a qualquer custo', ef: { axes: { fe: 4, razao: 3, ordem: 2 }, gold: -30 } },
    ],
  },
  {
    id: 'mutacao', titulo: 'Crias Mutantes', peso: 3, cond: c => c.race === 'bestiais' || c.race === 'demonios',
    texto: 'Nascem crias com mutações estranhas: chifres demais, olhos demais, fome demais.',
    opcoes: [
      { texto: 'Celebrar como dádiva', ef: { axes: { feral: 5, desejo: 2 }, pop: 1 } },
      { texto: 'Sacrificá-las aos espíritos', ef: { axes: { fe: 3, carnificina: 3 } } },
      { texto: 'Estudá-las', ef: { axes: { razao: 5 }, progresso: 10 } },
    ],
  },
  {
    id: 'tesouro', titulo: 'O Grande Saque', peso: 3, cond: c => c.race === 'goblins',
    texto: 'Os batedores voltaram com uma montanha de tralhas brilhantes. O bando inteiro está de olho.',
    opcoes: [
      { texto: 'Repartir com todos', ef: { axes: { liberdade: 4, comercio: 3 }, happy: [8, 5] } },
      { texto: 'Cofre do Chefão', ef: { axes: { ordem: 4, comercio: 4 }, gold: 60 } },
      { texto: 'Comprar armas e mais armas', ef: { axes: { guerra: 5 }, unit: 'guerreiro' } },
      { texto: 'Desmontar e construir engenhocas', ef: { axes: { razao: 5 }, progresso: 15 } },
    ],
  },
  {
    id: 'silicio', titulo: 'Mentes de Silício', peso: 3, cond: c => c.era >= 3 && c.axes.razao >= 18,
    texto: 'Engenheiros propõem conectar uma mente-máquina ao governo. Dizem que ela "não erra".',
    opcoes: [
      { texto: 'Venerar a máquina como divindade', ef: { axes: { razao: 8, fe: 3, ordem: 4, xenofobia: 2 } } },
      { texto: 'Usá-la apenas como ferramenta', ef: { axes: { razao: 5, comercio: 2 }, progresso: 20 } },
      { texto: 'Destruí-la', ef: { axes: { fe: 6, liberdade: 2 } } },
    ],
  },
  {
    id: 'hereges', titulo: 'Hereges Entre Nós', peso: 3, cond: c => c.era >= 2 && c.axes.fe >= 15,
    texto: 'Um grupo questiona os dogmas abertamente nas ruas de {capital}.',
    opcoes: [
      { texto: 'Criar uma inquisição', ef: { axes: { fe: 6, ordem: 5, xenofobia: 3 }, security: [10, 8] } },
      { texto: 'Tolerar a divergência', ef: { axes: { liberdade: 5, integracao: 3 } } },
      { texto: 'Condená-los ao trabalho forçado', ef: { axes: { ordem: 4, sangue: 2 }, gold: 20 } },
    ],
  },
  {
    id: 'obsessao', titulo: 'A Obra Perfeita', peso: 2, cond: c => c.era >= 2,
    texto: 'Um artista de {capital} jura que comporá a melodia perfeita — se lhe derem tudo o que pedir.',
    opcoes: [
      { texto: 'Dar-lhe tudo', ef: { axes: { desejo: 6 }, gold: -20, happy: [10, 5] } },
      { texto: 'Patrocinar com moderação', ef: { axes: { comercio: 2, liberdade: 3 }, gold: -10, happy: [4, 5] } },
      { texto: 'Proibir a vaidade', ef: { axes: { ordem: 3, fe: 3 } } },
    ],
  },
  // ---- eventos de contexto (disparados por ações, não aleatórios)
  {
    id: 'prisioneiros', titulo: 'Prisioneiros de Guerra', contexto: true,
    texto: 'Após a batalha contra {inimigo}, sobreviventes foram capturados. O que fazer com eles?',
    opcoes: [
      { texto: 'Executá-los', ef: { axes: { carnificina: 3, guerra: 3 }, relacaoAlvo: -8 } },
      { texto: 'Torná-los servos', ef: { axes: { ordem: 4, sangue: 1 }, gold: 15 } },
      { texto: 'Libertá-los', ef: { axes: { liberdade: 4, integracao: 2 }, relacaoAlvo: 10 } },
      { texto: 'Drenar o sangue deles', cond: c => c.race === 'vampiros', ef: { axes: { sangue: 5 }, happy: [6, 5] } },
      { texto: 'Oferecê-los aos Quatro Maiores', cond: c => chaosTotal(c.axes) >= 8, ef: { axes: { decadencia: 2, carnificina: 2, sussurros: 2, desejo: 2 }, relacaoAlvo: -10 } },
    ],
  },
  {
    id: 'captura', titulo: 'Cidade Conquistada', contexto: true,
    texto: '{cidade} caiu! Seus habitantes, antes de {inimigo}, aguardam o seu julgamento.',
    opcoes: [
      { texto: 'Anexar e integrar seu povo', ef: { captura: 'anexar', axes: { integracao: 5 } } },
      { texto: 'Escravizar a população (+produção, -felicidade)', ef: { captura: 'escravizar', axes: { ordem: 4, xenofobia: 3, sangue: 2 } } },
      { texto: 'Converter à força à nossa fé', cond: c => c.axes.fe >= 12, ef: { captura: 'converter', axes: { fe: 5, ordem: 2 } } },
      { texto: 'Transformar em rebanho de sangue (sacia a Fome)', cond: c => c.race === 'vampiros', ef: { captura: 'rebanho', axes: { sangue: 6, ordem: 2 } } },
      { texto: 'Sacrificar a população aos Quatro', cond: c => chaosTotal(c.axes) >= 10, ef: { captura: 'sacrificar', axes: { decadencia: 3, carnificina: 3, sussurros: 3, desejo: 3 } } },
      { texto: 'Arrasar até o chão (exterminar)', ef: { captura: 'arrasar', axes: { guerra: 4, xenofobia: 4, carnificina: 3 } } },
    ],
  },
];
export const EVENT_BY_ID = Object.fromEntries(EVENTS.map(e => [e.id, e]));
