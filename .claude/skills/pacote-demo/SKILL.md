---
name: pacote-demo
description: Gera o pacote DEMO (Ouro) para um prospect de qualquer agência — Doc1 diretoria e mandatos + Raio-X, Doc2 temas mais votados do mês, Doc3 agenda e inteligência comparativa, Doc4 Radar + calendário, boletim mensal e alerta pré-pauta — todos com selo «DEMONSTRAÇÃO» na capa e no rodapé, com pipeline/pacote_demo.sh. Use quando pedirem «pacote demo», «demo Ouro» ou «os documentos de exemplo para a empresa X».
---
# Pacote DEMO (Ouro)

**Antes:** perguntar a marca (skill marca-relatorio: iris | circle | nery). Nada de `clientes/` vai ao git. Nunca atribuir motivo a diretor; sem nomes de advogados.

1. Pasta: `clientes/_prospeccao/<slug>/demo_pacote/` com
   - `empresa.json`: `{"nome": "X (DEMONSTRAÇÃO)", "aliases": [...], "agencias": ["aneel"], "logo": "...", "demo": true, "contato": "IRIS em parceria com Grupo Nery", "temas_consultoria": [{"titulo": "... (exemplo)", "regex": "...", "desde": "2023-01-01"}]}`
   - `radar.json`: `{"nome", "marca", "agencias", "temas": {ag: regex}, "empresas": {ag: regex}, "processos": {}, "emails": []}` (emails vazio: demo não dispara e-mail).
   - Nenhum dado de cliente (sem `processos.json`): os processos públicos aparecem como exemplo.
2. Gerar: `bash pipeline/pacote_demo.sh <slug> <ag> <AAAA-MM> <marca>` (ex.: `bash pipeline/pacote_demo.sh ons aneel 2026-11 iris`).
   Roda `relatorio_diretoria.py`, `monitoramento.py raio_x|agenda`, `temas_mes.py`, `radar.py <cfg.json> --saida`, `boletim.py`, `alerta_pauta.py`; junta em `demo_pacote/entrega/Doc1…Doc4, Boletim_mensal, Alerta_pre_pauta` e carimba com `pipeline/selo_demo.py`.
   Marca do parceiro: variáveis `MARCA_PARCEIRO`, `LOGO_PARCEIRO_B/P` (o script define).
3. Conferir (obrigatório, skill **checklist-documento**; nada é enviado antes): `pacote_demo.sh` já roda `pipeline/checar_documento.py --demo` e para com exit 1 se falhar; depois `auditar_falas.py` nos HTML; agentes **conferente-recorte**, **conferente-contagens**, **conferente-pessoas**, **auditor-respostas** e **conferente-final**; capa de cada PDF (revisor-visual). Qualquer GRAVE → corrigir no gerador e regerar. Catálogo: `docs/erros_documentos.md`.
4. Sem pauta publicada, o alerta usa o calendário + itens retirados/vista mais recentes (modelo).
