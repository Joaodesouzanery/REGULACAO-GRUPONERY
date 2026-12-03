---
name: entrega-em-rodadas
description: Roteiro de conferência de documentos em até 3–4 rodadas PEQUENAS (não uma rodada gigante e não 6): R1 teste grátis + 3 conferentes; R2 correção nos geradores + reconferência só dos graves; R3 fechamento com conferente-final e auditor-respostas; R4 só se sobrar grave. Use ao gerar dossiê, pacote ou relatório.
---
# Entrega em rodadas pequenas (decisão do usuário, 03/12/2026)
- **R1** gerar → `checar_documento.py` e `auditar_falas.py` (sem IA) → `conferente-recorte`, `conferente-contagens`, `conferente-pessoas` (1 por documento).
- **R2** 1 corretor mexe **nos geradores** (nunca à mão no PDF) → reconferência só dos graves da R1 (1 conferente por documento).
- **R3** `conferente-final` + `auditor-respostas` por documento, só com zero grave da R2.
- **R4** só se sobrar grave real. Máximo 4 rodadas. Diga agentes e tokens antes de cada rodada (meta ≤ 0,5 M tokens).
- Cada achado vira regra em `docs/erros_documentos.md` e, se der, teste em `checar_documento.py`.
- Enviar ao usuário **só PDFs finais**. Dossiê de setor (ex.: Copa Energia): nunca rotular «é parte» item em que a empresa não é nomeada.
