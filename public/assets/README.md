# Sua pixel art

Hoje o jogo desenha arte provisória por código. Para trocar por arte sua:

1. Salve o PNG **16x16** nesta pasta (`assets/`) com um dos nomes abaixo.
2. Adicione o nome (sem `.png`) em `assets/manifest.json`, por exemplo:
   ```json
   ["terrain_planicie", "unit_vampiros_guerreiro", "city_2"]
   ```
3. Recarregue a página. Tudo que estiver no manifesto substitui o provisório.

O jogo procura do mais específico para o mais genérico:

| O quê | Nomes aceitos (em ordem) |
|---|---|
| Terreno | `terrain_<terreno>_<variante 0-3>`, `terrain_<terreno>` |
| Recurso (ícone 7x7) | `res_<recurso>` |
| Cidade | `city_<raça>_<era 0-4>`, `city_<era>` |
| Unidade | `unit_<raça>_<tipo>`, `unit_<tipo>` |

- **Terrenos:** `agua`, `planicie`, `floresta`, `colina`, `montanha`, `deserto`, `pantano`
- **Recursos:** `trigo`, `caca`, `madeira`, `pedra`, `peixe`, `ferro`, `cavalos`, `ouro`, `cristal`, `obsidiana`, `veu`
- **Raças:** `humanos`, `vampiros`, `demonios`, `bestiais`, `goblins`
- **Eras:** 0 Tribal, 1 Chefatura, 2 Reino, 3 Império, 4 Metrópole
- **Unidades:** `guerreiro`, `lanceiro`, `soldado`, `cavaleiro`, `veterano`, `legiao`, `elite`, `colono`, `agente`

Obs.: a arte provisória pinta as unidades e cidades com a cor de cada civilização. A arte externa
não é recolorida; a cor do dono aparece no círculo sob a unidade e na borda do território. Se
quiser recolorir automaticamente (ex.: uma cor "chave" vira a cor da civ), dá pra adicionar depois.
