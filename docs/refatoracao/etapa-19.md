# 19 · Painel de modelos locais

Prompt SHA-256 d1882b9232c8b5e63ed489cba4b9f43990a7cbd963347c5590c33d34d2e79e1c

## 2026-12-16T23:56:16-03:00 · EM EXECUÇÃO

Conferir contratos, permissões, interface e regressão na pilha isolada.

### Recursos e contratos

- apps/api/{admin,local_ai}.py, apps/web/{Admin,LocalAI}.jsx, compose.local.yaml, tests/{local19.py,ciclo19.py,tela19.mjs}. Sem alteração de banco. sh lab-ciclo build, sh lab-ciclo test local19, python3 -B tests/ciclo19.py e node tests/tela19.mjs. O diagnóstico leu afinidade, proc e cgroups. Contêiner com duas CPUs, 3905 MiB de RAM, 2982 disponíveis, 26997 MiB de disco disponíveis, sem dispositivo GPU exposto. Sem limite adicional de processos no cgroup da API. Os perfis opcionais têm limites próprios. Nenhuma imagem dos três runtimes instalada na VM exclusiva, nenhum modelo autorizado.
- Testados os três contratos com transporte sintético. Falta de memória, servidor desligado e modelo ausente diferenciados. Resposta simulada de um token, redirect 302 recusado. Destinos fixos sem fallback, rede Compose interna sem porta no host. HTTP real do painel detectou Ollama desligado. Cadastro com URL recusado, teste sem revisão bloqueado. Download bloqueado mesmo com tamanho confirmado por restrição do mestre. Origem, licença e revisão são declaradas e conferidas pelo operador, sem verificação externa automática. Pico de memória se refere à API. Inferência real e consumo do modelo não executados.
- Perfis validados por sintaxe em subshell com . ./engine.sh e docker compose -p forgeia-ciclo-src --env-file /dev/null -f compose.yaml -f compose.ciclo.yaml -f compose.local.yaml --profile '*' config --quiet. Não iniciar sem imagem e pesos auditados. Regressão ciclo18.py e tela18.mjs passou. Em 127.0.0.1:4175 escolha Ana → Administração → IA · Local. Abra ficticio e confira indisponibilidade e download bloqueado. Captura .local/ciclo/tela-19.png. Para voltar mantenha compose.local.yaml fora da pilha, worker fake.
- Fontes consultadas em 16/12/2026. [Ollama MIT](https://github.com/ollama/ollama) [0.40.23](https://github.com/ollama/ollama/releases/tag/v0.40.23) com [tags](https://docs.ollama.com/api/tags) e [generate](https://docs.ollama.com/api/generate). [llama.cpp MIT](https://github.com/ggml-org/llama.cpp) [1.2.0](https://github.com/ggml-org/llama.cpp/releases/tag/v1.2.0) e [servidor](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md). [vLLM Apache 2.0](https://github.com/vllm-project/vllm) [0.35.0](https://github.com/vllm-project/vllm/releases/tag/v0.35.0) com [interface compatível](https://docs.vllm.ai/en/latest/serving/openai_compatible_server/). Últimos dois perfis esperam imagens locais específicas, compatibilidade de binários arm64 não verificada. No [macOS](https://docs.ollama.com/macos) uma instalação nativa em Apple Silicon pode aproveitar Metal quando a VM não expõe GPU. Não acessar servidor pessoal. Exigir isolamento próprio e bloqueio de nuvem antes de habilitar qualquer ponte ao host.

## 2026-12-16T23:58:38-03:00 · VALIDADA COM RESSALVA OPCIONAL

Três contratos simulados e diagnóstico real passaram. Sem modelo local autorizado, inferência real não executada. Seguir para 20.
