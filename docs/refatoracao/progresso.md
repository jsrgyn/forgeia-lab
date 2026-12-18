# Refatoração · progresso local

## Etapa 11 · diagnóstico de 16/12/2026

Somente documentação. Criados [base.md](base.md) e este registro. Acrescentada uma entrada ao fim de [docs/progresso.md](../progresso.md) conforme AGENTS.md. Nenhuma alteração de código, dependência, configuração, Git, banco, fila, autorização ou perfil persistente. Não houve implantação ou retomada da etapa 10.

### Verificações executadas

1. Conferidos pwd -P, git rev-parse --show-toplevel, git status e instruções. Antes da etapa havia 93 arquivos não rastreados, zero indexados e nenhum HEAD na raiz.
2. ./lab doctor e ./lab status confirmaram motor local exclusivo, quatro serviços saudáveis, migração encerrada com sucesso e publicação do Compose somente em loopback. HTTP 200 nas duas interfaces. Ver [comandos de inspeção](base.md#reprodução-complementar-e-medições).
3. PostgreSQL consultado com BEGIN READ ONLY e ROLLBACK. Revisão 0006, oito tabelas com RLS forçada, papel app sem superusuário ou bypass, zero eventos visíveis sem escopo. A matriz carregada da imagem e docs/transicoes.md têm 87 entradas e diferença simétrica zero.
4. node tests/metrics.mjs passou. A [prova com Playwright](base.md#prova-reproduzível-de-consulta) passou em três execuções, de 676 a 1.138 ms. A última verificou novamente os nove prefixos transcritos. A sessão de Lia recebeu 403 para Boreal e 403 com CSRF inválido. As verificações de escrita e concorrência não foram repetidas.
5. Conferidos ZIPs, referências Git e bancos SQLite históricos. A igualdade entre backup e restaurado é evidência de um ensaio anterior. Não foi feita restauração nesta rodada. Os três blocos de comandos foram conferidos em zsh.

### Como conferir sem escrever

Em http://127.0.0.1:4173 selecione Lia em Aurora, abra Demandas e clique D02. Na linha do tempo confira Lia na criação, Ana em Produto, Rui no plano e na revisão, Lia na integração e Carla em QA. Em Evidências e decisões, v9 deve mostrar a devolução por C002 indevido e as invalidações. Não confirme ações nem use Busca do catálogo, que registra consultas. Em Agentes, D01 aparece concluída e D04 aguardando. Em http://127.0.0.1:4188 apenas consulte o estado. O teste automatizado abriu o detalhe de D02. A janela teve apenas o GET confirmado.

### Bloqueios por prioridade

| Prioridade | Situação | Próximo ponto seguro |
|---|---|---|
| P0 · preservação | Sem commit principal e sem prova de restauração PostgreSQL. Um reset ou migração pode perder trabalho. | Antes de qualquer mudança persistente, definir cópia autorizada e validar restauração em destino separado conforme a base. |
| P0 · isolamento | Papéis fictícios, proprietário do esquema e agendador técnico com visão ampla. | Não conectar organizações reais. Definir identidade, fronteira organizacional e papéis de banco antes de um piloto. |
| P1 · escopo | Roteiro 12–30 não localizado. A etapa 10 ficou parada na revisão humana dos rótulos da 09. | Obter o roteiro e a decisão humana. Não inferir autorização nem etapas pela numeração. |
| P1 · rastreabilidade | API, Git da fixture e serviço de versão mantêm históricos distintos. | Definir vínculo inequívoco de projeto, demanda, versão, SHA e digest antes de automatizar passagem entre fluxos. |
| P2 · repetibilidade | Ensaios dependem de IDs locais e de Chromium ignorado pelo Git. OLMo excede a VM atual. | Preservar as referências do ensaio e manter fake. Não baixar modelos. |

### Retorno e limite

Nenhuma reversão de serviço ou banco é necessária. Para desfazer apenas a documentação em uma revisão futura, preservar cópias, separar os dois documentos novos e reverter somente a entrada identificada como etapa 11 no histórico geral. Não usar reset ou limpeza da árvore. A linha de base é o ponto de parada. Nenhuma etapa seguinte iniciada.

## Etapa 12 · regressão e migração segura | 16/12/2026

### Escopo e comportamento

A raiz e a [linha de base](base.md) foram conferidas. O portal original permaneceu na porta 4173 com PostgreSQL 0006 confirmado por SELECT em transação somente leitura no fim da etapa. O ensaio usa 127.0.0.1:4174, cookie lab12, imagens locais distintas, projeto Compose aleatório e volumes próprios. Não houve alteração na autenticação normal da porta 4173, ativação de modelos ou instalação de dependências. Os arquivos locais não relacionados foram preservados.

A matriz de 87 transições já prevê cadastro, especificação, plano, revisão, devolução, retomada, QA, documentação e Congelar. Ela continua sendo a autoridade. A revisão Alembic 0007 só acrescenta lab_orgs (um UUID por projeto sintético), org_events (índice por organização dos hashes dos eventos), selection_flags (histórico de ativação) e um gatilho para projetar eventos novos na mesma transação. As três tabelas usam RLS forçada, escopo dos membros da fila e proteção contra alteração e exclusão. As chaves antigas e os eventos não foram reescritos. Não há downgrade destrutivo.

A consulta POST /api/backlog/{project} funciona em 0006 com selection nula e em 0007 sem configuração com enabled falso. Ativar seleção e Desativar seleção só admitem Operações no projeto da sessão. A decisão registra pessoa, organização, motivo, data, revisão esperada mais um e chave idempotente. A atualização usa a trava da fila. O preenchimento confirma lotes independentes e retoma apenas eventos ausentes. Ativação incompleta foi recusada. Com a chave ligada, a API exige projeção íntegra, estado Elegível, documentação, decisões vigentes de Produto, plano, revisão e QA, separação de autoria, revisão e QA e dependências publicadas. A lista e o comando Congelar usam o mesmo critério, sem publicação automática.

### Ensaio comprovado

Execução forgeia-t12-bf63e0269687. [Log do ensaio](../../.local/segundo12.log), [inventário inicial](../../.local/forgeia-t12-bf63e0269687/antes.txt), [primeira passagem](../../.local/forgeia-t12-bf63e0269687/depois1.txt), [segunda passagem](../../.local/forgeia-t12-bf63e0269687/depois2.txt), [antes da cópia](../../.local/forgeia-t12-bf63e0269687/final.txt) e [após restauração](../../.local/forgeia-t12-bf63e0269687/restaurado.txt). Arquivos locais ignorados pelo Git. O primeiro ensaio revelou HTTP 401 pela leitura do nome antigo do cookie. Corrigido no servidor e repetido em instância nova.

| Ponto | Eventos Aurora / Boreal | Índice Aurora / Boreal | Resultado |
|---|---|---|---|
| 0006 após cadastro Boreal e aprovação de especificação de D01 | 14 / 1 | inexistente | Leitura e escrita legadas funcionaram |
| 0007 após lote parcial encerrado | 14 / 1 | 2 / 0 | Ativação prematura recusada |
| Retomada | 14 / 1 | 14 / 1 | Inseridas 12 e 1 |
| Segunda passagem completa | 14 / 1 | 14 / 1 | Inseridas 0 e 0 |
| Após decisões simuladas | 30 / 1 | 30 / 1 | 1 trabalho aguardando, 1 ativação Aurora, 0 em Boreal |
| Novo volume restaurado antes de novos comandos | 30 / 1 | 30 / 1 | Mesmo conteúdo, UUIDs, auditoria e elegibilidade |

Os 12 registros do catálogo de cada projeto ficaram inalterados. A comparação original.txt × migrado.txt das quatro tabelas de negócio verificadas deu SHA-256 d1c8bf97f4eb776c93fa961950ea3f3f0f56693618da4fb706666453d239403d. Os inventários das duas passagens deram a9a2bd1807bda53273850794ddf6cf5ce55f9923fbdbd0dea50010142804d893. Os inventários final e restaurado deram 354ae77e9b9913a7c2aadd5b833c5fbaf88e9addf7ac7396da0928ee0ad8fef7. São hashes dos relatórios canônicos de contagens e linhas selecionadas, não de todo o cluster. Recalculadas também as cadeias de eventos. O heartbeat, volátil, não integra o relatório.

- Aurora c44853d5-9c0d-4beb-8818-015cc0a0ae3a. D01 v10 elegível. Ana aprovou especificação, Rui aprovou plano e revisão do trabalho de Lia, Carla aprovou QA, Lia documentou. D02 retomada após devolução em v9, nova especificação, plano, revisão e integração, devolvida novamente por Carla em v18 por C002. D03 v1 bloqueada por D02. D04 v1 sem regra, analista fake aguardando resposta.
- Boreal c4ee77ed-7200-4a58-8a14-8001c9243aa9. Eva criou D01 v1 com Sol Verde. Mesmo código sem mistura de dados. Chave desligada e nenhuma elegível.
- Todas as transições até a documentação e o reteste ocorreram com a função desligada. Depois, Playwright simulou Davi ativando apenas Aurora. Consulta e ações autorizadas retornaram somente D01. Na cópia restaurada Davi congelou D01 v11, desativou a função e Carla voltou a ter Validar pelo fluxo antigo. A fonte reaberta continuou em v10.
- Exercitados autoria indevida, chave repetida, versão obsoleta, dependência bloqueante, QA sem reintegração, projeto alheio, CSRF inválido, perfil sem autoridade, SHA divergente, QA ausente e escrita cruzada em RLS. Passaram tests/rls.py, backlog.py e jobs.py no banco restaurado e tests/metrics.mjs no host. O teste selection12.py foi executado separadamente na cópia antes do congelamento e na fonte, com rollback, e incluído no roteiro. A ativação pelo navegador passou na rodada completa. Depois do ajuste do contador da tela, o modo rever confirmou consulta, histórico, pergunta, vazio móvel e erro de CSRF. O roteiro consolidado não foi executado outra vez do zero após esses dois ajustes.

### Conferência e reprodução

Em [Versões no ensaio](http://127.0.0.1:4174/), escolha Davi em Aurora e clique Versões. Confira [a seleção](../../.local/forgeia-t12-bf63e0269687/revisao/versoes.png), UUID, revisão, motivo e D01 como única elegível. Clique D01 para ver Congelar sem confirmar. Em Demandas, confira D02 e D04. Troque para Teo em Boreal e confira a lista vazia. O perfil Lia não pode alterar a chave. Para rever sem alterar a seleção, execute na raiz

```zsh
(
  . ./env.sh
  python3 -IB tests/http12.py verify
  evidencia=$(mktemp -d "$PWD/.local/rever12.XXXXXXXX")
  node tests/portal12.mjs "$evidencia" rever
)
```

Para repetir do início, deixe a porta 4174 livre. A parada abaixo é apenas da fonte do ensaio identificado e mantém seus volumes. Cada nova execução escolhe outro ID. Não usar ./lab up para este ensaio, pois esse comando migraria a pilha original. O motor exclusivo, as camadas de build em cache, os recursos locais do Compose e o Chromium do laboratório são pré-requisitos.

```zsh
./lab doctor
(
  . ./engine.sh
  docker compose -p forgeia-t12-bf63e0269687-src --env-file /dev/null -f compose.yaml -f compose.12.yaml stop
)
sh lab12
```

### Recuperação, limites e próximo ponto seguro

A estratégia executada foi cópia física a frio de PostgreSQL 17.12 com a mesma imagem fixada, volumes novos e os serviços parados. Evita perder registros por filtros RLS de uma exportação lógica. O auxiliar usa o usuário postgres do sistema do contêiner, sem rede, capacidades adicionais ou montagem do host. A origem é montada somente para leitura. O script confere o proprietário Compose, destino vazio, ausência de servidor ativo e igualdade da árvore copiada. Os sufixos pre, bak e copy identificam a proteção anterior a 0007, o backup final e a restauração independente. Nenhuma remoção de volume. A restauração validada foi bak → copy. O volume pre foi comparado a frio e não inicializado. Cópias no mesmo motor não cobrem perda da VM. Não comprovados pg_dump, restauração entre versões maiores ou recuperação de um sistema empresarial.

Rollback funcional por Davi em Versões, informando motivo e confirmando Desativar seleção. Para rollback de esquema, preservar a fonte e validar outra cópia do volume pre em novo destino isolado antes de qualquer troca. Nunca sobrescrever o volume corrente. Nenhuma remoção de coluna prevista. O próximo ponto seguro é revisar evidências e a decisão sobre ativação. Esta versão só mapeia um projeto por organização fictícia. Autenticação real, integração com Git e a janela de 4188 permanecem fora do escopo. Não houve promoção da cópia, publicação ou avanço de etapa.

Arquivos novos: lab12, compose.12.yaml, apps/api/{selection.py,backfill.py,migrations/versions/selection.py}, tests/{http12.py,check12.py,selection12.py,portal12.mjs}. Alterados apps/api/{backlog.py,catalog.py}, apps/web/{server.js,Board.jsx,Queue.jsx}, docs/progresso.md e este registro.

## Matriz do ciclo 11–30

Registro inicial em 2026-12-16T23:35:54-03:00. Git principal sem HEAD e sem arquivos indexados. Arquivos locais preservados. Exceção de 11 e 12 autorizada pelo usuário. SHA-256 do mestre 33bdb55111225769dcc55afe9af51bd74548642740cae8444c6d0ef45ea19a8d. Datas da tabela indicam o último registro.

| Etapa | Título | Estado | Data e fuso | Evidência | Próxima ação |
|---|---|---|---|---|---|
| 11 | Diagnóstico e proteção do que já funciona | VALIDADA | 2026-12-16T23:35:54-03:00 | [Registro](etapa-11.md) | Preservar evidências |
| 12 | Testes de regressão e migração segura | VALIDADA | 2026-12-16T23:35:54-03:00 | [Registro](etapa-12.md) | Preservar evidências |
| 13 | Organizações, setores e equipes | VALIDADA | 2026-12-16T23:40:07-03:00 | [Registro](etapa-13.md) | Preservar evidências |
| 14 | Usuários, acesso e responsabilidade | VALIDADA | 2026-12-16T23:45:33-03:00 | [Registro](etapa-14.md) | Preservar evidências |
| 15 | Catálogo de ferramentas, regras e integrações | VALIDADA | 2026-12-16T23:48:49-03:00 | [Registro](etapa-15.md) | Preservar evidências |
| 16 | Editor e ciclo de vida de skills | VALIDADA | 2026-12-16T23:50:54-03:00 | [Registro](etapa-16.md) | Preservar evidências |
| 17 | Cadastro de agentes e identidade Git | VALIDADA | 2026-12-16T23:53:42-03:00 | [Registro](etapa-17.md) | Preservar evidências |
| 18 | Painel de conexões de IA e assinaturas | VALIDADA | 2026-12-16T23:56:16-03:00 | [Registro](etapa-18.md) | Preservar evidências |
| 19 | Painel de modelos locais | VALIDADA COM RESSALVA OPCIONAL | 2026-12-16T23:58:38-03:00 | [Registro](etapa-19.md) | Preservar evidências |
| 20 | Perfis de modelos e especialização em código | VALIDADA | 2026-12-17T00:00:31-03:00 | [Registro](etapa-20.md) | Preservar evidências |
| 21 | Roteamento por evento, sessão e orçamento | VALIDADA | 2026-12-17T00:02:32-03:00 | [Registro](etapa-21.md) | Preservar evidências |
| 22 | Memória semântica, DNA e MySQL | VALIDADA COM RESSALVA OPCIONAL | 2026-12-17T00:08:10-03:00 | [Registro](etapa-22.md) | Preservar evidências |
| 23 | Editor de processos, eventos e aprovações | VALIDADA | 2026-12-17T21:10:28-03:00 | [Registro](etapa-23.md) | Preservar evidências |
| 24 | Observabilidade e eventos da operação | VALIDADA | 2026-12-17T21:12:55-03:00 | [Registro](etapa-24.md) | Preservar evidências |
| 25 | Execução durável e recuperação | VALIDADA | 2026-12-17T21:15:06-03:00 | [Registro](etapa-25.md) | Preservar evidências |
| 26 | Orquestração de líderes e especialistas | VALIDADA | 2026-12-17T21:16:46-03:00 | [Registro](etapa-26.md) | Preservar evidências |
| 27 | Programador autônomo em ambiente isolado | VALIDADA COM RESSALVA OPCIONAL | 2026-12-17T21:18:34-03:00 | [Registro](etapa-27.md) | Preservar evidências |
| 28 | QA, releases e suporte como módulos | VALIDADA | 2026-12-17T21:20:10-03:00 | [Registro](etapa-28.md) | Preservar evidências |
| 29 | Escritório virtual animado e interativo | VALIDADA | 2026-12-17T21:24:14-03:00 | [Registro](etapa-29.md) | Preservar evidências |
| 30 | Segunda empresa e ensaio de aceitação | EM EXECUÇÃO | 2026-12-17T21:27:24-03:00 | [Registro](etapa-30.md) | Repetições de selection12 e tela24 corrigidas e aprovadas. Duas unidades exercitadas  |
