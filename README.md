# Dominium

Estratégia em **tempo real** em pixel art, para navegador, no estilo dos grandes RTS (Age of Empires,
Warcraft, StarCraft). Colete, construa, avance de idade e destrua seus inimigos — enquanto sua
sociedade ganha forma sozinha: **ninguém escolhe a ideologia, ela nasce do que você constrói e decide.**

## Como rodar

Precisa do Node.js. Na primeira vez:

```powershell
npm install
```

Para jogar:

```powershell
npm run dev
```

Abra http://localhost:5173. Outros comandos: `npm run typecheck` (checa os tipos),
`npm run build` (versão final em `dist/`) e uma partida só entre IAs, sem navegador:

```powershell
node tools/rts-sim.mjs 30 minha-semente 3 medio
```

## Como jogar

**Economia**
- **Aldeões** coletam: clique direito em frutas/caça (comida), árvores (madeira), ouro, pedra ou ferro.
  Eles levam a carga ao depósito mais próximo.
- **Depósitos**: Centro da Vila (tudo), Serraria (madeira), Acampamento de Mineração (pedra/ouro/ferro),
  Moinho (comida). Construa perto dos recursos.
- **Casas** dão +5 de população. Treine aldeões sem parar no Centro da Vila.
- **Fazendas** (depois do Moinho) dão comida quando as frutas acabam.
- **Caça:** cervos fogem quando alguém chega perto, mas cansam logo; mate com aldeões e eles já
  pegam a carne. **Lobos** andam em bando: um sozinho é fraco, mas um bando mata aldeões isolados
  — vá em grupo ou com soldados. Lobo morto também dá carne.
- **Árvores:** são obstáculos — ninguém atravessa a floresta, é preciso contornar ou abrir caminho.
  O aldeão corta, a árvore cai e fica um **tronco** (mais madeira). Tirando o tronco, o chão fica
  limpo e dá para passar e construir ali. O mapa sempre deixa trilhas entre as vilas.
- Quem passa atrás de um prédio ou de uma árvore deixa o que está na frente **40% opaco**.
- **Vegetação (mato):** manchas de arbustos nas planícies e na beira das florestas. Dá para andar
  por cima, mas **não dá para construir**. Clique direito no mato com aldeões (ou botão 🌿 / `V`)
  para limpar: eles arrancam aquele e os vizinhos, e ganham um pouco de madeira.
- **Pedreiras:** regiões raras com muitas pedras juntas.
- **Idades** (Tribal → Chefatura → Reino → Império → Metrópole): avance no Centro da Vila.
- **Pesquisas** nos prédios: machados, picaretas, arado, forja, armaduras, flechas, veteranos...
- **Mercado**: compra e venda de recursos por ouro (o preço muda conforme você negocia).

**Ritmo:** coletar é rápido, mas avançar de idade é caro e demorado; até uns 15 minutos as guerras são
de pequenos bandos. **Mundo vivo** (opção na tela inicial): mapa Continente com uma vila para cada
sociedade de cada raça (4 humanas, 2 vampiras, 2 bestiais, 2 goblins, 5 demoníacas do Caos).

**Guerra**
- Contra-ataques: **lanceiros** vencem cavalaria, **cavalaria** vence arqueiros, **arqueiros** vencem
  infantaria, **aríetes** derrubam prédios. Centros da Vila, torres e fortalezas atiram flechas.
- Todos começam em guerra. Pela **Diplomacia** dá para propor trégua ou pacto e mandar tributos.
- Vitória: destruir todos os povos **ou** ter Pacto de Paz com todos os que restarem.

**Sua sociedade (o diferencial)**
- **O que o povo faz molda quem ele é** (vale para você e para a IA): matar soldados puxa para o
  Belicismo; massacrar aldeões, para a Carnificina; trair pactos, para os Sussurros; fazer a paz, para a
  Integração; caçar lobos, para a Selvageria; fazendas, para a Ordem; ouro, para o Comércio; pesquisas,
  para a Razão; exército grande, riqueza parada e aldeões ociosos também contam. Quem sofre um
  massacre passa a odiar o agressor. O painel **Sociedade** mostra o que mais moldou seu povo.
- Cada prédio puxa a ideologia: templos → Fé, bibliotecas → Razão, ferrarias/quartéis → Belicismo,
  mercados → Comércio, altares → Caos, câmaras de sangue (vampiros) → Sangue.
- **Eventos** com escolhas aparecem durante a partida (o jogo pausa). Alguns viram **duelos** que você luta.
- A partir da Chefatura a sociedade vira uma **facção** (Imperium, Tecnocracia, Corte do Visconde,
  Cultos do Caos...), com bônus e uma **unidade de elite** treinada na Fortaleza.

### Controles

| Ação | Comando |
|---|---|
| Selecionar | clique · arrastar caixa · Shift adiciona · duplo clique = todos do tipo na tela |
| Mover / coletar / atacar / construir | clique direito (decide pelo alvo) |
| Atacar-andando | `A` + clique |
| Limpar vegetação | aldeões + `V` + clique (Shift mantém) ou clique direito no mato |
| Ponto de encontro | prédio selecionado + clique direito |
| Grupos | `Ctrl+1..9` cria · `1..9` seleciona (duas vezes centraliza) |
| Comandos do painel | letra no canto de cada botão (ex.: `Q` aldeão, `E` casa) |
| Centro da Vila / aldeão parado | `H` / `.` |
| Pausa / velocidade | `P` / `+` `-` (1x, 2x, 3x) |
| Câmera | bordas da tela, setas, botão do meio, roda = zoom, clique no minimapa |
| Centralizar seleção / dispensar | `Espaço` / `Del` |
| Ver vidas e tarefas de todos | segurar `Alt` |
| Grade dos tiles / ir até o último ataque | `G` / `Backspace` |
| Revelar mapa (debug) | `F9` |

