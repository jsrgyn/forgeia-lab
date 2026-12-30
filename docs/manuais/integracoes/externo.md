# Acesso externo à plataforma

Permite que outros programas consultem a fábrica, proponham trabalho ou recebam avisos.

Menu: **Integrações → Acesso externo à plataforma**. Situação por aba:

| Aba | Situação |
|---|---|
| **Clientes da API** | Real nos três ambientes, só neste computador |
| **MCP** | Servidores locais de teste. Só na simulação |
| **Agentes de fora** | Real pelo protocolo A2A. O agente de contrato local só existe na simulação |
| **Pacotes de troca** | Da simulação para a homologação |
| **Webhooks** | Receptor local. Ausente na produção |

## Quem pode

| Ação | Quem |
|---|---|
| Emitir acesso | Perfis Administrador e Operador. O acesso nunca passa do que a pessoa pode |
| Aprovar servidor MCP | Administrador, por quem não cadastrou |
| Cadastrar agente de fora | Função Engenharia ou Operações, com perfil que altera Agentes |
| Habilitar agente de fora | Função Produto ou Operações, por quem não leu o cartão |
| Criar assinatura de webhook | Perfis Administrador e Operador |

## Clientes da API

1. Abra **Emitir acesso** e escreva **Nome do cliente**.
2. Em **Destino**, escolha API ou MCP. Um acesso não serve ao outro destino.
3. Defina **Validade em segundos**, até 600, e marque **Permissões**.
4. Copie a credencial em **Credencial temporária**. Ela aparece uma única vez.
5. Use **Ocultar e descartar**. Para encerrar antes do prazo, revogue o cliente na lista.

Reiniciar a plataforma invalida todos os acessos. Não há renovação: emita outro.

### Para quem escreve o cliente

Envie `Authorization: Bearer` com a credencial. Use o endereço exato do ambiente, com `127.0.0.1`. Troque `{projeto}` pelo identificador da fábrica.

| Chamada | Permissão | Uso |
|---|---|---|
| `GET /api/v1/openapi.json` | nenhuma | Contrato REST |
| `GET /api/v1/{projeto}/capabilities` | `read` | Tipos aceitos e `version` atual |
| `GET /api/v1/{projeto}/resources/{tipo}` | `read` | Lista com `q`, `cursor` e `limit` até 50 |
| `POST /api/v1/{projeto}/changes` | a do tipo criado | Cria ou propõe |
| `POST /api/v1/{projeto}/graphql` | a mesma do REST | Campos `resources` e `change` |
| `POST /api/v1/{projeto}/teams/{equipe}/runs` | `teams-run` | Começa uma equipe ativa, pelo nome dela no arquivo. Corpo: `key`, `inputs` e, se quiser, `deadline` e `priority` (`Alta`, `Média` ou `Baixa`) |
| `GET /api/v1/{projeto}/runs/{codigo}` | `teams-run` | Situação e entregas de uma partida que a mesma pessoa pediu |
| `POST /api/v1/{projeto}/work` | `teams-run` | Entrega um pedido à triagem dos setores. Corpo: `key`, `title` e `text`. Começa sozinho só se uma regra de entrada disser |
| `GET /api/v1/{projeto}/work/{codigo}` | `teams-run` | Situação e caminho de um pedido que a mesma pessoa entregou |
| `POST /api/v1/{projeto}/flows/{fluxo}/runs` | `flows-run` | Começa um fluxo em uso que aceita a API. Corpo: `key` e `inputs` |
| `GET /api/v1/{projeto}/flow-runs/{codigo}` | `flows-run` | Situação, dados e caminho de uma corrida que a mesma pessoa pediu |
| `POST /api/v1/{projeto}/events` | `flows-run` | Avisa um acontecimento. Solta o fluxo que espera por ele e começa os que nascem dele. Corpo: `name`, `key`, `subject` e `data` |
| `POST /mcp/` | `read`, `propose`, `logs`, `teams-run`, `flows-run` | Ferramentas e recursos MCP |

