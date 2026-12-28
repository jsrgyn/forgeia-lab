# 41 · Catálogo de integrações

- **Para quem:** quem decide ou configura uma integração.
- **Como ler:** "Real local" foi executado no laboratório. "Contrato" significa que o ForgeIA monta e lê o pedido certo contra um servidor de teste, sem conta. "Arquivo" troca um arquivo. "Referência" só aparece na tela.

Nenhuma conta externa foi usada. Antes de ligar qualquer uma, aprove o [fornecedor](35-qualidade-seguranca.md#revisar-um-fornecedor), guarde a credencial no cofre e repita o teste na instância do cliente.

## Matriz de capacidades

| Integração | Ler | Gravar | Receber evento | Situação | Licença ou plano | Guia |
|---|---|---|---|---|---|---|
| GLPI 10 (API legada) | sim | sim, por ferramenta | sim, assinado | Contrato | código aberto | [36](36-atendimento.md) |
| GLPI 11 (API v2, OAuth2) | — | — | — | Ausente | código aberto | [36](36-atendimento.md) |
| GitHub Actions, GitLab CI/CD, Jenkins, Forgejo, Azure DevOps, Tekton | situação e logs | disparar e cancelar | sim, assinado | Contrato | varia por plano | [34](34-integracao-entrega.md) |
| Argo CD, Flux CD | situação | sincronizar | — | Contrato (GitOps) | código aberto | [34](34-integracao-entrega.md) |
| Git local | sim | sim | — | Real local | código aberto | [08](08-ferramentas-conexoes.md) |
| Harbor, Nexus, GitHub Packages | catálogo | publicar | — | Contrato | varia por plano | [34](34-integracao-entrega.md) |
| Docker Compose | inventário | pilha descartável | — | Real local | código aberto | [34](34-integracao-entrega.md) |
| OpenTofu, Kubernetes | análise de arquivo | — | — | Arquivo | código aberto | [34](34-integracao-entrega.md) |
| Vercel, Cloudflare | — | — | — | Referência para escolha | plano comercial | [tutorial 17](../../tutoriais/escolher-hospedagem.md) |
| OTLP / OpenTelemetry | — | enviar traces | — | Real com coletor local | código aberto | [tutorial 12](../../tutoriais/opentelemetry.md) |
| Langfuse, Phoenix, LangSmith | — | enviar traces | — | Contrato | aberto ou comercial | [tutorial 12](../../tutoriais/opentelemetry.md) |
| Ragas | — | exportar casos | — | Arquivo | código aberto | [tutorial 13](../../tutoriais/ragas-promptfoo.md) |
| Promptfoo | importar resultado | exportar casos | — | Arquivo | código aberto | [tutorial 13](../../tutoriais/ragas-promptfoo.md) |
| Agentes A2A 1.0 | cartão e tarefas | delegar | pedidos de entrada | Real com agentes locais | — | [39](39-colaboracao-governanca.md) |
| MCP | descobrir | chamar ferramenta | — | Real em loopback | — | [12](12-mcp.md), [20](20-central-mcp.md) |
| API REST e GraphQL | sim | sim, com escopo | — | Real em loopback | — | [11](11-api-rest-graphql.md) |
| Webhooks e n8n | — | enviar assinado | receber assinado | Real local; n8n por arquivo | n8n tem licença própria | [13](13-webhooks-n8n.md) |
| Microsoft Project | importar XML | exportar XML e CSV | — | Arquivo | licença Microsoft | [33](33-produto-planejamento.md) |
| Google Drive e Workspace | arquivos escolhidos | documento | — | Contrato | conta Google | [Google](google-workspace.md) |
| OpenAI, Anthropic, Gemini, DeepSeek | — | resposta de modelo | — | Contrato | pago por uso | [21](21-gateway.md) |
| Ollama, llama.cpp, vLLM | — | resposta de modelo | — | Cadastro real, sem pesos instalados | código aberto | [06](06-ia-conhecimento.md) |
| E-mail | caixa de teste | caixa de teste | — | Real com servidor temporário | — | [09](09-comunicacao.md) |
| WhatsApp, SMS | — | — | — | Simulado | provedor pago | [09](09-comunicacao.md) |
| Notificação push do navegador | — | — | — | Ausente | — | [09](09-comunicacao.md) |
| MySQL, MariaDB, Oracle, SQL Server | validar consulta | — | — | Validação de texto, sem conexão | varia | [Bancos](../../tecnica/bancos.md) |
| PostgreSQL, SQLite | consulta de leitura | — | — | Real local | código aberto | [SQL](editor-sql.md) |
| Figma, Canva, Jira, Xray, TestRail, Qase | leitura por contrato | — | — | Contrato | varia por plano | [08](08-ferramentas-conexoes.md) |
| SonarQube, Trivy, OSV, npm audit | importar relatório | — | — | Arquivo | varia | [35](35-qualidade-seguranca.md) |

## Ligar uma integração, em qualquer caso

1. Escreva a finalidade e a classe dos dados.
2. Aprove o fornecedor para essa finalidade.
3. Registre só a **referência** do segredo, como `cofre:glpi-homologacao`.
4. Cadastre a conexão com o mínimo de ferramentas.
5. Use o botão de teste sem escrita.
6. Ative em homologação. Observe os logs e a seção **Quem acessou**.
7. Para desligar, desative a conexão e revogue a credencial na origem.

## Levar configuração entre ambientes

| Preciso levar… | Use | Guia |
|---|---|---|
| Configuração de uma organização | **Portabilidade**, ZIP assinado | [14](14-portabilidade-recuperacao.md) |
| Um recurso revisado para outra organização | **Catálogo de recursos** | [39](39-colaboracao-governanca.md#reutilizar-recursos-marketplace-interno) |
| Documentos e consultas | **Transferência de conhecimento** | [Transferência](transferencia-conhecimento.md) |
| O banco inteiro | `sh recovery38` | [14](14-portabilidade-recuperacao.md) |

Quando dois itens têm o mesmo nome, o segundo sai numerado, como `Conta (2)`. Confira na prévia.
