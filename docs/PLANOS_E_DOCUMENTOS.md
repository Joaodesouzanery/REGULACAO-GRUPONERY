# Planos (cotas), documentos e valores

Gerado por `python3 pipeline/tabela_planos.py` em 18/12/2026, a partir de `pipeline/proposta_pacotes_docx.py` (PACOTES, ADDON, EXTRAS, DOCS, SEMANAS) e `docs/PRODUTO_COTAS_DOCUMENTOS.md`.
Valores: **cotas Bronze/Prata/Ouro/Platinum** (decisão do usuário em 18/12/2026). As tabelas «Monitor/Inteligência/Estratégico» (`documentos/comercial/precos.md`) e «Essencial/Profissional/Completo» (`documentos/produto/modelo_comercial.md`) ficam como histórico.

## 1. Os planos

| Plano | Processos | Agências | Valor mensal | Por processo | Por agência | Mapeamento inicial (mês 1) | Documentos por mês* |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Bronze** | 5 | 3 | R$ 2.150 | R$ 430 | R$ 717 | R$ 750 (5 × R$ 150) | 8 |
| **Prata** | 10 | 6 | R$ 3.500 | R$ 350 | R$ 583 | R$ 1.500 (10 × R$ 150) | 11 |
| **Ouro** | 15 | 8 | R$ 5.000 | R$ 333 | R$ 625 | R$ 2.250 (15 × R$ 150) | 12 |
| **Platinum** | 25 | 10 | R$ 5.650 | R$ 226 | R$ 565 | R$ 3.750 (25 × R$ 150) | 12 |

\* Conta cada documento de cada semana (Radar semanal, por exemplo, conta 4); o boletim e o alerta pré-pauta (≈ 4 por mês quando ocorre) ficam à parte. Ouro e Platinum aceitam agências estaduais dentro do limite de agências.

## 2. Add-ons (preço de cada item a mais)

| Add-on | Bronze | Prata | Ouro | Platinum |
|---|---:|---:|---:|---:|
| + 1 processo monitorado | R$ 260 | R$ 210 | R$ 190 | R$ 140 |
| + 1 agência federal | R$ 430 | R$ 350 | R$ 330 | R$ 300 |
| + 1 agência estadual | R$ 350 | R$ 280 | R$ 260 | R$ 240 |

### Itens avulsos

| Item | Valor |
|---|---|
| Mapeamento inicial de um processo (histórico, linha do tempo e casos parecidos) | R$ 150 por processo, uma vez |
| Boletim mensal: resposta a 5 perguntas do associado | R$ 650/mês |
| Radar de Previsibilidade semanal no Bronze | R$ 500/mês |
| Fato urgente de 1 página, no mesmo dia | R$ 450/mês |
| Dossiê de empresa ou ativo avulso | R$ 2.800 |

## 3. O que cada plano entrega, semana a semana

### Bronze · 5 processos · 3 agências · R$ 2.150/mês

| Quando | Documentos |
|---|---|
| Semana 1 | Diretoria e mandatos + Raio-X dos processos |
| Semana 2 | Temas mais votados + atualização dos Raio-X |
| Semana 3 | Agenda e inteligência comparativa |
| Semana 4 | Decisões do tema + Calendário + Raio-X |

### Prata · 10 processos · 6 agências · R$ 3.500/mês

| Quando | Documentos |
|---|---|
| Semana 1 | Radar + Diretoria e mandatos + Raio-X |
| Semana 2 | Radar + Temas mais votados + Raio-X |
| Semana 3 | Radar + Agenda e inteligência comparativa |
| Semana 4 | Radar + Decisões do tema + Calendário |
| Quando ocorre | Alerta pré-pauta |

### Ouro · 15 processos · 8 agências · R$ 5.000/mês

| Quando | Documentos |
|---|---|
| Semana 1 | Radar + Diretoria e mandatos + Raio-X |
| Semana 2 | Radar + Temas mais votados + Agenda e inteligência comparativa |
| Semana 3 | Radar + Raio-X |
| Semana 4 | Radar + Calendário + Agências estaduais |
| Mensal | Boletim mensal (5 perguntas) |
| Quando ocorre | Alerta pré-pauta |

### Platinum · 25 processos · 10 agências · R$ 5.650/mês

| Quando | Documentos |
|---|---|
| Semana 1 | Radar + Diretoria e mandatos + Monitoramento em 8 blocos |
| Semana 2 | Radar + Temas mais votados + Agenda e inteligência comparativa |
| Semana 3 | Radar + Raio-X |
| Semana 4 | Radar + Calendário + Agências estaduais |
| Mensal | Boletim mensal (5 perguntas) |
| Quando ocorre | Alerta pré-pauta e Fato urgente |

## 4. Documentos: conteúdo, gerador e estado

