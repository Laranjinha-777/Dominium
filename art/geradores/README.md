# Geradores de sprites

Scripts em Python (Pillow + NumPy) que desenham os sprites do jogo. Os PNGs prontos que o jogo usa ficam em `public/assets`; aqui fica o que gera esses PNGs.

| Pasta | O que gera | Como rodar |
|---|---|---|
| `predios/` | Prédios dos humanos e dos Demônios (tiras de 8 quadros, cada quadro com largura de tamanho × 32 px) | ver abaixo |
| `tropas/` | Batedor, Lanceiro e Arqueiro romanos (rig, cavalo, cabeças, animações) | módulos importados uns pelos outros |
| `tropas/dados/` | Dados intermediários das tropas (`.pkl`) e a exportação para o jogo | `python export_troops.py` |
| `aldeao/` | Aldeão: trabalho, corte, açougue, morte, guerreiro tribal | `vil_work.py` pede `BASE PREVIA` na linha de comando |
| `natureza/` | Carvalho, conífera, carcaças, cervo morrendo, cavalo-fonte | um script por elemento |

## Prédios

Rodar dentro de `predios/`. O primeiro argumento é a pasta de saída; para pôr no jogo, copie os PNGs para `public/assets/predios/`.

```
python bld_v2.py SAIDA casa centro moinho quartel
python bld_v3.py SAIDA                  # serraria
python bld_mine4.py SAIDA               # mineracao
python bld_chefatura2.py SAIDA          # arquearia, estabulo
python bld_chefatura4.py SAIDA          # torre, templo, ferraria, biblioteca
python bld_demonios_horda.py SAIDA      # Demônios sem Deus (Horda), Tribal
python bld_demonios_horda_chef.py SAIDA # Horda, Chefatura e Altar Profano
python bld_demonios_arnylke.py SAIDA    # os 13 prédios de cada Deus; idem _vastrak, _azkhem, _ashaeloth
python prev.py SAIDA nome1 nome2 ...    # prévia lado a lado (GIF)

# conferência
python previa_rotulada.py PREVIA 4 a.png=Casa b.png=Templo  # PNG e GIF com rótulos
python quadros.py FOLHA.png 4 a.png 0 96                    # os 8 quadros lado a lado
python confere_cor_time.py PASTA                            # acha cor de time fora do tom (ficaria rosa no jogo)
```

- `iso.py` tem o renderizador isométrico.
- `bld_all.py` tem os objetos de cenário (poste, barril, saco, paliçada…).
- `bld_chefatura.py` e `bld_chefatura3.py` são versões anteriores, mas as finais importam ajudantes delas.

Em 10/12/2026, os 12 prédios gerados daqui saíram idênticos, pixel por pixel, aos do jogo. Em 17/12/2026, o mesmo vale para os 65 dos Demônios.

## Tropas

- `export_troops.py` lê `troops_final.pkl` e grava o Lanceiro e o Arqueiro em `public/assets/unidades/humanos_*`. Isso sobrescreve os arquivos do jogo.
- Em 10/12/2026, os 40 PNGs saíram idênticos aos do jogo.
- O Batedor está em `tropas/dados/batedor_{idle,walk,atk,death}_8dir.pkl`.
  - Esses arquivos são gravados por `tropas/anim_gif.py`, `atk_gif.py` e `death_gif.py`, a partir de `batedor_dirs.py`, `batedor_atk_dirs.py` e `batedor_death_dirs.py`.
  - Os quadros batem com os PNGs do jogo. Só o RGB dos pixels 100% transparentes é diferente, e isso não aparece.
  - Para virar as tiras PNG, um comando avulso só juntou lado a lado os quadros de cada direção, sem espelhar e sem margem.

Os caminhos dentro dos scripts são absolutos (`C:/Users/Usuario/Dominium/...`). Se o repositório mudar de lugar, troque esse prefixo.
