// =====================================================================
//  DEFINIÇÕES DO RTS — unidades, prédios, idades, pesquisas e recursos.
//  Inspirado em Age of Empires: aldeões coletam, prédios treinam,
//  idades liberam o que vem depois. Para balancear, edite aqui.
//  Unidades de tempo: segundos. Distâncias: tiles.
// =====================================================================

export const RES = ['comida', 'madeira', 'pedra', 'ouro', 'ferro'];
export const RES_INFO = {
  comida: { nome: 'Comida', cor: '#e8c060' },
  madeira: { nome: 'Madeira', cor: '#b07a3a' },
  pedra: { nome: 'Pedra', cor: '#b8b8b8' },
  ouro: { nome: 'Ouro', cor: '#ffd700' },
  ferro: { nome: 'Ferro', cor: '#8ea0c0' },
};
export const START_RES = { comida: 200, madeira: 200, pedra: 100, ouro: 100, ferro: 0 };

// recurso de cada nó do mapa: o que dá, quanto e quão rápido
export const NODES = {
  floresta: { res: 'madeira', amt: 250, rate: 0.55 }, // com o desgaste 5x, rende 50 de madeira
  madeira: { res: 'madeira', amt: 300, rate: 0.6 }, // madeira nobre
  trigo: { res: 'comida', amt: 250, rate: 0.6, nome: 'Arbustos de frutas' },
  caca: { res: 'comida', amt: 320, rate: 0.7, nome: 'Caça' },
  pedra: { res: 'pedra', amt: 350, rate: 0.45, nome: 'Jazida de pedra' },
  ouro: { res: 'ouro', amt: 450, rate: 0.45, nome: 'Mina de ouro' },
  ferro: { res: 'ferro', amt: 400, rate: 0.4, nome: 'Veio de ferro' },
  cavalos: { res: 'comida', amt: 200, rate: 0.6, nome: 'Manada' },
  cristal: { res: 'ouro', amt: 900, rate: 0.5, nome: 'Cristal Arcano', raro: true },
  obsidiana: { res: 'ferro', amt: 700, rate: 0.45, nome: 'Obsidiana Sombria', raro: true },
  veu: { res: 'ouro', amt: 600, rate: 0.5, nome: 'Fragmento do Véu', raro: true, caos: true },
  fazenda: { res: 'comida', amt: 300, rate: 0.45, nome: 'Fazenda' },
  // árvore derrubada: o tronco fica no chão até alguém tirar (aí o tile vira planície e dá para construir)
  tronco: { res: 'madeira', amt: 40, rate: 0.5, nome: 'Tronco caído' },
  // vegetação densa (mato): não deixa construir; limpar dá um pouco de madeira e libera o chão
  mato: { res: 'madeira', amt: 10, rate: 1.0, nome: 'Vegetação', clear: true },
  // carcaça de animal caçado (a quantidade vem do animal: UNITS[tipo].carne)
  carne: { res: 'comida', amt: 150, rate: 0.85, nome: 'Carne' },
};

export const AGES = [
  { nome: 'Tribal', desc: 'Bandos e tendas. Sobreviver é tudo.' },
  { nome: 'Chefatura', custo: { comida: 800 }, tempo: 150, desc: 'Aldeias se unem sob chefes: arqueiros, cavalaria leve, torres e templos.' },
  { nome: 'Reino', custo: { comida: 1500, ouro: 450 }, tempo: 200, desc: 'Ferro, cavaleiros, máquinas de cerco, fortalezas e a elite da sua facção.' },
  { nome: 'Império', custo: { comida: 2200, ouro: 1400 }, tempo: 240, desc: 'Campeões, universidades e grandes exércitos.' },
  { nome: 'Metrópole', custo: { comida: 3000, ouro: 2000, ferro: 500 }, tempo: 300, desc: 'Legiões e as tecnologias finais.' },
];

