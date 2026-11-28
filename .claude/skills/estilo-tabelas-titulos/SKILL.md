---
name: estilo-tabelas-titulos
description: Padrão visual de tabelas, títulos e fotos em todos os PDFs (design.py) — cabeçalho azul-claro, linhas alternadas, respiro e espaço depois da tabela; título com número da seção em pílula e fio lilás; subtítulo com barra lilás; fotos e degradês «assados» em JPEG (nunca transparência/filtro CSS, que deixa rosa em alguns leitores). Use ao criar ou mexer em qualquer gerador de PDF.
---
# Tabelas, títulos e fotos
**Tabelas (`d.tabela`)**: cabeçalho fundo #E6EEF5, texto azul, fio azul de 2 px; linhas alternadas #F4F7FA; célula 6×8 px; margem de 0,22 pol depois da tabela. Números à direita quando a coluna for só número. Não empilhar tabela + texto sem esse espaço.
**Títulos (`d.tecnica`)**: a seção começa com número («02 · …») → vira pílula azul antes do título; fio lilás de 2 px embaixo. Subtítulos `<h3>` dentro da página: versalete azul 10,5 pt com barra lilás à esquerda.
**Fotos**: capa, divisor e encerramento usam `d.assada(...)` (foto + degradê/véu já aplicados em JPEG). Proibido no CSS: `opacity`, `filter`, gradiente com `rgba(...,0)` sobre foto — alguns leitores de PDF (Preview/Chrome) mostram rosa. Retratos sem filtro.
**Conferir**: `densidade()` sem estouro (aviso de até ~0,05 pol é tolerável); abrir o PDF em pdftoppm e no Chromium.
