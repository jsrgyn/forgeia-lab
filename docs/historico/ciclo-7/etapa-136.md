# 136 · Habilidades de React e React Native

- Estado: validada localmente em 2026-12-27 (America/Sao_Paulo). Ficou bloqueada na autorização de pacotes até o usuário autorizar a lista, no mesmo dia.
- Base: commit da etapa 135, branch `forgeia/ciclo-7-119-142`.

## O que foi executado e o que não foi

| Situação | Itens |
|---|---|
| **Executado aqui, sem rede** | React: sintaxe, tipos, regras de código, testes de componente, pacote, acessibilidade e capturas. React Native: sintaxe, tipos, regras de código, testes de componente e pacote de JavaScript para Android e iOS |
| **Dependia de autorização** | Os [pacotes](pacotes-136.md) de tipos e de React Native. Autorizados e instalados só na imagem isolada |
| **Depende de SDK, aparelho ou conta** | Instalador Android, aplicativo iOS, notificação em aparelho e publicação em loja. A tela mostra "Compilação nativa pendente" |

## O que mudou

| Item | Onde |
|---|---|
| Verificação isolada, com etapas e evidência por revisão | [react136.mjs](../../../apps/api/react136.mjs), [movel136.cjs](../../../apps/api/movel136.cjs), [react136.py](../../../apps/api/react136.py), [tools67.py](../../../apps/api/tools67.py) |
| Dois modelos de projeto, com lista, detalhe, formulário, vazio, erro e testes | [modelos136/](../../../apps/api/modelos136) |
| 9 habilidades de React e 12 de React Native, com fontes oficiais, versão e data | modelos136/ |
| Quatro profissões e três personas com exercício; a `dev-react` foi reaproveitada | [profissoes.py](../../../apps/api/profissoes.py), [136.txt](../../../apps/api/personas/136.txt) |
| Projeto React e React Native reconhecidos sem confusão | [eng91.py](../../../apps/api/eng91.py) |
| Demanda vai só para agente com habilidade e ferramenta | [roster.py](../../../apps/api/roster.py), [jobs.py](../../../apps/api/jobs.py) |
| Envio, etapas e arquivos da atividade | [ci93.py](../../../apps/api/ci93.py) |
| Aprovação de QA exige a evidência da última revisão | [qual96.py](../../../apps/api/qual96.py) |
| Pacotes npm travados por SHA-512, abertos na imagem sem rede e sem script de instalação | [pacotes136.lock](../../../apps/api/pacotes136.lock), [pacotes136.py](../../../apps/api/pacotes136.py) |
| Manual | [react-e-react-native.md](../manuais-anteriores/react-e-react-native.md) |

## Decisões

- Entraram só os pacotes da lista autorizada: 5 de React e 503 de React Native. O conjunto foi resolvido de novo e comparado com a lista, sem diferença. Outros 8 acrescentados à imagem isolada (React, React DOM, esbuild, Lezer e dependências) já estavam travados no portal, com a mesma versão e o mesmo hash.
- O resultado de uma etapa que não rodou é "indisponível" ou "pendente", nunca "passou".
- Preparar cria rascunhos. Publicar, aprovar e ativar continua com pessoas.
- Código com senha ou chave é recusado antes de ser guardado.
- As opções de tipos, testes e montagem são as do executor. Afrouxar o `tsconfig` ou trocar a configuração do Jest ou do Babel no projeto não muda o resultado.
- O código do aplicativo roda no Node 22 já fixado no portal, com leitura e escrita só na pasta do pedido e sem abrir outros programas.
- O React Native já vem convertido na imagem, em um guardado só de leitura. A verificação caiu de 43 para 11 segundos.
- Não há prévia web do aplicativo: o modelo usa só componentes nativos.
- As 38 fontes oficiais foram abertas em 2026-12-27 e responderam.

## Defeitos achados e corrigidos

- Ativar um agente com base escolhida falhava com erro interno. Vinha da etapa 133.
- No cadastro do agente, opções com explicação ficavam umas sobre as outras e a caixa de marcar sumia. Vinha da etapa 133.

As duas correções entram no commit desta etapa.

Nesta segunda parte, dois defeitos meus foram corrigidos antes do commit: a resposta grande do executor chegava cortada, e o prazo de 8 segundos por teste reprovava código bom com a máquina ocupada.

## Como repetir

