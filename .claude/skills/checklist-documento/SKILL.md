---
name: checklist-documento
description: Checklist obrigatório antes de enviar QUALQUER documento de cliente, prospect ou demo (dossiê, pacote demo, boletim, relatório) — teste automático checar_documento.py, os 3 conferentes (recorte, contagens, pessoas), auditor-respostas e conferente-final. Use sempre antes de mandar um PDF; se algo falhar, o documento não sai.
---
# Checklist de documento (nada sai sem isto)

Catálogo dos erros que isto previne: `docs/erros_documentos.md`.

1. `python3 pipeline/checar_documento.py <pdf ou html> [--demo]` → exit 0. (Já roda no fim de `pacote_demo.sh` e do script de dossiês.)
2. `python3 pipeline/auditar_falas.py …` nos HTML (trechos literais e minutos).
3. Agentes, em paralelo, só leitura: **conferente-recorte** (parte × citada × fora), **conferente-contagens** (somas, %, retiradas, duplicatas), **conferente-pessoas** (ordem, ex-diretor, substituto, mandatos, advogados, motivo).
4. **auditor-respostas** (cada afirmação com SQL próprio) e **conferente-final**.
5. **revisor-visual**: capa (foto coerente com a entidade), sumário = seções, nada passando do pé, selo sem cobrir texto, sem quadrado vazio.
6. Qualquer GRAVE → corrigir no gerador (não no PDF), regerar e voltar ao passo 1.
7. Só depois: enviar. Se algo foi enviado antes de passar, avisar o usuário com a lista do que falta e reenviar a versão corrigida.

**Foto de diretor é obrigatória (26/12/2026)**: nenhum diretor, titular ou substituto, sai em documento sem retrato. Conselheiro (ANATEL) pode ficar com as iniciais. O gerador avisa «DIRETOR SEM FOTO» e devolve erro; se a página oficial recusar acesso automático, não contornar: passar o endereço ao usuário para salvar pelo navegador (skill fotos-oficiais).
