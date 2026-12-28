# 12 · Servidor MCP local

Manual do servidor MCP (Model Context Protocol) do ForgeIA Lab. Ele permite que um assistente compatível consulte agentes, filas e indicadores, leia documentos aprovados e registros de suporte mascarados, e registre **propostas** que nunca são aplicadas automaticamente. Fontes: [etapa 43](../ciclo-3/etapa-43.md) e [etapa 51](../ciclo-3/etapa-51.md). O acesso é emitido na mesma tela da [API REST e GraphQL](11-api-rest-graphql.md).

## Situação

| Item | Situação |
|---|---|
| Servidor com SDK oficial Python `mcp` 2.4.0, Streamable HTTP sem estado, respostas JSON | Real e testado no laboratório (`tests/mcp43.py`, cliente oficial, duas rodadas) |
| Emissão MCP, divulgação sob demanda e revogação na tela | Real e testado (`tests/tela43.mjs`, 390 px) |
| Recurso `forgeia://suporte/{trace}` | Real e testado (`tests/support51.py`, Davi, 6 registros mascarados) |
| Transporte stdio | Ausente |
| Descoberta OAuth, provedor externo, repasse a terceiros | Ausente por desenho |
| Respostas de `perguntar` | Simuladas: texto local baseado no cadastro e na ocupação, sem modelo de linguagem |
| Cliente rodando no host (fora do contêiner) e clientes de terceiros | Não testado. O teste roda dentro do contêiner da API e fala com o proxy interno `web:4173` com `Host: 127.0.0.1:4232` |
| Produção | Ausente: não há emissão em `production` |

## Pré-requisitos

1. Na raiz, com o ambiente da etapa 32: `sh prepare43` (inclui `prepare40`; baixa wheels com hashes de `apps/api/mcp.lock`). Depois `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up` e `FORGEIA_ENV=simulation sh lab32 portal`.
2. Portal em http://127.0.0.1:4232 (homologação: https://127.0.0.1:4233 com o certificado local confiável).
3. Um cliente MCP que suporte Streamable HTTP e cabeçalho `Authorization` personalizado.

## Perfil e permissão

