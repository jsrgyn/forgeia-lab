# 59 · Central de APIs de terceiros

Base local e remota conferida por fetch na branch forgeia/ciclo-4-56-80, 4708f70d4fbc9af5a30ff71e51c454db8b5fdb33. Retomados o servidor e teste incompletos da 59. A autorização excepcional cobre apenas o Git do ForgeIA nessa branch. Sem workflow ou hook ativo detectado.

## Operação e roteiro para a etapa 80

1. Na raiz, com a VM exclusiva ativa, executar os comandos abaixo. Abrir http://127.0.0.1:4232 e escolher Ana em Aurora. Em Administração → Central de APIs criar uma referência como loja-teste. Não inserir senha. Criar conexão REST com OAuth de cliente, referência, autorização de rede local justificada, leitura e escrita, paginação por cursor e idempotência. A URL da loja é resolvida no próprio processo, em loopback.
2. Testar conexão e importar contrato com o campo vazio. Conferir seis operações da Loja fictícia. Davi ativa a versão no lugar da autora. Alterar configuração ou reimportar volta para rascunho.
3. Lia gera ferramentas. Em Personas e kits, Lia submete, Ana aprova, Davi ativa. Usar kits separados de leitura (listarProdutos, obterProduto) e escrita (criarPedido). Ana atribui os kits às personas de Operações Compras leitura e Compras escrita e vincula João e Rosa, respectivamente. Nenhuma skill nova. O teste cria nomes únicos e retira os vínculos de agente do ensaio ao final.
4. Na central, selecionar agente e ferramenta. Para listar usar `{}`. Para criar usar `{"body":{"produto":"p1","quantidade":2}}`. Conferir prévia antes de confirmar. Consultar histórico e auditoria. Suspensão permite retomada com motivo. Revogação é definitiva.
5. Para GraphQL e webhook usar os documentos JSON exemplificados em tests/api59.py. A API administrativa usa área Central de APIs, operação, argumentos e versão esperada conforme apps/api/admin.py. O fluxo PKCE de ensaio usa pkce_start e pkce_finish pela API. O contrato inverso fica em /api/v1/openapi.json.

## Reprodução

```sh
sh lab32 build
FORGEIA_ENV=simulation sh lab32 up
# Em outro terminal na raiz, manter aberto durante os testes de interface
FORGEIA_ENV=simulation sh lab32 portal
```

```sh
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python - < tests/api59.py
node tests/tela59.mjs
docker exec -i forgeia33-simulation-api-1 python - < tests/kits57.py
docker exec -i forgeia33-simulation-api-1 python - < tests/orch58.py
```

## Evidências e correções

- A VM existente tinha socket recusando conexão e descritores revogados. Após parada do perfil e sinais INT e TERM ao hostagent exclusivo, sh start-vm retomou a instância. Sem recriar discos. Cinco serviços saudáveis.
- Primeiro ensaio falhou no GraphQL. A paginação por cursor substituía objetos sem lista. Restrita a GET com lista. Separado cache por operação e entrada, verificado cofre antes do cache, estabilizado ID do evento entre prévia e confirmação e vinculada ferramenta ao hash da operação. O primeiro acesso visual recusou conexão sem o portal. Iniciado o encaminhador exclusivo em loopback.
- Servidor 48ccfd passou nos 13 blocos. Seis operações REST com cinco verbos, cinco produtos em três páginas, repetição em cache, uma criação mesmo com repetição, recusa por kit, esquema e escopo, 429 após 12 chamadas. Metadados, rede privada, redirecionamento e resposta excessiva bloqueados. Sucesso na terceira tentativa após 503. PKCE, GraphQL com entradas distintas e webhook assinado aceitos. Seis formas de credenciais sintéticas ausentes do diário. Revogações bloquearam acessos. Quatro operações da API v1 reimportadas e isolamento Aurora/Boreal confirmado.
- Reexecução final a22b9d após validação de saída e vínculo ao contrato aprovado passou novamente e confirmou importação de coleção 2.1, suspensão e retomada.
- Regressões de servidor 57 (331dd6) e 58 (e7c0e5) passaram. Playwright local conforme rotina da 58 com requisições restritas ao portal. Criação, teste HTTP 200, importação e autoaprovação recusada. Sem transbordamento horizontal a 390 e 1280 px. Capturas locais em .local/tmp/tela59-{390,1280}.png.

## Alcance e reversão

Servidor em apps/api/api59.py, admin.py e main.py. Painel em apps/web/ApiCentral.jsx e Admin.jsx. Testes em tests/api59.py e tests/tela59.mjs. Sem migração ou dependência nova. Contrato local com loja HTTP fictícia, cofre sintético, chave, Basic, Bearer, OAuth de cliente, PKCE, GraphQL de consulta fixa e webhook. Intercâmbio JSON por subconjunto OpenAPI 3.x e coleção Postman 2.1. Não há introspecção, mTLS ou validação com fornecedor real. Chamadas externas desabilitadas. Cache, limites, tokens e idempotência da loja são por processo. Ensaio realizado somente no perfil simulation. Não comprova produção.

Para desativar, suspender as conexões e desligar a central pelo perfil com permissão Acesso. Preservar diário e histórico. Para voltar o código, reverter o commit da 59 em revisão própria e repetir build e up. Não remover volumes.
