# Abordagem

Primeiro contato com empresa, escritório ou associação: mostrar em 4 páginas o que a diretoria decidiu sobre o setor ou a própria empresa, só com dado público.

**Entrada:** Lista de prospects priorizada (`documentos/comercial/prospects.xlsx`, aba Prioridade).

**Documentos desta etapa:**
- Demo de empresa
- [Demo de agência](../pacote/demo_agencia.md)
- [Stories e posts](../pacote/stories_posts.md)
- E-mails da cadência

**Próximo passo:** Agendar reunião de 30 min para o diagnóstico.

**Preço de referência:** gratuito

**Skills:** proposta-comercial, demo-prospect, post-setor

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
