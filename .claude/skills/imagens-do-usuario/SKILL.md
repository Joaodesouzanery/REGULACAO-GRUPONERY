---
name: imagens-do-usuario
description: Toda imagem que o usuário manda no chat (logo, foto de rosto oficial, referência de design) vai para o GitHub na hora, no formato original, com uma cópia sem fundo (pipeline/tirar_fundo.py). Use sempre que chegar imagem no chat, antes de gerar qualquer documento que a use.
---
# Imagens do usuário → repositório (regra permanente, 03/12/2026)

1. A imagem recebida está em disco: `/tmp/claude-0/.../images/NN.ext` (o caminho aparece no texto da mensagem). **Não peça para o usuário salvar.**
2. Copie **no formato original, sem recomprimir**: logos em `docs/marca/clientes/<slug>.<ext>`; referências de design em `docs/referencias/<slug>.<ext>`.
3. **Tire o fundo sempre:** `python3 pipeline/tirar_fundo.py docs/marca/clientes/<slug>.<ext>` gera duas versões transparentes e recortadas: `<slug>_semfundo.png` (colorida, para as páginas claras) e `<slug>_claro.png` (para a CAPA escura: pixels de pouco contraste sobre o azul #003B4C viram branco; o que já contrasta, como o laranja da Copa, fica). Logo CLARO sobre fundo sólido de cor (ex.: Axia, branco sobre azul): `--solido` gera `<slug>_cor.png` (a marca na cor do fundo) e `<slug>_claro.png`. Logo pequena (< 800 px) ou serrilhada é **reconstruída sozinha** (`--reconstruir`: amplia 4×, separa a cor da marca do texto, texto sólido). O script chama `pipeline/checar_logo.py`, que grava `<arquivo>_folha.png` (logo sobre branco e sobre azul): **abra essa imagem e olhe antes de usar**; GRAVE = não usar. `design.capa()` e `design.tecnica()` escolhem sozinhos a versão (`design.logo_par`); **não existe mais caixa branca atrás de logo**: `checar_documento.py` acusa logo com fundo opaco ou capa com `.lcli` branco (fallback quando falta a `_claro.png`).
4. Só serve para fundo liso. Foto de pessoa com fundo complexo: avise e peça imagem melhor. Nunca desenhe logo em texto.
5. **Privacidade (repo público):** sobem apenas logos, retratos oficiais e referências de design. Captura de tela do Mac, terminal ou relatório de cliente **não sobe** (fica fora do git; ver `.gitignore`).
6. Duas imagens idênticas (`cmp`) → versione uma só.
7. Commit com `git add docs/marca docs/referencias`; push no branch de trabalho.
