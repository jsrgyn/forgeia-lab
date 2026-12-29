# Fatos externos consultados

Consulta de 29/12/2026. Isto é ponto de partida, não verdade permanente: preço, modelo e regra mudam. Antes de implementar, releia a página oficial e registre a data. O que está como **a confirmar** não foi lido na fonte e não pode virar código sem conferência.

## Layout

| Fato | Fonte |
|---|---|
| O template File Manager é pago, feito em React com Tailwind CSS. Repositório público não encontrado | https://tailgrids.com/templates/file-manager |
| Áreas do template: visão geral, meus arquivos, compartilhados, favoritos, recentes, lixeira e configurações. Menu lateral recolhível, pastas, grade ou lista, tema e menu de perfil. A página promete computador e tablet, sem citar celular | a mesma |
| O demo só devolve o título a um leitor automático. O desenho precisa ser visto no navegador | https://filemanager.demos.tailgrids.com/my-files |
| "All components are free and open-source", com cerca de 60 componentes React | https://tailgrids.com/docs/components |
| O repositório declara licença MIT | https://github.com/tailgrids/tailgrids |
| A licença do **site** proíbe revender, redistribuir e usar em construtor de site ou gerador de interface | https://tailgrids.com/license |
| Instalação por `npx @tailgrids/cli@latest init` e `add`; há guia para Vite, com `tailwindcss` e `@tailwindcss/vite` | https://tailgrids.com/docs/installation/vite |

As duas licenças divergem. Por isso, copie os componentes **do repositório MIT**, em revisão fixada, e guarde o arquivo de licença. Versões exigidas de React e Tailwind: a confirmar.

## Assinatura de Claude e ChatGPT

| Fato | Fonte |
|---|---|
| A Anthropic não permite que terceiro ofereça login do Claude.ai em seu produto, nem que encaminhe pedidos por credencial Free, Pro ou Max em nome de usuários, nem que colete ou guarde token de sessão | https://code.claude.com/docs/en/legal-and-compliance |
| A pessoa pode usar a própria assinatura no Claude Code oficial, sem modificação. Os limites supõem uso individual comum | a mesma |
| `claude -p` roda sem interação. O token de `claude setup-token` serve a "CI pipelines and scripts" e exige plano pago. Com `--bare`, a assinatura é ignorada | https://code.claude.com/docs/en/authentication e https://code.claude.com/docs/en/headless |
| Login do ChatGPT no Codex vale pela assinatura; chave de API é cobrada por uso | https://learn.chatgpt.com/docs/auth |
| `codex exec` roda sem interação, com saída em JSON e área somente leitura por padrão. Para automação, a página recomenda chave de API; login do ChatGPT é caminho avançado, só em máquina confiável | https://learn.chatgpt.com/docs/non-interactive-mode |

## Provedores por chave de API

| Provedor | Endereço | Autenticação | Conferir a chave sem gerar texto | Observação |
|---|---|---|---|---|
| OpenAI | `https://api.openai.com/v1` | `Authorization: Bearer` | `GET /models` | Pode exigir organização, projeto e verificação da organização para imagem |
| Anthropic | `https://api.anthropic.com/v1` | `Authorization: Bearer`; `x-api-key` é o modo antigo. Exige `anthropic-version` | `GET /models`, que traz `lifecycle` e `retires_at` | O código atual usa `x-api-key` e versão 2023-06-01: conferir |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta` | `x-goog-api-key` | `GET /openai/models` com Bearer | No nível gratuito, o conteúdo pode ser usado para melhorar produtos e lido por revisores. No pago, não |
| DeepSeek | `https://api.deepseek.com` | Bearer | `GET /models` | Compatível com OpenAI |
| Groq | `https://api.groq.com/openai/v1` | Bearer | `GET /models` | Quase todo compatível; sem `logprobs` nem `messages[].name` |
| OpenRouter | `https://openrouter.ai/api/v1` | Bearer | `GET /models` | Lista só texto por padrão. Repassa a outros fornecedores |
| xAI | `https://api.grok.com/v1` nos exemplos | Bearer | a confirmar | |
| Mistral | `https://api.mistral.ai`, inferido de exemplo | Bearer | `GET /v1/models`, a confirmar | |
| Cohere | a confirmar | Bearer | a confirmar | |
| ElevenLabs | `https://api.elevenlabs.io` | `xi-api-key` | `GET /v1/models` | Voz |

