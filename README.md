# Dominium

Simulador de civilizações em pixel art, para navegador. Da tribo à metrópole, com diplomacia,
guerra aberta e guerra fria entre raças. **Ninguém escolhe sua ideologia: ela nasce das escolhas.**

Protótipo jogável baseado no documento de design (*Civilization -4.pdf*).

## Como rodar

Precisa do Node.js (qualquer versão recente). Sem dependências, sem build.

```powershell
node serve.mjs
```

Abra http://localhost:5173.

Simulação sem navegador (todas as civs jogando como IA, útil para balancear):

```powershell
node tools/sim.mjs 250 minha-semente 4
```

## Controles

| Ação | Comando |
|---|---|
| Selecionar | clique esquerdo |
| Mover / atacar | clique direito |
| Câmera | arrastar, WASD ou setas · roda = zoom |
| Fim do turno | Enter |
| Próxima unidade | N |
| Fundar cidade | B |
| Fortificar | F |
| Revelar mapa (debug) | F9 |
| Pular cena | Espaço |
| Escolher golpe no duelo | 1 · 2 · 3 · 4 |

O **Conselheiro** (canto superior esquerdo) sempre mostra o próximo passo, e clicar numa dica leva
até o lugar certo. O botão **?** explica o jogo. O cursor diz o que o clique direito vai fazer
(mover e em quantos turnos, ou atacar e se a luta é vantajosa).

## Materiais e construção

- **6 materiais** num estoque do povo inteiro: Madeira, Pedra, Ferro e os raros Cristal Arcano,
  Obsidiana e Essência do Véu. Prédios e tropas custam produção **e** material; sem material a
  obra para (a cidade avisa o que falta).
- **De onde vêm:** dos tiles que as cidades trabalham (floresta = madeira, colina/montanha = pedra)
  e muito mais das **melhorias** que os **Trabalhadores** constroem no seu território: Fazenda,
  Serraria, Pedreira, Mina, Pasto e Altar da Fenda (cada uma leva alguns turnos, com barra de
  progresso no mapa).
- **Recursos estratégicos precisam de melhoria:** ferro, cristal e obsidiana só com Mina; cavalos
  com Pasto; o Véu com Altar da Fenda. Sem isso, nada de bônus ou de unidades que dependem deles.
- **Estoque tem limite** (cresce com cidades e Armazéns). O excedente pode ser vendido.
- **Painel Recursos:** estoque, ganho por turno, compra e venda (o Mercado melhora os preços).
  Materiais raros não se compram: só extraindo — por isso vale ir buscá-los longe.
- **Guerra econômica:** tropas em guerra podem **saquear** melhorias inimigas (ouro + material),
  e Trabalhadores atacados são **capturados**.
- Prédios de fim de jogo usam os raros: Torre Arcana (cristal), Forja Sombria (obsidiana),
  Portal do Véu (essência).

## Cenas visuais

Batalhas, duelos e espionagem aparecem como cenas em pixel art (botão **Cenas** liga/desliga):

- **Batalha:** os dois lados trocam golpes, com dano, sangue e o resultado (destruído, recuou,
  cidade tomada). No mapa, o dano também aparece flutuando e as unidades andam animadas.
- **Duelo (interativo):** nos eventos *O Desafio do Campeão* e *Duelo de Campeões*. Golpe forte vence
  finta, finta vence defesa, defesa vence golpe forte. Antes de cada rodada o inimigo dá uma
  pista do que vai fazer — mas às vezes blefa. Também dá para deixar ao acaso. Perder um desafio
  pelo poder mata seu líder.
- **Espionagem:** o agente se esgueira à noite até a cidade; sucesso, fracasso e descoberta aparecem
  na cena.

## O que já existe

- **Mundo procedural** com semente: continente, 7 terrenos, recursos base perto dos inícios e
  recursos de fim de jogo (Cristal Arcano, Obsidiana Sombria, Fragmento do Véu) mais longe, mas
  podendo nascer perto com sorte.
- **5 raças** jogáveis: Humanos, Vampiros, Demônios, Bestiais e Goblins, cada uma com traços,
  nomes de unidades e tendências próprias.
- **5 eras:** Tribal → Chefatura → Reino → Império → Metrópole.
- **Métricas:** economia, segurança, felicidade, educação, população e poder bélico (comparado ao
  maior rival).
- **Sociedade emergente.** A sociedade tem 14 eixos ideológicos (Fé, Razão, Ordem, Sangue,
  Decadência...). Eventos com escolhas, construções, conquistas e o próprio regime empurram esses
  eixos. Quando a afinidade com uma facção passa do limiar (na era certa), a sociedade *vira* essa
  facção. Também pode haver revolução ou corrupção pelo Caos depois.
  - Humanos: Reino dos Homens, **Imperium**, **Tecnocracia**, República Mercantil
  - Vampiros: Ninhada Feral, **Corte do Visconde** (se o Visconde for assassinado, a Corte se fragmenta)
  - Qualquer raça: **Culto de Arnylke**, **Hostes de Vastrak**, **Conclave de Azkhem**,
    **Corte de Ashaeloth**, **Caos Indivisível**
  - Bestiais e Goblins: facções provisórias (marcadas com `placeholder: true`), porque o documento
    ainda não as descreve
- **Escolhas de conquista:** anexar, escravizar, converter, transformar em rebanho (vampiros),
  sacrificar aos Quatro ou arrasar.
- **Guerra:** combate com força, terreno, fortificação, muralhas, veteranos e unidades de elite de
  cada facção.
- **Guerra fria:** agentes podem assassinar o comandante, sabotar cidades ou incitar revoltas,
  com chance de serem descobertos.
- **Diplomacia:** paz, guerra, trégua (12 turnos), pacto de paz e presentes. Ideologias rivais
  (Imperium × Caos, Azkhem × Arnylke...) se odeiam.
- **Vitória:** derrotar todos os povos **ou** ter Pacto de Paz com todos os que restarem.
  O fim mostra um resumo: que sociedade vocês se tornaram, o que pregavam e como o mundo foi marcado.

## Estrutura

```
index.html, style.css     interface
serve.mjs                 servidor local
src/data.js               TODO o conteúdo: raças, facções, eventos, unidades, construções
src/game.js               regras (sem DOM, roda no Node)
src/ai.js                 IA das outras civilizações
src/turn.js               sequência do turno
src/world.js              geração do mapa
src/render.js             desenho do mapa no canvas
src/sprites.js            arte provisória + carregamento da sua arte
src/ui.js, src/main.js    interface e controles
tools/sim.mjs             simulação sem navegador
assets/                   sua pixel art (veja assets/README.md)
```

Para adicionar ou balancear conteúdo, quase sempre basta editar `src/data.js`.

## Próximos passos sugeridos

- Arte própria (veja `assets/README.md`)
- Salvar/carregar partida
- Barcos e mapas com várias ilhas
- Mecânicas específicas: fraqueza dos vampiros ao sol e ao fogo, Instrumenta Vocalia da
  Tecnocracia, Dízimo Imperial, magia por círculos
- Facções completas para Bestiais e Goblins (hoje provisórias)
- Balanceamento: a IA ainda acumula ouro demais em partidas longas
