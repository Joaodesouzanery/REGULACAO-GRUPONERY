---
name: fato-urgente
description: Comunicado de 1 página no mesmo dia para o cliente quando algo muda — item dele entrou ou saiu de pauta, pedido de vista, resultado da reunião, diretor nomeado/saiu, consulta pública aberta com prazo curto. Use quando o Radar ou a coleta de sábado acusar novidade de cliente, ou o usuário disser «aconteceu X, avisa o cliente».
---
# Fato urgente

Formato fixo (1 página, marca perguntada antes):
1. **O que aconteceu** (1 frase, com data e reunião/ato).
2. **Por que importa para você** (processo do cliente afetado; prazo).
3. **O que fazer agora** (ex.: preparar memorial, sustentação, contribuição até DD/MM).
4. **Evidência**: fala literal com link no minuto (`consulta.py trecho`) ou link do DOU/pauta.
5. **O que observar a seguir** (próxima reunião, mandato do relator).

Regras: fato, não opinião; nunca atribuir motivo a diretor; retirada de pauta só como fato e com o motivo dito na sessão; sem nome de advogado. Se for pauta nova, gere também o `alerta_pauta.py`. Rodar `auditar_falas.py` e `conferente-final` mesmo sendo curto. Registrar no Radar da semana.
