# Piloto (2–3 processos monitorados)

30 a 60 dias acompanhando 2–3 processos do cliente nos 8 blocos, com Radar semanal e alerta pré-pauta.

**Entrada:** `clientes/<x>/<pasta>/processos.json` (nº do processo, fonte, sigiloso) e `data/radar/<slug>.json`.

**Documentos desta etapa:**
- [Monitoramento 8 blocos](../pacote/monitoramento_8_blocos.md)
- [Radar de Previsibilidade](../pacote/radar_previsibilidade.md)
- [Alerta pré-pauta](../pacote/alerta_pre_pauta.md)
- [Raio-X dos processos](../pacote/raio_x_processos.md)

**Próximo passo:** Reunião de resultado: o que o cliente soube antes, com prova. Proposta do contrato mensal.

**Preço de referência:** R$ 6–7 mil (direto) ou via parceiro

**Skills:** monitoramento-8-blocos, monitoramento-continuo, alerta-pre-pauta

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
