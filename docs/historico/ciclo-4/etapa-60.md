# 60 · Central MCP e MCP Builder

Base d6d6bef09e12f20ae9e6bf45e7c40f3088ef4e1a conferida por fetch em forgeia/ciclo-4-56-80. O perfil simulation acrescenta mcp60. A API monta somente para leitura o volume do socket Unix desse serviço. Não há socket Docker, porta publicada, segredo montado ou rede no serviço. O transporte HTTP usa apenas loopback dentro dele. A imagem reaproveita o [SDK Python oficial](https://github.com/modelcontextprotocol/python-sdk) mcp 2.4.0, licença MIT conferida nos metadados instalados, fixado por hash em mcp.lock. Versão MCP negociada em ambos os transportes 2025-11-25.

## Uso e roteiro para a etapa 80

1. Executar na raiz com a VM exclusiva ativa. Manter o portal em terminal separado.
```sh
sh lab32 build
FORGEIA_ENV=simulation sh lab32 up
FORGEIA_ENV=simulation sh lab32 portal
```
2. Abrir http://127.0.0.1:4232 em Aurora como Ana. Para HTTP criar referência na Central de APIs. Em Administração → Central MCP escolher servidor de teste ou Builder, nome único e transporte. O Builder cria configuração executável e manifesto para a ferramenta interna de contagem de caracteres. O código do SDK fica no modelo fixo bridge60.py. Não aceita código livre. O manifesto é declarativo e não contém segredo.
3. Davi revisa e conecta. O Builder testa medir_texto com Lua antes de ativar. Conferir recursos, prompts, descrição, esquema e hash. Lia gera rascunho da ferramenta escolhida. Em Personas e kits, Lia submete, Ana aprova e Davi ativa a ferramenta, a persona de Operações e o kit de leitura. Ana atribui o kit à persona e a persona a João. Nenhuma skill da 68 é ativada nesta etapa.
4. Selecionar agente, ferramenta e texto fictício. Conferir prévia e confirmar. A operação de leitura admite 512 caracteres, dez execuções por minuto por ferramenta e limite de 15 segundos na ponte. O diário guarda o hash da ferramenta, sem conteúdo das chamadas. Descrição e resultado são dados. A triagem por padrões é complementar à restrição a modelos locais e nomes fixos.
5. Para ensaiar mudança, Ana altera a descrição, tenta-se a chamada antiga, depois Ana redescobre. Gerar outra ferramenta e repetir aprovação e atribuição. A ferramenta antiga permanece no histórico. A revogação do servidor ou da referência bloqueia novas chamadas. No servidor MCP do ForgeIA usar consultar com view personas ou kits e escopo read.
6. Para reverter, revogar servidores, desatribuir kits de ensaio e restaurar o código anterior por reversão revisada. Repetir build e up. Parar apenas o serviço mcp60 do projeto de simulação se ainda estiver ativo. Preservar volumes e diário.

## Verificação

```sh
. ./engine.sh
docker inspect -f '{{.HostConfig.NetworkMode}} {{.Config.User}}' forgeia33-simulation-mcp60-1
docker exec -i forgeia33-simulation-api-1 python - < tests/central60.py
docker exec -i forgeia33-simulation-api-1 python - < tests/mcp43.py
node tests/tela60.mjs
```

- Inspeção do contêiner retornou none e 10001:10001. Na primeira sonda de transporte, structured_content veio vazio. Corrigida leitura do JSON de conteúdo do SDK. Ensaio 83819f aprovou stdio, HTTP, Builder, verificação de kits, nomes, descrição suspeita, mudança de hash e reaprovação, Boreal e revogações.
- A [especificação de autorização](https://modelcontextprotocol.io/specification/latest/basic/authorization) orienta a descoberta de metadados. O ensaio HTTP usa emissor efêmero local para cliente confidencial, referência fictícia do cofre, audiência por servidor, escopo read e acesso de curta duração. Não reutiliza o token do portal. Trata-se de contrato local, sem certificação de interoperabilidade OAuth, servidor externo ou login interativo. O Builder usa ferramenta interna, sem importador OpenAPI adicional. Não há execução de binários arbitrários. Staging e produção ficam desabilitados.
- Ensaio final 269d9e passou com metadados, troca de credencial sintética por acesso restrito e recusa de audiência incorreta. tests/mcp43.py passou com consultas adicionais de personas e kits ativos. O seletor de origem por rótulo exato expirou no navegador. Usando o campo mode, tests/tela60.mjs criou o rascunho tela-1797991433924, abriu o manifesto e comprovou a recusa de autoaprovação. Sem transbordamento em 390 e 1280 px. Capturas em .local/tmp/tela60-{390,1280}.png.
- Arquivos de execução em apps/api/{Dockerfile,admin.py,assistant43.py,service40.py,bridge60.py,central60.py}, profiles32.py e apps/web/{Admin.jsx,CentralMCP.jsx}. Testes, matriz e índices atualizados. Sem migração.
