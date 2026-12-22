# Como continuar o trabalho em outro chat

## Estado em 22/12/2026 (quórum, mandatos, ANPD, ANS)
- Quórum: casos curados em `data/quorum_casos.json`; `quorum_agencias.py` lê dali. Auditoria em `documentos/agencias/auditoria_quorum.md`.
- Mandatos: atos do DOU até 21/12/2026 aplicados; faltam ler Mendes (ANCINE), Nishida (ANP), Moreira (ANVISA), Ianelli (ANAC), Fioreze (ANA).
- ANPD: `baixar_atas_anpd.py` (pauta, ata e votos; OCR para ata em imagem) e `atas_anpd_para_analise.py` (ata vira `.analise.json`). Em andamento: baixar o resto, indexar, conferir amostra, preencher `atas_url`.
- ANS: 100 reuniões antigas em análise (10 do piloto válidas, 90 em lote). Depois: validar, indexar, completude e conferência cega de 20 itens.
- ANTT 1 (`6A8-zT0Sipw`): sem legenda; depende do Whisper no Mac.

## Para o usuário (conectar este repositório em outro chat do Claude)
1. Abra um chat/sessão do Claude Code conectado ao repositório `Joaodesouzanery/REGULACAO-GRUPONERY` (branch `claude/antt-directors-speeches-analysis-93r9hi` — o mais recente; `claude/director-profile-analysis-jnfixz` é a versão anterior).
2. O Claude lê `CLAUDE.md` automaticamente. Diga: «leia docs/CONTINUAR.md e continue de onde paramos» ou faça diretamente suas perguntas.
3. **O que viaja com o repositório:** transcrições, análises, banco, perfis, scripts, instruções, estado e pendências. **O que NÃO viaja:** a memória da conversa, as permissões do seu Mac, e a tarefa agendada semanal (pertence à sua conta: recriar com «crie uma tarefa semanal de monitoramento» + o texto em `docs/tarefa_semanal.txt`).
4. O download de transcrições novas continua sendo no Mac (veja `CLAUDE.md`).

## Estado (atualizado em 05/11/2026)
- Fonte da verdade do estado: `COBERTURA.md` (publicado × transcrito × analisado) e `sem_transcricao.md`.
- ANTT: **todas** as reuniões de diretoria com transcrição estão analisadas, de 2019 a out/2026: 281 reuniões, ≈ 2.350 itens, ≈ 9.250 votos de 20 diretores/substitutos. Única de diretoria sem análise: RD 1042 (28/09/2026), só música.
- Eventos (audiências, participativas, workshops, romeiros): **265 analisados** em `data/analise_eventos/<id>.evento.json` (2017–2026), com resumo, posições, encaminhamentos e falas de diretores (71 falas estruturadas, com minuto e trecho literal). Ficaram sem análise os ≈13 vídeos sem legenda utilizável (ver `sem_transcricao.md`). **Achado:** na grande maioria das audiências quem fala são ouvidores, superintendentes e gerentes; fala de diretor é rara (concentrada em 2024–2026). Ausência de fala de diretor ≠ ausência do diretor: a análise lê as janelas do resumo (abertura, menções, encerramento), não a sessão inteira. A data usada é a falada no encerramento quando difere do título. Falas de diretores pré-2019 (ex.: Jorge Bastos, DG em 2017) estão nos JSON mas não entram no banco (fora da lista de diretores).
- Qualidade: conferência cega em 3 rodadas + eventos (`agencias/antt/qualidade/README.md`): votos ≈ 93–94% (2019–2026), relator/resultado 93–100%, eventos 100% (trechos e falantes). `organizar.py` agora preserva `qualidade/`.
- Planilha: `agencias/antt/exportacoes/votos_diretores.xlsx` (resumo por diretor, diretor × tema, 9.251 votos com link no minuto, divergências/vistas, falas em eventos, mandatos, vacâncias).
- Mandatos/vacância: `data/mandatos.json`, `data/vacancias.json`, `agencias/antt/mandatos/` (9 vacâncias: média 211 d, mediana 191 d); nome completo, Senado e DOU confirmados por notícias/Senado para a maioria (pesquisa de 05/11/2026, com URLs em `fontes_pesquisa_2026_11`); posses NÃO confirmadas; Felipe Queiroz corrigido para fim legal 18/02/2027.
- Banco: `agencias/antt/exportacoes/regulacao.db.gz` (compactado, 27 MB); `data/regulacao.db` é regenerado por `05_indexar.py`.
- Levar para outra conta: `docs/LEVAR_PARA_OUTRA_CONTA.md` e `docs/HISTORICO_E_DECISOES.md`.
- Pendências: datas oficiais de posse/término (ver `data/mandatos.json`, campo `verificar`); nomes incertos de 2019–2021 («Menezes», grafias de Weber Ciloni, Eduardo Marra) a confirmar no DOU; itens sigilosos sem votos; Whisper para as 4 reuniões de diretoria sem texto: script pronto `pipeline/whisper_mac.sh` (rodar no Mac, com aprovação); outras agências: aguardando escolha do cliente (`docs/OUTRAS_AGENCIAS.md`); identificar «Menezes» e «Eduardo Marra»; datas de posse e de renúncia (Ciloni, Porto).
- Monitoramento: tarefa semanal na nuvem (texto em `docs/tarefa_semanal.txt`) + agendamento no Mac (`pipeline/instalar_agendamento_mac.sh`).