Fontes: https://developers.openai.com/api/reference/overview · https://platform.claude.com/docs/en/api/overview · https://platform.claude.com/docs/en/api/models-list · https://aistudio.google.com/docs/api-key · https://aistudio.google.com/docs/openai · https://aistudio.google.com/docs/terms · https://api-docs.deepseek.com · https://console.groq.com/docs/openai · https://openrouter.ai/docs/api-reference/overview · https://docs.grok.com/docs/api-reference · https://docs.mistral.ai/api · https://docs.cohere.com/reference/about · https://elevenlabs.io/docs/api-reference/authentication

Se listar modelos gera cobrança: não confirmado em nenhum deles. Diga isso na tela até confirmar.

## Imagem, vídeo e áudio

| Fato | Fonte |
|---|---|
| **O Sora e a API de vídeos da OpenAI foram desligados em 24/09/2026**, sem substituto direto. "ChatGPT vídeo" não pode ser oferecido | https://developers.openai.com/api/docs/guides/video-generation |
| Imagem na OpenAI: `/images/generations` e `/images/edits`, com resposta na mesma chamada. Modelos `gpt-image-2.6-*`. O `gpt-image-2` sai em 10/02/2027 | https://developers.openai.com/api/docs/deprecations |
| Áudio na OpenAI: `tts-1`, `tts-1-hd` e `gpt-4o-mini-tts` saem em **06/01/2027**; `whisper-1` e `gpt-4o-transcribe`, em 26/02/2027. O substituto de fala não usa o mesmo endereço | a mesma |
| "Nano Banana" é a família de imagem do Gemini: `gemini-nano-banana-3`, `gemini-nano-banana-2.1`, `gemini-3.1-flash-image`, `gemini-3-pro-image`. Resposta na mesma chamada, com espera de até 300 s | https://aistudio.google.com/docs/image-generation |
| Vídeo no Gemini: os modelos Veo 3.1 Preview foram desligados em 22/10/2026. O atual é `gemini-omni-1.2-flash`, de 3 a 15 s. Se a chamada é assíncrona: a confirmar | https://aistudio.google.com/docs/video |
| Fala no Gemini: `gemini-3.8-flash-tts` e `gemini-3.8-flash-lite-tts` | https://aistudio.google.com/docs/speech-generation |

## Modelo local

| Servidor | Endereço | Modelos | Observação | Fonte |
|---|---|---|---|---|
| Ollama | `http://localhost:11434`, com `/v1` compatível | `GET /api/tags` | Sem senha. Aceita ferramentas, sem `tool_choice`, e embeddings | https://docs.ollama.com/api/openai-compatibility |
| LM Studio | `http://localhost:1234/v1` nos exemplos | `GET /v1/models` | Token opcional. Saída por esquema JSON; modelo menor que 7B pode não aceitar | https://lmstudio.ai/docs/developer |
| llama.cpp | a confirmar | a confirmar | Conversa, embeddings, ferramentas e saída por esquema | https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md |

## Conceitos de equipe e fluxo

Usados como referência de vocabulário. Nada é instalado. Páginas em https://docs.crewai.com/en/concepts/ (`agents`, `tasks`, `crews`, `processes`, `flows`, `memory`, `knowledge`, `tools`). Projeto com licença MIT e telemetria ligada por padrão.

| Peça | Campos e padrões do CrewAI |
|---|---|
| Agente | `role`, `goal`, `backstory` obrigatórios; `max_iter` 20; `allow_delegation` falso; `verbose` falso; `max_retry_limit` 2; `cache` verdadeiro; `llm`, `tools`, `max_rpm`, `max_execution_time` |
| Tarefa | `description` e `expected_output` obrigatórios; `context`, `async_execution` falso, `human_input` falso, `output_json`, `callback`, `guardrail`, `guardrail_max_retries` 3 |
| Equipe | `process` sequencial por padrão; no hierárquico, `manager_llm` ou `manager_agent` é obrigatório |
| Fluxo | `@start`, `@listen` com `or_` e `and_`, `@router`, `@persist`, estado tipado com `id`, `@human_feedback` |
| Ferramenta | `name`, `description`, `args_schema`, `_run` |
| Conhecimento | até 5 trechos e nota mínima 0,6 por padrão |
