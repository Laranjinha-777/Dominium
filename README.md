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
node tools/sim.mjs 250 minha-semente 8 grande
```

## Como jogar (estilo Civilization)

- **Botão de ação** (canto inferior direito, ou `Enter`): sempre leva à próxima pendência — cidade
  sem produção, unidade sem ordens — e, quando não há nada, passa o turno. `Shift+Enter` passa
  o turno mesmo com pendências.
- **Unidades:** clique esquerdo seleciona, **clique direito move/ataca**. O painel no canto inferior
  esquerdo mostra retrato, força, vida, movimento e as ações. Depois de agir, o jogo pula sozinho
  para a próxima unidade.
- **Cidades:** os banners no mapa mostram população, o que está sendo produzido e em quantos turnos,
  com barras de crescimento e produção. Clicar abre a tela da cidade (abas *Treinar*, *Construir* e
  *Prédios*) e mostra o rendimento de cada tile em volta.
- **Notificações** aparecem acima do botão de ação; clicar leva até o lugar.
- Calendário: o turno 1 é 4000 a.C.

| Ação | Comando |
|---|---|
| Próxima ação / fim do turno | Enter |
| Encerrar turno mesmo assim | Shift+Enter |
| Pular unidade | Espaço |
| Próxima unidade | N |
| Fundar cidade | B |
| Fortificar | F |
| Dispensar | Del |
| Câmera | arrastar, WASD ou setas · roda = zoom · clique no minimapa |
| Revelar mapa (debug) | F9 |
| Pular cena | Espaço |
| Escolher golpe no duelo | 1 · 2 · 3 · 4 |

O **Conselheiro** (canto superior esquerdo) dá dicas de estratégia; o botão **?** explica o jogo.

## O que já existe

- **4 tamanhos de mapa** (até 128x80) e **até 11 rivais**.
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
