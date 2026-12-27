# Contratos, eventos e limites

## Rotas internas

Todas usam POST, sessão, `X-CSRF` e o corpo `{"area","op","args","expected"}`.

| Rota | Uso | Limite do corpo |
|---|---|---|
| `/api/admin/{projeto}` | módulos em geral | 8 KB |
| `/api/roteiro/{projeto}` | roteiro de implantação, prontidão, o que falta antes de um cadastro e o que depende de um item; corpo próprio `{"op","args"}`, sem gravar cadastros | 8 KB |
| `/api/evo/{projeto}` | Biblioteca SQL, Transferência, Personalidades, Biblioteca de arquivos e módulos 87 a 118 | 1,5 MB |
| `/api/rag/{projeto}` | Conhecimento · RAG | 420 mil caracteres |
| `/api/editor/{projeto}` | Biblioteca editorial | 260 mil caracteres |
| `/api/documents/{projeto}` | Documentos locais | 420 mil caracteres |

Uma rota com limite maior recusa áreas que não são dela. Cada módulo aplica ainda o próprio limite.

`/api/users/{operação}` e `/api/profiles/{operação}` valem para a instância toda e recebem os campos direto no corpo. `users/escolher` e `profiles/meu` atendem qualquer pessoa da fábrica; as demais operações, só o administrador.

### Listas dos módulos

Nenhuma leitura devolve lista sem limite. O corte é único, em `apps/api/vistas.py`, e `tests/limites131.py` percorre todas as rotas para provar.

| O que | Limite | Quando passa |
|---|---|---|
| Lista ou mapa de um módulo, opções de um campo | 100 | os mais novos primeiro; o total vem em `cortes`, pelo caminho da lista |
| Fichas de uma seção descrita pelo servidor | 10 | idem |
| Linhas de tabela | 25 | idem |
| Nós, ligações e blocos de um desenho | 400 | idem |
| Tarefas, histórico de promoção e biblioteca do portal | 100 | só os mais novos |
| `Consultar` de Demandas | 500 | os mais novos, com `total` |

A operação **`colecao`** funciona em qualquer módulo e serve o resto por página. `args`: `caminho` (lista de chaves até a lista), `pagina`, `tamanho` (até 100), `busca`, `ordem`, `filtros`, `facetas` e, para um só registro, `id` com `chave`. Resposta: `itens`, `total`, `pagina`, `paginas`, `opcoes`.

Outros campos comuns da leitura: `nomes` traduz identificador de pessoa e agente; `prontas` diz quais listas o módulo já entrega da mais nova à mais antiga; `choices`, em Personas e kits, traz as opções dos campos.

A rota de filas aceita, além de `lista`, `ver` e `novo`: `inicio` (resumo do Início), `painel` (números e dez itens por setor) e `execucoes` (trabalhos dos agentes por página). O campo `quem` traz o nome de quem responde.

## Entradas de outros sistemas

| Rota | Uso | Autenticação |
|---|---|---|
| `GET /.well-known/agent-card.json` | cartão A2A público | nenhuma; sem dado de projeto |
| `POST /a2a/{projeto}` | tarefas A2A 1.0 por JSON-RPC | credencial por agente |
| `/api/v1/…` e `/mcp/` | API pública e MCP | credencial com escopo ([guia 11](../manuais/11-api-rest-graphql.md)) |

Os módulos 87 a 118 usam a rota interna `/api/evo/{projeto}`, com sessão. Eles **não** foram abertos na API pública. Os eventos assinados de integração contínua e de GLPI entram pelas operações `receive` e `event` desses módulos. Para receber de um servidor real, falta publicar uma rota.

## Eventos assinados

| Origem | Conferência | Repetição |
|---|---|---|
| Integração contínua | assinatura antes do conteúdo | mesma entrega devolve a mesma execução |
| GLPI | assinatura; o evento só diz qual chamado mudou | o conteúdo é lido pela API |
| Webhook de saída | HMAC, com data ([guia 13](../manuais/13-webhooks-n8n.md)) | identificador da entrega |

## Contratos de arquivo

| Contrato | Produz ou lê |
|---|---|
| `forgeia.regressao-ia/1` | resultado de avaliação para o pipeline |
| CycloneDX | lista de componentes |
| SARIF, npm audit, OSV, Trivy | achados de segurança |
| JUnit e outros de teste | evidência de QA |
| XML do Microsoft Project | plano |
| OTLP/HTTP em JSON | traces |
| ZIP assinado da Portabilidade | configuração e catálogo |

## API pública e MCP

A API pública fica em `/api/v1/` e o MCP em `/mcp/`. Os módulos 81 a 118 **não** foram expostos nesses canais. Os escopos existentes estão nos guias [11](../manuais/11-api-rest-graphql.md) e [12](../manuais/12-mcp.md).

## Eventos registrados

| Área | Ações | Conteúdo |
|---|---|---|
| Conhecimento · RAG | wizard, ingest, index, search, rate, rollback, disable | alias, versões, contagens e impressões digitais |
| Biblioteca editorial | draft, approve, archive, revoke | versão e texto do documento |
| Biblioteca SQL | versão, publicação, liberação, execução | versão, hash, linhas e tempo, sem valores |
| Transferência de conhecimento | exportar, importar | contagem, origem e hash |

## Limites e respostas

| Código | Significado |
|---|---|
| 403 | sem permissão, alcance ou função |
| 402 | limite de gasto atingido |
| 409 | versão mudou, conflito ou pré-requisito ausente |
| 413 | conteúdo acima do limite |
| 422 | campo inválido. Sem mensagem própria, a resposta é "Confira os campos preenchidos" |
| 423 | fornecedor revogado ou parada de emergência |
| 429 | em um minuto: mais de 600 pedidos da mesma sessão, 12.000 da instância ou 30 usos de convite e recuperação |

As métricas disponíveis são tempo, bytes, contagens e avaliações Útil ou Insuficiente. Desde a etapa 112 há custo com tarifa cadastrada; sem tarifa, ele aparece como desconhecido.
