# Plano comercial com a Circle: jornada, Radar de Previsibilidade e novos clientes

*Atualizado em 30/11/2026. Uso interno. Retirada de pauta é sempre fato com fonte: nunca motivo pessoal ou ilícito atribuído a diretor (cláusula 8 do contrato de parceiro). Marca perguntada antes de cada documento.*

**Onde está cada coisa**
- Lista priorizada: `documentos/comercial/prospects_painel.xlsx` (`python3 pipeline/prospects_painel.py`).
- Guias por etapa: `documentos/jornada/`; guias por documento: `documentos/pacote/`.
- Imagens para redes: `documentos/marketing/stories/`.

## 1. Jornada (o que fazer em cada etapa)

| Etapa | O que fazer | Documento | Pronto? |
|---|---|---|---|
| 1. Abordagem | Contato direto ou pelo Marcelo | Demo de empresa (4 p.) ou demo de agência; stories do Radar | Sim |
| 2. Diagnóstico | Reunião de 30 min: ouvir as dores e pegar 2–3 processos | Relatório da empresa, dossiê de entidade ou de ativo, prévia completa | Sim |
| 3. Piloto (30–60 dias) | Monitorar os 2–3 processos reais | 8 blocos, Radar semanal, alerta pré-pauta, raio-X | Sim |
| 4. Contrato mensal | Rotina | Pacote mensal, Radar semanal, boletim | Sim |
| 5. Fato urgente | Pauta nova, retirada, vista, troca de diretor, consulta aberta | Fato urgente (1 página) ou alerta pré-pauta, no mesmo dia | Sim |
| 6. Ação da Circle | A Circle decide a via institucional | Fatos com fonte do Radar | — |

## 2. Radar de Previsibilidade: o serviço que abre a porta

Quatro sinais por empresa, toda semana:
1. **Retirada de pauta**, com a frase dita na sessão (link no minuto) e o histórico de retiradas do relator.
2. **Sucessão de diretoria**: mandato vencendo em 6 meses, vaga aberta com substituto, sabatina marcada (`data/sabatinas.json`). É a janela legítima de interlocução institucional, onde a Circle mais agrega.
3. **Prazo real × esperado** do processo, comparado a ≥ 20 casos parecidos.
4. **Consultas públicas abertas** no setor, com o prazo para contribuir.

- **Como roda:** sábado de manhã o Mac coleta (vídeos, pautas, calendário, consultas). No domingo ou na segunda o chat gera `python3 pipeline/radar.py <cliente>`, roda as conferências e envia.
- **Preço:** piso do Grupo Nery R$ 6–7 mil/mês por cliente; via Circle (concessionárias) R$ 10–20 mil/mês.
- **Post de lançamento:** `documentos/marketing/stories/radar/` (5 stories).

## 3. Metas e cadência

| Semana | Ação | Material | Meta |
|---|---|---|---|
| 1 | Top 15 da aba Prioridade (energia, portos, rodovias) | Dossiê de entidade ou demo + story do Radar | 15 envios |
| 1 | Post de lançamento do Radar (5 stories) | `stories/radar` | 1 série |
| 2 | Pelo Marcelo: 5–8 concessionárias que ele conhece (Motiva, Ecorodovias, Infraamerica, Vinci, aéreas) | Dossiê + Radar de exemplo | 3 reuniões |
| 2 | 15 escritórios de regulatório/infraestrutura | Relatório para escritório | 5 respostas |
| 3–4 | Associações (ABCR, ABTP, ANTF, ABDIB, Abrate) | Demo de agência | 2 reuniões |
| Contínuo | Um story por semana: agência, setor ou sinal | `post_story.py` | 4 por mês |

Funil-alvo por mês: 15 envios → 5 reuniões → 1–2 pilotos → 1 contrato. Registre tudo na aba Cadência; a data vencida fica vermelha.

## 4. Situação por empresa-alvo (pontos da aba Prioridade)

| Grupo | Agência | Material pronto | Falta |
|---|---|---|---|
| Energia (Neoenergia, Energisa, Copel, Axia) | ANEEL | Base até 17/11/2026; dossiê de entidade testado | Whisper das RPO 24ª e 25ª de 2026 |
| Portos (CS Portos, Santos Brasil, Portos RS) | ANTAQ | Pacote completo, Radar | — |
| Rodovias (Motiva, Ecorodovias, Arteris, Vinci) | ANTT | Base madura | Pauta e calendário da ANTT pelo Mac |
| Aeroportos e aéreas | ANAC | 191 de 203 reuniões com texto | Lista histórica de diretores e análise |
| Petróleo e gás; saneamento | ANP, ANA | 239/245 e 160/166 com texto | Diretores, lote teste e conferência cega |
| Escritórios | várias | Relatório para escritório | — |
