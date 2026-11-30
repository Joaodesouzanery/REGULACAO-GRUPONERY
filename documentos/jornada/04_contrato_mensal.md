# Contrato mensal

Pacote do mês por cliente + Radar toda semana + fato urgente no mesmo dia.

**Entrada:** Conversa mensal com o cliente (skill `consulta-mensal-cliente`) e processos atualizados.

**Documentos desta etapa:**
- Pacote mensal (4 PDFs + planilha)
- [Radar de Previsibilidade](../pacote/radar_previsibilidade.md)
- [Boletim mensal](../pacote/boletim_mensal.md)
- [Agenda e inteligência comparativa](../pacote/agenda_comparativa.md)

**Próximo passo:** Renovação; ampliar para mais processos/agências.

**Preço de referência:** piso Grupo Nery R$ 6–7 mil/mês; via Circle R$ 10–20 mil/mês

**Skills:** pacote-mensal, contratos, conformidade-entrega

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
