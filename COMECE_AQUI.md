# Comece aqui

Este repositório guarda tudo o que o Grupo Nery levantou sobre as diretorias das 12 agências reguladoras federais: quem são os diretores, seus mandatos (com o ato do Diário Oficial), como votam, o que disseram e o que cada reunião decidiu. Serve para responder perguntas com prova e para gerar documentos.

## Se você acabou de conectar o repositório em outra conta ou outro chat
1. Abra uma sessão do Claude Code neste repositório, no ramo `claude/antt-directors-speeches-analysis-93r9hi` (o mais recente; `claude/director-profile-analysis-jnfixz` é o espelho).
2. O Claude lê `CLAUDE.md` sozinho. Diga: **«leia COMECE_AQUI.md e docs/CONTINUAR.md e continue de onde paramos»**, ou faça a sua pergunta direto.
3. O que vem junto: transcrições, análises, mandatos, retratos, scripts, skills, documentos e pendências. O que não vem: a memória das conversas antigas, o que está em `clientes/` (nunca sobe) e os bancos de consulta, que se refazem em segundos.

## Onde está cada coisa
| Quero | Abra |
|---|---|
| Quem está em cada diretoria hoje, com início, fim e ato | `documentos/agencias/diretorias_hoje.md` |
| Mandatos das 12 agências (dados) | `data/mandatos_agencias.json` · por agência: `data/<ag>/mandatos.json` (ANTT: `data/mandatos.json`) |
| Prova de cada mandato | `documentos/agencias/conferencia_mandatos.md` |
| Uma pasta por diretor (ficha, foto, votos, falas) | `diretores/README.md` |
| Retratos e minibios | `data/<ag>/dirigentes/` · `docs/marca/diretores/<ag>/` |
| Transcrições das reuniões | `data/<ag>/transcricoes/` (ANTT: `data/transcricoes/`) |
| Análise de cada reunião (item, relator, voto a voto) | `data/<ag>/analise/*.analise.json` |
| Audiências e eventos | `data/<ag>/analise_eventos/*.evento.json` |
| Cada agência organizada por ano | `agencias/README.md` |
| O que temos e o que falta por agência | `COMPLETUDE.md` · `COBERTURA.md` · `documentos/agencias/quadro_agencias.md` |
| O que está versionado, em números | `docs/NO_GITHUB.md` |
| Documentos prontos (agências, projetos, comercial) | `docs/DOCUMENTOS.md` · `documentos/README.md` |
| Diretorias incompletas e processos parados | `documentos/projetos/diretorias_incompletas/README.md` |
| Briefings de posts | `documentos/marketing/briefings/` |
| Todos os scripts, skills e agentes | `docs/MAPA.md` |
| Estado, pendências e histórico | `docs/CONTINUAR.md` · `docs/HISTORICO_E_DECISOES.md` |

## Comandos do dia a dia
```bash
python3 pipeline/05_indexar.py                 # refaz o banco da ANTT (10 s)
bash pipeline/ag.sh aneel python3 pipeline/05_indexar.py   # idem para outra agência
python3 pipeline/consulta.py ficha "Nome do Diretor"       # perfil com evidência
python3 pipeline/consulta.py prazos            # mandatos: início, fim, dias que faltam
python3 pipeline/diretorias_hoje.py            # regenera o quadro das diretorias
python3 pipeline/inventario_github.py          # regenera docs/NO_GITHUB.md
python3 pipeline/checar_integridade.py         # antes de todo commit
```

## Regras que valem sempre
- Toda afirmação sai com prova: reunião, item, voto, trecho literal e endereço da sessão; mandato sai com o ato do Diário Oficial. Onde o ato não foi lido, o dado diz «ato não lido» ou «calculado».
- Mudou um mandato: grave em `data/<ag>/mandatos.json` com `ato_dou` e o endereço, rode `conferir_mandatos.py` e `diretorias_hoje.py`.
- O repositório é público. Nada de cliente, de prospecção ou de captura de documento de cliente entra aqui.
- Baixar transcrições novas só funciona no Mac: `MAC/COLAR_NO_TERMINAL.md`.
- Trocar o repositório de conta (transferir ou dar acesso a outra pessoa) é feito por você no GitHub, em Settings; o conteúdo não muda.
