# Dashboard DEMO: roteiro de apresentação (Circle, IRIS e Grupo Nery)

**Arquivos** (abrem no navegador, sem internet):

| Marca | Arquivo |
|---|---|
| Grupo Nery | `documentos/dashboard/demo/index.html` |
| Circle + Grupo Nery | `documentos/dashboard/demo/index_circle.html` |
| IRIS + Grupo Nery | `documentos/dashboard/demo/index_iris.html` |

**Gerar de novo:** `python3 pipeline/dashboard_demo.py [--parceiro circle|iris]`. O modelo da página fica em `pipeline/dashboard_demo.html`.

**Dados:** reuniões públicas reais da diretoria da ANTT sobre um grupo concessionário de rodovias. Os nomes das concessionárias viram «Concessionária Exemplo A, B…» e os números de processo viram «Processo 01, 02…». Nenhum dado de cliente. Antes de apresentar, confira que nenhum nome real escapou: `grep -ci "eco" documentos/dashboard/demo/index.html` deve dar 0 nos nomes da empresa.

**Conceito:** transformar o acompanhamento regulatório de coleta de processos em inteligência. O painel mostra o que está acontecendo, quem conduz, quanto deve levar, os próximos passos e como a agência decidiu em casos parecidos.

**Três camadas** (no topo da tela): MONITORAR → ANALISAR → ANTECIPAR.

## Roteiro de 10 minutos

| Aba | Camada | O que mostrar | Frase-chave | De onde vem o dado |
|---|---|---|---|---|
| 1. Visão geral | Monitorar | Indicadores (processos, sessões, última movimentação), alertas e lista dos processos, mais recentes primeiro | «Em 10 segundos você sabe o que mudou na semana.» | Reuniões públicas da diretoria, pautas, Diário Oficial |
| 2. Mapeamento do processo | Monitorar | Clique num processo: linha do tempo, sessão a sessão, resultado, relator e o voto de cada diretor com a frase dita e o link para o minuto do vídeo | «Não é resumo: é a prova, no minuto.» | Vídeo e transcrição da sessão |
| 3. Inteligência de prazo | Analisar | Faixa típica de casos parecidos, mediana e onde o processo está | «Seu processo está dentro ou fora do normal?» | Processos do mesmo tema com mais de uma sessão |
| 4. Agenda regulatória | Antecipar | Calendário oficial, pauta publicada, ligação reunião ↔ processo | «No dia em que a pauta sai, você recebe o alerta.» | Calendário e pautas oficiais |
| 5. Inteligência sobre a agência | Analisar | Diretoria (Diretor-Geral primeiro), foto, mandato, ato no DOU, quantas vezes relatou, divergiu e pediu vista | «Quem decide e como tem decidido.» | Senado, DOU, votos registrados |
| 6. Busca e banco de dados | Analisar | Buscar «reequilíbrio» ou «pedágio»: 3 anos de decisões com link | «Todo o histórico, pesquisável.» | Base de decisões (3 anos na demo; 2018+ no produto) |
| 7. Inteligência comparativa | Antecipar | Casos parecidos de outras empresas, unânimes ou com divergência | «Como a agência decidiu antes em casos iguais ao seu.» | Busca por similaridade de assunto |
| 8. Visão do cliente | Antecipar | Os 4 sinais do Radar (retirada, sucessão, prazo, consultas) e os processos sem decisão final | «O que pode mudar o seu processo nas próximas semanas.» | Radar de Previsibilidade |

## O que é demo e o que é produto

| Item | Na demo | No produto |
|---|---|---|
| Dados | Uma agência (ANTT), um grupo, dados públicos | Até 12 agências, processos do cliente (SEI informado pelo cliente) |
| Atualização | Gerada na hora | Toda semana (sábado) e no mesmo dia quando sai pauta |
| Alertas | Na tela | E-mail e fato urgente de 1 página |
| Acesso | Arquivo HTML | Login por cliente |
| Consultas públicas | Texto de exemplo | Lista real com prazo de contribuição |

## Cuidados ao apresentar
- Prazos e placares são **estimativas** com base em casos passados; diga isso.
- Retirada de pauta é **fato com fonte**, nunca motivo atribuído a diretor.
- Não explique o método de coleta (vídeo, legenda, IA). Diga «reuniões públicas da diretoria».
- Proposta, preço e fases: `documentos/produto/dashboard_monitoramento.md`.
