# Diretores: uma pasta por pessoa

Busca por **pessoa**: `diretores/<agência>/<nome>/`. Busca por **agência** (reuniões, temas, exportações): `agencias/<agência>/`. Esta árvore é gerada do banco e de `mandatos.json` na data da última rodada; a cópia em `agencias/` pode estar defasada até o próximo `organizar.py`. Onde existe, `agencias/<ag>/diretores/` guarda o perfil por tema e aponta para cá.

| Agência | Pastas | Base | Índice dos diretores | Cópia (perfil por tema) | Pasta da agência |
|---|---|---|---|---|---|
| ANTT | 20 | base até 2026-11-09 (9394 votos) | [diretores/antt/](./antt/README.md) | [agencias/antt/diretores/](../agencias/antt/diretores/) | [agencias/antt/](../agencias/antt/) |
| ANM | 18 | base até 2026-11-04 (16245 votos) | [diretores/anm/](./anm/README.md) | [agencias/anm/diretores/](../agencias/anm/diretores/) | [agencias/anm/](../agencias/anm/) |
| ANTAQ | 16 | base até 2026-11-13 (16425 votos) | [diretores/antaq/](./antaq/README.md) | [agencias/antaq/diretores/](../agencias/antaq/diretores/) | [agencias/antaq/](../agencias/antaq/) |
| ANEEL | 21 | base até 2026-11-17 (13099 votos) | [diretores/aneel/](./aneel/README.md) | [agencias/aneel/diretores/](../agencias/aneel/diretores/) | [agencias/aneel/](../agencias/aneel/) |
| ANP | 22 | base até 2026-11-27 (8334 votos) | [diretores/anp/](./anp/README.md) | ainda não gerada | [agencias/anp/](../agencias/anp/) |

## O que tem em cada pasta

- `ficha.md`: nome completo, cargo, status, situação do mandato (calculada na data indicada na ficha; asterisco = mandato não conferido no DOU), minibio, formação, mandato com datas e ato do DOU (com link quando há; sem ato, «a confirmar»), fontes e links para a pasta da agência.
- `foto.*`: só o retrato oficial que o perfil já traz (`data/<ag>/dirigentes/`) com `foto_fonte` registrada; a ficha avisa foto sem fonte ou abaixo de 600 px. Sem retrato oficial, sem foto.
- `perfil.md`: votos, relatorias, acompanha/diverge/vista, argumentos recorrentes e evidências com link no minuto (`consulta.py perfil`).
- `votos.csv`: todos os votos com justificativa e link do vídeo no minuto.
- `falas.md`: falas e menções em audiências, participativas e workshops.
- `mandato.md`: registro de `mandatos.json` associado ao nome completo (não ao primeiro nome); ambíguo ou ausente vem escrito.

## Regras

- Chave: `nome_chave` do perfil igual a `votos.diretor`. Quem vota e não tem perfil ganha ficha mínima (lacuna de dados, não ausência de mandato); correspondência aproximada de perfil (nomes contidos, candidato único) vem marcada na ficha. Nomes parecidos não são fundidos: só entra «hipótese a confirmar» quando há evidência objetiva nos votos.
- Ex-diretores e substitutos permanecem, marcados como na fonte. Superintendentes não têm pasta aqui (perfis em `data/<ag>/dirigentes/`).
- A legenda do YouTube é automática: nomes, números e valores podem estar errados; o minuto de quem só acompanha o relator é aproximado.
- `votos.csv` é o gabarito da conferência cega: o conferente nunca abre `diretores/**`.
- Repositório público: só dado público, retratos oficiais e minibios de fonte pública. Motivo de saída ou afastamento de pessoa só aparece com URL pública no próprio texto; sem URL, fica apenas o fato oficial (data e ato). Nada de fonte interna ou de terceiros recebida do usuário.

## Regerar

`python3 pipeline/05_indexar.py && python3 pipeline/diretores_pasta.py todas` (ou uma agência: `antt`, `anm`, `antaq`, `aneel`, `anp`). Para agências fora da ANTT o script monta a raiz virtual por conta própria e lê `data/<ag>/regulacao.db`. Com `--corrigir-agencias` também reescreve `mandato.md` e `falas_audiencias.md` em `agencias/<ag>/diretores/<nome>/`. A segunda rodada seguida deve reescrever 0 arquivos.