## Skills (.claude/skills/)
- `cuidados-pipeline` (checklist antes de commit + `pipeline/checar_integridade.py`) · `resposta-com-evidencia` (ficha fixa: `consulta.py ficha`) · `vacancia-agencia` (`vacancias.py` + `agencias/VACANCIA_AGENCIAS.md`) · `relatorio-cliente` (`pipeline/relatorio.py`, pasta `clientes/` fora do git; ver `docs/PRODUTO_CONSULTORIA.md`).
- Todo voto tem `trecho` literal (legenda a partir do minuto) e `trecho_tipo` (`fala_no_minuto` ou `janela_do_item`).

## Painel web e camada de empresas
- Painel (abre no chat, sem baixar): https://claude.ai/artifact/LN3GvfwZijv8PsarfmLiC3 — dados gerados por `python3 pipeline/painel_dados.py <pasta>`; subir cada JSON como asset do artifact e atualizar `datasets/<id>.source.url`.
- Empresas: `data/entidades.json` (ANTT) e `data/anm/entidades.json`; microtemas: `data/microtemas.json` e `data/anm/microtemas.json`.
- Comandos: `consulta.py empresa X | grupo X | microtema X [--diretor Y] | precedentes "texto" | relator X | reincidencia | sustentacoes | tramitacao`; monitor por cliente: `python3 pipeline/monitor.py --dias 7` (config `data/monitor.json`).

## Várias agências
- ANTT (piloto) usa a raiz: `data/`, `agencias/antt/`. Outras agências: `data/<sigla>/` (config em `data/<sigla>/config_agencia.json`: diretores, apelidos, temas, playlists, URL das atas) e `agencias/<sigla>/`.
- Qualquer script para outra agência: `bash pipeline/ag.sh anm python3 pipeline/<script>.py ...` (ex.: `05_indexar.py`, `consulta.py ficha "Mauro Sousa"`, `organizar.py`, `vacancias.py`).
- ANM: config, mandatos (12 nomes 2018–2026, com fontes) e vacâncias iniciais prontos; **falta a coleta no Mac** (abaixo). Atas oficiais da ANM: gov.br/anm/…/atas-da-rop (trazem link do vídeo) → usar como gabarito.

