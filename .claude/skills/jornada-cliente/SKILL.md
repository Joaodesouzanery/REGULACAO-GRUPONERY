---
name: jornada-cliente
description: Roteiro do cliente de ponta a ponta — Abordagem → Diagnóstico → Piloto (2–3 processos) → Contrato mensal → Fato urgente — dizendo em cada etapa qual documento gerar, com que comando, e qual o próximo passo. Use quando o usuário falar de um cliente ou prospect («o que mando para a empresa X?», «fechamos piloto», «cliente pediu monitoramento contínuo»).
---
# Jornada do cliente

Guias em `documentos/jornada/` (uma página por etapa) e `documentos/pacote/` (uma página por documento), gerados por `python3 pipeline/guias_documentos.py`. **Mudou um gerador? Edite as tabelas desse script e rode-o de novo.**

1. Descubra a etapa do cliente (pergunte se não estiver claro).
2. Abra o guia da etapa e siga a lista de documentos dela.
3. **Pergunte a marca** antes de gerar (skill `marca-relatorio`).
4. Gere, rode as conferências (`auditar_falas.py`, `auditor-respostas`, `conferente-final`) e envie.
5. Diga ao usuário o próximo passo da etapa.

Cliente que pediu **monitoramento contínuo**: etapa 03 (piloto) ou 04 (contrato). Crie `data/radar/<slug>.json`, rode `radar.py` toda semana depois da coleta de sábado e use `fato-urgente` para o que não pode esperar.