// tipos de unidade: inf (infantaria), cav (cavalaria), arq (arqueiros), cerco, civil
// arm: [corpo a corpo, perfuração]; bonus: dano extra contra uma classe
export const UNITS = {
  aldeao: { nome: 'Aldeão', classe: 'civil', hp: 25, atk: 3, arm: [0, 0], range: 0.6, rof: 2, speed: 1.6, los: 4, custo: { comida: 50 }, tempo: 18, age: 0, villager: true, carry: 10 },
  guerreiro: { nome: 'Guerreiro', classe: 'inf', hp: 45, atk: 5, arm: [0, 1], range: 0.6, rof: 2, speed: 1.4, los: 5, custo: { comida: 60, madeira: 20 }, tempo: 21, age: 0 },
  batedor: { nome: 'Batedor', classe: 'cav', hp: 45, atk: 3, arm: [0, 2], range: 0.6, rof: 2, speed: 2.8, los: 8, custo: { comida: 80 }, tempo: 25, age: 1, bonus: { arq: 2 } },
  lanceiro: { nome: 'Lanceiro', classe: 'inf', hp: 45, atk: 3, arm: [0, 0], range: 0.7, rof: 2.4, speed: 1.4, los: 5, custo: { comida: 35, madeira: 25 }, tempo: 20, age: 1, bonus: { cav: 15 } },
  arqueiro: { nome: 'Arqueiro', classe: 'arq', hp: 30, atk: 4, perf: true, arm: [0, 0], range: 5, rof: 2, speed: 1.5, los: 7, custo: { madeira: 25, ouro: 40 }, tempo: 26, age: 1, bonus: { inf: 2 } },
  soldado: { nome: 'Soldado', classe: 'inf', hp: 65, atk: 9, arm: [1, 1], range: 0.6, rof: 2, speed: 1.4, los: 5, custo: { comida: 60, ouro: 20, ferro: 10 }, tempo: 21, age: 2 },
  besteiro: { nome: 'Besteiro', classe: 'arq', hp: 35, atk: 6, perf: true, arm: [0, 0], range: 6, rof: 2, speed: 1.5, los: 8, custo: { madeira: 25, ouro: 40, ferro: 5 }, tempo: 24, age: 2, bonus: { inf: 3 } },
  cavaleiro: { nome: 'Cavaleiro', classe: 'cav', hp: 120, atk: 10, arm: [2, 2], range: 0.7, rof: 1.9, speed: 2.3, los: 6, custo: { comida: 60, ouro: 70, ferro: 15 }, tempo: 30, age: 2, bonus: { arq: 4 } },
  ariete: { nome: 'Aríete', classe: 'cerco', hp: 175, atk: 2, arm: [0, 8], range: 0.8, rof: 3.5, speed: 0.9, los: 3, custo: { madeira: 160, ouro: 75 }, tempo: 35, age: 2, bonus: { predio: 120 } },
  campeao: { nome: 'Campeão', classe: 'inf', hp: 85, atk: 13, arm: [2, 2], range: 0.6, rof: 2, speed: 1.4, los: 5, custo: { comida: 60, ouro: 30, ferro: 20 }, tempo: 21, age: 3 },
  legiao: { nome: 'Legionário', classe: 'inf', hp: 110, atk: 16, arm: [3, 3], range: 0.6, rof: 2, speed: 1.5, los: 5, custo: { comida: 70, ouro: 40, ferro: 30 }, tempo: 22, age: 4 },
  // animais selvagens (dono: a Natureza, id -1). Não são treinados.
  // Lobo: fraco sozinho, perigoso em bando (mais rápido que aldeão, morde rápido).
  lobo: { nome: 'Lobo', classe: 'animal', animal: true, hp: 18, atk: 2.5, arm: [0, 0], range: 0.6, rof: 1.2, speed: 1.9, runMult: 1.15, los: 5, custo: {}, tempo: 0, age: 99, carne: 60 },
  // Cervo: passivo, foge quando alguém chega perto, mas cansa logo (dá para alcançar).
  cervo: { nome: 'Cervo', classe: 'animal', animal: true, passive: true, hp: 8, atk: 0, arm: [0, 0], range: 0.5, rof: 2, speed: 1.1, runMult: 2.2, los: 5, custo: {}, tempo: 0, age: 99, carne: 150 },
  elite: { nome: 'Elite', classe: 'inf', hp: 90, atk: 12, arm: [2, 3], range: 0.7, rof: 2, speed: 1.6, los: 6, custo: { comida: 80, ouro: 60, ferro: 25 }, tempo: 28, age: 2, elite: true },
};

