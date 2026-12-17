# Arte do jogo

Tudo que está aqui (em qualquer subpasta) é carregado sozinho: o Vite gera o `manifest.json`.
A **pasta é só organização** — o jogo procura cada sprite pelo **nome do arquivo**.

```
terreno/            terrain_<tipo>_00.png ...      chão isométrico 32x32
recursos/           res_ouro_00.png ...            jazidas
decoracao/          decor_flor_00.png ...          enfeites
efeitos/            fx_brilho_agua_00.png ...      brilhos e efeitos
predios/            bld_<facção|raça>_<tipo>.png (tira de 8 quadros), bld_<tipo>.png, bld_fazenda_solo_00.png ...
unidades/aldeao/    unit_aldeao_<dir>.png (parado), unit_aldeao_andar_<dir>.png (tira)
animais/lobo/       unit_lobo_<parado|correr|atacar|morrer|uivar>_<dir>.png
animais/cervo/      unit_cervo_<parado|andar|correr|morrer|sumir>_<dir>.png
arvores/            arvore_balanco_a/b, arvore_golpe_1..3, arvore_queda, arvore_tronco
```

- **Variações:** nomes com `_00`, `_01`... viram variações sorteadas por tile.
- **Animações:** uma tira horizontal por animação e direção, quadros quadrados lado a lado.
  O pé é a última linha com pixel. Direções: `n ne e se s sw w nw`; o que faltar é espelhado
  ou usa a diagonal mais perto.
- **Prédios:** o jogo procura `bld_<facção>_<tipo>`, depois `bld_<raça>_<tipo>`, depois `bld_<tipo>`. Os Demônios usam
  `bld_demonios_*` (Horda) e trocam tudo quando escolhem um Deus: `bld_arnylke_*`, `bld_vastrak_*`, `bld_azkhem_*`, `bld_ashaeloth_*`.
- **Cor do time:** pinte as partes do time com `#FF80FF` `#FF00FF` `#B000B0` `#600060`.
- Os pacotes originais (folhas grandes, versões sem sombra, GIFs) ficam em `art/fontes/`, fora do jogo.
