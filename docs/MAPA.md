# Mapa do repositório (scripts, skills e agentes)

Gerado por `python3 pipeline/mapa.py` a partir das descrições de cada arquivo (não editar à mão). Roteiro: `docs/CONTINUAR.md`; completude: `COMPLETUDE.md`.

## Scripts (`pipeline/`)

| Script | O que faz |
|---|---|
| `00_init_db.py` | — |
| `01_coletar.py` | Lista os vídeos de um canal (abas /videos e /streams) -> data/videos.jsonl, com `tipo` e `prioridade`. Uso: 01_coletar.py @canalANTT [anos] (anos=0: sem corte; lê videos, streams, shorts e playlists;… |
| `02_transcrever.py` | Baixa a legenda pt de cada vídeo de data/videos.jsonl -> data/transcricoes/{id}.json [{t, d, x}] (retomável). Ordem: youtube-transcript-api; fallback yt-dlp (json3). Processa por prioridade… |
| `03_preparar.py` | Prepara cada transcrição para leitura/análise: turnos de fala (separados por '>>'), marcadores de pauta e menções normalizadas a diretores. Saída: data/analise/{id}.turnos.json e data/analise/{id}.md… |
| `05_indexar.py` | Carrega data/analise/*.analise.json em data/regulacao.db (tabelas de schema2.sql) e normaliza diretores, temas e categorias de voto. |
| `07_preparar_eventos.py` | Prepara resumos de leitura (data/analise_eventos/<id>.md) de audiências/participativas/workshops/romeiros: abertura (15 min), janelas ±75 s em torno de falas/menções de diretores e encerramento, com… |
| `ag.sh` | Roda qualquer comando do pipeline para uma agência. A ANTT (piloto) usa a raiz (data/); as demais usam data/<sigla>/ através de uma «raiz virtual» data/<sigla>/.raiz (data -> ..,… |
| `agenda_comparativa.py` | Documento 3 «Agenda e inteligência comparativa» do pacote cliente completo (docs/PACOTE_CLIENTE_SPEC.md, 04/12/2026). PDF AUTÔNOMO de 7 páginas, com capa própria (design.capa), padrão do dossiê… |
| `alerta_pauta.py` | Alerta pré-pauta (produto D) do pacote «cliente completo» (docs/PACOTE_CLIENTE_SPEC.md): 1 a 2 páginas no padrão do dossiê (design.py), sem capa. página 1 item do cliente na pauta publicada (relator,… |
| `amostra.py` | Conferência por amostra. Uso: amostra.py sortear / comparar sortear: sorteia (semente fixa) 6 reuniões por ano (2019-2024) e 3 itens por reunião; grava data/qualidade/amostra_cega.json (sem votos) e… |
| `apresentacao_nery.py` | Apresentação institucional do Grupo Nery (comercial), no padrão visual dos relatórios, com densidade de whitepaper. Não cita ferramenta, repositório nem método de coleta. Uso: python3… |
| `ata_para_analise.py` | Cria análises a partir de atas oficiais para reuniões SEM vídeo analisado. Uso: bash pipeline/ag.sh anm python3 pipeline/ata_para_analise.py Gera data/analise/ata_<TIPO>_<NNN>.analise.json (mesmo… |
| `atas_2026.py` | Deliberações «só da ata»: reuniões de diretoria de um ano que têm ATA oficial publicada mas NÃO estão na base (sem vídeo ou sem análise). Lê data/<ag>/documentos_<ano>.json (entradas tipo=ata e… |
| `atas_anpd_para_analise.py` | ANPD: transforma as atas dos circuitos deliberativos (data/anpd/atas/txt, de baixar_atas_anpd.py) em .analise.json. Uso: python3 pipeline/atas_anpd_para_analise.py (depois: bash pipeline/ag.sh anpd… |
| `atas_mac.py` | Mac (só leitura pública, sem senha): baixa atas/pautas/deliberações de 2026 das agências cujos sites a nuvem não abre (ANTT, ANEEL, ANAC, ANATEL, ANA, ANS, ANTAQ). Parte das páginas-índice oficiais,… |
| `auditar.py` | Auditoria da base e dos relatórios entregues. Uso: python3 pipeline/auditar.py [pasta_relatorio ...] Base (ANTT e ANM): integridade referencial, links (minuto dentro da duração do vídeo), trecho… |
| `auditar_falas.py` | Auditoria automática das falas citadas num documento (skill auditoria-falas). Para cada «trecho literal» seguido de link do YouTube com &t=, confere se o trecho existe na transcrição do vídeo e se o… |
| `baixar_atas_aneel.py` | Baixa as atas e pautas das reuniões públicas da diretoria da ANEEL (www2.aneel.gov.br não abre da nuvem: rodar NO MAC). As atas trazem o voto de cada diretor e corrigem a atribuição de quem só disse… |
| `baixar_atas_anpd.py` | Baixa pautas, atas e votos do Conselho Diretor da ANPD publicados em gov.br (circuitos e reuniões). Funciona na nuvem. Uso: python3 pipeline/baixar_atas_anpd.py [--ano 2026] [--so-indice] Saída:… |
| `baixar_dou_mac.py` | Baixa do DOU (Seção 2 e edições extras, oficial, via INLABS da Imprensa Nacional) os atos de pessoal de cada agência (nomeação, exoneração, recondução, designação/convocação de substituto, vacância,… |
| `baixar_leis.py` | Baixa do Planalto o texto compilado das leis e converte em docs/leis/<id>.md. O Planalto bloqueia IPs de nuvem (redireciona para gov.br/planalto): RODE NO MAC. Uso: python3 pipeline/baixar_leis.py… |
| `baixar_tudo.sh` | Baixa TODAS as transcrições pendentes, sozinho: roda em lotes, envia ao GitHub a cada lote e dorme quando o YouTube limita (429). Uso: caffeinate -i bash pipeline/baixar_tudo.sh |
| `boletim.py` | Boletim mensal da agência (pacote «cliente completo», docs/PACOTE_CLIENTE_SPEC.md): 7 páginas no padrão de pipeline/design.py. capa com KPIs · 01 o mês em números e as decisões por tema · 02… |
| `boletim_cliente.py` | Boletim mensal DO CLIENTE (peça 2 do pacote), todo no padrão Grupo Nery (pipeline/design.py): capa · sumário · 01 Na próxima reunião (alerta pré-pauta) · 02 Suas perguntas (uma página por resposta) ·… |
| `capa_linkedin.py` | Capa (fundo do perfil) do LinkedIn do Grupo Nery: faixa de fotos de setor + logo. Tamanho oficial 1584 x 396; sai também em 2x. Três versões (A, B, C) e prévias com o molde do perfil. Uso: python3… |
| `checagem_mensal.py` | Checagem do dia 1 (rodar em outro chat todo mês): o que mudou ou precisa conferir na diretoria de cada agência. Uso: python3 pipeline/checagem_mensal.py [antt anm antaq anpd artesp ...] (sem… |
| `checar_datas_mandatos.py` | Duas conferências na base inteira (só leitura): 1) data da sessão × data ou ano escritos no título do vídeo; 2) voto de diretor fora do mandato (mandatos.json), que costuma ser nome trocado, voto… |
| `checar_documento.py` | Testes automáticos de documento de cliente/demo (HTML ou PDF). Exit 1 se algum teste GRAVE falhar. Uso: python3 pipeline/checar_documento.py <arquivo.html/.pdf> [...] [--demo] [--paginas 6-7]… |
| `checar_eventos.py` | Confere falas de eventos contra a transcrição: o trecho existe? o minuto bate (até 120 s)? o diretor está no cadastro? Uso: checar_eventos.py <ag> [id ...] (sem ids: todos). Sai com 1 se houver… |
| `checar_integridade.py` | Checagem antes de commit (obrigatória; ver .claude/skills/cuidados-pipeline). Uso: python3 pipeline/checar_integridade.py [--atualizar] Falha (código 1) se: - algum arquivo versionado em pastas… |
| `checar_logo.py` | Confere logos PNG (sem fundo) antes de entrar em documento e grava a FOLHA DE CONTATO para olhar. Uso: python3 pipeline/checar_logo.py logo_semfundo.png [logo_claro.png ...] GRAVE (código 1): sem… |
| `cobertura.py` | Gera COBERTURA.md: vídeos publicados x transcritos x analisados, por ano e tipo. Uso: python3 pipeline/cobertura.py |
| `cobertura_resposta.py` | Bloco «Cobertura desta resposta» — rodar antes de TODA resposta sobre diretor/assunto. Uso: python3 pipeline/cobertura_resposta.py <agencia> [diretor] [tema] [AAAA-AAAA] Diz: o que existe no canal ×… |
| `colar_transcricao.py` | MAC: baixa sozinho o texto das reuniões de diretoria (2023 em diante) que faltam, sem login e sem espera, e as fotos oficiais. Para no bloqueio do YouTube e, colado de novo, continua do que falta.… |
| `coletar_todas.sh` | COMANDO ÚNICO DO MAC: coleta ANTT, ANM e ANTAQ em sequência (só baixa o que falta) e mede o tempo de cada uma. Uso: cd ~/REGULACAO-GRUPONERY && git pull && caffeinate -i bash… |
| `coletar_tudo_e_enviar.sh` | COLETA TOTAL (rodar no Mac): inventaria TODO o canal (sem corte de ano; videos, streams, shorts e playlists), baixa todas as transcrições que faltam e envia tudo ao GitHub a cada lote. Pode ser… |
| `completude.py` | Painel de COMPLETUDE de todas as agências (2018+): vídeos, diretoria, mandatos, agenda, prazos, comparativa, processos de clientes e qualidade. Gera COMPLETUDE.md e imprime a tabela. Uso: python3… |
| `concessoes_extrair.py` | Extrai concessões rodoviárias das páginas oficiais da ANTT baixadas em data/concessoes/mac/ (antt_rodovias__*.html) e acrescenta a data/concessoes/contratos_f1.json sem duplicar nem apagar. Uso:… |
| `concessoes_mac.py` | Mac (só leitura pública, sem senha): baixa as páginas/listas oficiais de concessões e arrendamentos para data/concessoes/mac/, com data e URL. A nuvem depois extrai as datas de fim e completa… |
| `confere_links.py` | Confere se cada link «trecho literal ▶ minuto» cai NA FALA: minuto do link a até 15 s do ponto onde o trecho aparece na transcrição. Uso: python3 pipeline/confere_links.py <documento.html> [--ag… |
| `conferencia_eventos.py` | Conferência dos eventos (audiências/participativas/workshops). Uso: conferencia_eventos.py trechos -> confere AUTOMATICAMENTE se cada trecho literal de fala de diretor existe na transcrição perto do… |
| `conferir_dou.py` | Baixa o texto de cada ato do DOU citado numa tabela de mandatos (links extraídos do PDF), para a conferência auditável. Roda NO MAC (o in.gov.br não abre da nuvem). Uso: cd ~/REGULACAO-GRUPONERY &&… |
| `conferir_inventario.py` | Reconferência rápida do inventário de vídeos (sem baixar nada). Para cada agência: (a) ids que sumiram do videos.jsonl em relação a um commit anterior (--antes <ref>, padrão HEAD~40); (b) buracos na… |
| `conferir_iris.py` | Compara o que está no outro sistema (CSV exportado do resultado de conferencia.sql) com o último pacote gerado por exportar_iris.py. Uso: python3 pipeline/conferir_iris.py <exportado.csv>… |
| `conferir_mandatos.py` | Confere os mandatos contra uma 2ª fonte (Senado: data/sabatinas.json) e testes internos; grava documentos/agencias/conferencia_mandatos.md. Estados: confirmado_2_fontes (DOU conferido + Senado),… |
| `consulta.py` | Consulta a base: perfil por diretor/tema, busca de texto e lista de itens com citação (link do YouTube no minuto). Uso: consulta.py perfil "Alex Azevedo" [--tema onibus] consulta.py ficha "Lucas… |
| `contatos_mac.py` | Completa contatos INSTITUCIONAIS dos prospects abrindo o site oficial de cada empresa (rodar NO MAC: a nuvem é bloqueada). LGPD: guarda só e-mail genérico do domínio da empresa (contato@, ri@,… |
| `contatos_xlsx.py` | Junta documentos/comercial/contatos_*.csv numa planilha com uma aba por bloco: documentos/comercial/prospects_contatos.xlsx. |
| `cotas_produtos.py` | Gera a pasta «COTAS - PRODUTOS/» na raiz: uma subpasta por cota (Bronze, Prata, Ouro, Platinum; sem Apoiador desde 08/12/2026) e um .md por documento entregue (semana 1–4 e mensais), com o que traz e… |
| `cruzar_atas.py` | Cruza as análises (vídeos) com as atas oficiais. Uso: bash pipeline/ag.sh anm python3 pipeline/cruzar_atas.py Entrada: data/atas/indice_atas.json (tipo ROP/REP, numero, data, itens[id, relator,… |
| `dashboard.py` | Dashboard HTML (protótipo estático) — Monitoramento de Processos Regulatórios, 8 abas, dados reais embutidos, design Grupo Nery. Uso: python3 pipeline/dashboard.py clientes/<x>/<pasta> →… |
| `dashboard_demo.py` | Dashboard DEMO de Monitoramento de Processos Regulatórios (Circle / IRIS / Grupo Nery) — 8 abas, 3 camadas (Monitorar → Analisar → Antecipar). Dado PÚBLICO real da base (ANTT) de um grupo… |
| `dashboard_geral.py` | Dashboard GERAL de consulta (todas as agências com base de votos, várias empresas ao mesmo tempo) — HTML único, dados públicos, design Grupo Nery. Filtros: agências, empresas (uma ou várias, por… |
| `demo_empresa.py` | DEMO de prospecção (4 páginas, só dado público): mostra o suficiente para a empresa querer o resto. Uso: python3 pipeline/demo_empresa.py <ag> "<Nome da empresa>" "<alias1/alias2>" [--foto… |
| `demonstrativo.py` | DEMONSTRATIVO DE INTELIGÊNCIA REGULATÓRIA — documento padrão de 6 páginas (16:9) para empresa nova (skill demonstrativo-regulatorio, comando /demo). Uso: python3 pipeline/demonstrativo.py <slug>… |
| `desfecho.py` | Desfecho de um item para o interessado (empresa): favorável / desfavorável / parcial / neutro. Usa o texto do voto do RELATOR + resultado + resumo, porque «aprovado por unanimidade» só diz que o voto… |
| `design.py` | Sistema de design único dos documentos (padrão Grupo Nery, nov/2026). Cores fixas: azul petróleo #003B4C + lilás #BCCFFF + cinzas. No máximo 2 cores por página; status em tons de azul/cinza com… |
| `diretores_lib.py` | Funções compartilhadas do organizar.py e do diretores_pasta.py (pasta por pessoa diretores/<ag>/<nome>/): slug, casamento EXATO e conservador de mandato (sem «primeiro nome»), falas por nome… |
| `diretores_pasta.py` | Pasta por pessoa na raiz: diretores/<agência>/<nome>/ (ficha.md, foto oficial, perfil.md, votos.csv, falas.md, mandato.md) + índices README. Uso: python3 pipeline/diretores_pasta.py… |
| `diretorias_hoje.py` | Quem está HOJE em cada diretoria (12 agências federais da tabela IRIS + ARTESP, estadual): cargo, início, fim, titular/substituto, ato (tipo, data e link; «ato a confirmar» quando ato_dou é null) e… |
| `dirigentes.py` | Perfis de dirigentes (diretores e superintendentes): fonte canônica em data/<ag>/dirigentes/<slug>.json (+ <slug>.jpg). Uso: python3 pipeline/dirigentes.py migrar (cria a pasta a partir de… |
| `documentos_agencia.py` | Documento público da AGÊNCIA (não de empresa): panorama da diretoria, decisões, temas, prazos, relatorias, mandatos/vacância e transparência. Vai para documentos/agencias/<ag>/panorama_<ag>.pdf (pode… |
| `dossie_ativo.py` | Dossiê de um ATIVO (terminal, arrendamento, concessão): todas as deliberações da diretoria sobre ele, empresas afetadas e voto de cada diretor. Uso: python3 pipeline/dossie_ativo.py <ag> "<regex do… |
| `dossie_entidade.py` | Dossiê de uma ENTIDADE/EMPRESA num tema da agência (ex.: ONS em transmissão na ANEEL), para prospecção completa (não demo). Uso: python3 pipeline/dossie_entidade.py <ag> "<regex entidade>" "<regex… |
| `dossie_regras.py` | Regras puras (sem argv, sem banco) do dossie_entidade.py — testáveis à parte. Nasceram da conferência de 03/12/2026 (docs/erros_documentos.md, tipos 39–60): - ids_materia(): números de REH / CP / AP… |
| `dossies_prospeccao.sh` | — |
| `dou_links_mac.py` | Confere NO MAC (a nuvem não abre o in.gov.br) se cada link do DOU de documentos/agencias/provas_mandatos.csv leva à página do ato certo: abre a URL, tira o HTML e exige o NOME da pessoa na página… |
| `dou_resolver_mac.py` | Resolve NO MAC o link CERTO (in.gov.br/web/dou/-/<slug>) de cada ato do DOU salvo em data/fontes_dou/<ag>/*.txt. Por quê: os links «pesquisa.in.gov.br/imprensa/jsp/visualiza…» (visualizador antigo,… |
| `empresas_por_agencia.py` | Empresas com itens nas reuniões de diretoria, por agência (zero token: só lê os .analise.json). Uso: python3 pipeline/empresas_por_agencia.py [--min 1] Saída pública:… |
| `eventos_repetidos.py` | Acha eventos publicados em dois vídeos (transmissão e cópia) comparando sequências de 6 palavras das transcrições e grava em data/[ag/]duplicatas_manuais.json (o mais curto aponta para o mais longo).… |
| `exportar_iris.py` | Pacote «gostinho» para o app IRIS Regulação (Supabase): SÓ deliberações + votos, de um ano (padrão 2026). Uso: python3 pipeline/exportar_iris.py [--ano 2026] [--com-pdfs] --com-pdfs: inclui… |
| `faltantes.py` | O que falta coletar/analisar em TODOS os canais: por agência, tipo e ano — no canal / com texto / analisado — e a lista dos vídeos de diretoria sem texto. Uso: python3 pipeline/faltantes.py →… |
| `fila_whisper.py` | Fila de reuniões de diretoria (2018+) sem texto utilizável, para o Whisper no Mac: mais recentes primeiro, sem privadas nem duplicatas. Uso: fila_whisper.py → «agencia id» por linha fila_whisper.py… |
| `fotos_mac.py` | MAC: baixa em alta resolução as fotos oficiais (Flickr de órgãos públicos) que a nuvem não alcança. Não recorta nem troca nada: grava em data/<ag>/dirigentes/brutas/<slug>.jpg; a nuvem confere a… |
| `guias_documentos.py` | Gera os guias organizados de cada documento e de cada etapa da jornada do cliente: documentos/jornada/<NN_etapa>.md e documentos/pacote/<documento>.md (+ README de cada pasta). Fonte única: as… |
| `indexar_leis.py` | Indexa docs/leis/**/*.md em data/leis.db (tabela leis + FTS5 leis_fts), quebrando por artigo. Cabeçalho esperado no .md: linhas «# <nome>» e «URL: <url>». Artigos começam com «Art. N». Uso: python3… |
| `iniciar_agencia.py` | Começa uma agência nova em 1 sessão: pasta, raiz virtual, config a partir do modelo, prompts de análise/evento. Uso: python3 pipeline/iniciar_agencia.py <sigla> @Canal "Nome da agência" [--simular]… |
| `instalar_agendamento_mac.sh` | Instala um agendamento semanal (sábado 08:00) no Mac usando launchd. Desinstalar: launchctl unload ~/Library/LaunchAgents/br.antt.monitor.plist |
| `inventario_documentos.py` | Gera docs/DOCUMENTOS.md: TODOS os documentos que o projeto tem (arquivos no repositório), os que sabe GERAR (script + skill) e as POSSIBILIDADES de documentos novos. Arquivos de clientes/ não entram… |
| `inventario_github.py` | O que está versionado no GitHub, por agência, e o que fica fora de propósito. Gera docs/NO_GITHUB.md. Uso: python3 pipeline/inventario_github.py |
| `ligar_atas_mac.py` | Liga os PDFs baixados no Mac (data/atas_mac/<ag>/ + indice.json, de pipeline/atas_mac.py) às reuniões de diretoria do ano na base (data/<ag>/regulacao.db) e grava em data/<ag>/documentos_<ano>.json,… |
| `mac_tudo.sh` | COMANDO ÚNICO DO MAC: traz tudo o que falta das agências e envia ao GitHub. Bloco pronto: MAC/COLAR_NO_TERMINAL.md, bloco ÚNICO. Etapas: 1 Diário Oficial (única que pede e-mail e senha, logo no… |
| `mandatos_docs.py` | Todos os diretores das 12 agências: início/fim legal, entrada e saída efetivas. Leitura de data/<ag>/mandatos.json (ANTT: data/mandatos.json). Zero token. Saída:… |
| `mandatos_mac.py` | UM comando no Mac para conferir no DOU todos os mandatos sem ato do DOU confirmado (13 agências). Para cada pessoa de documentos/agencias/provas_mandatos.csv sem linha tipo=DOU confirmada, busca na… |
| `mapa.py` | Regenera docs/MAPA.md (scripts, skills, agentes e comandos) a partir das descrições de cada arquivo — nada fica de fora. Uso: python3 pipeline/mapa.py (rodar sempre que criar script, skill ou agente;… |
| `mapa_tema.py` | Mapeamento de um assunto por diretor (usado em todo relatório de consultoria): como cada diretor em exercício votou em itens que casam com uma regex (assunto + resumo), quem relatou, desfecho,… |
| `marca.py` | Marca comum dos PDFs: parceiro (padrão Circle) + «em parceria com Grupo Nery». Venda só por parceiro revendedor. Uso nos geradores: from marca import parceria_html, MARCA_CSS → coloque… |
| `monitor.py` | Monitor de empresas/temas por cliente (funcionalidade 10). Uso: python3 pipeline/monitor.py [--dias 7] [--cliente X] Config: data/monitor.json (fica no repositório SEM dados sensíveis; use apelidos… |
| `monitor_8blocos.py` | Documento «Monitoramento de processos: os 8 blocos» para 1–3 processos de um cliente (padrão Grupo Nery, página cheia). Blocos: 1 visão geral · 2 mapeamento · 3 inteligência de prazo · 4 agenda · 5… |
| `monitoramento.py` | Monitoramento de Processos: documentos 3 e 4 do pacote (mesmo visual do relatório em painel). raio_x → «Raio-X dos Processos» (blocos 1 Visão geral, 2 Mapeamento, 3 Prazo, 8 Visão do cliente) agenda… |
| `monitorar.sh` | Monitor (Mac, sábado 08:00 pelo agendamento): coleta rápida de TODAS as agências da fila + pautas/calendários/consultas (bruto) e envia ao GitHub. Uso manual: bash pipeline/monitorar.sh Agendar: bash… |
| `normas_indexar.py` | Indexa as normas do DOU (data/normas/<ag>/indice.jsonl + .txt) num banco SEPARADO e pequeno: data/normas/normas.db (FTS5). Fora do regulacao.db de propósito (não pesa nele). Regerável: python3… |
| `notas_cliente.py` | Notas «O que observar» para o cliente (skill notas-ao-cliente) e placar de cada decisão. Regra: só aparece o que se aplica aos processos/agenda daquele cliente; no máximo 5 notas, ordenadas por… |
| `organizar.py` | Gera a árvore organizada agencias/<agencia>/ a partir de data/ (fonte de trabalho). Idempotente: apaga e recria (exceto agencias/<ag>/qualidade/). Uso: python3 pipeline/organizar.py [antt] (rodar… |
| `pacote_boletim.py` | Dados do Boletim mensal do pacote «cliente completo» (docs/PACOTE_CLIENTE_SPEC.md, 04/12/2026). Biblioteca sem argv: o gerador de páginas é pipeline/boletim.py. Agnóstico de agência; nenhum número… |
| `pacote_demo.sh` | Pacote «cliente completo» (Ouro) para uma entidade — skill pacote-demo e docs/PACOTE_CLIENTE_SPEC.md. Saída em clientes/_prospeccao/<slug>/demo_pacote/entrega/DEMO_<EMPRESA>_<NN>_<Titulo>.pdf (fora… |
| `pacote_mandatos.py` | Mandatos, atos do DOU e cadeiras para os documentos do pacote «cliente completo» (Doc1A diretoria e mandatos; reaproveitável por boletim, radar e dossiês). Sem argv e sem banco: lê data/<ag>/… |
| `pacote_mensal.sh` | Pacote mensal do cliente (skill pacote-mensal): 4 PDFs + checagens + cópia para entrega/. Uso: bash pipeline/pacote_mensal.sh clientes/<x>/<pasta> AAAA-MM |
| `pacote_raio_x.py` | Documento 1B «Raio-X dos processos» do pacote cliente completo (docs/PACOTE_CLIENTE_SPEC.md, 04/12/2026). PDF AUTÔNOMO de 7 páginas, com capa própria (design.capa), padrão do dossiê (design.py): capa… |
| `pacote_temas.py` | Dados do Documento 2 «Temas mais votados do mês» (pacote cliente completo, docs/PACOTE_CLIENTE_SPEC.md, 04/12/2026). Biblioteca sem argv: o gerador de páginas é pipeline/temas_mes.py. Agnóstico de… |
| `pacote_votos.py` | Votos por diretor para os documentos do pacote «cliente completo» (Doc1A comparadores; reaproveitável por boletim e radar). Mesma regra de divergência do dossie_entidade.py (_div_regra), sem a… |
| `painel_dados.py` | Gera os JSONs do painel web (Painel ANTT · ANM) a partir dos bancos. Uso: python3 pipeline/painel_dados.py [pasta_saida] Depois: subir cada JSON como asset do artifact e atualizar… |
| `pautas.py` | Pautas futuras e calendário (Proposta 2, bloco 4 · Agenda). Só fontes públicas; nada de contornar bloqueio. Uso: python3 pipeline/pautas.py <ag> [--proximas 3] - Calendário oficial:… |
| `pautas_mac.py` | (rodar NO MAC) Baixa as páginas públicas de calendário, pautas e consultas públicas das agências (a nuvem não abre gov.br) e salva o bruto em data/<ag>/brutos/<data>/ para a nuvem extrair… |
| `pdf_leve.py` | Deixa os PDFs leves para folhear: sem transparência/blur (camadas que o leitor recompõe a cada página), fontes locais (Inter instalada), véus embutidos nas próprias fotos (preparar_fotos.py) e PDF… |
| `pdf_mandatos.py` | PDF «Diretorias e mandatos» das 12 agências federais, no padrão design.py (16:9), no desenho do PDF IRIS de 10/11/2026. Uso: python3 pipeline/pdf_mandatos.py [--marca iris/circle/nery/iris+circle]… |
| `pendencias.py` | O que está pendente hoje na operação (usado pelos lembretes). Uso: python3 pipeline/pendencias.py |
| `pendentes.py` | Processos sem decisão desde 2023: o que aconteceu depois (decidido ou pendente) e ligação com falta de diretor. Uso: python3 pipeline/pendentes.py preparar <pasta> [n_lotes] (monta os lotes de… |
| `planilha_cliente.py` | Planilha do cliente (xlsx): todas as decisões que citam a empresa (2018+) com voto de cada diretor, relator, desfecho e link. Uso: python3 pipeline/planilha_cliente.py clientes/<x>/<pasta>… |
| `planilha_votos.py` | Planilha Excel de votos por diretor (ANTT), a partir de data/regulacao.db (rode 05_indexar.py antes). Uso: python3 pipeline/planilha_votos.py [saida.xlsx] (padrão:… |
| `post_story.py` | Stories/posts 1080×1920 (Instagram/LinkedIn) do Grupo Nery no formato «palavra gigante com foto dentro das letras». Só número agregado e público; sem cliente, sem método de coleta. Marca: só Grupo… |
| `prazos.py` | Inteligência de prazo (bloco 3) — processos que passaram por MAIS DE UMA sessão (vista, retirada, retorno): tempo entre a 1ª aparição de um processo na diretoria e a decisão, por tipo/tema. Processo… |
| `prazos_mandatos.py` | Mandatos das 12 agências: início, fim, dias decorridos e dias que faltam HOJE, com situação da prova (ato do DOU). Uso: python3 pipeline/prazos_mandatos.py [--ag anac,antt] [--nome texto] [--todos]… |
| `preparar_fotos.py` | Gera os recortes fixos das fotos de setor para os relatórios (sempre as mesmas imagens, sem corte feio). Uso: python3 pipeline/preparar_fotos.py Entrada: docs/marca/setores/<setor>.jpg +… |
| `previa_completa.py` | Prévia COMPLETA gratuita (10–14 páginas) para prospect, só com dado público: capa, painel com falas, diretoria sem desfoque e controle por cadeira, temas da empresa analisados, agenda e «o que… |
| `previsao.py` | Previsão de votação por diretor (passado × futuro) — usada no relatório por empresa. Ideia simples e auditável: para cada diretor do colegiado atual, a taxa histórica de acompanhar o relator nos… |
| `proposta_iris_docx.py` | Proposta de SERVIÇO Grupo Nery × IRIS (cotas de associação), em DOCX: 1 documento por semana, documentos por cota (cotas maiores herdam os das menores), preço por documento, composição de custo… |
| `proposta_pacotes_docx.py` | Pacotes IRIS por PROCESSOS e AGÊNCIAS (Bronze/Prata/Ouro/Platinum), com preço efetivo por processo e por agência, add-ons, pacotes adicionais, o que sai em cada semana e a justificativa do preço… |
| `prospects_painel.py` | Painel de prospecção otimizado: documentos/comercial/prospects_painel.xlsx Junta prospects.csv + prospects_contatos.xlsx e calcula PRIORIDADE com dado da base: itens na diretoria nos últimos 24 meses… |
| `prototipo_desfechos.py` | PROTÓTIPO (1 página) do novo bloco «Desfechos»: 3 grupos (Decisão tomada · Em aberto · Outros) em barra empilhada, tabela de 1 linha por rótulo com n, % e os 3 processos mais recentes (nº, data, ▶… |
| `provas_mandatos.py` | Provas dos mandatos: para cada diretor, TODOS os links que sustentam as datas (DOU na página certa, Senado, agência, imprensa, PDF IRIS). Zero token. Saída: documentos/agencias/provas_mandatos.csv e… |
| `quadro_agencias.py` | QUADRO COMPARATIVO das 12 agências: coleta, texto, análise, o que falta, última coleta, mandatos e calendário. Skill quadro-agencias. Grava documentos/agencias/quadro_agencias.md e .csv… |
| `qualidade_lib.py` | Taxas da conferência cega lidas dos arquivos agencias/<ag>/qualidade/conferencia_*.md (nada escrito à mão). Usado por cobertura_resposta.py, consulta.py (ficha) e dossie_entidade.py. Formato dos .md:… |
| `quorum_agencias.py` | Quórum, vacâncias e empates nas agências: o que a base de votos mostra (somente leitura). Uso: python3 pipeline/quorum_agencias.py [--desde 2023-01-01] [--md documentos/agencias/quorum_medido.md] Por… |
| `radar.py` | Radar de Previsibilidade Regulatória — monitoramento contínuo de um cliente (1–2 páginas + resumo para e-mail). Quatro sinais + agenda, só FATOS com fonte (skill previsibilidade-regulatoria): 0.… |
| `raio_x.py` | Atalho: python3 pipeline/raio_x.py clientes/<x>/<pasta> (= pipeline/monitoramento.py <pasta> raio_x) |
| `reclassificar_unanimidade.py` | Reclassifica «unanimidade» sem base na legenda (regra de dez/2026, ANEEL clipes de 2018). Uso: python3 pipeline/reclassificar_unanimidade.py <ag> <lista_ids.txt> [--aplicar] Item cujo resultado diz… |
| `recorte_entidade.py` | Recorte por entidade para os documentos do pacote (raio-X, agenda, temas do mês, radar, alerta), com a mesma regra do dossie_entidade.py: entidade no INTERESSADO (ou, sem interessado, no assunto),… |
| `relatorio.py` | Relatório da consultoria (PDF, identidade Grupo Nery) a partir de uma pasta de semana do cliente. Uso: python3 pipeline/relatorio.py clientes/<cliente>/<AAAA-semNN> [--titulo "..."] [--agencia antt]… |
| `relatorio_agencia.py` | Relatório de apresentação de uma agência (PDF Grupo Nery), montado da base. Uso: python3 pipeline/relatorio_agencia.py antt/anm Gera agencias/<ag>/apresentacao/{perguntas.md, respostas/,… |
| `relatorio_diretoria.py` | Documento 1A «Diretoria e mandatos» de uma agência (pacote «cliente completo», docs/PACOTE_CLIENTE_SPEC.md): 7 páginas no padrão design.py. 1 capa (KPIs) · 2 Quem decide (todos os retratos,… |
| `relatorio_diretorias_retrato.py` | «Diretorias incompletas» em página em pé (piloto do formato novo): coluna estreita à esquerda (rótulo, ilustração do setor, número-chave) e conteúdo à direita. Os números vêm todos de… |
| `relatorio_empresa.py` | Relatório por EMPRESA (até 3 agências) — formato do rascunho de 11/2026 (identidade Circle, 16:9). Uso: python3 pipeline/relatorio_empresa.py clientes/<cliente>/<pasta> (lê empresa.json; gera… |
| `relatorio_escritorio.py` | Relatório para ESCRITÓRIO DE ADVOCACIA (linha atacado / parceria IRIS), só dado público: 1) próximas agendas, 2) como a diretoria votou em pautas parecidas com a atuação do escritório, 3) prospecção… |
| `relatorio_nery.py` | Relatório da EMPRESA no padrão Grupo Nery (azul + lilás; brochura com divisores de seção e páginas técnicas brancas). Mesmo conteúdo do relatorio_painel.py, mais as narrativas analíticas… |
| `relatorio_painel.py` | Relatório da EMPRESA em formato PAINEL (produto B, design 2026-11): capa com a foto do cliente (sem corte do assunto), painel-resumo (processos · calendário · desfechos · risco por diretor),… |
| `relatorio_processos_parados.py` | «Processos parados por falta de diretor» (IRIS + Grupo Nery): janeiro de 2023 a 22/12/2026, 11 agências. Pendentes hoje vêm de pipeline/pendentes.py consolidar (planilhas/itens_sem_decisao.json).… |
| `relatorio_quorum.py` | Relatório «Diretorias incompletas» (IRIS + Grupo Nery): processos travados por falta de diretor e quem pode votar hoje em 11 agências, de janeiro de 2023 a 22/12/2026. Todo número é lido dos dados:… |
| `relatorio_v2.py` | Relatório «Circle» (v2): apresentação 16:9, uma ideia por página. Uso: python3 pipeline/relatorio_v2.py <pasta> --titulo "..." [--subtitulo "..."] [--agencia antt] [--sem-marca] [--anexo] v3: capa +… |
| `restaurar_datas.py` | Recoloca em videos.jsonl datas, duração e marca de duplicata que uma coleta apagou, usando um commit de referência. Uso: restaurar_datas.py [commit] (padrão 67f58084, última versão íntegra de… |
| `retiradas.py` | Indicador de retirada de pauta (Radar de Previsibilidade Regulatória). Só FATOS: quem retirou, motivo dito na sessão (resultado/resumo), quantas vezes, dias até voltar, desfecho quando voltou, e taxa… |
| `revisar_portugues.py` | Revisão de português dos documentos (skill revisao-portugues): acentuação, crase óbvia, espaços, aspas e travessão. Não altera falas literais da legenda (entre «»). Uso: python3… |
| `screenshots_relatorio.js` | — |
| `secoes_consultoria.py` | Seções de consultoria do relatório (lidas de empresa.json), usadas por relatorio_empresa.py: - temas_consultoria: [{"titulo", "regex", "agencia"?, "desde"?}] → 1 página por assunto: como cada diretor… |
| `selo_demo.py` | Carimba «DEMONSTRAÇÃO» num PDF pronto: selo grande na capa (página 1) e faixa no rodapé de todas as páginas. Uso: python3 pipeline/selo_demo.py arquivo.pdf [...] (sobrescreve o arquivo; usado por… |
| `senado_indicacoes.py` | Indicações de diretores de agências reguladoras federais ao Senado (MSF = mensagens do Presidente da República). Fonte única: Dados Abertos do Senado (público, abre da nuvem e do Mac): lista do ano… |
| `similares.py` | Casos semelhantes (Proposta 2, bloco 7): os N itens da base mais parecidos com um texto (assunto de pauta, resumo de processo), por busca textual ponderada (FTS5/bm25) + bônus por tema e empresa.… |
| `split.py` | — |
| `tabela_planos.py` | Tabela única de planos (cotas), documentos e valores → docs/PLANOS_E_DOCUMENTOS.md e .xlsx. Lê PACOTES, ADDON, MAPEAMENTO, EXTRAS, DOCS e SEMANAS de pipeline/proposta_pacotes_docx.py SEM importá-lo… |
| `temas_mes.py` | Documento 2 do pacote «cliente completo»: «Temas mais votados do mês» de uma agência (7 páginas, docs/PACOTE_CLIENTE_SPEC.md). capa com KPIs do mês · 01 temas mais votados (barras, n) · 02 resultado… |
| `tirar_fundo.py` | Tira o fundo de logos/imagens (fundo uniforme) e grava versões transparentes, recortadas justo: <nome>_semfundo.png logo colorido sem fundo (para páginas claras) [fundo claro/liso: modo padrão]… |
| `transparencia.py` | Quadro comparativo de transparência e facilidade das agências (skill transparencia-agencias). Lê data/<ag>/transparencia.json (notas do agente auditor-transparencia) + números da base e escreve… |
| `triagem_eventos.py` | Triagem de eventos (audiências, workshops, participativas) por prioridade de análise (skill triagem-eventos). alta = audiência/consulta pública, tomada de subsídios, esclarecimento de leilão, revisão… |
| `vacancias.py` | Estatísticas de vacância de cadeira titular a partir de data/vacancias.json. Uso: python3 pipeline/vacancias.py [agencia] Gera agencias/<agencia>/mandatos/{README.md,vacancias.csv}. |
| `validar.py` | Valida data/analise/*.analise.json: JSON válido e campos mínimos. Uso: validar.py |
| `validar_evento.py` | Valida data/analise_eventos/*.evento.json. Uso: python3 pipeline/validar_evento.py |
| `validar_mandatos.py` | Valida data/<ag>/mandatos.json e data/<ag>/vacancias.json (a ANTT fica na raiz: data/mandatos.json, data/vacancias.json). Regras: JSON válido; raiz é lista de objetos; mandatos têm `diretor` ou… |
| `valor_analises.py` | Quanto das análises tem informação útil? Por agência: itens, % com relator, % com voto por diretor (≥2), % com justificativa, % com trecho literal, % procedimentais (informe/retirada/homologação sem… |
| `varrer_sem_decisao.py` | Separa, por agência, os itens sem decisão final desde 2023 e marca os que têm indício de falta de diretor (no resumo ou no trecho falado do item). Uso: python3 pipeline/varrer_sem_decisao.py <ag>… |
| `whisper_mac.sh` | TRANSCRIÇÃO POR ÁUDIO (Whisper) das reuniões SEM legenda utilizável — rodar NO MAC (o YouTube bloqueia download na nuvem). Só rode com aprovação do responsável. Baixa apenas o áudio, transcreve… |

## Skills (`.claude/skills/`)

| Skill | Quando usar |
|---|---|
| **agenda-comparativa** | Gera o documento 4 (agenda e comparativa — blocos 4, 6 e 7) com pipeline/agenda_comparativa.py: próximas pautas, precedentes e contradições da diretoria nos temas do cliente. Use quando pedir «agenda… |
| **agenda-pauta** | Coleta e mostra pautas e calendário oficial das próximas reuniões de diretoria (gov.br) com pipeline/pautas.py. Use quando pedir «próximas reuniões», «pauta da ANTAQ», «quando o item X entra em… |
| **alerta-pre-pauta** | Gera o alerta pré-pauta (produto D) — itens de interesse do cliente na pauta publicada, relator, como cada diretor votou em casos parecidos e previsão rotulada como inferência — com… |
| **analise-lote** | Analisa em lote as reuniões de diretoria que já têm texto mas ainda não têm .analise.json (qualquer agência; prioridade ANEEL) — fila, workflow de analistas em paralelo, validação, indexação e… |
| **atualizar-mandatos** | Importa uma tabela de composição de diretorias (PDF/planilha de terceiros, como o «IRIS Diretorias e mandatos», página da agência ou DOU), compara com data/<ag>/mandatos.json e… |
| **auditoria-falas** | Confere automaticamente cada trecho literal com link no minuto de um documento (HTML do relatório, boletim, raio-X, agenda, demo) contra a transcrição — existe? o minuto bate (±2 min)? Use antes de… |
| **auditoria** | Auditoria completa da base e dos relatórios — integridade, links no minuto, trechos literais, conferência cega, e afirmação por afirmação das respostas entregues. Use quando o usuário pedir… |
| **base-legal** | Busca e cita a base legal (leis das agências, Lei 13.848, Lei 9.784, LINDB, LGPD, LAI, conflito de interesses, regimentos internos) com pipeline/consulta.py lei. Use quando a pergunta envolver regra… |
| **boletim-mensal** | Gera o boletim mensal de uma agência (produto premium à parte) — mês em números, decisões por tema, divergências/vistas, quem relatou, empresas em pauta, diretoria (vagas, mandatos), eventos, o que… |
| **calendario-agencias** | Cadastra e mantém o calendário oficial de reuniões de diretoria e as pautas publicadas de TODAS as agências (ANTT, ANM, ANTAQ, ANEEL, ANP) em data/<ag>/calendario.json e data/<ag>/pautas/. Use no dia… |
| **casos-semelhantes** | Lista precedentes (decisões semelhantes) para um item ou processo, com voto de cada diretor, resultado e link no minuto, usando pipeline/similares.py. Use quando pedir «casos parecidos»,… |
| **checagem-mensal** | Checagem do dia 1 de cada mês — diretoria e superintendentes de cada agência mudaram? (nomeações, reconduções, renúncias, substitutos, vagas). Atualiza mandatos/vacâncias/bios/superintendentes e… |
| **checklist-documento** | Checklist obrigatório antes de enviar QUALQUER documento de cliente, prospect ou demo (dossiê, pacote demo, boletim, relatório) — teste automático checar_documento.py, os 3 conferentes (recorte,… |
| **cobertura-em-toda-resposta** | OBRIGATÓRIA em toda resposta sobre diretor, agência, empresa ou assunto — confere o que a base cobre (reuniões no canal × com texto × analisadas, anos faltando, vídeos sem legenda/Whisper, datas de… |
| **comparar-diretores** | Perguntas que comparam diretores («quem diverge mais», «quem relata concessões», «como cada um vota em X») — resposta sempre com TODOS os diretores em exercício lado a lado (mesmos indicadores), e o… |
| **completude** | Painel de completude de TODAS as agências (ANTT, ANM, ANTAQ, ANEEL, ANP) — vídeos no canal × com texto × analisados, itens e votos, diretoria (foto ≥600, formação, minibio), superintendentes,… |
| **conformidade-entrega** | Etapa 11 do montar-relatorio — checklist de conformidade antes de enviar qualquer PDF ao cliente (clientes/ fora do git, aviso de estimativa, fontes, marca do parceiro + Grupo Nery, autorização de… |
| **consulta-mensal-cliente** | Roteiro da conversa mensal (30 min) com o cliente que gera as perguntas do boletim do mês e atualiza clientes/<x>/<pasta>/processos.json. Use antes de cada ciclo mensal ou quando pedir «preparar a… |
| **contratos** | Gera a minuta de contrato (parceiro revendedor, termos do cliente final e DPA LGPD) a partir de clientes/<x>/contrato.json e dos modelos em documentos/contratos/; confere com o agente… |
| **controle-diretoria** | Monta e mantém o controle da diretoria por cadeira (como o painel da ANTT) para cada agência — data/<ag>/cadeiras.json com cadeira, ocupantes, nº do mandato, titular/substituto, decreto, posse,… |
| **cuidados-pipeline** | Checklist obrigatório antes de qualquer commit/push neste repositório (regulação/diretores). Use sempre que rodar organizar.py, 05_indexar.py, análises por subagente, conferências, ou ao mexer em… |
| **dados-do-cliente** | Como receber, usar, proteger e apagar dados de processos que o cliente informa (e-mail/planilha → clientes/<x>/<pasta>/processos.json com fonte e sigiloso; raio-X; eliminação no término). Use ao… |
| **demo-agencia** | Demo de uma AGÊNCIA (não de empresa) para abordagem setorial e associações — diretoria atual com mandatos, temas mais decididos, prazos, retiradas por relator e 3 falas no minuto, só dado público… |
| **demo-prospect** | Gera o demo de prospecção (4 páginas, só dado público) para uma empresa-alvo com pipeline/demo_empresa.py e a mensagem de LinkedIn que o acompanha. Use quando pedir «demo para a empresa X», «material… |
| **demonstrativo-regulatorio** | Demonstrativo de Inteligência Regulatória — documento padrão de 6 páginas (16:9) para empresa nova ou prospect, gerado por pipeline/demonstrativo.py com um comando (/demo). Use quando pedirem demo,… |
| **entrega-em-rodadas** | Roteiro de conferência de documentos em até 3–4 rodadas PEQUENAS (não uma rodada gigante e não 6): R1 teste grátis + 3 conferentes; R2 correção nos geradores + reconferência só dos graves; R3… |
| **estilo-tabelas-titulos** | Padrão visual de tabelas, títulos e fotos em todos os PDFs (design.py) — cabeçalho azul-claro, linhas alternadas, respiro e espaço depois da tabela; título com número da seção em pílula e fio lilás;… |
| **fato-urgente** | Comunicado de 1 página no mesmo dia para o cliente quando algo muda — item dele entrou ou saiu de pauta, pedido de vista, resultado da reunião, diretor nomeado/saiu, consulta pública aberta com prazo… |
| **fotos-oficiais** | Regras para imagens nos relatórios — retratos de diretores/superintendentes de gov.br, Flickr oficial, Agência Senado, Agência Brasil (nessa ordem), recorte quadrado 800×800 a partir da MAIOR versão… |
| **imagens-do-usuario** | Toda imagem que o usuário manda no chat (logo, foto de rosto oficial, referência de design) vai para o GitHub na hora, no formato original, com uma cópia sem fundo (pipeline/tirar_fundo.py). Use… |
| **jornada-cliente** | Roteiro do cliente de ponta a ponta — Abordagem → Diagnóstico → Piloto (2–3 processos) → Contrato mensal → Fato urgente — dizendo em cada etapa qual documento gerar, com que comando, e qual o próximo… |
| **lacunas-agencias** | Fecha as lacunas recorrentes de todas as agências — calendário/pautas, fotos e minibios de superintendentes, mandatos ainda não confirmados no DOU e conferência cega pendente (ANEEL) — usando os… |
| **lote-mac** | O que fazer quando o Mac do usuário envia um lote novo ao GitHub (legendas da coleta, transcrições Whisper, DOU). Use quando o usuário disser «dei push no Mac», «rodei a coleta», «pode analisar o… |
| **mandatos-no-chat** | Responde no chat sobre mandatos de diretores de qualquer das 12 agências — nome completo, início, fim, dias decorridos e dias que faltam hoje, titular/substituto, ato do DOU e se a prova está… |
| **mapa-assunto** | Mapeia como cada diretor vota num assunto (ex.: reequilíbrio de arrendamento, passivo ambiental) — relatorias, acompanha, diverge, vista, vencido — com pipeline/mapa_tema.py e conferência de falso… |
| **marca-relatorio** | Regra de marca em TODO documento de cliente ou prospect (relatório, demo, radar, alerta, boletim) — perguntar ao usuário qual parceiro vai na capa (IRIS, Circle ou só Grupo Nery) ANTES de gerar;… |
| **monitoramento-8-blocos** | Gera o documento «Monitoramento de processos — os 8 blocos» (visão geral, mapeamento, prazo, agenda, agência, busca, comparativa, visão do cliente) para 1–3 processos de um cliente com… |
| **monitoramento-continuo** | Produto de Monitoramento Contínuo (Radar de Previsibilidade) por cliente — config em data/radar/<slug>.json, Radar semanal com pipeline/radar.py, alertas no mesmo dia, e-mails automáticos para… |
| **montar-relatorio** | Roteiro-mestre de qualquer relatório de cliente (empresa, temático, boletim) — uma etapa por vez, cada uma com sua skill/agente e critério de «pronto»; só avança quando a etapa anterior passou. Use… |
| **notas-ao-cliente** | Caixa «O que observar» e selos de placar nos documentos do cliente — só notas que se aplicam aos processos e à agenda daquele cliente (reunião virtual de vários dias sem transmissão, item… |
| **nova-agencia-energia** | Particularidades para iniciar ANEEL ou ANP — vocabulário técnico (RTP/RTA, bandeiras, MMGD, RAP, CDE, CCEE/PLD, leilões), formatos de reunião (RPO na ANEEL, RD na ANP), filtro de título e checklist.… |
| **nova-agencia-rapida** | Começa uma agência nova em uma sessão (ANEEL, ANAC, ANP, ANATEL, ARTESP…): estrutura, config, prompts, inventário do canal, mandatos/minibios/superintendentes e comando do Mac. Use quando o usuário… |
| **nova-agencia** | Checklist para iniciar (ou retomar) uma nova agência reguladora no projeto — raiz virtual, config, inventário do canal, coleta no Mac, análise por subagentes, conferência, atas, mandatos, vacância,… |
| **ordem-cronologica** | Em todo documento de cliente ou prospect, decisões, casos, linhas do tempo de acompanhamento e listas de processos vêm das MAIS RECENTES para as mais antigas, e o documento diz até que reunião a base… |
| **ordem-diretoria** | Ordem fixa da diretoria em qualquer documento, tabela ou ficha — Diretor-Geral (ou Diretor-Presidente) primeiro, depois titulares por início de mandato, substitutos por último. Use sempre que listar… |
| **pacote-demo** | Gera o pacote DEMO (Ouro) para um prospect de qualquer agência — Doc1 diretoria e mandatos + Raio-X, Doc2 temas mais votados do mês, Doc3 agenda e inteligência comparativa, Doc4 Radar + calendário,… |
| **pacote-mensal** | Gera o pacote mensal completo de um cliente (1 relatório da empresa, 2 boletim, 3 raio-X, 4 agenda comparativa + planilha) com todas as checagens (densidade, falas, auditor, guardião) e copia para… |
| **pagina-cheia** | Regra de densidade e escrita de TODOS os documentos de cliente (relatório da empresa, boletim, raio-X, agenda comparativa, demo) — nenhuma página técnica com espaço sobrando; o espaço livre vira… |
| **perfis-dirigentes** | Perfis de diretores e superintendentes (foto oficial, formação, minibio, mandato) guardados no repositório em data/<ag>/dirigentes/ e prontos para qualquer relatório; atualiza quando alguém entra ou… |
| **post-setor** | Cria carrossel (até 10 cards) para Instagram/LinkedIn do Grupo Nery em parceria com a Circle sobre um setor ou agência, só com números agregados e públicos — sem cliente, sem explicar como os dados… |
| **previsao-voto** | Previsão de voto e placar para um item futuro com pipeline/previsao.py + mapa_tema.py, sempre com backtest, n por diretor e rótulo «inferência». Use quando pedir «como deve votar», «placar provável»… |
| **previsibilidade-regulatoria** | Radar de Previsibilidade Regulatória — indicador de retirada de pauta (pipeline/retiradas.py), sucessão de diretoria, prazo esperado × real e consultas abertas, por empresa. Use em alertas para… |
| **proposta-comercial** | Prepara o kit de abordagem de um prospect do Grupo Nery — demo de 4 páginas (demo_empresa.py), e-mails da cadência personalizados (documentos/comercial/emails.md), mensagem de LinkedIn e proposta de… |
| **prospeccao** | Monta e atualiza a lista de possíveis clientes do Grupo Nery (empresas reguladas, escritórios, associações, investidores) em documentos/comercial/prospects.csv/.xlsx, com motivo de interesse tirado… |
| **quadro-agencias** | Quadro comparativo das 12 agências (vídeos no canal × com texto × analisados × falta analisar × sem legenda × última coleta × mandatos sem DOU × próxima reunião) e fila de análise por prioridade. Use… |
| **qualidade-maxima** | Regime de qualidade reforçado para ANEEL e ANP (prioridade comercial, porta grande de mercado) — conferência cega de 30 itens por lote, auditor em toda entrega, fotos oficiais em alta,… |
| **raio-x-processos** | Gera o documento 3 (raio-X dos processos do cliente — blocos 1, 2, 3 e 8) com pipeline/raio_x.py a partir de clientes/<x>/<pasta>/processos.json e prazos.py. Use quando pedir «raio-X dos processos»,… |
| **recorte-entidade** | Como decidir se um item de reunião é «da empresa» — classificar parte × citada × fora antes de qualquer dossiê, demo, alerta ou radar; regex de entidade e exclusões; precedentes só com ligação de… |
| **relatorio-cliente** | Gera o relatório da consultoria para um cliente a partir das perguntas da semana (pacote de N perguntas sobre diretores/agências/temas). Use quando o usuário disser «perguntas do cliente X»,… |
| **relatorio-empresa** | Relatório por EMPRESA cliente (até 3 agências: ANTT, ANM, ANTAQ) no formato capa da empresa → processos e calendário → diretoria (minibio, mandato) → decisões setoriais → previsão (placar e % com… |
| **relatorio-escritorio** | Relatório para escritório de advocacia ou cliente novo (agenda, como a diretoria votou em pautas parecidas, acompanhamento) com pipeline/relatorio_escritorio.py — com as 7 regras de qualidade que… |
| **relatorio-visual** | Regras do layout dos relatórios em PDF (identidade Circle, 16:9) — 1 página por pergunta, fotos fixas por setor, peso < 1 MB, conferência por screenshot. Use ao gerar ou mudar relatórios para cliente… |
| **resposta-com-evidencia** | Formato obrigatório (ficha fixa) para responder perguntas sobre diretores de agências — perfil, tema, empresa, divergências, falas, mandatos. Use sempre que o usuário perguntar algo como «o diretor X… |
| **retomar-workflow** | Registra e retoma lotes longos de análise (workflows de analistas, ex.: ANEEL) sem refazer o que já terminou — runId, lista de reuniões e script ficam em docs/lotes.md. Use quando o usuário pedir… |
| **revisao-portugues** | Garante português correto em TODOS os documentos (PDF/HTML de cliente, apresentação, e-mails, posts, README): acentuação, crase óbvia, espaços, aspas «», travessão só onde precisa — sem mexer nas… |
| **transparencia-agencias** | Avalia e compara a TRANSPARÊNCIA e a FACILIDADE de acompanhar cada agência reguladora (vídeos das reuniões, legenda, pautas e atas publicadas, calendário, votos por escrito, composição e currículos,… |
| **triagem-eventos** | Classifica eventos (audiências, workshops, participativas) por prioridade antes de analisar — alta (audiência/consulta pública, leilão, tarifa, resolução), média, baixa (encerramento de P&D,… |
| **vacancia-agencia** | Mantém sempre atualizado o tempo de vacância de diretoria (cadeira titular vaga) de cada agência reguladora — média, mediana, máximo, vagas em aberto e % de dias-cadeira vagos — e o comparativo entre… |

## Agentes (`.claude/agents/`)

| Agente | Função |
|---|---|
| **analista-evento** | Analisa UM evento público (audiência pública, reunião participativa, workshop) a partir da transcrição e grava o .evento.json validado — falas de diretores, temas, pedidos dos participantes, com… |
| **analista-prazos** | Calcula prazos de tramitação com pipeline/prazos.py — mediana e faixa por tipo de processo — e compara um processo do cliente com ≥ 20 semelhantes. Use no bloco 3 do raio-x-processos ou quando… |
| **analista-reuniao** | Analisa UMA reunião de diretoria (ou uma parte dela) a partir do .md preparado e grava o .analise.json validado. Use para lotes novos (legendas do Mac, Whisper, nova agência) — um subagente por… |
| **analista-tema** | Escolhe a regex de um assunto (ex.: reequilíbrio de arrendamento, passivo ambiental), roda pipeline/mapa_tema.py e confere 10 itens contra falso positivo até precisão ≥ 90%. Use na etapa 4 do… |
| **auditor-previsao** | Confere qualquer previsão de voto/placar em relatório — backtest refeito, n por diretor, regex/mapa de tema e rótulo «inferência». Use antes de entregar relatório com previsão (skill previsao-voto,… |
| **auditor-respostas** | Audita um relatório de cliente já escrito — confere cada afirmação (número, tendência, evidência citada) contra a base com SQL próprio e marca confirmada / imprecisa / sem base / inferência. Use… |
| **auditor-transparencia** | Avalia a transparência e a facilidade de acompanhar UMA agência reguladora pelos critérios da skill transparencia-agencias (transmissão, legenda, pauta, atas, calendário, composição, sigilo,… |
| **conferente-cego** | Conferência cega por amostra — relê itens sorteados direto da transcrição, SEM ver a base nem as análises, e grava respostas para pipeline/amostra.py comparar. Use em rodadas de qualidade (nova… |
| **conferente-contagens** | Confere números de um documento de cliente/demo — somas que fecham, % com denominador, n baixo com aviso, processos/sessões duplicados, retiradas e vistas fora da contagem de decisões/divergências.… |
| **conferente-final** | Revisor externo de qualquer documento antes do envio (relatório, demo, radar, alerta, boletim) — lê o PDF/HTML como um leitor crítico de fora (o papel que o ChatGPT fez no relatório Lobo de Rizzo) e… |
| **conferente-pessoas** | Confere as pessoas de um documento de cliente/demo — Diretor-Geral primeiro, ex-diretores e substitutos marcados, datas de mandato coerentes e com ato do DOU, nenhum nome de advogado, nenhum motivo… |
| **conferente-recorte** | Confere se cada item de um documento de cliente/demo é mesmo da entidade (parte × citada × fora), se precedentes têm ligação com ela e se não há contradição do tipo «nenhum item» com itens listados.… |
| **curador-fotos** | Busca, avalia e propõe fotos genéricas de setor (Openverse/Wikimedia, licença livre) para os relatórios — 2 opções por setor no padrão editorial numa folha de contato, sem marcas, pessoas em destaque… |
| **detector-contradicao** | Encontra possíveis contradições da diretoria — mesmo tema com desfecho oposto em menos de 24 meses — e compara as justificativas lado a lado, rotulando como inferência. Use no bloco 7… |
| **guardiao-dados-cliente** | Antes de cada entrega ou commit, confere que dados de cliente não vazam — nada de clientes/ no git, materiais públicos (documentos/marketing, demos) sem processos/CNPJs/estratégia de cliente, e… |
| **pesquisador-calendario** | Encontra o calendário oficial de reuniões de diretoria e as pautas publicadas de uma agência reguladora (gov.br), com data, número, formato e URL de fonte, e devolve no formato de… |
| **pesquisador-dirigentes** | Levanta os superintendentes (e diretores) de uma agência nas páginas oficiais do gov.br (composição/quem é quem), baixa retratos oficiais e minicurrículos, e grava o perfil canônico em… |
| **pesquisador-empresa** | Levanta dados públicos de uma empresa cliente — CNPJ, razão social, grupo econômico, aliases, contratos com a agência, terminais/concessões — sempre com fonte, e grava… |
| **pesquisador-juridico** | Atualiza as bases legais citadas nos modelos de contrato (LGPD, resoluções da ANPD, Lei 9.609/9.610, 12.846, 12.813, termos do YouTube) com fonte oficial e data. Use a cada 6 meses ou quando a ANPD… |
| **pesquisador-mandatos** | Pesquisa mandatos de diretores de uma agência (nome completo, aprovação no Senado, nomeação/posse no DOU, fim legal, renúncia, substitutos) com fontes, no formato de data/[<sigla>/]mandatos.json. Use… |
| **pesquisador-prospects** | Levanta empresas-alvo por setor/agência para o Grupo Nery e seus contatos institucionais públicos (site, fale-conosco, RI, LinkedIn da empresa), com fonte, e o motivo de interesse a partir da base de… |
| **pesquisador-tcu** | Levanta acórdãos do TCU sobre uma agência reguladora e um tema (fiscalização de outorgas, tarifas, leilões, concessões), com nº/ano, relator, data, síntese e URL oficial. Use para enriquecer… |
| **redator-demo** | Escreve o gancho e a mensagem de LinkedIn para uma empresa-alvo a partir do demo gerado (demo-prospect), só com dado público e sem nenhum dado de cliente. Use depois de gerar o demo. |
| **revisor-comercial** | Revisa material comercial e de marketing do Grupo Nery (apresentação, one-pager, e-mails, posts, planilha de prospects) — não pode citar ferramenta, repositório, método de coleta («YouTube»,… |
| **revisor-contratual** | Confere uma minuta de contrato (parceiro, cliente final, DPA) ou uma entrega (PDF/MD) contra documentos/contratos/checklist_contrato.md, item por item, com evidência. Use antes de enviar minuta ou… |
| **revisor-energia** | Confere termos técnicos de tarifa, leilão, transmissão, petróleo e gás (RTP/RTA, bandeiras, MMGD, RAP, CDE, CCEE/PLD, oferta permanente, partilha) em entregas da ANEEL e da ANP, apontando uso errado… |
| **revisor-portugues** | Revisa o português de um documento (HTML/PDF/MD) do projeto — acentuação, concordância, regência, crase, pontuação, frases longas e clareza — sem alterar falas literais entre «» nem números/datas.… |
| **revisor-visual** | Revisa visualmente um relatório em PDF/HTML gerado por pipeline/relatorio_v2.py — abre os screenshots de cada página e aponta corte feio de foto, texto estourando, cartões vazios, números incoerentes… |

## Comandos (`.claude/commands/`)

| Comando | O que faz |
|---|---|
| `/checagem-mensal` | Checagem do dia 1 (diretoria, mandatos, vagas, superintendentes) |
| `/comparar` | Compara todos os diretores de uma agência numa pergunta |
| `/demo` | Demonstrativo de Inteligência Regulatória (6 páginas) para uma empresa nova — nome + logo colada [+ agência] |
| `/diretoria` | PDF do quadro da diretoria + comparador + superintendentes de uma agência |
| `/lote-mac` | Processa o que o Mac enviou ao GitHub (legendas, Whisper, DOU) |
| `/pergunta` | Responde uma pergunta sobre diretor/agência com evidência (ficha fixa, trecho literal, link no minuto) |
| `/relatorio-empresa` | Relatório por empresa (nome + CNPJ, até 3 agências) |
| `/relatorio` | Monta o relatório da semana para um cliente (N perguntas → PDF Circle de ~13 páginas, auditado) |
