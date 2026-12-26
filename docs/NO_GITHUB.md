# O que está no GitHub

Gerado em 26/12/2026 por `python3 pipeline/inventario_github.py`. Conta arquivos versionados; «fora» = existe no disco e não está no git.

| Agência | Transcrições | Análises de reunião | Análises de evento | Mandatos | Retratos | Árvore organizada | Fora do git |
|---|---:|---:|---:|---:|---:|---:|---|
| ANTT | 562 | 287 | 267 | 20 | 10 | 2686 | — |
| ANM | 153 | 131 | 34 | 18 | 18 | 977 | — |
| ANTAQ | 295 | 153 | 140 | 18 | 12 | 1455 | — |
| ANEEL | 1345 | 1051 | 248 | 12 | 24 | 1258 | — |
| ANP | 468 | 241 | 215 | 22 | 10 | 5 | — |
| ANAC | 217 | 191 | 23 | 17 | 8 | 4 | — |
| ANATEL | 206 | 136 | 70 | 19 | 6 | 18 | — |
| ANA | 185 | 160 | 24 | 25 | 8 | 2 | — |
| ANS | 300 | 193 | 69 | 18 | 10 | 8 | — |
| ANVISA | 330 | 288 | 23 | 20 | 5 | 8 | — |
| ANPD | 20 | 176 | 20 | 7 | 4 | 1 | — |
| ANCINE | 0 | 0 | 0 | 6 | 2 | 0 | — |

## Pastas

| Pasta | Arquivos | O que tem |
|---|---:|---|
| `data/` | 21754 | fonte de trabalho: transcrições, análises, mandatos, vacâncias, dirigentes, atas |
| `agencias/` | 6424 | árvore organizada por agência (reuniões por ano, diretores, temas, planilhas) |
| `diretores/` | 520 | uma pasta por pessoa (ficha, foto, votos, falas, mandato) |
| `docs/` | 336 | roteiros, marca, mapa, referências |
| `pipeline/` | 165 | scripts |
| `documentos/` | 147 | documentos gerados (agências, projetos, jornada, marketing, contratos) |
| `.claude/` | 107 | skills, agentes, comandos e hooks |
| `COTAS - PRODUTOS/` | 26 |  |
| `ideias/` | 3 | anotações de produto |
| `MAC/` | 1 | comandos para o Mac |

## Fora do git, de propósito

- `data/**/regulacao.db`: bancos de consulta; refazem-se em segundos com `python3 pipeline/05_indexar.py` (ANTT) ou `bash pipeline/ag.sh <ag> python3 pipeline/05_indexar.py`.
- `clientes/`: dados e documentos de cliente. Nunca sobem.
- `exportacoes_iris/`: pacotes para o outro sistema; entregues à parte.
- `data/atas_mac/**/*.pdf`, `data/raw/`: arquivos brutos baixados no Mac; os índices e os úteis (`data/<ag>/atas_pdf/`) estão no git.

Transcrições ou análises fora do git sem motivo: **0**.
