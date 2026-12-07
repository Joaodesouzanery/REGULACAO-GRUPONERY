# Pacote «cliente completo» (especificação, 04/12/2026)

Sete PDFs por empresa, no padrão do dossiê (`pipeline/design.py`). Vale para **Axia/ONS (ANEEL)** e **Copa Energia (ANP)**; o gerador é o mesmo, muda o `empresa.json`.
Comando único: `bash pipeline/pacote_demo.sh <slug> <ag> <AAAA-MM> iris --cliente` (nomeia `DEMO_<EMPRESA>_<NN>_<Titulo>.pdf` em `clientes/_prospeccao/<slug>/demo_pacote/entrega/`, fora do git).

## Regras que valem para todos os documentos
1. **Páginas**: 6 a 7 por documento (Alerta: 1 a 2). Capa (`d.capa`) + conteúdo + a última página é a **cobertura**. Sem divisores, sem página de transição, sem «versão de trabalho».
2. **Sem selo «DEMONSTRAÇÃO»** nas páginas (modo `--cliente`). A capa traz na linha fina «Exemplo com dados públicos». Aviso «amostra / n baixo» só onde n < 20.
3. **Design**: só `design.py` (`capa`, `tecnica`, `quem_decide`, `numeros`, `legenda_visual`, `tabela`, `barras`, `citacao`, `notas_box`, `selo`, `selo_placar`, `agenda_cards`, `quadro_mandatos`). Texto corrido 12 pt, tabela 10,5 pt, nada abaixo de 9 pt fora de rodapé; proibido CSS `opacity`/`filter`/`rgba(...,0)` sobre foto (fica rosa). CSS local de um gerador: `d.CSS += "..."` antes de `d.documento(...)`. **Não edite `design.py`**: se faltar componente, registre em `pedido_design` na resposta.
4. **Fotos de diretores só no Doc1A** («Quem decide», todos numa página, Diretor-Geral primeiro). Nos demais documentos: nome, cargo e iniciais, sem retrato repetido.
5. **«Como ler» = só legenda visual** (`d.legenda_visual(total, partes, chips)` + 1 linha de recorte no `.trod`). Nenhum parágrafo explicativo.
6. **Rótulos de desfecho factuais** via `desfecho.rotulo_item(c, item_id)` → «Aprovado», «Aprovado por maioria», «Provido», «Negado», «Retirado de pauta», «Vista concedida», «Adiado», «Prejudicado»… Proibido em texto visível: «Favorável», «Desfavorável», «Neutro», «a favor/contra a empresa» (`checar_documento.py` bloqueia). Cores neutras (sem verde/vermelho de bom/ruim). Retirada, adiamento e vista **não são decisão** (`desfecho.eh_decisao`, `SEM_DECISAO`) e não entram em % de provimento nem em divergências.
7. **Evidência**: toda fala é literal, entre «», com reunião, item e link `&t=segundos` (`auditar_falas.py --ag <ag>` 100%). Nunca atribuir motivo a diretor. Todo número com **n** e denominador; n < 20 recebe «n baixo». Previsão só como «inferência» com backtest.
8. **Recorte da entidade** (skill `recorte-entidade`): `empresa.json` (`regex_entidade`, `regex_tema`, `regex_excluir`, `pares`, `recorte_rotulo`); item é «parte», «citada» ou «fora». Precedente só com ligação de tema **e** de entidade. Pares (concorrentes) só no modo setor.
9. **Ordem**: Diretor-Geral primeiro (skill `ordem-diretoria`); listas e decisões das **mais recentes para as mais antigas** (skill `ordem-cronologica`), com a data da última reunião da base.
10. **Pessoas**: substituto/interino marcado; ex-diretor marcado «(ex-diretor, período)» na primeira citação; mandato sem ato do DOU = «ato a confirmar» (asterisco). Nunca nome de advogado.
11. **Cobertura** (última página): vem de `cobertura_resposta.py`/`qualidade_lib.py`: conferência cega com taxa e n, **sessões** (não «reuniões» = vídeos), ANEEL 2018 «parcial», ANP a partir de 06/02/2019. Nunca «desde 2018» sem checar a primeira data da base.
12. **Dado que falta** (calendário/pauta não coletados, processo do cliente não informado): escrever «não localizado em <fonte> até <data>» e dizer o que fazer; nunca inventar nem preencher com modelo sem aviso.
13. **Logo**: `d.logo_par(...)` (claro na capa escura, colorida nas páginas claras); nunca em caixa branca.