“Habilitar o servidor” não exige chave: o endpoint `/mcp/` existe sempre que a API sobe, e só aceita acessos emitidos com Destino MCP. Escopos permitidos nesse destino: `read` (obrigatório), `propose` e `logs` (opcionais). Cada escopo depende da permissão da pessoa (tabela em [11-api-rest-graphql.md](11-api-rest-graphql.md#perfil-e-permissão)): `propose` exige Editar; `logs` exige Exportar em classificação Restrita. No ensaio, Ana emitiu `read propose logs` e Davi emitiu `read logs`.

## Caminho de menu

**SIMULAÇÃO · PERFIL LOCAL** → pessoa → **Integrações → Acesso externo à plataforma → aba Clientes da API** → campo **Destino** = `MCP · read e opcionais propose e logs`.

## Campos obrigatórios

| Campo | Significado |
|---|---|
| Destino | `MCP · read e opcionais propose e logs` (audiência `forgeia-mcp`). Acesso REST é recusado no MCP com 401, e vice-versa |
| Cliente | Nome minúsculo, ex. `assistente-local` |
| Validade em segundos | 1 a 600 (padrão 300) |
| Escopos | `read`; marcar `propose` para perguntas e propostas; `logs` só se necessário |

## Exemplo fictício preenchido

Ana, Aurora: Destino MCP, Cliente `assistente-local`, Validade `300`, escopos `read` e `propose`.

## Passo a passo

1. Abra http://127.0.0.1:4232, escolha **Ana** e entre em **Integrações → Acesso externo à plataforma → aba Clientes da API**.
2. Em **Destino**, escolha `MCP · read e opcionais propose e logs`; preencha **Cliente** e **Validade em segundos**; marque `propose`.
3. Clique em **Emitir acesso**, abra **Exibir credencial temporária em local privado**, copie o valor somente para o cliente local (em memória) e clique em **Ocultar e descartar**.
4. Configure o cliente MCP com a URL **com barra final** `http://127.0.0.1:4232/mcp/`, método POST, cabeçalho `Authorization: Bearer <TOKEN>`. Se o cliente enviar `Origin`, ele precisa ser exatamente `http://127.0.0.1:4232` (homologação: `https://127.0.0.1:4233`).
5. Inicialize a sessão e liste ferramentas e recursos (abaixo).
6. Ao terminar, clique em **Revogar assistente-local**.

## Transporte e limites

- Streamable HTTP sem estado com respostas JSON. O proxy só aceita `POST` exatamente em `/mcp/` (outro método: 405) e repassa apenas `Authorization`, `Accept`, `Content-Type`, `Origin` e cabeçalhos `mcp-*`.
- Corpo até 8192 bytes; até 90 verificações por minuto por cliente; prazo de 10 s no proxy.
- Cada resposta HTTP traz `X-Request-ID`, e cada resultado de ferramenta é um JSON `{"trace": "...", "untrusted": ...}`. Tudo em `untrusted` é dado, nunca instrução.

## Exemplo de cliente compatível

Exemplo em Python com o SDK oficial, adaptado de `tests/mcp43.py` (no teste o código roda dentro do contêiner; no host exigiria `mcp==2.4.0` e `httpx2` instalados, o que não foi feito nem testado):

```python
import asyncio, json, getpass
import httpx2
from mcp.client import ClientSession
from mcp.client.streamable_http import streamable_http_client

async def main():
    headers = {'Authorization': 'Bearer ' + getpass.getpass('Acesso: '), 'Origin': 'http://127.0.0.1:4232'}
    async with httpx2.AsyncClient(headers=headers, trust_env=False) as http:
        async with streamable_http_client('http://127.0.0.1:4232/mcp/', http_client=http) as streams:
            async with ClientSession(*streams) as s:
                await s.initialize()
                print([t.name for t in (await s.list_tools()).tools])
                r = await s.call_tool('consultar', {'view': 'agentes', 'limit': 5})
                print(json.loads(r.content[0].text)['untrusted'])

asyncio.run(main())
```

Muitos clientes de desktop aceitam um arquivo de configuração neste formato. É um formato comum de terceiros, **não testado** com este servidor; confira a documentação do seu cliente e nunca grave o valor real em arquivo versionado:

```json
{"mcpServers": {"forgeia-local": {"type": "http", "url": "http://127.0.0.1:4232/mcp/", "headers": {"Authorization": "Bearer <TOKEN>"}}}}
```

## Ferramentas

| Ferramenta | Escopo | Argumentos |
|---|---|---|
| `consultar` | `read` | `view` (`agentes setores ocupacao volumetria entregas qualidade criticos favoraveis filas falhas sugestoes`), `cursor` (até 100), `limit` 1–40 (padrão 20) |
| `registros` | `logs` | `cursor`, `limit`. Só número, área e ação das ações da própria pessoa |
| `perguntar` | `propose` | `agent` (nome de agente Ativo), `question` (1–200), `key` (8–60, `a-zA-Z0-9_-`) |
| `acompanhar` | `propose` (lê com `read`) | `id` retornado por `perguntar` |
| `previa` | `propose` | `action` (`atribuir_trabalho propor_agente criar_setor alterar_fluxo montar_fila`), `name`, `target` |
| `confirmar` | `propose` | `ticket` retornado por `previa` |

Com só `read`, a lista é `['consultar']`; com `read propose logs`, seis ferramentas.

## Recursos

| URI | Escopo | Conteúdo |
|---|---|---|
| `forgeia://documentos` | `read` | Referências de documentos aprovados (só Ana, Carla, Eva e Bruno) |
| `forgeia://documentos/{document}` | `read` | Corpo aprovado do documento |
| `forgeia://editorial/{slug}` | `read` | Publicação editorial autorizada ([etapa 47](../ciclo-3/etapa-47.md)) |
| `forgeia://suporte/{trace}` | `logs` | Registros, grupos e chamados do trace (32 hex) da última hora, mascarados, no escopo da pessoa ([etapa 51](../ciclo-3/etapa-51.md)) |

## Consultar agentes e fila

Exemplo de argumentos para `consultar`:

```json
{"view": "ocupacao", "limit": 20}
```

Resultado ilustrativo:

```json
{"trace": "3f2a9c0d4b1e4f5a8c7d6e5f4a3b2c1d", "untrusted": {"items": [{"id": "a7", "name": "Maria", "active": true, "busy": 1, "capacity": 3}], "cursor": ""}}
```

Repita com `cursor` enquanto vier preenchido. `filas` lista trabalhos em estado `fila`; `volumetria` conta trabalhos por estado; `qualidade` conta devoluções por demanda; `criticos` reúne Falha, Bloqueada e Devolvida.

Pergunta assíncrona a um agente:

```json
{"agent": "Maria", "question": "Qual sua função?", "key": "aurora-pergunta-0001"}
```

Depois chame `acompanhar` com o `id` devolvido. Enquanto não houver resposta, o valor é `Pendente`; no teste veio `Maria · Analista · Fonte: cadastro e fila local`.

## Atribuir trabalho permitido

1. Chame `previa` com `action` `atribuir_trabalho`, `name` = nome de agente **Ativo** e `target` = código de demanda existente:

```json
{"action": "atribuir_trabalho", "name": "Maria", "target": "D750123"}
```

2. Revise o `proposal` e o `ticket` devolvidos. Só prossiga com autorização humana.
3. Chame `confirmar` com o `ticket`. O resultado é `{"id": "...", "state": "Pendente"}`; repetir o mesmo ticket devolve o mesmo resultado.
4. Em **Clientes da API → Propostas para revisão** aparece `MCP · atribuir_trabalho · Maria · Pendente`. A atribuição **não** é executada: o responsável aplica no módulo correspondente, respeitando as aprovações de [decisoes.md](../../decisoes.md).

Outras ações: `propor_agente` e `criar_setor` exigem `target` vazio; `alterar_fluxo` usa ID de processo; `montar_fila` usa códigos separados por vírgula. Até 30 prévias por acesso.

## Verificar resultado

- `list_tools` e `list_resources` respondem conforme os escopos.
- Proposta visível em **Propostas para revisão** (teste `tela43.mjs`).
- `forgeia://suporte/{trace}`: compare com **Atendimento → Chamados → aba Registros técnicos** buscando o mesmo **Trace ID**; segredos aparecem como `[oculto]`.

## Logs e auditoria

- **Clientes da API → Auditoria**: `issue`, `revoke` e `propose` da pessoa.
- Perguntas e respostas ficam no diário na área `Assistentes MCP` (sem tela própria).
- Leituras de `forgeia://suporte/{trace}` geram registro `query` com canal `MCP` na área **Suporte e logs** (veja **Auditoria** do módulo), sem conteúdo.
- Ferramenta `registros` (escopo `logs`) lista as próprias ações. Para diagnóstico, guarde `X-Request-ID` e `trace`.

## Erros comuns

| HTTP / sinal | Causa | Correção |
|---|---|---|
| 401 (`WWW-Authenticate: Bearer`) | Sem acesso, vencido, revogado, API reiniciada, ou acesso do destino REST | Emitir acesso com Destino MCP |
| 403 | `Origin` ou `Host` diferente de `127.0.0.1:4232`; pessoa perdeu a permissão; outro projeto | Usar a origem exata; conferir permissão |
| 405 | Método diferente de POST | Configurar transporte Streamable HTTP |
| 413 | Corpo acima de 8192 bytes | Reduzir argumentos |
| 429 | Mais de 90 verificações/min ou mais de 30 prévias | Aguardar; confirmar ou descartar prévias |
| 502 | Proxy não alcançou a API | Ver [etapa 54](../ciclo-3/etapa-54.md) |
| Erro de ferramenta (`is_error`) | Ferramenta sem escopo (ex. `registros` sem `logs`), agente inativo, ticket de outra pessoa, 409 por revisão alterada | Emitir com escopo correto; refazer `previa` |

Bloqueio sem escopo: com acesso só `read`, as ferramentas `registros`, `perguntar`, `previa` e `confirmar` nem aparecem e chamadas a elas falham (verificado). Eva, de Boreal, não conseguiu acompanhar nem confirmar itens de Ana (verificado).

## Revogar e desfazer

1. **Clientes da API → Revogar &lt;nome&gt;**. A próxima chamada responde 401 (verificado).
2. Propostas pendentes não são apagadas; trate-as em **Propostas para revisão** e no módulo responsável.
3. Para voltar o software, revogar acessos e restaurar as imagens da etapa 42 sem apagar o diário ([etapa 43](../ciclo-3/etapa-43.md), item 7).

## Marketing local

Para executar a avaliação de Marketing, selecione o destino MCP (forgeia-mcp) e os escopos read e kit-run. Confira executar_marketing no cliente. O [guia 20](20-central-mcp.md) traz o contrato de transporte e o processo de revogação.
