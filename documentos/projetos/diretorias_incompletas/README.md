# Diretorias incompletas: processos parados por falta de diretor

Situação em **22/12/2026**. Documentos informativos, sem valor de parecer jurídico.

## Comece por aqui
| O que | Arquivo |
|---|---|
| **Resposta direta: parados hoje e prejudicados desde 2023, por agência** | [processos_parados.pdf](processos_parados.pdf) |
| Planilha, um processo por linha, com link da sessão no minuto | [processos.csv](processos.csv) |
| Versão longa: composição das 12 agências, regras de desempate, prazos | [diretorias_incompletas.pdf](diretorias_incompletas.pdf) |
| O que foi lido em cada agência e o que falta | [cobertura.md](cobertura.md) |

## Fontes e conferência
| Tema | Arquivo |
|---|---|
| Casos, um a um (fonte dos números) | [data/quorum_casos.json](../../../data/quorum_casos.json) |
| Composição de cada diretoria | [data/quorum_composicao.json](../../../data/quorum_composicao.json) · [quorum_hoje.md](../../agencias/quorum_hoje.md) |
| Regras de quórum e desempate | [docs/leis/quorum_agencias.md](../../../docs/leis/quorum_agencias.md) |
| Auditorias dos números | [auditoria_quorum.md](../../agencias/auditoria_quorum.md) |
| Atos do Diário Oficial | [data/fontes_dou](../../../data/fontes_dou) |
| Cancelamento da reunião da ANM de 16/12 | [notícia oficial](https://www.gov.br/anm/pt-br/assuntos/noticias/diretoria-colegiada-marca-reuniao-extraordinaria-publica-para-16-de-dezembro) |
| Gravações já em texto | `data/transcricoes` (ANTT) e `data/<agência>/transcricoes` |

## Gerar de novo
`python3 pipeline/relatorio_processos_parados.py` e `python3 pipeline/relatorio_quorum.py`
