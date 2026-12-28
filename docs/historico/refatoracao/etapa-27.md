# 27 · Programador autônomo em ambiente isolado

Prompt SHA-256 55f53e54e3ddd7d05b99e7f8ecec7829af40ce0f310ead282f486b135ef44fa6

## 2026-12-17T21:16:46-03:00 · EM EXECUÇÃO

Conferir contratos, permissões, interface e regressão na pilha isolada.

## 2026-12-17T21:18:12-03:00 · EM CORREÇÃO

Recusas de caminho, QA e timeout 124 passaram. Comparador criou chave help_config sem extensão e bloqueou árvore correta. Corrigir a chave, preservar execução anterior.

### Adaptador simulado e proposta

- fixtures/{lab27,code27.py}, apps/api/{admin,code_agent}.py, apps/web/{Admin,CodeAgent}.jsx e tests/tela27.mjs. Reuso de fluxo.py e isolado.py. [OpenHands SDK](https://docs.openhands.dev/sdk), [1.73.0](https://github.com/OpenHands/software-agent-sdk/releases/tag/v1.73.0), [MIT](https://github.com/OpenHands/software-agent-sdk), [Python 3.12+](https://pypi.org/project/openhands-sdk/). API de agentes e ferramentas compatível em linguagem, pacote ausente no runtime offline e sem modelo autorizado. Sem instalação, integração real não validada. Broker determinístico sem executor de comandos fornecidos pelo usuário ou modelo. O único alvo permitido é help_config.py.
- sh lab-ciclo build e sh fixtures/lab27 ensaio. Fixture independente de D01 com decisões fictícias. Repositório f9494c01f9, commit 346dff68d7338e8d74a2ad11a8f4361b40afef9c, Git local sem remoto. Ver fixtures/execucoes/f9494c01f9/D01-v1/{plano.md,PR.patch,preflight.txt}. A configuração acrescenta Ativo e Inativo ao Help que já verifica permissão, busca por nome e situação. Extensão repetiria filtro, implementação própria também repetiria autorização. Testes protegidos 8/8 incluindo nome combinado, vazio e acesso negado. Escopo e testes protegidos recusados, timeout 124 confirmado, plano ausente bloqueado. Execução em contêiner temporário sem rede, socket ou segredos, UID 10001, 0,5 CPU, 96 MiB, 24 processos, tmpfs 2 MiB e 10 segundos. Serviço local de proposta verifica árvore, autoria, SHA e ausência de merge. Nenhuma autorização do portal decorre do relatório.
- node tests/tela27.mjs conferiu diff e relatório via Ana → Administração → Programação em 127.0.0.1:4175. Captura .local/ciclo/tela-27.png. Regressão ciclo26 e roster17 passou. Reversão por não promover a branch. Preservar trabalhos anteriores.

## 2026-12-17T21:18:34-03:00 · VALIDADA COM RESSALVA OPCIONAL

D01 simulada passou. OpenHands e modelo real não verificados. Seguir para 28.
