# Aldeão — uma pasta por animação

```
parado/     unit_aldeao_<dir>.png              pose parada (1 imagem por direção)
andar/      unit_aldeao_andar_<dir>.png        tira pronta (quadros lado a lado)
atacar/     North_0001.png, East_0005.png...   quadros soltos, do jeito que o editor exporta
cortar/     (coloque aqui)                     derrubar árvore / arrancar mato
```

**Para adicionar uma animação:** crie (ou use) a pasta com o nome dela e solte os quadros
exportados direto lá dentro: `North_0001.png`, `North-East_0001.png`, `East_0001.png`,
`South-East_0001.png`, `South_0001.png`... O jogo monta a animação sozinho.

- **Direções:** mande pelo menos `North`, `North-East`, `East`, `South-East`, `South`; as outras
  (`South-West`, `West`, `North-West`) são espelhadas. Se mandar as 8, ele usa as 8.
- **Tamanho:** qualquer um (32, 40, 44, 48...). Quadros de tamanhos diferentes são alinhados pelo pé.
- **Cor do time:** pode mandar com o macacão azul — o jogo troca o azul pela cor de cada povo.
- **Pastas que o jogo já entende:**

| Pasta | Quando toca |
|---|---|
| `andar` | andando |
| `atacar` | lutando (o golpe acompanha o tempo do ataque) |
| `cortar` | cortando árvore ou arrancando mato |
| `minerar` | pedra, ouro, ferro |
| `coletar` | frutas, carne |
| `cultivar` | trabalhando na fazenda |
| `construir` | construindo ou consertando |

Depois de soltar os arquivos, recarregue a página (com o `npm run dev` rodando o manifesto
se atualiza sozinho).