## Documentos e páginas-alvo
| Doc | Gerador (dono) | Páginas | Conteúdo |
|---|---|---|---|
| 1A Diretoria e mandatos | `relatorio_diretoria.py` | 7 | capa (KPIs) · **Quem decide** (todos os retratos, mandato curto + ato do DOU com link) · controle por cadeira (`quadro_mandatos`: vagas, substitutos, ex-diretores, «vaga desde») · comparador «quem relata e em quais temas» · comparador «quem diverge/vista/vencido» · como cada diretor votou no tema do cliente (n) + superintendentes · cobertura |
| 1B Raio-X | `monitoramento.py` modo `raio_x` | 7 | capa · processos (do cliente; sem SEI do cliente, públicos marcados «exemplo (processo público)»; Copa: modo setor GLP) · linha do tempo · prazo (`prazos.py`, mediana e faixa, n) · semelhantes e voto de cada diretor · busca/banco · cobertura |
| 2 Temas do mês | `temas_mes.py` | 7 | capa · temas mais votados do mês (barras) · resultado factual dos itens · quem relatou/votou · divergências e vistas · falas com link · cobertura |
| 3 Agenda e comparativa | `agenda_comparativa.py` (arquivo novo, standalone) | 7 | capa · calendário oficial e próxima reunião (virtual × transmitida) · pauta publicada e itens do cliente · precedentes · mudança de entendimento (`detector-contradicao`, só com n suficiente) · como cada diretor vota nos temas da pauta (inferência) · cobertura |
| 4 Radar e calendário | `radar.py` | 7 | **fase 2** (depois do Bloco A): 4 sinais, calendário, consultas, pautas, sucessão, cobertura |
| Boletim mensal | `boletim.py` | 7 | capa · mês em números · decisões por tema · divergências e vistas · quem relatou · empresas e diretoria (vagas) · o que esperar · cobertura |
| Alerta pré-pauta | `alerta_pauta.py` | 1–2 | item do cliente na pauta, relator, como cada diretor votou em casos parecidos, previsão (inferência), notas «O que observar» |

## Empresas
| slug | agência | nome | recorte |
|---|---|---|---|
| `axia` | aneel | Axia Energia | transmissão (empresa.json) |
| `ons` | aneel | ONS | transmissão/procedimentos de rede |
| `copa-energia` | anp | Copa Energia | GLP (setor; Copa/Copagaz/Copa Gás são a entidade; Liquigás/Ultragaz/Supergasbras/Nacional Gás são pares) |
Mês de referência: `2026-11`. Marca: IRIS + Grupo Nery (`MARCA_PARCEIRO=iris`).

## Como testar (cada gerador, para as 3 empresas)
```bash
export MARCA_PARCEIRO=iris LOGO_PARCEIRO_B=docs/marca/iris/logo_iris_branco.png LOGO_PARCEIRO_P=docs/marca/iris/logo_iris_azul.png
P=clientes/_prospeccao/<slug>/demo_pacote      # tem empresa.json e radar.json
python3 pipeline/<gerador>.py ...               # ver `bash pipeline/pacote_demo.sh` para a linha de cada um
python3 pipeline/checar_documento.py $P/<doc>.pdf --paginas 6-7    # sem GRAVE
python3 pipeline/auditar_falas.py $P/<doc>.html --ag <ag>           # 100%
pdftoppm -r 45 -png $P/<doc>.pdf /tmp/x && (abrir e olhar cada página)  # sem estouro, sem página vazia
```
O gerador imprime avisos de `design.densidade()`: precisam ficar em zero (corpo sobre o rodapé, vazio no pé > 1,4 pol).

## Portões antes do envio (por pacote)
`checar_documento.py` sem GRAVE nos 7 · `auditar_falas.py` 100% · 3 conferentes (`conferente-contagens`, `-pessoas`, `-recorte`) lendo os 7 PDFs da empresa · `auditor-respostas` · `conferente-final`. Catálogo de erros já resolvidos: `docs/erros_documentos.md`.
