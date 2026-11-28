---
name: ordem-diretoria
description: Ordem fixa da diretoria em qualquer documento, tabela ou ficha — Diretor-Geral (ou Diretor-Presidente) primeiro, depois titulares por início de mandato, substitutos por último. Use sempre que listar diretores (relatórios, dossiês, radar, quadro de votos).
---
# Ordem da diretoria
- Use `design.ordem_diretoria(nomes, mandatos)` (lê `data/<ag>/mandatos.json`): DG primeiro; titulares pela data de início; substitutos (e quem não tem mandato vigente na base) por último.
- Nunca ordene por número de votos ou alfabeto em lista de diretoria.
- Cargo exibido só com fonte; designação sem fonte (ex.: «substituta do DG») não aparece no documento — fica em `nota_cargo`.