## No Mac (o que só ele faz)
1. Ficar no branch certo: `git fetch origin && git checkout claude/antt-directors-speeches-analysis-93r9hi && git pull`.
2. Whisper (aprovado para as 4 reuniões sem legenda): `brew install ffmpeg` (uma vez) e `caffeinate -i bash pipeline/whisper_mac.sh`.
3. DOU (posses) pelo terminal: cadastro gratuito no INLABS (https://inlabs.in.gov.br), depois
   `export INLABS_EMAIL='...'; read -rs INLABS_SENHA; export INLABS_SENHA` e `python3 pipeline/baixar_dou_mac.py --todas` (por agência, 14 dias, DO2 e DO2E, com log); depois `git add data && git commit -m DOU && git pull --no-edit && git push`. Retenção da INLABS: `--teste`. Tudo em `docs/BAIXAR_DOU_NO_MAC.md`.
4. **Coleta no Mac (comando único):** `caffeinate -i bash pipeline/coletar_todas.sh` — ANTT, ANM e ANTAQ em sequência. Só baixa transcrições que faltam (o que já está em `transcricoes/` nunca é baixado de novo). Inventário: rápido (60 vídeos mais recentes por aba + playlists do config) nos dias comuns; **total** (canal inteiro, todas as playlists) no dia 1 ou com `--total`. Lives agendadas são puladas sem erro; privados são marcados e tentados de novo 1×/mês. Tempo por agência: `data/tempos_coleta.jsonl`.
   ANM, coleta completa (manual): `caffeinate -i bash pipeline/coletar_tudo_e_enviar.sh anm PLoP8nQ7f1EABonZ_nYkKU9xsGx6L6PjY8` (varre o canal inteiro da ANM + a playlist e diz quantas reuniões estão fora dela); sem legenda: `caffeinate -i bash pipeline/whisper_mac.sh --agencia anm`.
5. Relatório de cliente (PDF, Grupo Nery): gerado no chat (`pipeline/relatorio.py`); imagens de setor em `docs/marca/setores/<setor>.jpg`.

## Comandos
```
python3 pipeline/validar.py                 # valida data/analise/*.analise.json
python3 pipeline/05_indexar.py              # reconstrói o banco (data/regulacao.db)
python3 pipeline/cobertura.py               # COBERTURA.md e sem_transcricao.md
python3 pipeline/organizar.py antt          # regenera agencias/antt/
python3 pipeline/consulta.py perfil "Alex Azevedo" [--tema onibus]
python3 pipeline/consulta.py trecho "pagamento avulso" [--tipo audiencia]
python3 pipeline/consulta.py falas Felipe | mandatos | temas | diretores | tema <tema> | busca <texto>
python3 pipeline/planilha_votos.py          # planilha xlsx de votos por diretor
python3 pipeline/amostra.py comparar 2025_2026  # conferência por amostra (rodadas: 2019_2024, 2019_2024_b, 2025_2026)
bash pipeline/whisper_mac.sh                # (no Mac) transcrição por áudio das reuniões sem legenda
python3 pipeline/03_preparar.py             # gera data/analise/<id>.md (leitura) das transcrições novas
```

## Como analisar reuniões pendentes (inclusive em paralelo)
1. `python3 pipeline/cobertura.py` → lista de reuniões de diretoria transcritas sem análise.
2. `python3 pipeline/03_preparar.py`. 3. Dividir em lotes de ~200 KB de `data/analise/<id>.md` e passar cada lote a um subagente com `pipeline/prompt_analise.txt` (esquema, regras, validação). 4. `python3 pipeline/validar.py`; `05_indexar.py`; regenerar perfis; commit/push.
Modelo de esquema: `data/analise/Zyxhofbj7g0.analise.json`.

## Outra agência
Criar `agencias/<sigla>/`, coletar com `python3 pipeline/01_coletar.py @canalXXX 0` no Mac (adaptar tipos/regex em `01_coletar.py`), transcrever (`02_transcrever.py`), analisar e indexar como acima; manter diretores/mandatos próprios em `mandatos.json`.

## Limites
Legenda automática (erros de nomes/números), falantes inferidos, minuto aproximado nos votos «acompanha», itens sigilosos fora da transmissão, vídeos sem legenda. Não faça afirmações sobre intenção/emoção; use dados.

## Estado em 10/11/2026 (ANTAQ e relatório v4)
- **ANTAQ:** 93 reuniões de diretoria 2019–2026 analisadas (3.291 itens, 11.375 votos), base `data/antaq/regulacao.db` (`bash pipeline/ag.sh antaq python3 pipeline/05_indexar.py`). Conferência cega: voto 92,3%, relator/resultado 100% (`agencias/antaq/qualidade/`). Vacâncias em `data/antaq/vacancias.json` (vaga de Flávia Takafashi aberta desde 19/02/2026).
- **Pendências ANTAQ:** 2016–2018 (55 reuniões com legenda) e eventos (120 audiências, 7 participativas, 10 workshops) — subagente `analista-evento`; datas de várias sessões vêm do upload (conferir nas atas do gov.br); Parte 1 da 465ª e 466ª voltou à fila da coleta no Mac; entidades/microtemas da ANTAQ.
- **Whisper:** nenhuma transcrição Whisper chegou ao GitHub até 10/11 (ANTT 4 reuniões; ANM sem legenda). Ver `docs/MAC_COMANDOS.md`.
- **Relatório:** `pipeline/relatorio_v2.py` (v4): capa, sumário em cartões de foto, 1 página por pergunta, «como ler»; ~13 páginas, < 1 MB. Fotos por setor em `docs/marca/setores/` (Openverse/Wikimedia, créditos) → `preparar_fotos.py`.

## Lembretes (11/2026)
- Segunda 15h07 (tarefa semanal): roda `pendencias.py` e lembra a coleta do Mac.
- Dia 1, 08h41: checagem mensal (skill `checagem-mensal`).
- `documentos/produto/`: segundo produto (avaliação).


## Produtos e comandos (nov/2026)
- A · Relatório temático («10 perguntas» + diretoria): `python3 pipeline/relatorio_v2.py <pasta> --agencia <ag>`
- B · Relatório da empresa (com mapeamentos, análise antecipada e contrato em foco via empresa.json): `python3 pipeline/relatorio_empresa.py clientes/<x>/<pasta>`
- C · Boletim mensal: `python3 pipeline/boletim.py <ag> AAAA-MM`
- D · Alerta pré-pauta: `python3 pipeline/pautas.py <ag>` → `python3 pipeline/alerta_pauta.py clientes/<x>/<pasta>`
- Roteiro de qualquer entrega: skill `montar-relatorio` (12 etapas) · pendências: `python3 pipeline/pendencias.py`
- Venda só por parceiro (Circle etc.), marca «em parceria com Grupo Nery»; contratos em `documentos/contratos/`.


## ⭐ Prioridade comercial: ANEEL e ANP (porta grande de mercado, comprador identificado)
- Padrão de qualidade máximo (skill qualidade-maxima): conferência cega de 30 itens por lote, auditor em toda entrega, fotos oficiais em alta, revisor-energia.
- ANEEL iniciada em 15/11/2026 (data/aneel; 11 reuniões de 2026). Histórico 2018–2025: no Mac `caffeinate -i bash pipeline/coletar_tudo_e_enviar.sh aneel @aneel --total`.
- ANP é a próxima (playlist PLvGUUvSxkN9WLZpSBz_bnvTzpnuTj1oVr).
- No Mac só roda COLETA. Relatórios de cliente (clientes/, fora do git) são gerados no chat.

## Pacote por contrato (4 documentos)
1 Relatório da empresa (`relatorio_painel.py`) · 2 Boletim mensal do cliente (`boletim_cliente.py <pasta> AAAA-MM`) · 3 Raio-X dos Processos (`raio_x.py <pasta>`) · 4 Agenda e Inteligência Comparativa (`agenda_comparativa.py <pasta>`). Demo de prospecção: skill demo-prospect.
- Diretorias atuais e fins de mandato: `documentos/agencias/diretorias_hoje.md` (`python3 pipeline/diretorias_hoje.py`).

## Pendências: DOU e mandatos (04/12/2026)
**Fluxo** (tabela completa em `docs/checagem_mensal.md`; passos do Mac em `docs/SABADO.md` seção 4/4b e `docs/BAIXAR_DOU_NO_MAC.md`):
- Semanal (Radar «Sucessão», Panorama «Diretoria»): principal = `python3 pipeline/senado_indicacoes.py --atualizar` (nuvem, grava `data/sabatinas.json`); conferência = `baixar_dou_mac.py --dias 14` no Mac, manual.
- Dia 1: principal = DOU do mês anterior (`DO2` + `DO2E`, `--dias 35`, Mac); conferência = gov.br da agência + Senado; fecha vacâncias, substitutos e `cadeiras.json`; depois `python3 pipeline/diretorias_hoje.py`.
- Regra de ouro: sem ato, `ato_dou` null, `ato_status` `nao_localizado`, `fonte_alternativa` e `verificar`; o documento do cliente diz «ato a confirmar».
- Da nuvem abrem: Senado (dados abertos e www25), gov.br das agências (HTTP 429: tentar de novo depois) e notícias. Bloqueados: in.gov.br, INLABS, Planalto, DOE-SP, ARTESP, ALESP. Subagente `pesquisador-mandatos` não tem Write: devolve JSON.

**Em aberto:**
- DOU semanal **sem automação** (nem no `monitorar.sh` nem no agendamento do Mac): hoje é comando manual.
- Retenção da INLABS **não medida**: rodar `python3 pipeline/baixar_dou_mac.py --teste` no Mac e guardar o resultado do log (`data/fontes_dou/log_execucao.jsonl`).
- 23 mandatos com `ato_status` `nao_localizado` (contagem de 04/12/2026 em `data/mandatos.json` e `data/*/mandatos.json`: ANATEL 14, ARTESP 7, ANAC 1, ANM 1). Resolver com o DOU baixado no Mac ou com `python3 pipeline/conferir_dou.py` (a ARTESP depende do DOE-SP, não do DOU); ao achar o ato: `ato_dou`, `ato_dou_url`, `dou_conferido`, tirar o `nao_localizado`, regerar `diretorias_hoje.py`.
- ANAC: Decreto de 10/02/2026 e Portaria de Pessoal nº 190/2026 (texto nunca lido, erro 502); ANATEL: Portarias nº 1.048 e 1.077 de 2026 sem data de publicação (lista completa em `docs/BAIXAR_DOU_NO_MAC.md`, seção 7).
- ARTESP: nomeação no DOE-SP, fora do DOU e fora do `senado_indicacoes.py` (estadual); conferir por PDF que o usuário mandar.
- **Boletim e Radar ainda não imprimem a data da última conferência** (`dou_conferido`): só o Doc1A (`pacote_mandatos.ato_info`) e o dossiê de entidade usam o campo. Regra definida, implementação pendente nos geradores.
- `data/sabatinas.json`: rodar `--atualizar` no início de cada checagem; registros sem `origem` `senado_indicacoes.py` (cadastrados à mão) são preservados pelo script.

## ANATEL lote60 (13/12/2026)
- 60 reuniões (2018–2025) analisadas: 548 itens, 1.509 votos, 100% válidas. ANATEL: 133/133 com texto analisadas; 13 sem legenda.
- Conferência cega `anatel_lote60` (22 itens, 11 reuniões): relator 90,9%, resultado 86,4%, voto por diretor **80,9%** (abaixo do padrão ~94%). Causa provável: legendas 2018–2020 com um só marcador de tempo e presidente não nomeado (voto inferido). Pendente: revisar votos de presidente inferido e cadastrar Abraão Balbino e Silva (substituto 2020).
- 14/12: 5 reuniões 2018–19 reanalisadas (votos sem fala removidos). Rodada cega `anatel_lote60_b` (24 itens, 12 reuniões 2018–19): relator/resultado 100%, voto por diretor **61,2%** bruto. Das 38 diferenças, 29 são «não localizado» pelo conferente (legenda 2018–19 não identifica quem fala; base usa proclamação de unanimidade). Contradição real ≈ 9/98 (≈ 91% excluindo não localizados). **Regra: ANATEL 2018–2019 = confiança menor nos votos individuais; relator e resultado confiáveis.** Sempre avisar na cobertura.

## Estado em 18/12/2026 (arquivo IRIS, rotina semanal, normas, planos)
- **Quórum e vacâncias (pergunta de imprensa, resposta só no chat):** `python3 pipeline/quorum_agencias.py --md documentos/agencias/quorum_medido.md` mede, desde 2023, reuniões por nº de presentes, empates citados na sessão e itens não decididos (4 × 5 presentes); `documentos/agencias/quorum_hoje.md` é o quadro de hoje das 12 agências (votantes, vagas, desempate, prazos de substitutos); `docs/leis/quorum_agencias.md` traz as regras com artigo (números de artigo a conferir no Planalto antes de ir a cliente). **Mandatos NÃO atualizados nos JSON:** ver correções listadas no fim de `quorum_hoje.md` (ANA presidência interina = Larissa Rêgo; ANCINE falta Galantine; ANEEL fim_nota da Ludimila errado; ANM/ANTAQ/ANPD/ANS/ANTT/ANVISA com substitutos novos). DOU de 08–18/12 só no Mac: `python3 pipeline/baixar_dou_mac.py --todas --dias 35` (senha pedida no Terminal).
- **Auditoria do quórum (20/12/2026):** `documentos/agencias/auditoria_quorum.md`. Casos distintos em vez de registros, sessões em vez de vídeos, critério estrito de «não decidido»; ANEEL sem voto de qualidade em norma; ANM 5+1; ANATEL 4; ANVISA 2; ANP 1. `quorum_hoje.md` corrigido. **Pendente (aguarda o Mac):** DOU de 08 a 20/12 e atos vazios de 2026 (bloco 2 de `MAC/COLAR_NO_TERMINAL.md`, agora com `--com-periodos`), coleta das 12 agências (bloco 1), normas da semana; depois aplicar os atos em `mandatos.json` e regerar `diretorias_hoje.py`, `quorum_hoje.md`.
- **Decisões confirmadas:** Bronze sem Radar semanal (add-on R$ 500); Ouro/Platinum sem «Decisões do tema».
- **ANVISA completa:** 288/288 reuniões analisadas (212 de 2018–2022 no lote de 16–18/12). Conferência cega do lote (20 itens, 10 reuniões): relator 100%, resultado 95%, voto por diretor 97,6% (82/84), em `agencias/anvisa/qualidade/` (rodada `anvisa_2018_22` em `pipeline/amostra.py`).
- **Arquivo IRIS 2026:** `python3 pipeline/exportar_iris.py --com-pdfs` agora inclui `reunioes_2026.csv` (todas as reuniões colegiadas do ano, com situação, confiança, links e motivo da lacuna). Lacunas sem solução hoje: ANATEL (atas), ANTT jan–abr, ANAC 4 presenciais, ANS 3; ANAC eletrônica só com documento, sem votos.
- **Pendências:** `pipeline/pendencias.py` cobre as 11 agências com o mesmo recorte do quadro (ANEEL 2019+). Faltam analisar: ANS 100 reuniões; eventos (ANEEL 185, ANP 214, ANS 69…); boletins de nov/2026 de ANTT, ANM, ANTAQ.
- **Normas:** `python3 pipeline/normas_indexar.py` (banco `data/normas/normas.db`, regerável, fora do git) e `normas_indexar.py busca "<regex>" --ag <ag> --dias 30`. O Radar ganhou página «normas no Diário Oficial que citam o seu tema». Só nov–dez/2026 coletados; 2018–2025 pendente (Mac, INLABS).
- **Planos:** `docs/PLANOS_E_DOCUMENTOS.md` e `.xlsx` (gerados por `pipeline/tabela_planos.py` a partir de `proposta_pacotes_docx.py`); valem as cotas Bronze/Prata/Ouro/Platinum.

## 22/12/2026: ANS completa e base da ANPD
- **ANS:** 100 reuniões de 2018–2022 analisadas; 193 no total. Conferência cega `ans_2018_22`: relator e resultado 80% (16/20); voto 87% quando audível (40/46). 2018–2019 votam em coro: não usar para perfil individual.
- **ANPD:** 176 circuitos deliberativos de 2021–2026 lidos das atas oficiais; ver `agencias/anpd/qualidade/conferencia_atas_cd.md`. Atualizar: `python3 pipeline/baixar_atas_anpd.py`, `python3 pipeline/atas_anpd_para_analise.py`, `bash pipeline/ag.sh anpd python3 pipeline/05_indexar.py`.
- **Falta:** ANTT `6A8-zT0Sipw` (Whisper no Mac); atas da ANEEL (site bloqueado daqui); razões de voto da ANPD.

## Eventos, 22/12/2026
Os 541 eventos da fila foram analisados (0 pendentes). Conferência cega: ANEEL 18/20, ANP 20/20, ANS/ANA/ANAC/ANVISA/ANTAQ 18/20 (as 2 divergências foram relidas e a análise ficou). Falas literais e minuto: `pipeline/checar_eventos.py <ag>` = 0 problema em todas. Eventos em dois vídeos: `pipeline/eventos_repetidos.py`. Datas e mandatos: `pipeline/checar_datas_mandatos.py`. Coleta que apaga data: `pipeline/restaurar_datas.py`. Quórum: 890 sessões desde 2023.

**22/12/2026 (vale sobre os números acima):** total de sessões desde 2023 é **863** (ANEEL 169), não 889/890; vaga + ausência na ANEEL são **7** processos, não 5. Relatório: `python3 pipeline/relatorio_quorum.py`.
