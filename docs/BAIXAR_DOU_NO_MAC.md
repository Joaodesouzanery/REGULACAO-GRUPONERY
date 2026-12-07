# Baixar o DOU no Mac (INLABS): atos de pessoal das agências

> **Comandos atuais para colar: `MAC/COLAR_NO_TERMINAL.md`** (a senha do DOU é pedida pelo próprio script; não use `read`/`export`).

O in.gov.br e a INLABS bloqueiam IPs de nuvem. Por isso o download do DOU só roda **no Mac**, com `pipeline/baixar_dou_mac.py`. A INLABS (https://inlabs.in.gov.br) é o serviço oficial e gratuito da Imprensa Nacional que entrega cada edição do DOU em ZIP de XML; o cadastro é feito uma vez no site.

O script (versão 3, dez/2026) procura **por agência**, não por pessoa: em cada dia ele abre os atos da Seção 2 (edição normal `DO2` e extra `DO2E`) e guarda os que citam a agência (nome por extenso, sigla ou órgão do cabeçalho) junto com verbo ou cargo de pessoal. As listas por nome de `pipeline/dou_buscas.json` ficam como reforço.

## 1. Comando único (copie e cole)

```bash
cd ~/REGULACAO-GRUPONERY
export INLABS_EMAIL='seu@email'
read -rs INLABS_SENHA; export INLABS_SENHA        # digite a senha: ela não aparece e não fica no histórico
git pull --no-edit && python3 pipeline/baixar_dou_mac.py --todas && git add data && git commit -m "DOU: atos novos e log" && git pull --no-edit && git push
```

- Sem opções, o script roda `--todas --dias 14`: as 12 agências de `dou_buscas.json`, últimos 14 dias até hoje, `DO2` e `DO2E`.
- O e-mail e a senha vivem só nas variáveis de ambiente da janela do Terminal. O script nunca os grava em arquivo, log, índice ou mensagem de erro.
- O log (`data/fontes_dou/log_execucao.jsonl`) muda a cada execução; por isso o `git commit` sempre tem o que commitar, e o log vai junto como prova do que foi tentado.
- Na checagem do dia 1 de cada mês, use `--dias 35` (cobre o mês inteiro com folga).

## 2. Opções

| Opção | Efeito |
|---|---|
| `--todas` (padrão) / `--agencia anac` / `--agencia anac,anatel` | quais agências |
| `--dias N` (padrão 14) | janela rolante de N dias até hoje |
| `--de AAAA-MM-DD --ate AAAA-MM-DD` | janela fixa (não combina com `--dias`) |
| `--com-periodos` + `--periodos-desde AAAA-MM-DD` | soma à janela os dias dos `periodo` de `dou_buscas.json` (atos já conhecidos); com `--periodos-desde` só os que terminam a partir da data |
| `--teste` | mede a retenção da INLABS (seção 5); não grava atos |
| `--so-cache` | reanalisa só os ZIPs já baixados (sem login, sem rede); útil depois de mudar a regra de seleção |
| `--so-forte` | descarta as seleções «fracas» (só cargo, sem verbo de pessoal) |
| `--fds` | pede também o `DO2` regular em fim de semana e feriado (por padrão só o `DO2E`) |
| `--refazer` | ignora o cache e baixa de novo |
| `--pessoa "Nome"` (exige `--agencia`) | só atos que citam essa pessoa |
| `--pausa S` | segundos entre downloads (padrão 1) |

Os ZIPs ficam em `~/.cache/dou_inlabs` (cada dia é baixado uma vez; ZIP baixado no próprio dia da edição é baixado de novo na execução seguinte).

## 3. O que sai

- `data/fontes_dou/<ag>/<data>_<edicao>_<idMateria>.xml` (o XML original da INLABS) e `.txt` (cabeçalho + texto limpo, com o link do PDF/versão certificada).
- `data/fontes_dou/<ag>/indice.jsonl`: uma linha por ato, **sem repetição** (chave: data + idMateria), nunca linha vazia, e a pasta/índice só nascem quando há ato. Atos que já existem não são regravados. Na primeira execução o índice antigo da ANTT (9 linhas para 3 atos) é compactado sozinho.
- Cada linha traz `forca`: **forte** (agência + verbo de pessoal: nomear, exonerar, reconduzir, designar, substituir, convocar, aposentar, declarar vago, posse, renúncia), **fraca** (agência + cargo: diretor-presidente, diretor-geral, conselheiro, fora da abertura padrão «O DIRETOR-GERAL DA AGÊNCIA…» e da assinatura) ou **nome** (só apareceu o nome de `dou_buscas.json`). A seleção é ampla de propósito: «forte» não quer dizer «é ato de diretor» (uma designação de fiscal de contrato também é «forte»). Leia o ato antes de usar.
- `data/fontes_dou/log_execucao.jsonl`: uma linha por dia (`tipo: "dia"`) e uma de resumo (`tipo: "execucao"`).

## 4. Como ler o log

Cada dia da janela recebe um destes estados (na tela e no log). O estado do dia é o da edição normal `DO2`; o `DO2E` aparece só quando existe.

| Estado | O que significa | O que fazer |
|---|---|---|
| `zip_baixado` | ZIP baixado agora e analisado | nada |
| `zip_cache` | ZIP já estava no cache local | nada |
| `fim_de_semana` / `feriado` | dia sem edição normal; só o `DO2E` foi tentado (e não existia) | nada. Só feriados nacionais estão na lista; feriado do DF aparece como `sem_edicao` |
| `sem_edicao` | a INLABS respondeu que não há arquivo (HTTP 404, ou HTTP 200 sem ZIP e sem tela de login; o detalhe mostra qual) | em dia útil recente é normal para **hoje** (ainda não publicado) e para ponto facultativo. **Não prova que não houve ato**; rode de novo depois |
| `fora_da_retencao_provavel` | dia útil sem arquivo e **mais antigo** que o ZIP mais antigo obtido na execução | a INLABS provavelmente já apagou; confirme com `--teste` e veja a seção 6 |
| `sessao_expirada` | a INLABS devolveu a tela de login (ou 401/403) mesmo depois de um novo login | o dia NÃO vale como «sem ato». Confira a conta e rode de novo |
| `erro_http` / `erro_rede` | HTTP 429/5xx ou falha de rede depois de 4 tentativas (esperas de 5, 20 e 60 s) | rode de novo; o cache evita rebaixar o que deu certo |
| `zip_corrompido` | a resposta começava com `PK` mas não abre como ZIP | rode com `--refazer` |
| `sem_cache` | só no `--so-cache`: o ZIP não está no cache | rode sem `--so-cache` |

No resumo final: **dias com ZIP**, **data mais antiga com ZIP**, **atos novos** (por agência e por força), **atos já existentes** e, para cada ato conhecido de `dou_buscas.json`, se foi **encontrado** ou por que não (janela não cobre, sem ZIP nos dias do período, ZIP sem a pessoa). Estados da execução: `ok`, `sem_credenciais`, `login_falhou` (saída 2, nada baixado), `interrompido_pelo_usuario` (Ctrl-C: o que já foi salvo fica) e `interrompido_por_erro` (o erro vai para o log; nenhuma exceção é engolida em silêncio).

Ver a última execução:

```bash
tail -n 1 data/fontes_dou/log_execucao.jsonl | python3 -m json.tool
```

## 5. `--teste`: quanto tempo a INLABS guarda

```bash
python3 pipeline/baixar_dou_mac.py --teste
```

Pede o `DO2` de **um dia por mês nos últimos 18 meses** (o dia 15 ou o primeiro útil depois), sem gravar atos nem cache, e imprime a **data mais antiga com ZIP**. Como ler:

- «DATA MAIS ANTIGA DISPONÍVEL: 2026-06-15» e amostras mais antigas `sem_edicao`: a retenção termina entre a última amostra sem arquivo e essa data. Dias anteriores à retenção não podem ser baixados pela INLABS.
- Todas as 18 amostras com ZIP: a retenção é de pelo menos 18 meses; dá para fazer o histórico com `--de/--ate`.
- «Nenhum ZIP obtido» ou amostras `sessao_expirada`/`erro_*`: o teste não mediu nada; confira o login e rode de novo.

A retenção da INLABS (hipótese de 4 a 9 meses) **ainda não foi medida**: o primeiro `--teste` no Mac é o que decide. Guarde o resultado: ele fica no log (`modo: "teste"`, `data_mais_antiga_com_zip`, `retencao_aprox_meses`). Com retenção curta, rode o comando único **toda semana** (a janela de 14 dias se sobrepõe) para não deixar buraco.

## 6. Se a retenção for curta: conferência manual

A INLABS não devolve o que já apagou, e o script não tem como recuperar. Para atos mais antigos que a retenção:

1. **Busca pública do DOU**, só como **conferência manual**: abra https://www.in.gov.br/consulta no navegador, pesquise o nome entre aspas, **Seção 2**, no período, e em cada resultado relevante (decreto, termo de posse, exoneração, portaria de convocação) clique em **Versão certificada** e salve o PDF em `data/fontes_dou/` como `<sobrenome>_<tipo>_<AAAA-MM-DD>.pdf` (ex.: `asfor_nomeacao_2022-12-07.pdf`).
2. Se o site pedir **CAPTCHA**, resolva você mesmo, como pessoa, no navegador. Não automatize a busca nem tente contornar a verificação; isto é conferência manual, não coleta.
3. Para atos de que já temos o link do in.gov.br: `python3 pipeline/conferir_dou.py` baixa o texto pelos links de `data/auditoria_mandatos_links.json` e tenta de novo os que falharam (a Portaria de Pessoal nº 190/2026 e o Decreto de 10/02/2026 da ANAC voltaram erro 502 em 28/11/2026).
4. `git add data/fontes_dou && git commit -m "PDFs DOU" && git push`. No chat: «leia os PDFs do DOU e atualize os mandatos» (skill **atualizar-mandatos**: grava o ato em `ato_dou`/`ato_dou_url` e regera `documentos/agencias/diretorias_hoje.md`).

Notícia (Agência iNFRA, Diário do Transporte) vale como **fonte secundária**: diga isso quando usar.

## 7. Atos conhecidos de 2026 (reforço em `dou_buscas.json`)

O script diz no resumo se cada um foi encontrado. Para buscar exatamente os dias deles:

```bash
python3 pipeline/baixar_dou_mac.py --agencia anac,anatel,anpd --com-periodos --periodos-desde 2026-01-01
```

| Agência | Ato | Publicação no DOU | Pendência |
|---|---|---|---|
| ANAC | Decreto de 10/02/2026 | não consta na base | texto nunca lido (erro 502); data e conteúdo |
| ANAC | Portaria de Pessoal nº 190, de 19/03/2026 | não consta na base | texto nunca lido (erro 502); confirmar que convoca Roberto Honorato |
| ANAC | convocação de Cláudio Ianelli | 24/04/2026 (Agência iNFRA, fonte secundária) | número e data da portaria |
| ANAC | Portaria de Pessoal nº 852, de 19/10/2026 | 22/10/2026 | texto já lido |
| ANATEL | Portaria de Pessoal nº 846, de 31/08/2026 (Suzana Silva Rodrigues) | 01/09/2026 | texto já lido |
| ANATEL | Portaria de Pessoal nº 1.048, de 23/10/2026 (Nilo Pasquali) | não consta na base | data de publicação |
| ANATEL | Portaria de Pessoal nº 1.077, de 29/10/2026 (Alexandre Freire) | não consta na base | data de publicação |
| ANPD | Portaria GABPR/ANPD nº 758, de 05/11/2026 (Iagê Miola) | 06/11/2026 | data da vacância não consta no ato |
| ARTESP | nomeação de Guilherme Martins Pellegrini | DOE-SP, 09/10/2026 | **fora do DOU**: o script não cobre; registrado em `_fontes_alternativas` de `dou_buscas.json` |

Os períodos marcados `periodo_derivado` são janelas de **busca** (data do ato até alguns dias depois), não datas de publicação.

## 8. Limites

- A seleção favorece achar (poucos atos escapam) e aceita ruído; por isso `forca` e `gatilhos` em cada linha do índice.
- O texto do XML da INLABS não substitui a versão certificada do DOU; cite o PDF (`url_pdf` no índice) quando o ato for decisivo.
- `sem_edicao` não prova ausência de ato; só `zip_baixado`/`zip_cache` com o dia lido provam que o dia foi varrido.
- Nomes de pessoa só reforçam a busca; atos que citam apenas o nome sem a agência são aceitos quando o texto fala de diretor, conselho diretor ou Presidente da República.

## Anexo: pendências antigas para conferência manual

Estas linhas eram a lista de busca manual no in.gov.br antes do script automático. Confira em `data/auditoria_mandatos/` e em `data/mandatos.json` o que já foi resolvido antes de gastar tempo.

| Pessoa | Buscar | Período | O que falta |
|---|---|---|---|
| Weber Ciloni | "Weber Ciloni" | 01/2018–12/2021 | nomeação, posse, renúncia/exoneração (2021) |
| Alexandre Porto | "Alexandre Porto Mendes de Souza" | 01/2020–12/2021 | nomeação (20/07/2021), posse, renúncia (~ago/2021) |
| Murshed Menezes Ali | "Murshed Menezes Ali" | 01/2020–12/2021 | designação como substituto, períodos de exercício |
| Eduardo José Marra | "Eduardo José Marra" | 01/2020–12/2021 | designação como substituto, períodos |
| Davi Barreto | "Davi Ferreira Gomes Barreto" | 05/2019–03/2023 | nomeação, posse |
| Marcelo Vinaud | "Marcelo Vinaud Prado" | 2017–2021 | recondução (DOU 20/04/2017), posse |
| Rafael Vitale | "Rafael Vitale Rodrigues" | 07/2021–02/2025 | nomeação, posse |
| Guilherme Sampaio | "Guilherme Theo Rodrigues da Rocha Sampaio" | 07/2021 e 08–09/2025 | posse como diretor e como DG; prazo do mandato de DG |
| Fábio Rogério | "Fábio Rogério Teixeira Dias de Almeida Carvalho" | 07/2021–02/2023 | posse, saída |
| Luciano Lourenço | "Luciano Lourenço da Silva" | 04/2022–02/2025 | posse |
| Felipe Queiroz | "Felipe Fernandes Queiroz" ou "Felipe Queiroz" + ANTT | 12/2022–02/2023 | posse |
| Lucas Asfor | "Lucas Asfor Rocha Lima" | 12/2022–03/2023 | posse; prazo do mandato |
| Alex Azevedo | "Alex Antonio de Azevedo Cruz" | 08–09/2025 | nomeação, posse, **prazo do mandato** (há conflito) |
| Severino Neto | "Severino Medeiros Ramos Neto" | 11/2025–02/2026 | posse |
| Substitutos 2025–26 | "José Aires Amaral Filho", "Alessandro Baumgartner", "Marcelo Cardoso Fonseca" | 2025–2026 | portarias de convocação |

Atas: a ANTT publica **pautas** em PDF (gov.br/antt) e **deliberações** no DOU/ANTTlegis; não achamos uma listagem pública de **atas**. Se encontrar (ex.: gov.br/antt → Acesso à informação → Reuniões de diretoria), salve 2–3 exemplos em `data/fontes_atas/` para avaliar o formato.
