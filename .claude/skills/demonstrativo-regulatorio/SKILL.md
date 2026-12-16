---
name: demonstrativo-regulatorio
description: Demonstrativo de Inteligência Regulatória — documento padrão de 6 páginas (16:9) para empresa nova ou prospect, gerado por pipeline/demonstrativo.py com um comando (/demo). Use quando pedirem demo, demonstrativo, material de abordagem ou «o que a diretoria decidiu sobre a empresa X».
---
# Demonstrativo de Inteligência Regulatória
**Comando:** `/demo <empresa> [agência]` (+ logo colada). Gerador: `python3 pipeline/demonstrativo.py <slug> [--ag aneel] [--marca iris|circle|nery]` → `clientes/_prospeccao/<slug>/demonstrativo/DEMO_<EMPRESA>_Demonstrativo.pdf` (fora do git).

## Páginas (sempre nesta ordem)
1. Capa com a logo e 4 números (decisões desde o 1º ano da base, % sem voto divergente, próximas reuniões, processos sem decisão final).
2. **Controle da diretoria**: SEMPRE as 5 cadeiras, nesta ordem: Diretoria-Geral, Diretoria 2, 3, 4, 5 (regra central em `pacote_mandatos.cadeiras()`; vale para todos os documentos; nome oficial da agência fica em `cadeira_oficial`).
3. **Diretoria em exercício**: retrato, cargo, mandato, ato do DOU e votos; Diretor-Geral primeiro.
4. **Onde a empresa está hoje**: Painel 01 «O que a diretoria decidiu», 02 «O que está em aberto» (último registro do processo é vista, retirada ou adiamento), 03 «O que vem a seguir» (calendário + pauta; sem pauta diz «não localizada até <data>»).
5. **Desfechos, falas e calendário**: donut com rótulos FACTUAIS (Aprovado, Provido, Negado, Retirado de pauta, Vista concedida…; nunca «a favor/contra a empresa»), 2 falas literais com link, datas e fins de mandato, decisões no tema quando há poucos itens da empresa, «O que observar».
6. Cobertura e conferência (+ cobertura por ano e reuniões já coletadas ainda sem análise).
Tudo aberto; **só a previsão de voto fica de fora** (é parte do serviço). Sem tarja, sem desfoque.

## Regras
- Marca: pergunte IRIS+Grupo Nery / Circle+Grupo Nery / só Grupo Nery antes de gerar (`marca-relatorio`).
- Logo: `imagens-do-usuario` (reconstrução automática + folha de contato que você DEVE olhar). Sem logo, a capa sai só com o nome: avise o usuário.
- Links: só `diretores_lib.link_video`/`seg_link`; o minuto é o início da fala localizada na transcrição (−2 s). `python3 pipeline/confere_links.py <html> --ag <ag>` exige ±15 s.
- Conferência antes de enviar: `checar_documento.py`, `auditar_falas.py`, `confere_links.py`, agentes `conferente-recorte`, `conferente-contagens`, `conferente-pessoas`, depois `conferente-final` (skill `entrega-em-rodadas`). Corrigir no gerador, não no PDF.
- `empresa.json`: nome, aliases, agencias, setor, logo, foto_capa, `regex_entidade`, `regex_tema` (usado nas decisões do tema), `regex_excluir` (veja `recorte-entidade`).
- Termine com «Cobertura desta resposta».

## Duas agências e prospect não regulado (dez/2026, caso EPE: ANEEL + ANP)
- `empresa.json` com `"por_agencia": {"anp": {...}}` (chaves que valem só para uma agência: `modo_tema`, `regex_tema`, `incluir_se_parte`, `n_decididos`, `assunto_max`, `recorte_texto`).
- Rode a 2ª agência com `--exportar-secoes x.json` e a 1ª com `--importar-secoes x.json`: um só PDF, seções numeradas em sequência, coberturas lado a lado.
- `"paginas_extras": [{secao, titulo, antes, tabela{cab,linhas,larg}, corpo, rodape, ag}]` entram antes de «O que você recebe depois» (ex.: página de receita para a EPE).
- `"substituir"` troca «empresa» pelo nome da entidade e tira «legenda/transcrição» do texto do documento; `"eyebrow"` muda a linha da capa.
