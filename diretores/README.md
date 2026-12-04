# Diretores: uma pasta por pessoa

Busca por **pessoa**: `diretores/<agência>/<nome>/`. Busca por **agência** (reuniões, temas, exportações): `agencias/<agência>/`. As duas árvores são geradas dos mesmos dados e se apontam uma à outra: `agencias/<ag>/diretores/` continua com a cópia (perfil por tema) e traz um índice para cá.

| Agência | Pastas | Índice dos diretores | Pasta da agência |
|---|---|---|---|
| ANTT | 20 | [diretores/antt/](./antt/README.md) | [agencias/antt/](../agencias/antt/) |
| ANM | 18 | [diretores/anm/](./anm/README.md) | [agencias/anm/](../agencias/anm/) |
| ANTAQ | 16 | [diretores/antaq/](./antaq/README.md) | [agencias/antaq/](../agencias/antaq/) |
| ANEEL | 21 | [diretores/aneel/](./aneel/README.md) | [agencias/aneel/](../agencias/aneel/) |
| ANP | 22 | [diretores/anp/](./anp/README.md) | [agencias/anp/](../agencias/anp/) |

## O que tem em cada pasta

- `ficha.md`: nome completo, cargo, status, situação do mandato, minibio, formação, mandato com datas e ato do DOU (com link quando há), fontes e links para a pasta da agência.
- `foto.*`: só o retrato oficial que o perfil já traz (`data/<ag>/dirigentes/`); sem retrato oficial, sem foto.
- `perfil.md`: votos, relatorias, acompanha/diverge/vista, argumentos recorrentes e evidências com link no minuto (`consulta.py perfil`).
- `votos.csv`: todos os votos com justificativa e link do vídeo no minuto.
- `falas.md`: falas e menções em audiências, participativas e workshops.
- `mandato.md`: registro de `mandatos.json` associado ao nome completo (não ao primeiro nome); ambíguo ou ausente vem escrito.

## Regras

- Chave: `nome_chave` do perfil igual a `votos.diretor`. Quem vota e não tem perfil ganha ficha mínima; correspondência aproximada de perfil (nomes contidos, candidato único) vem marcada na ficha.
- Ex-diretores e substitutos permanecem, marcados como na fonte. Superintendentes não têm pasta aqui (perfis em `data/<ag>/dirigentes/`).
- A legenda do YouTube é automática: nomes, números e valores podem estar errados; o minuto de quem só acompanha o relator é aproximado.
- `votos.csv` é o gabarito da conferência cega: o conferente nunca abre `diretores/**`.
- Repositório público: só dado público, retratos oficiais e minibios de fonte pública.

## Regerar

`python3 pipeline/05_indexar.py && python3 pipeline/diretores_pasta.py todas` (ou uma agência: `antt`, `anm`, `antaq`, `aneel`, `anp`). Para agências fora da ANTT o script monta a raiz virtual por conta própria e lê `data/<ag>/regulacao.db`. Com `--corrigir-agencias` também reescreve `mandato.md` e `falas_audiencias.md` em `agencias/<ag>/diretores/<nome>/`.
