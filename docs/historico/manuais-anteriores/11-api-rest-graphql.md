# 11 · API REST e GraphQL

Manual para quem nunca usou a API do ForgeIA Lab. A API v1 permite que um programa local consulte cadastros e peça criações ou propostas em nome de uma pessoa simulada, com escopos escolhidos por ela. Fonte técnica: [etapa 40](../ciclo-3/etapa-40.md). Manuais relacionados: [MCP](12-mcp.md), [Webhooks e n8n](13-webhooks-n8n.md), [Portabilidade e recuperação](14-portabilidade-recuperacao.md).

## Situação

| Item | Situação |
|---|---|
| Emissão e revogação de cliente pelo portal, consultas REST e GraphQL, criação via `changes`, paginação, idempotência, conflitos e recusas | Real e testado no laboratório (simulação, `tests/service40.py`, `tests/tela40.mjs`) |
| Homologação (https://127.0.0.1:4233) | O código emite clientes em `staging`; o roteiro testado foi na simulação. Não testado manualmente neste manual |
| Produção (porta 4234) | Ausente por desenho: a emissão só ocorre em simulação e homologação |
| Renovação automática de token | Ausente. Renovar = emitir outro e revogar o antigo |
| Provedor de identidade externo, OAuth | Ausente |
| Execução de `docs/ciclo-3/cliente40.py` no host | Testado na etapa 40 (três chamadas) |

## Pré-requisitos

1. Laboratório preparado conforme a etapa 40: `sh prepare40` (uma vez, com rede; baixa somente o wheel graphql-core 3.2.6 com hash fixado), depois `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up` e `FORGEIA_ENV=simulation sh lab32 portal`.
2. Portal de simulação aberto em http://127.0.0.1:4232.
3. Um terminal local para as chamadas (`curl` ou Python 3). As chamadas precisam ir exatamente para `127.0.0.1:4232`: o proxy recusa com 403 outro `Host` (por exemplo `localhost:4232`) e um cabeçalho `Origin` diferente de `http://127.0.0.1:4232`.

## Perfil e permissão

Não há chave “habilitar API”: ela já está ativa nos perfis `simulation` e `staging` para projetos não listados em `FORGEIA_DISABLED_PROJECTS`. O que cada pessoa pode delegar depende das permissões dela:

| Escopo | Permissão exigida da pessoa | Uso |
|---|---|---|
| `read` | Ler | Consultas (`capabilities`, `resources`, `graphql` de leitura) |
| `sectors` | Estrutura | Criar setor |
| `agents` | Gerenciar modelo | Criar agente (nasce Inativo) |
| `skills` | Editar skill | Criar skill (nasce Rascunho) |
| `tasks` | Editar, e papel Autoria na fila | Cadastrar demanda |
| `propose` | Editar | Registrar proposta pendente (inclui desativação) |
| `logs` | Exportar (classificação Restrita) | Usado no destino MCP, ver [12-mcp.md](12-mcp.md) |

No teste da etapa 40, Ana (Produto, Aurora) emitiu `read sectors agents skills` e Lia (Autoria, Aurora) emitiu `read tasks propose`. Lia recebeu 403 ao pedir `sectors`. O formulário só mostra os escopos que a pessoa pode conceder.

## Caminho de menu

Seletor **SIMULAÇÃO · PERFIL LOCAL** → escolher a pessoa → **Integrações → Acesso externo à plataforma → aba Clientes da API**.

## Campos do formulário

| Campo | Obrigatório | Significado e limites |
|---|---|---|
| Destino | Sim | `REST e GraphQL` (audiência `forgeia-v1`) ou `MCP · read e opcionais propose e logs` (audiência `forgeia-mcp`). Um acesso de um destino é recusado com 401 no outro |
| Cliente | Sim | Nome em minúsculas: começa com letra, depois letras, dígitos ou hífen, 2 a 33 caracteres (ex.: `painel-local`) |
| Validade em segundos | Sim | Inteiro de 1 a 600. Padrão 300 |
| Caixas de escopo | Ao menos uma | Somente escopos permitidos à pessoa. `read` vem marcado |

Limites: 12 clientes vigentes por pessoa e organização, 256 no total (429 ao exceder). Os clientes ficam somente na memória da API: reiniciar a API invalida todos.

## Exemplo fictício preenchido

Ana, projeto Aurora: Destino `REST e GraphQL`, Cliente `painel-local`, Validade `300`, escopos `read` e `agents`.

## Passo a passo: emitir e testar

1. Abra http://127.0.0.1:4232 e escolha **Ana** em **SIMULAÇÃO · PERFIL LOCAL**.
2. Abra **Integrações → Acesso externo à plataforma → aba Clientes da API**.
3. Preencha o formulário como no exemplo e clique em **Emitir acesso**.
4. Abra **Exibir credencial temporária em local privado**. O campo **Credencial temporária** mostra o valor uma única vez. Copie-o apenas para o programa local; não cole em chat, arquivo versionado ou bilhete.
5. Clique em **Ocultar e descartar** para limpar a tela. O cliente aparece na lista como `painel-local · forgeia-v1 · read, agents · <hora de expiração>`.
6. Teste em outro terminal com o cliente de exemplo, que pede o valor sem eco e executa a [coleção](../ciclo-3/colecao40.json):

```sh
python3 docs/ciclo-3/cliente40.py
```

7. Ou teste com `curl` (o valor fica no histórico do shell; prefira o cliente acima):

```sh
curl -s -H "Authorization: Bearer <TOKEN>" http://127.0.0.1:4232/api/v1/Aurora/capabilities
```

Não há “salvar/ativar” separado: o acesso vale desde **Emitir acesso** até expirar ou ser revogado.

## URLs

| Método | URL | Autenticação |
|---|---|---|
| GET | `http://127.0.0.1:4232/api/v1/openapi.json` | Não exige; contrato OpenAPI (também pelo link **Ver o contrato da API** na tela) |
| GET | `/api/v1/{projeto}/capabilities` | `read` |
| GET | `/api/v1/{projeto}/resources/{tipo}?q=&cursor=&limit=` | `read` |
| POST | `/api/v1/{projeto}/graphql` | `read` para `resources`; escopo da criação para `change` |
| POST | `/api/v1/{projeto}/changes` | Escopo do tipo criado ou `propose` |

`{projeto}` é `Aurora` ou `Boreal` e precisa ser o projeto da pessoa que emitiu. Tipos aceitos em `{tipo}`: `organizations sectors teams agents leaders supervisors orchestrators tasks activities queues processes skills documents instructions dna rules manifests contracts connections metrics proposals`. `documents` e `dna` só respondem para Ana, Carla, Eva e Bruno; `connections` e `manifests` exigem Usar conexão e mostram só o setor da pessoa. Cada item volta reduzido a `id`, `label` e `state`.

## Exemplos de consulta

Capacidades (resposta ilustrativa, valores fictícios):

```json
{"resources": ["organizations", "sectors", "agents", "tasks", "proposals"], "scopes": ["read", "agents"], "version": 812, "limit": 50}
```

A lista real de `resources` traz os 21 tipos. IDs e números dos exemplos são ilustrativos. Guarde `version`: ela é a revisão atual do diário administrativo e será usada em `expected`.

Agentes com filtro e paginação por cursor:

```sh
curl -s -H "Authorization: Bearer <TOKEN>" "http://127.0.0.1:4232/api/v1/Aurora/resources/agents?q=ana&limit=5"
```

```json
{"items": [{"id": "a1", "label": "Analista Aurora", "state": "Ativo"}], "cursor": "", "version": 812}
```

Regra do cursor: `limit` de 1 a 50 (padrão 20), `q` até 80 caracteres sem diferenciar maiúsculas, `cursor` até 128 caracteres. Se `cursor` vier preenchido, repita a chamada com `&cursor=<valor>`; pare quando vier vazio. Os itens são ordenados por `id`.

GraphQL equivalente (um único campo raiz, profundidade até 3, até 12 campos, 200 tokens e 4096 caracteres):

```json
{"query": "query Find($q:String!){resources(kind:\"agents\",q:$q,limit:5){items{id label state} cursor version}}", "variables": {"q": "ana"}}
```

```sh
curl -s -H "Authorization: Bearer <TOKEN>" -H "Content-Type: application/json" \
  -d @consulta.json http://127.0.0.1:4232/api/v1/Aurora/graphql
```

A resposta vem em `{"data": {"resources": {...}}}`, idêntica ao REST (conferido pelo teste).

## Criar tarefa ou alteração

Corpo de `POST changes` (campos extras são recusados):

| Campo | Obrigatório | Regra |
|---|---|---|
| `kind` | Sim | Um dos tipos acima |
| `name` | Sim | 2 a 48 caracteres |
| `key` | Sim | Chave de idempotência: 8 a 60 caracteres `a-z A-Z 0-9 _ -` |
| `expected` | Sim | `version` atual, obtida em `capabilities` |
| `parent` | Para `tasks` | Código livre `D` + 2 a 6 dígitos. Em `sectors`, ID do setor pai (opcional). Em desativação, ID visível do alvo |
| `action` | Não | `create` (padrão) ou `deactivate` |

Exemplo como Lia (cliente com `read tasks`):

```json
{"kind": "tasks", "name": "Revisar cadastro de clientes", "key": "aurora-tarefa-0001", "expected": 812, "parent": "D750123"}
```

```sh
curl -s -H "Authorization: Bearer <TOKEN>" -H "Content-Type: application/json" \
  -d @tarefa.json http://127.0.0.1:4232/api/v1/Aurora/changes
```

```json
{"id": "D750123", "label": "Revisar cadastro de clientes", "state": "Análise"}
```

Mutation GraphQL equivalente:

```json
{"query": "mutation New($input:Change!){change(input:$input){id label state}}", "variables": {"input": {"kind": "agents", "name": "Analista Clientes", "key": "aurora-agente-0001", "expected": 812}}}
```

Resultados por tipo: `sectors` → `Criado`; `agents` → `Inativo`; `skills` → `Rascunho`; `tasks` → estado da fila (`Análise`); demais tipos → proposta `Pendente`, sem executar nada.

## Acompanhamento

Não existe rota de status por ID. Acompanhe consultando:

- `GET resources/tasks?q=<trecho do nome>` para a demanda criada, ou a tela **Minhas atividades**;
- `GET resources/proposals` para as suas propostas (`state` = `Pendente`);
- **Integrações → Acesso externo à plataforma → aba Clientes da API → Propostas para revisão** no portal.

## Idempotência

- Repetir o mesmo `key` com o mesmo conteúdo no mesmo cliente devolve o resultado original (sem duplicar).
- Mesmo `key` com conteúdo diferente → 409.
- Nova `key` com `expected` antigo → 409 `Revisão desatualizada`. Consulte `capabilities`, revise a intenção e só então use outra chave.
- A chave é por cliente: outro cliente com a mesma `key` não reaproveita o resultado.

## Desativar por proposta

Com cliente `read propose`, envie `action` `deactivate` e o ID visível em `parent`:

```json
{"kind": "agents", "name": "Analista Clientes", "key": "aurora-desativa-0001", "expected": 815, "parent": "a1", "action": "deactivate"}
```

A resposta é `Pendente`. A proposta aparece em **Propostas para revisão**; o responsável aplica no módulo próprio respeitando as aprovações de [decisoes.md](../../decisoes.md). Alvo inexistente → 404.

## Verificar resultado

- Setor em **Cadastros da fábrica → Fábrica, escritórios e setores → aba Estrutura**; agente em **Pessoas e agentes**; habilidade em **Habilidades**; tarefa em **Minhas atividades** (o teste compara os três canais: portal, REST, GraphQL).
- Toda resposta de `/api/v1/` traz `X-Request-ID`. Guarde-o para diagnóstico.

## Logs e auditoria

- **Integrações → Acesso externo à plataforma → aba Clientes da API → Auditoria** (expandir): emissões (`issue`), revogações (`revoke`), criações (`create`) e propostas (`propose`) da própria pessoa, com data.
- O diário (`admin_log`, área `Clientes da API`) guarda hash da requisição e cliente, nunca o valor do acesso.

## Erros comuns

| HTTP | Mensagem ou causa | Correção |
|---|---|---|
| 401 | `Credencial ausente ou vencida`: sem `Bearer`, expirado, revogado, API reiniciada ou acesso MCP usado na REST | Emitir outro acesso com o destino certo |
| 403 | Escopo ausente, outro projeto (ex. cliente de Aurora em `/api/v1/Boreal`), pessoa sem a permissão, `Host`/`Origin` diferente de `127.0.0.1:4232`, método diferente de GET/POST | Conferir escopo, projeto e URL exata |
| 404 | Rota fora da lista do proxy, ou alvo de desativação inexistente | Conferir caminho e ID |
| 409 | `Revisão desatualizada` ou mesma `key` com outro conteúdo | Reconsultar `version`; não reutilizar chave para outra intenção |
| 413 | Corpo acima de 8192 bytes | Reduzir o corpo |
| 414 | URL acima de 2048 caracteres | Encurtar `q`/`cursor` |
| 422 | `Verifique os campos e limites da operação` / `Consulta inválida`: campo extra, `limit` > 50, GraphQL fora dos limites ou com introspecção `__` | Ajustar ao contrato |
| 429 | Mais de 90 acessos por minuto por cliente, ou limite de clientes na emissão | Aguardar um minuto; revogar clientes sem uso |
| 502 | Proxy não alcançou a API | Ver [etapa 54](../ciclo-3/etapa-54.md), contingência “502 do portal” |

## Renovar, revogar e desfazer

1. **Renovar**: emitir novo cliente (mesmos campos), trocar no programa e clicar em **Revogar &lt;nome&gt;** no antigo.
2. **Revogar**: em **Clientes da API**, botão **Revogar &lt;nome&gt;**. A próxima chamada responde 401.
3. **Desfazer cadastros de teste**: não há exclusão pela API. Use propostas `deactivate` ou os fluxos normais de cada módulo.
4. **Voltar o software**: revogar clientes e voltar às imagens da etapa 39, preservando o diário ([etapa 40](../ciclo-3/etapa-40.md), item 6).

## Avaliação de Marketing

1. Em Clientes da API, Lia seleciona a Destino REST e GraphQL (forgeia-v1) e o escopo kit-run. Restrinja a concessão à simulação. O kit Marketing precisa estar ativo com Rui.
2. O [cliente local](../../../examples/sdk78.py) envia o corpo abaixo por POST a `/api/v1/Aurora/kit-run`. No GraphQL use a mutação runKit com os mesmos campos e peça accepted, event, trace e receipt.
3. Confira o recibo 202 e a correlação. A mesma chave e texto recuperam a resposta. Outro texto com a chave usada retorna 409. Revogue a concessão ao encerrar.

```json
{"key":"horta_demo_01","text":"Confira o calendário de plantio."}
```
