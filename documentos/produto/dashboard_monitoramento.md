# Dashboard de Monitoramento de Processos Regulatórios (proposta de produto · Circle e IRIS)

*30/11/2026. Conceito: deixar de só coletar processos e passar a ter inteligência. O painel mostra o que está acontecendo, quem conduz, quanto deve levar, os próximos passos e como a agência decidiu em casos parecidos.*

**Três camadas:** MONITORAR (processos, reuniões, pautas, movimentações) → ANALISAR (histórico, prazos, responsáveis, similares) → ANTECIPAR (próximos passos, prazo provável, riscos, possíveis inconsistências).

## 1. Os 8 blocos e o que já temos

| Bloco | O que mostra | Já existe (script/dado) | Falta |
|---|---|---|---|
| 1. Visão geral | Processos por agência e área, status, tempo de tramitação, previsão, alertas | `processos.json` do cliente, `prazos.py`, `radar.py` (alertas) | Movimentação SEI automática por processo |
| 2. Mapeamento do processo | Linha do tempo, decisões, área responsável, etapa atual e próximas | `raio_x.py`, itens e votos da base (cada sessão que tratou o processo) | Etapas internas do SEI (antes de chegar à diretoria) |
| 3. Inteligência de prazo | Tempo médio de ≥ 20 casos parecidos, estimativa, acima/abaixo do normal | `prazos.py` (mediana, faixa, n), `analista-prazos` | — |
| 4. Agenda regulatória | Calendário, pautas, aviso por e-mail, link da pauta, resultado | `pautas.py`, `pautas_mac.py`, `calendario.json`, `alerta_pauta.py`, tarefas agendadas | E-mail: falta o conector Gmail; pauta e calendário da ANTT dependem do Mac |
| 5. Inteligência sobre agências | Diretores e superintendentes (foto, currículo, mandato), atuação, quem é quem | `data/<ag>/dirigentes/`, `superintendentes.json`, `diretorias_hoje.md`, `consulta.py perfil` | Superintendentes completos de ANP, ANA e ANAC |
| 6. Busca e banco de dados | Busca por processo, empresa, agência, tema ou responsável; ≥ 3 anos | `consulta.py busca/trecho`, `regulacao.db` (2018+), exportações CSV/XLSX | Interface web de busca |
| 7. Inteligência comparativa | Casos anteriores, padrões, possíveis contradições, justificativas | `similares.py`, `detector-contradicao`, `mapa_tema.py`, `previsao.py` (com backtest) | — |
| 8. Visão do cliente | Painel por cliente: processos, etapa, marcos, prazo, responsáveis, alertas | `monitor_8blocos.py`, `dashboard.py` (por cliente), Radar | Login por cliente (painel privado) |

**Resumo honesto:** cerca de 80% dos dados e da inteligência já existem e saem hoje em PDF semanal ou mensal. Para virar painel ao vivo faltam três coisas:
1. Interface web com login por cliente.
2. Movimentação SEI por processo. Vem do cliente ou de consulta pública ao SEI pelo Mac, sem contornar CAPTCHA.
3. E-mail automático pelo conector Gmail.

## 2. Versões

| | Circle | IRIS |
|---|---|---|
| Público | Concessionárias e empresas reguladas (relações institucionais) | Clientes da IRIS (inteligência e governo) |
| Ênfase | Bloco 5 (quem decide e sucessão) e Radar | Blocos 3, 6 e 7 (prazo, busca, comparativa) |
| Entrega | PDF semanal + painel por cliente | Painel multiagência + exportações |
| Marca | Circle + Grupo Nery | IRIS + Grupo Nery |

## 3. Fases

1. **Já (PDF):** Radar semanal + pacote mensal = blocos 1 a 8 em documento.
2. **Protótipo (2–3 semanas):** `dashboard_geral.py` ganha uma aba por cliente, a partir de `data/radar/<cliente>.json`, com as 3 camadas; é HTML estático, privado, gerado a cada sábado.
3. **Produto (6–8 semanas):** web com login, busca e alertas por e-mail; SEI por processo informado pelo cliente.

## 4. Preço de referência

- Monitoramento em PDF: piso Grupo Nery R$ 6–7 mil/mês; via Circle R$ 10–20 mil/mês.
- Painel por cliente: acima do PDF, a definir com os parceiros depois do protótipo.

Regras de sempre: só fonte pública ou informada pelo cliente; previsão rotulada como estimativa, com n e backtest; nunca atribuir motivo a diretor; dado de cliente fora do GitHub.
