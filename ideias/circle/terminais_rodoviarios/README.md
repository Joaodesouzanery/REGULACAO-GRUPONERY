# IDEIA (em avaliação, não é produto): Raio-X de Concessões de Terminais Rodoviários · Circle + Grupo Nery

> Pasta de ideia. Nada aqui foi gerado para cliente nem prometido. A planilha e as capturas da Circle ficam em
> `clientes/circle/terminais/` (fora do git). Aqui entram só a proposta, o roteiro e as fontes.

## O porquê
- A Circle tem um case de **renovação de concessão de terminal rodoviário junto a município**: os terminais de São Paulo operados pela Socicam (Barra Funda e Tietê). Antes de citar a Socicam pelo nome, é preciso a autorização da Circle.
- Quer prospectar **outros donos e operadores de terminal**, numa conversa com o CEO.
- O documento precisa mostrar que **conhecemos o mercado e o processo do dono** antes da primeira reunião.

## Diagnóstico honesto
| O que o documento precisa | Temos hoje? | De onde vem |
|---|---|---|
| Contrato municipal (concessão, aditivos, prorrogação, nova licitação) | **não** | PNCP (2021+), diário oficial do município, portal da prefeitura |
| Quem decide (prefeitura, câmara, TCE) | **não** | diários, câmara municipal, TCE do estado |
| Fluxo interestadual que passa pelo terminal | **sim** (ANTT) | mercados TRIP, empresas, decisões da diretoria (base própria) |
| Comparativo com outras renovações | parcial | o case da Circle + o levantamento dos terminais |

## O produto proposto
1. **Raio-X por terminal** (4–5 páginas, 1 por alvo). Roteiro em `roteiro_documento.md`.
2. **Panorama do mercado** (1–2 páginas, isca): terminais das capitais e das cidades acima de 300 mil habitantes × operador × situação do contrato (vigente, prorrogação precária, licitação aberta, vence em até 24 meses).

## Piloto sugerido
- Os 6 alvos da planilha da Circle (fora do git) mais Barra Funda e Tietê como referência.
- Começar pelo alvo com licitação aberta em 2026.
- Esforço:
  1. coleta PNCP e diários;
  2. modelo (reaproveitar `pipeline/demonstrativo.py` e `design.py` com a seção «contrato municipal»);
  3. 1 demo conferido (`checar_documento`, `conferente-final`, `revisor-comercial`, `guardiao-dados-cliente`).

## Perguntas em aberto
- A Circle autoriza citar a Socicam como case?
- Os alvos são só os da planilha ou o mapa nacional?
- O formato é PDF por terminal, painel único ou os dois?
- A marca: Circle + Grupo Nery (confirmar antes de gerar).

## Cuidados
- Nome de executivo só com fonte pública.
- A coluna «melhor abordagem comercial» da planilha é interna e nunca vai para o documento do alvo.
- Nada de capturas da planilha no git.
