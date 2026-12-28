# 20 · Perfis de modelos e especialização em código

Prompt SHA-256 d9a39111ca8895041adcc53ff63efd12843e986dcb33735c5ef3eb97468adb48

## 2026-12-16T23:58:38-03:00 · EM EXECUÇÃO

Conferir critérios e recursos disponíveis.

## 2026-12-17T00:00:11-03:00 · EM CORREÇÃO

Consulta 422 após comparação. A projeção tratou o relatório de comparação como cadastro. Filtrar somente entradas com item, preservar auditoria.

### Perfis e comparação

- apps/api/{admin,model_profiles}.py, apps/web/{Admin,Models}.jsx, tests/{ciclo20.py,tela20.mjs}. Cadastro vinculado a conexões da organização ou simulador. Sem nova dependência. Consultei em 16/12/2026 a [ficha Qwen](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF) Apache 2.0 e o [catálogo Ollama](https://ollama.com/library/qwen2.5-coder:0.5b). Q4_K_M, 494M parâmetros, 398 MB, identificador curto 4ff64a7f502a. Candidato à CPU arm64 com contexto curto e uma execução. Os pesos caberiam no limite de 2 GiB, sem prova de memória de pico ou velocidade. Confirmar digest completo antes de instalar. [GPT-4.1 mini](https://developers.openai.com/api/docs/models/gpt-4.1-mini) com snapshot gpt-4.1-mini-2025-04-14 é referência remota opcional. Exigiria autorização de serviço, envio de dados e orçamento. Sem autorização real, sem chamada, sem ranking. Nenhum modelo baixado.
- sh lab-ciclo build, python3 -B tests/ciclo20.py, node tests/tela20.mjs. Em 127.0.0.1:4175 escolha Ana → Administração → IA · Modelos e perfis. Compare os dois últimos perfis Programação. Bateria determinística de seis respostas sintéticas com igualdade de patch declarativo, correção, Help, casos ocultos de permissão e inatividade, português e esclarecimento. Não executa patch nem comprova qualidade. O custo desconhecido fica nulo. Não houve intervenção humana na bateria. Validação positiva real só implementada para Análise local Ollama com evidência derivada no servidor, não executada. Demais perfis continuam informados. Para reversão pare a pilha experimental sem remover auditoria.

## 2026-12-17T00:00:31-03:00 · VALIDADA

Sete perfis. Embeddings recusado para programação. Evidência falsa recusada. Mesma bateria A 6/6 em 9,084 µs e B 3/6 em 4,166 µs, só avaliador sintético. Auditoria relida e Chromium 20 e regressão 19 passaram. Seguir para 21.
