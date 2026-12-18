# 18 · Painel de conexões de IA e assinaturas

Prompt SHA-256 ff46340cc6216fa0914e9b86f5b872162e726b112e31939d6488e3c79a9b8017

## 2026-12-16T23:53:42-03:00 · EM EXECUÇÃO

Conferir contratos, permissões, interface e regressão na pilha isolada.

### Fontes oficiais consultadas em 16/12/2026

| Produto | Titular, modalidade e limites | Custos |
|---|---|---|
| [OpenAI API](https://platform.openai.com/docs/api-reference/chat/create) | Serviço com chave do projeto autorizado, Bearer para chat completions. Cotas do projeto. | [Uso conforme modelo e tokens](https://openai.com/api/pricing/) |
| [Claude API](https://platform.claude.com/docs/en/api/messages/create) | Serviço com chave do workspace Anthropic, Messages com limite de saída e versão da API. | [Entrada e saída por modelo](https://platform.claude.com/docs/en/about-claude/pricing) |
| [Gemini Developer](https://ai.google.dev/api/generate-content) | Serviço com chave do projeto Google e generateContent, sujeito ao modelo e região. | [Faixas e cotas](https://ai.google.dev/gemini-api/docs/pricing) |
| [DeepSeek](https://api-docs.deepseek.com/) | Serviço da conta API com Bearer e chat completions. Limites variam por modelo. | [Tokens e cache](https://api-docs.deepseek.com/quick_start/pricing) |
| [Codex com ChatGPT](https://developers.openai.com/codex/auth) | Titular entra no cliente oficial, interativo. Respeitar permissões do workspace. Eventual acesso Enterprise não foi delegado a este laboratório. | Consumo do plano ou créditos, separado da cobrança por chave API |
| [Claude Code](https://code.claude.com/docs/en/legal-and-compliance) | Titular usa [cliente oficial](https://code.claude.com/docs/en/authentication). OAuth da assinatura restrito ao uso previsto. Serviços devem ter autorização de API própria. | Plano pessoal ou empresarial, API cobrada separadamente |
| [Antigravity](https://antigravity.google/docs/install/) | Titular usa aplicativo oficial. [SDK](https://antigravity.google/docs/sdk/authentication/) distingue Gemini Developer e plataforma empresarial Google anteriormente Vertex AI. Chave oficial ou identidade de projeto conforme modalidade, sem reaproveitar sessão. | [Planos e limites](https://antigravity.google/pricing), SDK sujeito à cobrança da plataforma escolhida |

Nenhuma delegação de usuário para o ForgeIA foi habilitada. Sem callback OAuth, importação de sessão ou teste comercial. Para extensão implementar request e parse em apps/api/connections.py, registrar adaptador e teste independente. Compatível usa POST /v1/chat/completions em loopback dinâmico com Bearer sintético, model e messages, resposta choices[0].message.content. Não aceita URL arbitrária. Estados de autenticação se referem ao simulador. Todos os produtos reais permanecem não verificados.

### Verificação

- apps/api/{admin,connections}.py e apps/web/{Admin,Connections}.jsx. Sem pacote ou migração nova. sh lab-ciclo build, python3 -B tests/ciclo18.py, node tests/tela18.mjs. Cinco adaptadores × cinco cenários HTTP simulados em servidor local. Recebidos 200, 401, 403, 429 e timeout em cada um. Cinco verificações de expiração, cota e rotação passaram. Três registros interativos sem referência de serviço recusaram teste e execução com 403. Campo cookie recusado com 422. Revogação impede teste com 409.
- Em 127.0.0.1:4175 escolha Ana → Administração → IA · Conexões. Abra OpenAI, informe data futura e configure. Expanda a conexão e teste cenários. Use Revogar para desfazer acesso local. Chromium abriu formulário, configurou e verificou indicação de não verificado. Captura .local/ciclo/tela-18.png. Nenhuma chamada de inferência externa.

## 2026-12-16T23:56:16-03:00 · VALIDADA

Contratos simulados passaram. Provedores reais não verificados conforme roteiro. Regressão roster17, tela17 e vault15 passou. Seguir para 19.
