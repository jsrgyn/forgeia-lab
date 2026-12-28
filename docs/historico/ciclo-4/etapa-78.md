# Etapa 78 · Interoperabilidade em validação

Base local 976c807 em 23/12/2026. Validação local retomada após recuperar a VM exclusiva. O código em andamento inclui catálogo e pacote assinado, REST v1, GraphQL, MCP, webhook, OpenAPI, AsyncAPI e cliente de exemplo. O executor demonstrativo cobre a avaliação ética de Marketing com Rui. Não há evidência de execução geral dos demais kits nem de serviços externos.

## Operação local

Em Administração → Interoperabilidade na simulação, exportar Marketing com Rui. Na homologação habilitar Personas e kits, cadastrar a área Marketing e importar o ZIP com destino staging-local. Conferir as dependências, submeter, aprovar com outra pessoa e ativar com Operações. O vínculo local representa o destino do webhook. O teste recusou simulation-local no destino e verificou staging-local. Não houve transferência de credencial externa.

## Verificações

- Rodar na raiz `python3 -B tests/offline78.py`. Passaram sete casos de estrutura e cinco de webhook com funções extraídas por AST, dados sintéticos e memória isolada. A validação agora rejeita dependência repetida, ciclo, campo de estado, versão incompatível, ausência de persona e tipo divergente. O ensaio de webhook cobre aceite, repetição, corpo alterado, chave incorreta e expiração. Não testa assinatura do ZIP, HTTP ou banco.
- Passaram análise sintática Python, `node --check apps/web/server.js`, `node --check tests/tela-area.mjs`, `sh -n tests/transfer78.sh` e `git diff --check`.
- O contexto colima-forgeia-lab aponta ao socket exclusivo previsto por engine.sh. Na primeira tentativa, Docker indisponível. O início normal com sh start-vm falhou com conexão recusada em ha.sock. O PID registrado ainda existe. Sem encerramento forçado ou remoção de arquivos.

## Reprodução

Depois de confirmar o socket e o nome colima-forgeia-lab, executar em série. Se a porta 4232 não responder, iniciar FORGEIA_ENV=simulation sh lab32 portal em outro terminal para a conferência visual.

```sh
. ./engine.sh
docker info --format '{{.Name}}'
python3 -B tests/package78.py
sh lab32 build
for perfil in simulation staging; do
  FORGEIA_ENV=$perfil sh lab32 validate && FORGEIA_ENV=$perfil sh lab32 up || exit 1
done
sh tests/transfer78.sh
cat examples/sdk78.py tests/client78.py | docker exec -i forgeia33-simulation-api-1 python -B -
cat examples/sdk78.py tests/worker78.py | docker exec -i forgeia33-simulation-worker-1 python -B -
for teste in api59 central60 mcp43; do
  docker exec -i forgeia33-simulation-api-1 python -B - < tests/$teste.py || exit 1
done
node tests/tela-area.mjs 78 Interoperabilidade 'Exportar Marketing · Rui com Rui' 'Baixar pacote assinado' Ana
```

## Resultados de 23/12/2026, 22h em São Paulo

O agente Lima foi identificado pelo PID e pelo socket exclusivo. Após SIGINT e saída do processo, sh start-vm recuperou colima-forgeia-lab. Build e subida dos dois perfis concluídos. Portal de simulação em loopback iniciado pelo comando acima após conexão recusada.

- ZIP isolado de quatro objetos com chave fictícia efêmera aceito. Alterações no manifesto e na assinatura recusadas.
- Transferência de Marketing da simulação para homologação com seis skills e oito ferramentas. Testados destino incorreto, arquivo inválido, recusa de autoaprovação, ativação por terceira pessoa e reimportação com os mesmos identificadores.
- Cliente no contêiner da API recebeu três eventos assinados no loopback e conferiu correlação e resultado de REST, GraphQL e MCP. Passaram repetição, conflito, rotação por nova emissão e revogação. Outro cliente no worker executou REST e MCP e confirmou recusa de leitura insuficiente e de Boreal. O worker usou o receptor interno padrão. A recepção assinada no cliente e a chamada entre contêineres foram ensaios separados.
- GET /api/v1/openapi.json e /api/v1/asyncapi.json pelo portal retornaram OpenAPI 3.1.0 com kit-run e evento, e AsyncAPI 3.0.0 com canal kit. Regressões api59, central60 e mcp43 passaram.
- A exportação simultânea à regressão exibiu Atualize. Em série, o Playwright passou e a inspeção das capturas .local/tmp/tela78-390.png e .local/tmp/tela78-1280.png confirmou link e impressão digital legíveis, sem transbordamento horizontal ou erros da página. A importação foi exercitada pelo serviço.
- Git remoto e CI não consultados por AGENTS.md. A etapa 79 depende de dispensa da publicação obrigatória.

## Reversão

Reconstrução somente em simulação e homologação. Para desativar após teste, revogar concessões e suspender o kit em homologação, preservando histórico e volumes. Para desfazer a mudança de código, revisar o diff da etapa separadamente das alterações anteriores.