| Documento | Gerador | Estado | O que traz |
|---|---|---|---|
| Diretoria e mandatos | `relatorio_diretoria.py` | pronto | diretor-geral primeiro; foto, formação e minibio de cada diretor; início, fim de mandato e ato no Diário Oficial; cadeiras vagas e substitutos; mandatos que vencem em 6 meses; superintendentes onde a agência publica; votos, relatorias e vistas de cada diretor no tema do cliente |
| Raio-X do processo (1 página por processo) | `monitoramento.py raio_x` | pronto | linha do tempo sessão a sessão; etapa atual e próxima; relator e voto de cada diretor, com fala literal e link no minuto; prazo do processo × mediana de ≥ 20 casos parecidos (com n e faixa); retiradas e vistas com o motivo dito na sessão; condicionantes com prazo; o que observar na próxima reunião |
| Temas mais votados do mês | `temas_mes.py` | pronto | ranking por tema, com contagem; 3 decisões de destaque por agência (relator, resultado, quem divergiu, link no minuto); relatores mais ativos; retiradas e vistas do mês |
| Agenda e inteligência comparativa | `agenda_comparativa.py` | pronto | próximas pautas e quais itens tocam os processos do cliente; casos parecidos anteriores, com o voto de cada diretor; padrões de decisão da agência; possíveis contradições, como inferência, com as duas justificativas lado a lado |
| Radar de Previsibilidade (4 sinais) | `radar.py` | a portar (1 → 7 páginas) | retirada de pauta, com a frase dita na sessão e o histórico do relator; sucessão de diretoria: mandatos vencendo, vagas, sabatinas marcadas; prazo real × esperado de cada processo; consultas públicas abertas no setor, com o prazo para contribuir |
| Decisões do tema | `pacote_votos.py` | a portar para design.py | o que foi decidido no mês no tema do cliente, por relator; voto de cada diretor, justificativa e link no minuto |
| Calendário | `radar.py / calendário` | pronto | reuniões previstas do mês seguinte e pautas já publicadas |
| Agências estaduais | `a criar` | a criar (ARTESP: 7 mandatos, sem coleta) | atos do Diário Oficial do Estado, pautas e atas (sem voto por diretor) |
| Boletim mensal (5 perguntas) | `boletim.py` | pronto | cada pergunta respondida com decisão, voto, fala literal e link no minuto; taxa de conferência da base |
| Alerta pré-pauta (1 página) | `alerta_pauta.py` | a portar (Diretor-Geral primeiro) | item na pauta, relator, como cada diretor votou em casos parecidos; previsão como inferência, com o backtest; próximo passo |
| Monitoramento em 8 blocos | `monitor_8blocos.py` | a portar | visão geral, mapeamento, prazo, agenda, agência, busca, comparativa e visão do cliente, por processo |
| Fato urgente (1 página) | `skill fato-urgente` | pronto (manual) | o que aconteceu, por que importa, o que fazer, evidência com minuto ou ato do DOU |

## 5. Quantos documentos de cada tipo por mês

| Documento | Bronze | Prata | Ouro | Platinum |
|---|---:|---:|---:|---:|
| Diretoria e mandatos | 1 | 1 | 1 | 1 |
| Raio-X | 3 | 2 | 2 | 1 |
| Temas mais votados | 1 | 1 | 1 | 1 |
| Agenda e inteligência comparativa | 1 | 1 | 1 | 1 |
| Decisões do tema | 1 | 1 | 0 | 0 |
| Calendário | 1 | 1 | 1 | 1 |
| Radar | 0 | 4 | 4 | 4 |
| Agências estaduais | 0 | 0 | 1 | 1 |
| Boletim mensal | 0 | 0 | 1 | 1 |
| Monitoramento em 8 blocos | 0 | 0 | 0 | 1 |
| **Total** | **8** | **11** | **12** | **12** |

Boletim mensal (5 perguntas): Ouro e Platinum no plano; add-on R$ 650/mês nos demais. Alerta pré-pauta: Prata, Ouro e Platinum «quando ocorre». Fato urgente: add-on R$ 450/mês (Platinum: quando ocorre).

## 6. Semana de trabalho (rotina)

| Dia | O que fazer |
|---|---|
| **Sábado** | Mac coleta (`bash pipeline/monitorar.sh`: pautas, consultas, vídeos novos das 12 agências, legendas); `git push`. Depois, no chat: «rodei o sábado». |
| **Sábado/domingo** | Análise das reuniões novas (`analise-lote`), `validar`, `05_indexar`, `quadro_agencias.py`, `pendencias.py`; Radar de cada cliente e fatos urgentes. |
| **Domingo** | Produção dos documentos da semana de cada cliente (tabela da seção 3). |
| **Segunda** | Conferência leve (`auditar_falas`, `auditor-respostas`, `conferente-final`, fotos, Diretor-Geral primeiro) e envio dos documentos da semana 1 de todos. |
| **Terça a sexta** | Fluxo normal: enviar os documentos de cada cliente nas datas combinadas; alertas pré-pauta no dia da reunião. |
| **Dia 1 do mês** | Checagem de mandatos/DOU, boletins mensais, pacote mensal (`bash pipeline/pacote_mensal.sh`). |

## 7. Inconsistências e pontos a decidir

- **Radar no Bronze:** a tabela de semanas do Bronze não traz o Radar; ele aparece como add-on R$ 500/mês. Prata, Ouro e Platinum têm Radar toda semana. Confirmar se é isso mesmo.
- **Documentos ainda não portados** para o padrão atual (`design.py`): Radar em 7 páginas, Alerta pré-pauta, Decisões do tema, Monitoramento em 8 blocos. **A criar:** Agências estaduais (ARTESP sem coleta).
- **Raio-X** conta 1 página por processo: o Platinum, com 25 processos, produz 25 páginas por ciclo; a conferência é o gargalo (3 conferentes + auditor + conferente final por documento).
- **Prata «Decisões do tema»** e **Ouro/Platinum «Decisões do tema»:** a distribuição por cota está «a confirmar» em `PRODUTO_COTAS_DOCUMENTOS.md`.
- **Preços antigos:** `precos.md` (Monitor R$ 18 mil, Inteligência, Estratégico R$ 85 mil) e `modelo_comercial.md` (Essencial R$ 6 mil, Profissional R$ 15 mil, Completo R$ 22–25 mil) contradizem as cotas; marcados como substituídos.
- **Estimativa de custo** (horas a R$ 220/h, IA a preço de lista): ver `proposta_pacotes_docx.py` (cronograma Lobo de Rizzo/Axia); medir no primeiro mês real.