// nomes por raça (o que não estiver aqui usa o nome genérico)
export const RACE_UNIT_NAMES = {
  humanos: { aldeao: 'Aldeão', guerreiro: 'Guerreiro Tribal', batedor: 'Batedor', lanceiro: 'Lanceiro', arqueiro: 'Arqueiro', soldado: 'Soldado', besteiro: 'Besteiro', cavaleiro: 'Cavaleiro', ariete: 'Aríete', campeao: 'Veterano', legiao: 'Legião' },
  vampiros: { aldeao: 'Servo Ghoul', guerreiro: 'Ghoul Faminto', batedor: 'Morcego Batedor', lanceiro: 'Caçador Noturno', arqueiro: 'Atirador da Noite', soldado: 'Cria de Sangue', besteiro: 'Besteiro Pálido', cavaleiro: 'Cavaleiro Pálido', ariete: 'Aríete Sangrento', campeao: 'Senhor da Noite', legiao: 'Hoste Imortal' },
  demonios: { aldeao: 'Escravo Possesso', guerreiro: 'Diabrete', batedor: 'Cão Infernal', lanceiro: 'Possuído', arqueiro: 'Lançador de Chamas', soldado: 'Demônio Menor', besteiro: 'Cuspidor de Fogo', cavaleiro: 'Montaria Infernal', ariete: 'Máquina de Carne', campeao: 'Arauto do Véu', legiao: 'Hoste Infernal' },
  bestiais: { aldeao: 'Coletor do Clã', guerreiro: 'Bruto Mutante', batedor: 'Farejador', lanceiro: 'Caçador Chifrudo', arqueiro: 'Arremessador', soldado: 'Guerreiro da Matilha', besteiro: 'Arpoador', cavaleiro: 'Cavalgador de Feras', ariete: 'Chifre-Aríete', campeao: 'Alfa Mutante', legiao: 'Grande Matilha' },
  goblins: { aldeao: 'Peão Goblin', guerreiro: 'Goblin com Porrete', batedor: 'Montador de Lobo', lanceiro: 'Goblin Lanceiro', arqueiro: 'Goblin Fundeiro', soldado: 'Bando de Saque', besteiro: 'Goblin Bombardeiro', cavaleiro: 'Cavaleiro de Javali', ariete: 'Turbo-Aríete', campeao: 'Chefe Goblin', legiao: 'Turba Mecânica' },
};