O painel **Objetivos** (canto superior esquerdo) sempre mostra o próximo passo.

### Modo dev

Escreva **`devtools`** no campo *Nome do povo* da tela inicial (tanto faz maiúscula, `Dev Tools` também vale) e
comece a partida. Um painel azul aparece à direita (`F8` abre e fecha), para você ou para qualquer outro povo:

- trocar raça, idade e facção na hora (serve para ver a arte de cada sociedade);
- criar prédios e unidades com um clique, erguer **todos os prédios** de uma vez e apagar a seleção;
- recursos infinitos, tudo na hora, invencível, IA parada, mapa revelado (`F9`) e grade (`G`);
- velocidade até 10x, paz ou guerra com todos e disparar qualquer evento.

O nome fica em `DEV_NAME`, em `src/rts/dev.js`.

## Estrutura

```
index.html, src/main.tsx   entrada (Vite + React)
src/core/                  dados do mundo: raças, facções, eventos (data.js), mapa (world.js), rng
src/rts/                   MOTOR RTS (JS puro, roda no Node)
  defs.js                  unidades, prédios, idades, pesquisas, recursos — balanceamento aqui
  sim.js                   simulação em tempo real: movimento, coleta, construção, combate, eventos
  ai.js                    IA: economia, idades, exército, ataques, diplomacia
  path.js                  A* e grade espacial
  dev.js                   modo dev (ferramentas de teste)
src/render/                canvas: mapa e unidades (rtsRender.js), sprites, cenas de duelo
src/ui/                    INTERFACE (React + TypeScript + Zustand)
  controller.ts            laço em tempo real, mouse/teclado, comandos
  components/              barra superior, painel inferior, objetivos, notificações, janelas
public/assets/             sua pixel art (veja public/assets/README.md)
tools/rts-sim.mjs          partida IA x IA sem navegador
```

## Sua pixel art

O mapa usa **câmera isométrica** com tiles de **32x32** (face de cima em losango de 32x16, da
linha 8 à 24 da imagem). Solte os PNGs em `public/assets/` (em qualquer subpasta: `terreno/`,
`recursos/`, `animais/lobo/`...; veja `public/assets/README.md`): o `manifest.json` é gerado sozinho
pelo Vite. Nomes com sufixo `_00`, `_01`... viram **variações** sorteadas por tile.

| Grupo | Uso no jogo |
|---|---|
| `terrain_planicie`, `terrain_floresta`, `terrain_deserto` (+ `terrain_deserto_rachado`) | chão; colinas usam a planície tingida |
| `terrain_pedra` | chão das pedreiras |
| `arvore_*` (arvores/) | árvores das florestas: balanço, golpes, queda e tronco no chão |
| `unit_lobo_*`, `unit_cervo_*` (animais/) | lobos e cervos (parado, andar/correr, atacar, morrer) |
| `terrain_agua_rasa` / `terrain_agua` / `terrain_agua_funda` | água na beira / normal / funda |
| `decor_rocha_agua`, `fx_brilho_agua` | rochas no mar e brilho animado |
| `res_ouro`, `res_ferro`, `res_pedra` | jazidas (desenhadas 10 px acima do tile) |
| `decor_flor`, `decor_arbusto` | enfeites na grama |
| `bld_fazenda_solo` | fazenda, da terra vazia (00) à plantação cheia |

Prédios: `bld_<facção>_<tipo>`, `bld_<raça>_<tipo>` ou `bld_<tipo>` (nessa ordem), com largura = tamanho x 32 px (casa 2x2 = 64 px)
e a ponta de baixo do losango encostada na borda de baixo da imagem. Enquanto não existem, o
jogo usa a arte provisória gerada por código.

Unidades: pose parada `unit_<tipo>_<dir>.png` e animações em tira horizontal
`unit_<tipo>_<animação>_<dir>.png` (quadros quadrados lado a lado; o pé é a última linha com
pixel). Direções: `n`, `ne`, `e`, `se`, `s`, `sw`, `w`, `nw` — as que faltarem são espelhadas.
**Mais fácil:** solte os quadros soltos que o editor exporta (`North_0001.png`, `South-East_0002.png`...)
direto numa pasta `public/assets/unidades/<unidade>/<animação>/` (ex.: `aldeao/cortar/`): o jogo monta a
animação sozinho e troca o azul do macacão pela cor do time. Veja `public/assets/unidades/aldeao/LEIA-ME.md`.
Ou, para gerar tiras prontas, coloque os quadros numa
pasta e rode `python tools/montar-tiras.py <pasta> aldeao andar`: o script monta as tiras em
`public/assets/unidades/aldeao/` e guarda os originais em `art/`. Para trocar o azul do macacão
pela cor do time: `python tools/cor-do-time.py <pasta>`.
