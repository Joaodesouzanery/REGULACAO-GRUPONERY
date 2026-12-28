# Processos parados por falta de diretor

Levantamento de janeiro de 2023 a 22/12/2026. Processos: 11 agências (as sessões da ANCINE não foram lidas). Composição das diretorias: as 12 agências.

| Arquivo | O que é |
|---|---|
| `processos_parados.pdf` | Documento principal, em página em pé: o que segue sem decisão até a última sessão lida de cada agência e o que já parou por falta de voto. |
| `planilhas/pendentes.csv` | Um processo por linha: sem decisão localizada até a última sessão lida de cada agência, com a ligação com falta de diretor, dias de espera e endereço da sessão. |
| `planilhas/itens_sem_decisao.csv` | Todos os processos que saíram de uma sessão sem decisão no período, com o que aconteceu depois. |
| `planilhas/parados_por_falta_de_voto.csv` | Processos que pararam por cadeira vaga, ausência ou impedimento de diretor, com placar e desfecho. |
| `planilhas/sessoes.csv` | Sessão por sessão: lida ou não, número de itens e endereço. |
| `planilhas/imprensa/` | As mesmas planilhas sem o endereço das sessões, para enviar a jornalistas. |
| `atas/` | Atas e pautas oficiais das sessões sem texto (ou o endereço oficial, quando o documento não pôde ser baixado). |
| `cobertura.md` | O que a leitura alcança em cada agência. |
| `diretorias_incompletas.pdf` | Versão longa, em página em pé (piloto do formato novo): os mesmos números, mais «quando um diretor a mais mudaria o resultado», quem vota em cada agência, regras de desempate, diretorias com retrato e próximos prazos. Gerador: `python3 pipeline/relatorio_diretorias_retrato.py`. |

## Como ler a coluna «ligação com falta de diretor»

1. **Dito na sessão**: a sessão registrou empate, falta do terceiro voto ou espera por diretor.
2. **Ausência pontual**: faltava um diretor naquele dia.
3. **Relator ou vista de quem saiu**: inferência; quem conduzia o processo não está mais na diretoria.
4. **Agência com cadeira vaga hoje**: inferência; nenhum dos sinais acima.
5. **Sem ligação**.

«Sem decisão localizada» quer dizer que o processo não voltou com decisão nas sessões e atas lidas até a última sessão lida de cada agência. Decisão tomada fora de sessão pública não aparece.

Para refazer: `python3 pipeline/pendentes.py consolidar data/pendentes_leitura documentos/projetos/diretorias_incompletas/planilhas` e `MARCA_PARCEIRO=iris python3 pipeline/relatorio_processos_parados.py`.