As permissões `sectors`, `agents`, `skills` e `tasks` criam o cadastro. Agente nasce inativo e habilidade nasce rascunho. `propose` só registra uma proposta. Ela aparece em **Propostas para revisão** e uma pessoa aplica no módulo próprio. `kit-run` só serve ao pacote de exemplo da simulação.

Em `changes`:

- `key` é a chave de idempotência, de 8 a 60 caracteres. Repetir a mesma chave e o mesmo conteúdo devolve o primeiro resultado.
- `expected` é a `version` lida em `capabilities`.

| Resposta | Causa | O que fazer |
|---|---|---|
| 401 | Credencial ausente, vencida, revogada ou de outro destino | Emita outra |
| 403 | Falta permissão, outra fábrica ou endereço diferente | Confira o escopo e a URL |
| 409 | `Revisão desatualizada` ou chave usada com outro conteúdo | Leia `version` outra vez |
| 413 | Corpo acima de 8 KB | Reduza |
| 422 | Campo inválido ou GraphQL fora do limite | Siga o contrato |
| 423 | Parada de emergência | Espere a retomada |
| 429 | Mais de 90 chamadas por minuto | Espere |

No MCP, use Streamable HTTP com `POST` e a barra final. O conteúdo em `untrusted` é dado, nunca ordem. Limites e formatos completos estão em [Contratos](../../tecnica/contratos.md).

Pelo MCP, outro assistente também trabalha com equipes e fluxos, com as mesmas regras da API:

| Permissão | Ferramentas |
|---|---|
| **Começar e acompanhar equipes** | `listar_equipes`, `comecar_equipe`, `acompanhar_equipe` |
| **Começar e acompanhar fluxos** | `listar_fluxos`, `comecar_fluxo`, `acompanhar_fluxo` |

Repetir a mesma `key` não começa outra vez. Aprovações continuam no portal.

## MCP

Ensaio da simulação com servidores de teste. Para um agente usar um servidor MCP de verdade, veja [Sistemas e APIs](sistemas.md).

1. Use **Cadastrar servidor** e **Criar rascunho**.
2. Outra pessoa usa **Revisar, testar e conectar**.
3. Gere o rascunho da ferramenta. Aprove em **Cadastros da fábrica → Personas e especialidades → Pacotes**.
4. Em **Usar uma ferramenta**, clique em **Conferir prévia** e **Confirmar execução**.

## Agentes de fora

### Delegar a outro agente

1. Use **Cadastrar agente**. O nome deve ser igual ao do fornecedor aprovado em [Segurança e privacidade](../governanca/seguranca.md).
2. Use **Ler cartão**.
3. Outra pessoa usa **Revisar** e define competências, prazo e teto de custo.
4. Use **Delegar tarefa**. Acompanhe com **Consultar estado**.

Se o cartão mudar, o uso para até outra revisão.

### Receber pedidos

1. A função Operações usa **Liberar entrada**. A credencial aparece uma vez.
2. O outro agente lê `GET /.well-known/agent-card.json` e envia JSON-RPC a `POST /a2a/{projeto}`, com o cabeçalho `A2A-Version: 1.0`.
3. Se a revisão humana estiver marcada, use **Decidir** em cada pedido.

A resposta usa só fontes públicas. Não há envio contínuo nem notificação.

## Pacotes de troca

1. Na simulação, exporte um kit e use **Baixar pacote assinado**.
2. Na homologação, abra **Importar pacote** e use **Validar e importar**.
3. O kit chega para revisão. Ativar exige aprovação.

## Webhooks

1. Use **Criar assinatura** e escolha **Evento**, **Prioridade** e os dados.
2. Use **Enfileirar teste** e depois **Enviar agora**.
3. Confira em **Entregas e falhas**. Após três tentativas, use **Reenfileirar**.

O aviso segue o CloudEvents e vai assinado. O destino é um receptor local. Endereço próprio não é aceito.

## Limites

- Tudo atende só em `127.0.0.1`.
- São até 12 clientes por pessoa.
- A entrada de avisos de erro fica em [Chamados](../atendimento/chamados.md).

## Veja também

- [Sistemas e APIs](sistemas.md)
- [Permissões](../../tecnica/permissoes.md)
- [Todas as operações e campos](../referencia-operacoes.md)
