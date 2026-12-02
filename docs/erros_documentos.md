# Catálogo de erros de documentos (dossiês e pacote DEMO Axia/ONS, nov–dez/2026)

Cada tipo: **exemplo real** · **causa no gerador** · **regra que impede** · **quem pega** (teste automático `pipeline/checar_documento.py`, agente ou skill).
Regra geral: nenhum documento sai sem `checar_documento.py` (exit 0) + `conferente-recorte` + `conferente-contagens` + `conferente-pessoas` + `auditor-respostas` + `conferente-final` (skill **checklist-documento**).

| # | Tipo | Exemplo real | Causa no gerador | Regra | Quem pega |
|---|------|--------------|------------------|-------|-----------|
| 1 | Item que não é da entidade (parte × citada × fora) | Heineken no Doc1 da Axia; Mestra 3 no dossiê da Axia; itens em que a ONS só é citada aparecendo como «da empresa»; precedentes do alerta sem ligação com a entidade | regex de entidade casa em qualquer menção (ementa, fala, relatório) sem classificar o papel | classificar cada item em **parte / citada / fora**; só «parte» entra como «da empresa»; «citada» vai em seção própria; precedentes precisam de tema + entidade | skill **recorte-entidade**; agente **conferente-recorte** |
| 2 | Processo/sessão duplicada | mesmo processo duas vezes em documentos da ANEEL | duplicatas na base (mesmo item em duas análises/reuniões) e junção sem `DISTINCT` | deduplicar por (processo, data) no gerador; corrigir a base e reindexar | `checar_documento.py` (processo &gt; 2× na página); **conferente-contagens** |
| 3 | Contagens que não fecham; % sem denominador | somas por tema do Doc1 da ONS ≠ total; «0 de 0» | totais e parciais calculados em consultas diferentes / filtros diferentes | todo % com «x de n»; total = soma das partes, calculado da mesma lista | `checar_documento.py` («0 de 0»); **conferente-contagens** |
| 4 | Retirada/vista contada como decisão/divergência | Doc2: item retirado de pauta contado como decisão | resultado «retirado»/«vista» não filtrado antes de contar decisões | decisão = deliberado; retirada e vista em contagem própria | **conferente-contagens** |
| 5 | Ex-diretor sem marca | ex-diretor em tabela atual sem «(ex-diretor, até dd/mm/aaaa)» | lista de votos não cruzada com `mandatos.json` | toda pessoa com mandato encerrado leva a marca | **conferente-pessoas** |
| 6 | Substituto sem marca | Ludimila Lima sem «substituta» no Boletim e no Doc3 | gerador usa só o nome, sem o campo `substituto` do mandato | substituto sempre marcado | **conferente-pessoas** |
| 7 | Datas de mandato incoerentes | fim antes do início; posse não confirmada no DOU apresentada como certa | dados de fontes diferentes sem validação | fim &gt; início; sem `ato_dou` → «posse não confirmada no DOU» | **conferente-pessoas** |
| 8 | Texto cortado no meio da palavra | «transmiss…» | truncamento por número de caracteres | cortar em fim de frase/palavra; nunca no meio | `checar_documento.py` |
| 9 | Parêntese aberto não fechado | «(vigência 15/03/2025 e pedido…» | mesmo truncamento | idem | `checar_documento.py` (GRAVE em HTML, MÉDIO em PDF) |
| 10 | Conteúdo passando do pé / foto encobrindo páginas | Doc1: sumário fora do lugar, páginas encobertas pela foto | altura fixa sem quebra controlada | `break-inside: avoid`, foto só na capa | **revisor-visual** |
| 11 | Sumário ≠ seções | Doc1 com sumário fora do lugar | sumário escrito à mão | sumário gerado das seções | **conferente-final**, **revisor-visual** |
| 12 | Nome de advogado | «Dr. Fulano» em fala/resumo | trecho literal copiado sem filtro | nunca nome de advogado (LGPD/decisão do projeto) | `checar_documento.py` |
| 13 | Motivo atribuído a diretor | «o diretor votou contra porque…» sem fala que o diga | narrativa gerada por inferência | só motivo com trecho literal; senão «inferência» explícita | **auditor-respostas** |
| 14 | «Atribuição provável» | relator/voto rotulado «atribuição provável» | dado incerto publicado | incerto não entra; vai para conferência na gravação | `checar_documento.py` |
| 15 | Selo DEMONSTRAÇÃO ausente / cobrindo conteúdo | selo faltando em página ou sobre texto | `selo_demo.py` não rodado ou posição fixa | selo em todas as páginas, em margem livre | `checar_documento.py --demo`; **revisor-visual** |
| 16 | Logo errada ou quadrado vazio | Doc3: quadrado azul vazio | caminho de logo ausente vira caixa | sem logo → sem caixa | **revisor-visual**, **conferente-final** |
| 17 | Foto de capa incoerente | ONS com foto de usina eólica | foto escolhida pelo setor genérico | foto coerente com a entidade (operação/transmissão) | **revisor-visual**, skill fotos-oficiais |
| 18 | n baixo sem aviso | % calculado sobre 2 itens | nenhum limiar | n &lt; 5 → aviso «amostra pequena» | **conferente-contagens** |
| 19 | Contradição de texto | Doc3 da ONS: «nenhum item da empresa» com itens listados | frase fixa + tabela calculada com outro filtro | frase gerada da mesma lista | `checar_documento.py`; **conferente-recorte** |
| 20 | Diretor-Geral fora da primeira linha | tabela de diretoria em ordem alfabética | ordenação por nome | skill ordem-diretoria | `checar_documento.py` (HTML) |
| 21 | Dúvida que só a gravação resolve | votos de Sandoval em 18/09/2024; relator de 21/05/2024 | legenda automática ambígua | marcar «a conferir na gravação», nunca afirmar | **auditor-respostas** |

## Integração
- `pipeline/pacote_demo.sh` termina com `checar_documento.py --demo` (falha = exit 1, não envia).
- `dossies.sh` (scratchpad da sessão) idem para os dossiês Axia/ONS.

## Correções de 02/12/2026 (pacote Axia/ONS)
- Reuniões ANEEL gravadas duas vezes (mesmo nº e data, títulos «… ANEEL – data» × «… da Diretoria»): 45 vídeos marcados `duplicata_de` em `data/aneel/videos.jsonl` e `data/aneel/duplicatas_manuais.json`; análises duplicadas tiradas da base.
- `recorte_entidade.py`: regex da entidade com `\b` («Caxias» casava «Axia» → Heineken/RT1 no Doc1); parte só no núcleo do interessado (parênteses como «(Furnas)» = citada); mesma sessão com nº lido diferente pela legenda = duplicata.
- `temas_mes.py`: retirado de pauta/adiado não conta como decisão. `monitoramento.py`: «resultado da última reunião» usa todas as gravações da data e o mesmo recorte (sem «Nenhum item» contradito); sem página de sumário (saía encoberta pela foto).
- `pdf_leve.py`: diretor substituto em exercício leva «(substituta/o)» em todo texto; «Dr. Prenome» vira «[advogado da parte]».
- Capa: `foto_capa` no empresa.json → `FOTO_CAPA` (ONS = linha de transmissão). `05_indexar.py`: «vencida» também é vencido.

## Tipos novos (auditoria de 02/12/2026, 2ª rodada: auditor-respostas + conferente-final nos 14 PDFs)
| # | Erro | Exemplo | Causa | Correção no gerador | Quem pega |
|---|---|---|---|---|---|
| 22 | Totais que não fecham entre capa, «Como ler» e seção 04 | «95 de 105 … 104 decididos»; 92+13+3=108 com 107 itens | decididos na sessão e «decididos depois» contados com sobreposição; pendente calculado por outra regra | `dossie_entidade.py`: decididos = sessão (sem decisão posterior) + depois; pendentes = itens − decididos; capa diz «N na sessão + M depois; P sem decisão» | **conferente-contagens** |
| 23 | Vista ligada à decisão errada | RBSE 21/05/2024 item 10 ligado ao item 5 (REH 2.846, Mosna) em vez do item 6 de 10/06/2025 | `depois()` pegava o primeiro candidato parecido | candidatos da 1ª sessão posterior; vence processo igual, depois maior semelhança | **auditor-respostas** |
| 24 | Mesmo processo em dois cartões (vista e decisão) | AI 6/2022 de Furnas em 24/05 e 26/07/2022 | a sessão de decisão também passava no recorte | sessão de decisão absorvida no cartão da vista («→ decidido depois, em …») e fora das contagens | **conferente-contagens** |
| 25 | Parêntese órfão no interessado | «Furnas Centrais Elétricas)» | `limpa()` tira «(… S.A.» e deixa «)» | `_bal()` remove «)» sem par | `checar_documento.py` |
| 26 | Entidade fora do grupo/recorte | Eletronuclear (Angra 2) como «Axia é parte» | regex «Eletrobras» pega a ex-controlada | `--excluir Eletronuclear|Angra` no dossiê da Axia | **conferente-recorte** |
| 27 | «data não informada» em sessão recente | 24ª e 25ª RPO 2026 | vídeo sem data no inventário | «após <última reunião> (data a confirmar na pauta)» | `checar_documento.py` |
| 28 | Doc2 vazio / mês só com retirada | Axia 06/2026: 0 itens, ranking vazio, «Reuniões do mês: .» | mês escolhido = último com qualquer item, mesmo retirado; reuniões contadas só com item da entidade | mês = último com decisão da entidade; reuniões do mês vêm de `reunioes`; frase some se vazia; aviso n &lt; 5; capa diz até que reunião vai a base | **conferente-contagens** |
| 29 | Concordância de número em KPI | «1 itens no mês», «1 temas monitorados», «0 reunião gravada» | rótulo fixo no plural | `design.capa` concorda o rótulo com 1; `pdf_leve` trata 0 | `checar_documento.py` |
| 30 | Resultado cortado com o link colado | «consulta pública de 19/11/2026 a ▶ minuto» | `corte(...).rsplit(" ",1)` tirava a última palavra | `temas_mes.py` usa só `corte` (fecha parênteses) e separa o link com «·» | `checar_documento.py` |
| 31 | Desfecho do ponto de vista do requerente, não da entidade | cautelar da Samarco/REC Bandeirantes contra o ONS negada = «desfavorável» | `desfecho.py` lê o resultado, não o polo | PENDENTE: desfecho por polo (requerente × requerida × citada) | **auditor-respostas** |
| 32 | «Divergências» sem o voto «diverge» | Doc1 p.4: só vencido + revisor_diverge | métrica dv antiga em `relatorio_diretoria.py` | PENDENTE: rótulo «votos vencidos» ou incluir «diverge» | **conferente-contagens** |
| 33 | Relator nulo com relator_texto preenchido | alerta: «relator não identificado» em 5 de 6 precedentes | gerador lê só `relator` | PENDENTE: cair para `relator_texto` | **auditor-respostas** |
