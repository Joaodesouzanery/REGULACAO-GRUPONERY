# Diagnóstico

Reunião com o cliente + documento que mostra a exposição regulatória dele: processos em pauta, diretoria que decide, prazos, retiradas, precedentes.

**Entrada:** Nome, aliases e CNPJ da empresa; agências de interesse; processos que o cliente já sabe que tem.

**Documentos desta etapa:**
- [Relatório da empresa](../pacote/relatorio_empresa.md)
- Dossiê de entidade
- Dossiê de ativo
- Relatório para escritório

**Próximo passo:** Escolher 2 a 3 processos para o piloto.

**Preço de referência:** gratuito ou prévia (`previa_completa.py`)

**Skills:** relatorio-empresa, relatorio-escritorio

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
