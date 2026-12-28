# Contratos, eventos e limites

## Rotas internas

As rotas do portal usam POST, sessão e o cabeçalho `X-CSRF`. A maioria dos módulos recebe `{"area","op","args","expected"}`.

| Rota | Uso | Limite do corpo |
|---|---|---|
| `/api/admin/{fábrica}` | módulos em geral | 8 KB |
| `/api/backlog/{fábrica}` | fila de demandas | 8 KB |
| `/api/filas/{fábrica}` | listas de demandas e resumos do **Painel** | 8 KB |
| `/api/atividades/{fábrica}` | **Minhas atividades** | 8 KB |
| `/api/monitor/{fábrica}`, `/api/cena/{fábrica}` | **Monitor de agentes** e **Fábrica ao vivo** | 8 KB |
| `/api/roteiro/{fábrica}` | implantação e o que falta antes de um cadastro; corpo `{"op","args"}` | 8 KB |
| `/api/users/{operação}`, `/api/profiles/{operação}` | usuários e perfis da instância; campos direto no corpo | 8 KB |
| `/api/runtimes/{fábrica}` | formatos e linguagens | 64 KB |
| `/api/editor/{fábrica}` | documentos editoriais | 260 mil caracteres |
| `/api/rag/{fábrica}` | bases de conhecimento | 420 mil caracteres |
| `/api/documents/{fábrica}` | documentos locais | 420 mil caracteres |
| `/api/evo/{fábrica}` | módulos com envio maior | 1,5 milhão de caracteres |
| `/api/promotion/{fábrica}` | pacotes de configuração | 3 milhões de caracteres |
| `/api/arquivos/{fábrica}` | arquivos produzidos | 14 milhões de caracteres |

O arquivo em si vai codificado no corpo, por isso o limite da última rota é maior que os 10 MB por arquivo. Uma rota maior exige sessão antes de ler o corpo e recusa áreas que não são dela. Cada módulo aplica ainda o próprio limite.

`users/escolher` e `profiles/meu` atendem qualquer pessoa da fábrica. As demais operações dessas duas rotas são do administrador.

O conteúdo de um arquivo sai por `GET /api/arquivo/{fábrica}/{id}/ver`, `baixar` ou `legenda`. A permissão é conferida a cada pedido.

A saúde sai em `/api/liveness`, `/api/readiness` e `/api/health`. Veja [Observabilidade e continuidade](observabilidade-continuidade.md).

A lista de operações e campos está na [referência de operações](../manuais/referencia-operacoes.md).

### Listas

Nenhuma leitura devolve lista sem limite. O corte é único, em [vistas.py](../../apps/api/vistas.py).

| O que | Limite |
|---|---|
| Lista ou mapa de um módulo, opções de um campo | 100 |
| Fichas de uma seção descrita pelo servidor | 10 |
| Linhas de tabela | 25 |
| Nós, ligações e blocos de um desenho | 400 |
| Demandas na consulta geral | 500 |

Quando passa do limite, vêm os itens mais recentes e o total aparece em `cortes`.

A operação `colecao` funciona em qualquer módulo e entrega o resto por página. Ela recebe `caminho`, `pagina`, `tamanho` (até 100), `busca`, `ordem`, `filtros` e `facetas`. Para um só registro, use `id` com `chave`. A resposta traz `itens`, `total`, `pagina`, `paginas` e `opcoes`.

## Entradas de outros sistemas

| Rota | Uso | Autenticação | Corpo |
|---|---|---|---|
| `/api/v1/…` | API pública REST e GraphQL | credencial com escopo | 8 KB |
| `/mcp/` | ferramentas por MCP | credencial com escopo | 8 KB |
| `POST /api/inbox/v1/{fonte}/events` e `/status` | incidentes de fora | assinatura da fonte | 4 KB |
| `POST /a2a/{fábrica}` | tarefas entre agentes, por JSON-RPC | credencial por agente | 64 KB |
| `GET /.well-known/agent-card.json` | cartão público do serviço | nenhuma; sem dado de fábrica | sem corpo |

Todas ficam em loopback. O uso está em [Acesso externo à plataforma](../manuais/integracoes/externo.md) e [Chamados](../manuais/atendimento/chamados.md).

### API pública

| Caminho em `/api/v1` | Uso |
|---|---|
| `/openapi.json`, `/asyncapi.json` | contratos |
| `/{fábrica}/capabilities` | o que a credencial pode fazer |
| `/{fábrica}/resources/{tipo}` | leitura de cadastros |
| `/{fábrica}/changes` | cria tarefa ou propõe um cadastro; a proposta espera uma pessoa |
| `/{fábrica}/graphql` | as mesmas leituras e mudanças em GraphQL |
| `/{fábrica}/kit-run` | executa um kit de exemplo; indisponível em produção |

- A credencial dura de 1 segundo a 10 minutos.
- Ela fica só na memória da API. Reiniciar a API encerra todas.
- São 90 pedidos por minuto por cliente.
- São até 12 credenciais por pessoa e 256 no total.
- A permissão da pessoa é conferida a cada chamada.
- Bloquear a pessoa ou revogar a credencial vale na hora. Redefinir ou trocar a senha não encerra a credencial: ela segue até vencer.

Os demais módulos não estão na API pública.

## Eventos assinados

| Origem | Conferência | Repetição |
|---|---|---|
| Incidente de fora | assinatura e data | mesma entrega não cria outro item |
| Integração contínua | assinatura antes do conteúdo | mesma entrega devolve a mesma execução |
| GLPI | assinatura; o evento só diz qual chamado mudou | o conteúdo é lido pela API do GLPI |
| Webhook de saída | HMAC com data | identificador da entrega |

Os eventos de integração contínua e do GLPI entram por operações do portal, com sessão. Não há rota publicada para um servidor real entregá-los. Os webhooks de saída existem na simulação e na homologação e chegam só a um receptor local.

## Contratos de arquivo

| Contrato | Produz ou lê |
|---|---|
| `forgeia.regressao-ia/1` | resultado de avaliação para o pipeline |
| CycloneDX | lista de componentes |
| SARIF, npm audit, OSV, Trivy | achados de segurança |
| JUnit e outros de teste | evidência de QA |
| XML do Microsoft Project | plano |
| OTLP/HTTP em JSON | rastros |
| ZIP assinado | configuração, catálogo e conhecimento |

## Códigos de resposta

| Código | Significado |
|---|---|
| 401 | sem sessão |
| 402 | limite de gasto atingido |
| 403 | sem permissão, alcance ou função |
| 409 | a versão mudou, há conflito ou falta um pré-requisito |
| 413 | conteúdo acima do limite |
| 422 | campo inválido |
| 423 | fornecedor revogado ou parada de emergência |
| 429 | pedidos demais |
| 502 | a API não respondeu |
| 503 | banco ocupado; nada foi gravado |

O 429 vem, em um minuto, de mais de 600 pedidos da mesma sessão, 12.000 da instância ou 30 usos de convite e recuperação. Tentativas de entrada têm espera própria, descrita na [especificação técnica](../especificacao/tecnica.md#identidade-e-sessão).
