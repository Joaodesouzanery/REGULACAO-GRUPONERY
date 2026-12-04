# Diretores: uma pasta por pessoa

Busca por **pessoa**: `diretores/<agência>/<nome>/`. Busca por **agência** (reuniões, temas, exportações): `agencias/<agência>/`. Esta árvore é gerada do banco e de `mandatos.json` na data da última rodada; a cópia em `agencias/` pode estar defasada até o próximo `organizar.py`. Onde existe, `agencias/<ag>/diretores/` guarda o perfil por tema e aponta para cá.

| Agência | Pastas | Base | Índice dos diretores | Cópia (perfil por tema) | Pasta da agência |
|---|---|---|---|---|---|
| ANTT | 20 | base de 2019-03-12 a 2026-11-09 (9394 votos) | [diretores/antt/](./antt/README.md) | [agencias/antt/diretores/](../agencias/antt/diretores/) | [agencias/antt/](../agencias/antt/) |
| ANM | 18 | base de 2019-08-20 a 2026-11-04 (16127 votos) | [diretores/anm/](./anm/README.md) | [agencias/anm/diretores/](../agencias/anm/diretores/) | [agencias/anm/](../agencias/anm/) |
| ANTAQ | 16 | base de 2015-01-28 a 2026-11-13 (16411 votos) | [diretores/antaq/](./antaq/README.md) | [agencias/antaq/diretores/](../agencias/antaq/diretores/) | [agencias/antaq/](../agencias/antaq/) |
| ANEEL | 21 | base de 2018-01-23 a 2026-11-17 (13099 votos) | [diretores/aneel/](./aneel/README.md) | [agencias/aneel/diretores/](../agencias/aneel/diretores/) | [agencias/aneel/](../agencias/aneel/) |
| ANP | 22 | base de 2019-02-06 a 2026-11-27 (8334 votos) | [diretores/anp/](./anp/README.md) | ainda não gerada | [agencias/anp/](../agencias/anp/) |

## O que tem em cada pasta

- `ficha.md`: nome completo, cargo, status, situação do mandato (calculada na data indicada na ficha; asterisco = sem ato conferido no DOU; «fim legal» só quando o fim consta de ato do DOU (`fim_dou`) ou o registro está `confirmado: sim`, sem confiança baixa e sem renúncia; prazo legal sem ato (`fim_legal_tipo: legal`) vem como «prazo legal (a confirmar em ato)»; «fim (estimado)» para tipo estimado/inferido; «fim (a confirmar)» para confiança baixa, `confirmado: nao`, renúncia ou sem confirmação; `dou_conferido`/`ato_dou_url` são da nomeação e não confirmam o fim), minibio, formação, mandato com datas e ato do DOU (com link quando há; sem ato, «a confirmar»), fontes e links para a pasta da agência.
- `foto.*`: retrato oficial já guardado no perfil (`data/<ag>/dirigentes/`); quando a fonte (`foto_fonte`) não está registrada a ficha avisa, e também avisa foto abaixo de 600 px. Sem retrato oficial, sem foto.
- `perfil.md`: votos, relatorias, acompanha/diverge/vista, argumentos recorrentes e evidências com link no minuto (`consulta.py perfil`).
- `votos.csv`: todos os votos com justificativa e link do vídeo no minuto. Ata oficial sem vídeo (`ata_*`, ANM): a coluna link traz o PDF da ata (sem minuto) ou fica vazia; nunca um link do YouTube que não existe.
- `falas.md`: falas e menções em audiências, participativas e workshops.
- `mandato.md`: registro de `mandatos.json` associado ao nome completo (não ao primeiro nome); ambíguo ou ausente vem escrito.

## Regras

- Chave: `nome_chave` do perfil igual a `votos.diretor`. Quem vota e não tem perfil ganha ficha mínima (lacuna de dados, não ausência de mandato); correspondência aproximada de perfil (nomes contidos, candidato único) vem marcada na ficha. Nomes parecidos não são fundidos: só entra «hipótese a confirmar» quando há evidência objetiva nos votos.
- Ex-diretores e substitutos permanecem, marcados como na fonte. Superintendentes não têm pasta aqui (perfis em `data/<ag>/dirigentes/`); quem o perfil diz que não é diretor mas vota na base (ex.: secretário que vota como substituto) tem pasta, com «não é diretor: cargo …; votos registrados como … entre <datas>».
- Ordem do índice: em exercício, ex-dirigentes, sem mandato registrado; em cada bloco, Diretor-Geral/Presidente primeiro (só pelo cargo), titulares por início de mandato, substitutos por último. Início = primeira data disponível entre `inicio`, `posse`, `nomeacao_dou` e `nomeacao` de `mandatos.json`; a `nomeacao_dou` não vale quando `mandatos.json` diz Diretor-Geral e o perfil só Diretor (é a nomeação do cargo anterior); sem data própria, o menor `inicio` dos períodos do mesmo cargo e, por fim, a data do primeiro voto na base. Empate na primeira data da base significa «início anterior ou desconhecido» (o primeiro voto só limita o início por cima). Empate de início: quem saiu antes (fim legal; senão fim) vem antes e só depois o nome. † no índice: a ordem do grupo vem do cargo de `mandatos.json`, que difere do cargo do perfil mostrado.
- Votos de uma pessoa antes do início do mandato registrado (por exemplo, Sandoval Feitosa como Diretor antes de assumir a Direção-Geral da ANEEL) não são erro: a ficha mostra os períodos de `mandatos.json` e o primeiro voto na base.
- «Base de <primeira data com voto> a <última data>» nos índices é o intervalo de reuniões com votos no banco da agência.
- A legenda do YouTube é automática: nomes, números e valores podem estar errados; o minuto de quem só acompanha o relator é aproximado.
- `votos.csv` é o gabarito da conferência cega: o conferente nunca abre `diretores/**`.
- Repositório público: só dado público, retratos oficiais e minibios de fonte pública. Motivo de saída ou afastamento de pessoa só aparece com URL pública no próprio texto; sem URL, fica apenas o fato oficial (data e ato). Nada de fonte interna ou de terceiros recebida do usuário.

## Regerar

`python3 pipeline/05_indexar.py && python3 pipeline/diretores_pasta.py todas` (ou uma agência: `antt`, `anm`, `antaq`, `aneel`, `anp`). Para agências fora da ANTT o script monta a raiz virtual por conta própria e lê `data/<ag>/regulacao.db`. Com `--corrigir-agencias` também reescreve `mandato.md`, `falas_audiencias.md` e `votos.csv` em `agencias/<ag>/diretores/<nome>/`. A segunda rodada seguida deve reescrever 0 arquivos. A «situação calculada» usa a data de hoje; para regerar de forma reprodutível fixe `DIRETORES_HOJE=AAAA-MM-DD`.
