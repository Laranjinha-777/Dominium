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
- **Idades** (Tribal → Chefatura → Reino → Império → Metrópole): avance no Centro da Vila.
- **Pesquisas** nos prédios: machados, picaretas, arado, forja, armaduras, flechas, veteranos...
- **Mercado**: compra e venda de recursos por ouro (o preço muda conforme você negocia).

**Guerra**
- Contra-ataques: **lanceiros** vencem cavalaria, **cavalaria** vence arqueiros, **arqueiros** vencem
  infantaria, **aríetes** derrubam prédios. Centros da Vila, torres e fortalezas atiram flechas.
- Todos começam em guerra. Pela **Diplomacia** dá para propor trégua ou pacto e mandar tributos.
- Vitória: destruir todos os povos **ou** ter Pacto de Paz com todos os que restarem.

**Sua sociedade (o diferencial)**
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
| Ponto de encontro | prédio selecionado + clique direito |
| Grupos | `Ctrl+1..9` cria · `1..9` seleciona (duas vezes centraliza) |
| Comandos do painel | letra no canto de cada botão (ex.: `Q` aldeão, `E` casa) |
| Centro da Vila / aldeão parado | `H` / `.` |
| Pausa / velocidade | `P` / `+` `-` (1x, 2x, 3x) |
| Câmera | bordas da tela, setas, botão do meio, roda = zoom, clique no minimapa |
| Centralizar seleção / dispensar | `Espaço` / `Del` |
| Revelar mapa (debug) | `F9` |

O painel **Objetivos** (canto superior esquerdo) sempre mostra o próximo passo.

## Estrutura

```
index.html, src/main.tsx   entrada (Vite + React)
src/core/                  dados do mundo: raças, facções, eventos (data.js), mapa (world.js), rng
src/rts/                   MOTOR RTS (JS puro, roda no Node)
  defs.js                  unidades, prédios, idades, pesquisas, recursos — balanceamento aqui
  sim.js                   simulação em tempo real: movimento, coleta, construção, combate, eventos
  ai.js                    IA: economia, idades, exército, ataques, diplomacia
  path.js                  A* e grade espacial
src/render/                canvas: mapa e unidades (rtsRender.js), sprites, cenas de duelo
src/ui/                    INTERFACE (React + TypeScript + Zustand)
  controller.ts            laço em tempo real, mouse/teclado, comandos
  components/              barra superior, painel inferior, objetivos, notificações, janelas
public/assets/             sua pixel art (veja public/assets/README.md)
tools/rts-sim.mjs          partida IA x IA sem navegador
```

## Sua pixel art

Hoje a arte é provisória, gerada por código. Coloque PNGs em `public/assets/` e liste em
`public/assets/manifest.json` (detalhes em `public/assets/README.md`). Prédios usam a chave
`bld_<tipo>` ou `bld_<raça>_<tipo>` (imagem de 16 px por tile: casa 32x32, quartel 48x48...).