// prédios: size = lado em tiles. pop = moradia. drop = recursos que aceita.
// axes = quanto puxa a ideologia por minuto (o jeito de construir molda o povo)
export const BUILDINGS = {
  centro: { nome: 'Centro da Vila', size: 3, hp: 2400, custo: { madeira: 275, pedra: 100 }, tempo: 90, age: 1, pop: 5, drop: ['comida', 'madeira', 'pedra', 'ouro', 'ferro'], treina: ['aldeao'], pesquisa: ['idade', 'tear'], tiro: { dmg: 5, range: 6, rof: 2 }, los: 8, hotkey: 'C', desc: 'Treina aldeões, recebe todos os recursos, avança de idade.' },
  casa: { nome: 'Casa', size: 2, hp: 550, custo: { madeira: 30 }, tempo: 18, age: 0, pop: 5, hotkey: 'E', desc: '+5 de população.' },
  serraria: { nome: 'Serraria', size: 2, hp: 700, custo: { madeira: 100 }, tempo: 30, age: 0, drop: ['madeira'], pesquisa: ['machado', 'serra'], hotkey: 'L', desc: 'Depósito de madeira; pesquisas de lenhadores.' },
  mineracao: { nome: 'Acampamento de Mineração', size: 2, hp: 700, custo: { madeira: 100 }, tempo: 30, age: 0, drop: ['pedra', 'ouro', 'ferro'], pesquisa: ['picareta'], hotkey: 'N', desc: 'Depósito de pedra, ouro e ferro.' },
  moinho: { nome: 'Moinho', size: 2, hp: 700, custo: { madeira: 100 }, tempo: 30, age: 0, drop: ['comida'], pesquisa: ['arado'], hotkey: 'M', desc: 'Depósito de comida. Libera fazendas.' },
  fazenda: { nome: 'Fazenda', size: 2, hp: 300, custo: { madeira: 60 }, tempo: 15, age: 0, farm: true, req: 'moinho', hotkey: 'F', desc: 'Comida que não acaba tão cedo. Precisa de um Moinho.' },
  quartel: { nome: 'Quartel', size: 3, hp: 1200, custo: { madeira: 175 }, tempo: 45, age: 0, treina: ['guerreiro', 'lanceiro', 'soldado', 'campeao', 'legiao'], pesquisa: ['veteranos'], axes: { guerra: 0.5 }, hotkey: 'B', desc: 'Treina infantaria.' },
  arquearia: { nome: 'Arquearia', size: 3, hp: 1100, custo: { madeira: 175 }, tempo: 45, age: 1, treina: ['arqueiro', 'besteiro'], pesquisa: ['flechas'], hotkey: 'A', desc: 'Treina arqueiros.' },
  estabulo: { nome: 'Estábulo', size: 3, hp: 1100, custo: { madeira: 175 }, tempo: 45, age: 1, treina: ['batedor', 'cavaleiro'], hotkey: 'S', desc: 'Treina cavalaria.' },
  torre: { nome: 'Torre', size: 1, hp: 900, custo: { pedra: 125, madeira: 25 }, tempo: 50, age: 1, tiro: { dmg: 6, range: 7, rof: 1.6 }, los: 9, axes: { ordem: 0.3 }, hotkey: 'T', desc: 'Atira flechas nos inimigos próximos.' },
  templo: { nome: 'Templo', size: 2, hp: 800, custo: { pedra: 150 }, tempo: 45, age: 1, cura: 1.2, axes: { fe: 1.2 }, hotkey: 'P', desc: 'Cura unidades próximas. Puxa o povo para a Fé.' },
  ferraria: { nome: 'Ferraria', size: 2, hp: 900, custo: { madeira: 150 }, tempo: 40, age: 1, pesquisa: ['forja1', 'armadura1', 'forja2', 'armadura2'], axes: { guerra: 0.8 }, hotkey: 'R', desc: 'Melhora ataque e armadura. Puxa para o Belicismo.' },
  biblioteca: { nome: 'Biblioteca', size: 2, hp: 800, custo: { madeira: 120, pedra: 60 }, tempo: 40, age: 1, pesquisa: ['sabedoria', 'medicina'], axes: { razao: 1.2 }, hotkey: 'Y', desc: 'Pesquisas de conhecimento. Puxa para a Razão.' },
  altar: { nome: 'Altar Profano', size: 2, hp: 800, custo: { pedra: 100 }, tempo: 40, age: 1, cond: civ => civ.race === 'demonios' || civ.chaos >= 10, axes: { decadencia: 0.5, carnificina: 0.5, sussurros: 0.5, desejo: 0.5 }, hotkey: 'X', desc: 'Abre as portas aos Quatro Maiores.' },
  camara: { nome: 'Câmara de Sangue', size: 2, hp: 800, custo: { pedra: 120 }, tempo: 40, age: 1, raca: 'vampiros', cura: 2, axes: { sangue: 1.2 }, hotkey: 'J', desc: 'Sacia a Fome: cura muito rápido. Puxa para o Sangue.' },
  mercado: { nome: 'Mercado', size: 3, hp: 1200, custo: { madeira: 175 }, tempo: 50, age: 2, mercado: true, axes: { comercio: 1.2 }, hotkey: 'K', desc: 'Compra e venda de recursos com preço melhor. Puxa para o Comércio.' },
  oficina: { nome: 'Oficina de Cerco', size: 3, hp: 1200, custo: { madeira: 200 }, tempo: 50, age: 2, treina: ['ariete'], hotkey: 'O', desc: 'Constrói aríetes para derrubar muralhas e prédios.' },
  fortaleza: { nome: 'Fortaleza', size: 4, hp: 4800, custo: { pedra: 650 }, tempo: 150, age: 2, treina: ['elite'], tiro: { dmg: 11, range: 8, rof: 1.2 }, los: 10, axes: { ordem: 1 }, hotkey: 'Z', desc: 'Atira forte e treina a unidade de elite da sua facção.' },
};

