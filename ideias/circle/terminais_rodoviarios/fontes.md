# Fontes (IDEIA)

## PNCP: Portal Nacional de Contratações Públicas
- Tem API pública de consulta (contratos, contratações/editais, atas), sem senha.
- **Começa em 2021**, com a Lei 14.133; não vai até 2013.
- Cobre municípios que publicam no portal, o que é obrigatório pela nova lei.
- O host `pncp.gov.br` está **bloqueado na rede desta sessão de nuvem**. Para coletar, é preciso liberar o host no ambiente ou rodar no Mac.

## Antes de 2021
- **Compras federais:** dados abertos do Compras.gov.br / SIASG (desde ~2013), mas só da União. **Não cobrem a concessão municipal.**
- **Contratos municipais antigos:** diário oficial do município, portal de transparência, TCE do estado (sistemas de contratos e fiscalização). Não há API única; a coleta é por cidade.

## Federal (já temos)
- ANTT: decisões da diretoria, mercados TRIP e empresas.
- `dados.antt.gov.br`, que é CKAN, também está bloqueado nesta sessão. Ver o levantamento em `documentos/agencias/dados_abertos_e_normas.md`.
