# Fato urgente

Algo aconteceu e o cliente precisa saber hoje: item entrou em pauta, foi retirado, pedido de vista, diretor saiu/entrou, consulta pública abriu com prazo curto.

**Entrada:** Pauta nova (Mac), resultado da reunião, DOU ou notícia oficial.

**Documentos desta etapa:**
- [Alerta pré-pauta](../pacote/alerta_pre_pauta.md)
- [Fato urgente (1 página)](../pacote/fato_urgente.md)

**Próximo passo:** Enviar no mesmo dia; registrar no Radar da semana.

**Preço de referência:** incluso no contrato

**Skills:** fato-urgente, alerta-pre-pauta

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