// pesquisas feitas nos prédios
export const TECHS = {
  idade: { nome: 'Avançar de idade', especial: true },
  tear: { nome: 'Tear', custo: { comida: 50 }, tempo: 25, age: 0, desc: 'Aldeões +15 de vida.' },
  machado: { nome: 'Machado de Ferro', custo: { comida: 100, madeira: 50 }, tempo: 25, age: 0, desc: 'Lenhadores +20%.' },
  serra: { nome: 'Serra de Arco', custo: { comida: 150, madeira: 100 }, tempo: 35, age: 2, desc: 'Lenhadores +20%.' },
  picareta: { nome: 'Picareta', custo: { comida: 100, madeira: 75 }, tempo: 30, age: 1, desc: 'Mineradores +20%.' },
  arado: { nome: 'Arado', custo: { comida: 75, madeira: 100 }, tempo: 30, age: 1, desc: 'Fazendas e coleta de comida +20%.' },
  veteranos: { nome: 'Veteranos', custo: { comida: 200, ouro: 100 }, tempo: 40, age: 2, desc: 'Infantaria +20% de vida.' },
  flechas: { nome: 'Flechas Farpadas', custo: { madeira: 100, ouro: 100 }, tempo: 35, age: 2, desc: 'Arqueiros +1 ataque e +1 alcance.' },
  forja1: { nome: 'Forja', custo: { comida: 150, ouro: 50 }, tempo: 35, age: 1, desc: 'Infantaria e cavalaria +1 ataque.' },
  armadura1: { nome: 'Cota de Malha', custo: { comida: 100, ouro: 50 }, tempo: 35, age: 1, desc: 'Infantaria e cavalaria +1/+1 armadura.' },
  forja2: { nome: 'Forja de Ferro', custo: { comida: 220, ouro: 120, ferro: 40 }, tempo: 45, age: 2, req: 'forja1', desc: 'Infantaria e cavalaria +2 ataque.' },
  armadura2: { nome: 'Placas', custo: { comida: 200, ouro: 120, ferro: 40 }, tempo: 45, age: 2, req: 'armadura1', desc: 'Infantaria e cavalaria +1/+2 armadura.' },
  sabedoria: { nome: 'Sabedoria', custo: { comida: 150, ouro: 100 }, tempo: 40, age: 1, desc: 'Pesquisas e avanços de idade 25% mais rápidos.' },
  medicina: { nome: 'Medicina', custo: { comida: 150, ouro: 150 }, tempo: 40, age: 2, desc: 'Todas as unidades se curam devagar.' },
};

// tamanhos de mapa para o RTS (quadrados, como AoE)
export const RTS_MAPS = {
  pequeno: { w: 64, h: 64, nome: 'Pequeno', civs: 1 },
  medio: { w: 88, h: 88, nome: 'Médio', civs: 3 },
  grande: { w: 112, h: 112, nome: 'Grande', civs: 5 },
  enorme: { w: 136, h: 136, nome: 'Enorme', civs: 7 },
  continente: { w: 200, h: 200, nome: 'Continente', civs: 15 },
};
export const MAX_AI = 15;
export const POP_MAX = 200;
