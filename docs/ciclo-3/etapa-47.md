# 47 — Biblioteca editorial

Base de49d0f7fa0693c9de56ed66add5e4b53ffaf957. Roteiro no índice. editor47.py integra admin.py, catalog.py e assistant43.py. Editorial.jsx usa Admin.jsx, Catalog.jsx, Portable.jsx e proxy de server.js. Histórico por organização no diário com RLS. Sem migração ou serviço externo.

## Uso

1. Preparar conforme 43. Executar `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up` e `FORGEIA_ENV=simulation sh lab32 portal`. Em 127.0.0.1 porta 4232 selecionar Ana → Conhecimento → Biblioteca editorial. Também disponível em Administração → Portabilidade → Assistente ZIP editorial para perfis do catálogo.
2. Escolher Novo documento, identificador em minúsculas com letras, números e hífen, título, pasta, prioridade e um dos 11 tipos. Inserir modelo com o editor vazio. Digitar Markdown. A prévia React usa texto escapado, títulos, itens, negrito, código e referências internas. Sem HTML ativo, scripts, execução ou links externos. As colunas se empilham em telas pequenas.
3. Usar o seletor de arquivo para anexar até quatro TXT, PNG ou PDF de 16 KiB. Referenciar como `[Anexo](anexos/info.txt)` e publicações como `[Guia](guia.md)`. Enviar para revisão. O projeto e o autor são definidos pela sessão. No perfil Carla, buscar título ou identificador na pasta, abrir e Aprovar e publicar. Em Boreal usar Eva e Bruno.
4. Como Ana, abrir atividade em Conhecimento → Atividades para fixar citações publicadas com versão e hash. Editar documento publicado e enviar nova revisão. Como Carla comparar com a anterior e aprovar. A atividade preserva sua versão na seção Citações. Revogar retira da projeção corrente. Bloqueio crítico impede inclusive abertura histórica. O servidor reconstrói o índice na consulta, sem cache de publicações. Atualizar módulo para renovar a tela.
5. Abrir publicação e Exportar MD e anexos em ZIP. O pacote contém editor.json, MD em UTF-8 e anexos das referências, até oito documentos e 150000 bytes descompactados. Importar no seletor editorial. O ZIP editorial é separado do ZIP assinado de configuração. Confirmar referências na ordem das dependências. Importar MD avulso requer preencher título e anexar dependências. Importações ficam identificadas como externas, sem autoridade para dar instruções, inclusive após revisão.
6. No cliente da 43 acessar forgeia://editorial/{slug} com permissão de catálogo. A resposta distingue conteúdo externo e informa versão e hash. Para desfazer, revogar e publicar nova revisão com o texto histórico desejado. Para voltar o software restaurar imagens da 46 e preservar o diário.

## Evidência

Com `. ./engine.sh`, executar `docker exec -i forgeia33-simulation-api-1 python - < tests/editor47.py`, `node tests/tela47.mjs` e `cat tests/mcp43.py tests/editorMcp47.py | docker exec -i forgeia33-simulation-api-1 python -`. A primeira tentativa assumiu posição fixa no manifesto de chaves ordenadas. Corrigida para conferir igualdade integral por identificador. O navegador passou a localizar a caixa por papel acessível após preencher.

Passaram autoria separada, comparação, v1 fixada após aprovação da v2, bloqueio crítico, recusa de link ausente e JavaScript, isolamento Boreal, ZIP com emoji, acento, anexo e referência e rascunho externo em transação revertida. Chromium confirmou HTML inerte e prévia em 390 e 1280 px. Cliente MCP leu uma publicação e recebeu recusa imediata após revogação. O ensaio deixa publicação de teste revogada e a proposta da 43.

Regressão aprovada com MCP, tela36.mjs e portable36.py (assinaturas de 33 e 81 objetos), metrics.mjs, rls.py, connectors39.py, tela34.mjs, tela32.mjs e profiles32.py. Sete dimensões e três perfis.
