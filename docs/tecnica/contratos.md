# Contratos, eventos e limites

## Rotas internas

Todas usam POST, sessão, `X-CSRF` e o corpo `{"area","op","args","expected"}`.

| Rota | Uso | Limite do corpo |
|---|---|---|
| `/api/admin/{projeto}` | módulos em geral | 8 KB |
| `/api/evo/{projeto}` | Biblioteca SQL, Transferência, Personalidades e Biblioteca de arquivos | 1,5 MB |
| `/api/rag/{projeto}` | Conhecimento · RAG | 420 mil caracteres |
| `/api/editor/{projeto}` | Biblioteca editorial | 260 mil caracteres |
| `/api/documents/{projeto}` | Documentos locais | 420 mil caracteres |

Uma rota com limite maior recusa áreas que não são dela. Cada módulo aplica ainda o próprio limite.

## API pública e MCP

A API pública fica em `/api/v1/` e o MCP em `/mcp/`. Os módulos de conhecimento 81 a 86 **não** foram expostos nesses canais. Os escopos existentes estão nos guias [11](../manuais/11-api-rest-graphql.md) e [12](../manuais/12-mcp.md).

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
| 403 | sem permissão ou papel |
| 409 | versão mudou, conflito ou pré-requisito ausente |
| 413 | conteúdo acima do limite |
| 422 | campo inválido |
| 429 | mais de 30 acessos de sessão ou 600 gravações por minuto |

As métricas disponíveis são tempo, bytes, contagens e avaliações Útil ou Insuficiente. Não há custo monetário.