```sh
. ./engine.sh
sh prepare67 && sh lab32 build && sh lab32 up
sh instancia criar staging teste136 </dev/null
python3 -B tests/react136.py teste136
node tests/tela136.mjs teste136
sh tests/suite.sh eng91 ci93 qual96
```

## Resultado observado

| Critério | Resultado |
|---|---|
| Agentes React e React Native cadastrados, ativos só depois do exercício | Aprovado (`react136`) |
| Modelo React em tipos, análise, testes, compilação e capturas, sem rede | Aprovado |
| Teste quebrado e falha de acessibilidade plantados reprovam | Aprovado |
| Erro de tipo plantado reprova, mesmo com `tsconfig` frouxo no projeto | Aprovado nas duas tecnologias |
| Modelo React Native em tipos, análise, 5 testes e pacote das duas plataformas | Aprovado. Cerca de 810 KB de JavaScript para cada uma |
| Teste quebrado, arquivo inexistente, leitura fora da pasta e abertura de programa no aplicativo reprovam | Aprovado |
| Elemento da web e segredo no código do aplicativo reprovam | Aprovado |
| Demanda de cada tipo até a revisão humana | Aprovado, com todas as etapas executadas de verdade (`react136`) |
| Agente sem habilidade ou ferramenta não recebe, com motivo | Aprovado |
| Telas nas cinco larguras, com acessibilidade e downloads | Aprovado (`tela136`) |
| Regressão da fase | Aprovada, com os ajustes abaixo |

## Regressão da fase 4

Rodada com as etapas 132 a 136 juntas, antes da entrada dos pacotes. Depois dela foram repetidos `react136`, `tela136`, `tech67`, `eng91`, `ci93` e `qual96`. Tudo passou ao fim:

- **Serviços:** RLS, os módulos dos ciclos anteriores, kits por área, `runtimes53`, `client78` e os fluxos A e D do ciclo anterior.
- **Instância vazia:** estrutura132, saberes134, agentes133, dependencias130, matriz125, usuarios126, status127, listas128, menu127, essencial122, vazio121, zerar121, sessao124, convite123 e react136, com as telas 123 a 127, 130, 133 e 136.
- **Telas na simulação:** `tela34` até `tela134`, `telas-evo` (32 áreas), `tela131` (116 telas e abas) e os tutoriais 7 a 17.

| O que falhou primeiro | Causa | Acerto |
|---|---|---|
| sql85, tech67, api59, central60 | Um teste de catálogo deixou outro agente chamado João. Nomes podem se repetir, e o roteiro buscava só pelo nome | Roteiros, e também `runtimes53` |
| tela131 | A ajuda de Bases de conhecimento passava do tamanho | Texto encurtado |
| tela34 | A Biblioteca mudou de lugar na 134; a barra do editor rola no celular | Roteiro |
| telas-evo | Contava como campo sem nome a entrada de arquivo escondida do editor | Roteiro |
| obs103, tela64, tela125 | Falharam uma vez e passaram na repetição, sem mudança. Causa não confirmada | — |

A API da simulação parou uma vez por falta de memória, com dois testes pesados dentro dela ao mesmo tempo. Sozinhos, eles usaram até 431 de 768 MB. Depois das telas, ela ocupa cerca de 200 MB. Rode esses fluxos com `JOBS=1`.

Não rodados: `tela36`, `qa50` e `devkit68`, que já falhavam antes, `promotion37`, que usa a homologação, e roteiros dos primeiros ciclos (`tela14` a `tela32`, `portal`, `portal12`, `tela37`, `tela79`).

## Limites

- O resultado do pacote de JavaScript não prova que o aplicativo abre em um aparelho. Nenhum aparelho ou emulador foi usado.
- A imagem das ferramentas técnicas cresceu para cerca de 1 GB.
- A verificação ocupa o pedido até terminar. Com a máquina ocupada, chegou a 37 segundos.
- Os testes de componente rodam no mesmo processo que o código testado. Um código mal-intencionado poderia tentar enganar o próprio teste; a revisão humana continua necessária.
- Pela tela, cada envio muda um arquivo.
- O ambiente temporário e o editor de pipelines atendem só a projetos Python.
- As respostas do exercício vêm das regras locais, sem modelo de linguagem.

## Reversão

`git revert` do commit desta etapa e `sh prepare67` para refazer a imagem anterior. Não há mudança no banco. Projetos e execuções já criados continuam guardados, mas a versão anterior não sabe verificá-los.
