# 22 · Memória semântica, DNA e MySQL

Prompt SHA-256 b92d30891ad2749ac2d2e0f07fbae7027fcd20e00891f4179d195cfe725e23bc

## 2026-12-17T00:02:32-03:00 · EM EXECUÇÃO

Conferir contratos, permissões, interface e regressão na pilha isolada.

## 2026-12-17T00:07:31-03:00 · EM CORREÇÃO

Vite recusou chave extra no ternário de busca da estrutura em Admin.jsx linha 40. A versão anterior respondeu 404. Corrigir delimitador e repetir regressão.

### Verificações

- apps/api/{admin,memories,routing,scheduler}.py, apps/worker/main.py, apps/web/{Admin,Catalog,Memories}.jsx, compose.vector.yaml, tests/{ciclo22.py,critical22.py,tela22.mjs}. Consultas fixas ao ledger aprovado sob RLS. Metamodelo de apps/api/mysql.json, relacionamentos e exemplos da migração catalog.py, referências a fixtures/clientes/exemplos. SQL de exemplo é texto. Documentos pendentes e propostas de Conhecimento permanecem separados até revisão. Políticas por dimensão na organização, com a restrição mais forte prevalecendo. Cache de referências por sessão, fontes e manifesto. Expurgo lógico do índice ativo e preparação, preservando histórico imutável. Sem exclusão física. Reindexação lado a lado com troca por ID e hash.
- sh lab-ciclo build, python3 -B tests/ciclo22.py, node tests/tela22.mjs e sh lab-ciclo test critical22. C001 em Aurora retornou Lua Azul e em Boreal Sol Verde. Exclusão de metamodelo invalidou cache, sem resultado em Aurora, Boreal preservada. Fonte restaurada. Exclusão de DNA recusada. Dois ciclos de índice, troca obsoleta recusada. Consulta por C001, comprador, endereco e vínculo com rótulos de fixture. Textual 2/4 e híbrida sintética 4/4. Vetores de quatro atributos binários com vocabulário de teste. Sem inferência ou generalização demonstrada. Mudança crítica aprovada por outra pessoa simulada pausou reserva e manteve pacote original em transação revertida. Regressão jobs, roster17 e Chromium 13 passou.
- Confira em 127.0.0.1:4175 com Ana → Conhecimento → Memórias → C001. Captura .local/ciclo/tela-22.png. Reversão por modo Textual e Expurgar índice e cache. Perfil opcional validado somente por docker compose -p forgeia-ciclo-vector --env-file /dev/null -f compose.yaml -f compose.ciclo.yaml -f compose.vector.yaml --profile vector config --quiet após . ./engine.sh. Requer instalação previamente autorizada da extensão em stack independente. [pgvector](https://github.com/pgvector/pgvector) 1.0.0-pg17 conforme [tags oficiais](https://raw.githubusercontent.com/pgvector/pgvector/master/README.md) e [licença](https://raw.githubusercontent.com/pgvector/pgvector/master/LICENSE). Não baixado ou iniciado.

## 2026-12-17T00:08:10-03:00 · VALIDADA COM RESSALVA OPCIONAL

Isolamento, cache e suspensão crítica passaram. Cobertura parcial, sem embeddings reais ou execução pgvector. Seguir para 23.
