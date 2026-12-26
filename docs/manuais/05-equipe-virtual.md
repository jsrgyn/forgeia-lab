# 05 · Equipe virtual

Cadastro e operação dos agentes virtuais: Maria (analista), João (programador), um líder, um orquestrador e o responsável humano. Inclui hierarquia, escopo, turno, capacidade, ferramentas, identidade Git, distribuição, fila, pausa, transferência, inativação e retomada. Base conceitual: [MANUAL §4 Pessoas e agentes](../MANUAL.md#4-pessoas-e-agentes) e [MANUAL §11 Coordenação](../MANUAL.md#11-coordenação-de-líderes-e-especialistas).

Antes: [04 · Primeira administração](04-primeira-administracao.md). Depois: [06 · IA e conhecimento](06-ia-conhecimento.md) · [07 · Processos e aprovações](07-processos-aprovacoes.md).

> Regra de ouro: agente organiza e executa, **não aprova**. Aprovação é sempre de uma pessoa ([decisoes.md](../decisoes.md)).

## Situação

| Função pedida | Situação | Observação |
|---|---|---|
| Maria analista e João programador | **Real e testado** (já cadastrados) | Semeados em cada organização com Rosa e Caio (`apps/api/roster.py`). `tests/ciclo17.py`, `tests/tela17.mjs` |
| Líder e orquestrador virtuais | **Real e testado** | Campo **Nível** `Líder`/`Orquestrador` |
| Responsável humano | **Real** | Campo **Responsável humano** (pessoa da organização) |
| Hierarquia | **Real** | Campo **Superior**; o superior precisa ter nível acima (Executor < Líder < Orquestrador) |
| Escopo | **Real, automático** | Escopo = organização da sessão; área derivada da **Função** |
| Horários | **Simulado/descritivo** | Só o texto **Turno** (padrão `Integral`). O servidor não usa o turno para distribuir. Calendário de horários: **ausente** |
| Capacidades | **Real** | **Capacidade** (1–100) limita tarefas; **Habilidades** é texto descritivo |
| Ferramentas | **Real** | **Ferramenta** publicada na Biblioteca; autorização por agente em QA e evidências |
| Identidade Git | **Simulado** | Autor fictício `Nome <xxxxxxxx@example.invalid>`, leitura local de `fixtures/clientes`; "Autoria não autentica" |
| Distribuição e fila | **Real e testado** | Distribuição automática a executores; fila de Coordenação (`tests/ciclo26.py`, `tests/tela26.mjs`) |
| Pausa, transferência, inativação, retomada | **Real e testado** | `tests/ciclo17.py` |

Testes acima: pilha `ciclo` (porta 4175). O mesmo código roda em 4232; o [ensaio 54](../ciclo-3/etapa-54.md) não reexecutou estas telas.

## Permissões envolvidas

| Ação | Exige | Quem tem na semente |
|---|---|---|
| Ver cadastro de agentes | sessão na organização | todos |
| Cadastrar, revalidar, ativar, pausar, drenar, transferir, inativar | **Gerenciar modelo** em Agentes (Administrador e responsáveis) | Ana (Aurora), Bia (Boreal) |
| Enfileirar e operar tarefas na Coordenação | **Executar**; com IA, também **Usar conexão** | Operadores |
| Atribuir/delegar/transferir para um agente | ser o **Responsável humano** do agente ou Administrador | Ana/Bia, ou o humano indicado |
| Vaga de emergência | **Aprovar entrega** | Davi (Aurora), Teo (Boreal) |
| Autorizar ferramentas por agente | função Produto em QA e evidências | Ana, Bia |

---

## Função 1 · Conferir Maria e João

- **Pré-requisitos:** simulação em http://127.0.0.1:4232.
- **Caminho:** **Cadastros da fábrica → Agentes**.

1. Escolha **Ana** em **SIMULAÇÃO · PERFIL LOCAL**.
2. Abra `Maria · Analista · Ativo` e `João · Programador · Ativo`.
3. Em João, confira o bloco **Autoria não autentica. Perfil Git local simulado.** com `author`, `bot`, `repositories: ["fixtures/clientes"]`, `permission: "leitura local"`.
4. Veja **Superior** (`sem superior`), **Subordinados** e **Tarefas**.

Cadastrar outro agente com nome `Maria` ou `João` dá 409 (nome repetido, sem diferenciar maiúsculas). Use nomes distintos nos exemplos abaixo.

## Função 2 · Criar orquestrador, líder e executores

- **Pré-requisitos:** Função 1; pessoa responsável não bloqueada ([04](04-primeira-administracao.md)); para usar **Ferramenta**, item publicado na Biblioteca ([06](06-ia-conhecimento.md)).
- **Perfil e permissão:** **Gerenciar modelo** em Agentes: Ana ou Bia.
- **Caminho:** Cadastros da fábrica → Agentes → **Cadastrar agente**.

| Campo | Obrigatório | Significado |
|---|---|---|
| Nome | sim | 2–50 letras, números, espaço ou hífen; único na organização |
| Função | sim | Analista, Arquiteto, Líder técnico, Programador, QA, Documentador, Implantação, Suporte, Conhecimento, Designer, Pesquisa UX, UI, Acessibilidade, Analista de dados, Revisor de dados. Define a área (Produto, Engenharia, Qualidade, Operações, Suporte) |
| Nível | sim | `Executor`, `Líder`, `Orquestrador` |
| Responsável humano | sim | Pessoa que responde pelo agente e pode atribuir trabalho a ele |
| Superior | não | Agente de nível acima |
| Turno | sim | Texto descritivo (padrão `Integral`) |
| Capacidade | sim | 1–100 tarefas simultâneas (padrão 12) |
| Prioridade | sim | 0–10; maior recebe primeiro |
| Habilidades, Limites, Documentos | sim | Textos descritivos (ex.: `Sem implantação`, `DNA`) |
| Ferramenta | não | Ferramenta publicada na Biblioteca |
| Repositório local | não | `fixtures/clientes` gera identidade Git simulada |

**Exemplo fictício (Aurora), na ordem:**

| Nome | Função | Nível | Responsável humano | Superior | Capacidade | Prioridade | Repositório |
|---|---|---|---|---|---|---|---|
| Nexo Orquestra | Programador | Orquestrador | Ana | — | 4 | 5 | — |
| Atlas Lider | Programador | Líder | Rui | Nexo Orquestra | 6 | 5 | — |
| Maria Clara | Analista | Executor | Ana | — | 3 | 8 | — |
| Joao Pedro | Programador | Executor | Rui | Atlas Lider | 3 | 8 | fixtures/clientes |

1. Como Ana, abra **Cadastrar agente** e preencha a primeira linha.
2. Clique **Cadastrar**. O agente nasce `Inativo`.
3. Abra o agente e clique **Revalidar permissões** (confirmação).
4. Clique **Ativar**. O status vira `Ativo` e, com repositório, a identidade Git recebe referência.
5. Repita para as linhas seguintes (o superior precisa existir antes).

- **Verificar:** no orquestrador, **Subordinados** lista `Atlas Lider`; em Atlas, **Superior** `Nexo Orquestra`.
- **Logs/auditoria:** **Auditoria** do módulo (`create`, `validate`, `activate`).
- **Desfazer:** **Inativar** (Função 5). Não há exclusão nem edição de cadastro: para mudar campos, cadastre outro agente e inative o anterior.

## Função 3 · Ferramentas por agente

- **Pré-requisitos:** agente `Ativo`; ferramenta publicada.
- **Perfil:** Ana (Produto).
- **Caminho:** **Qualidade → Qualidade e evidências → aba Casos e provas** → **Ferramentas por agente**.

1. Em **Agente**, escolha o agente.
2. Marque as ferramentas e clique **Autorizar ferramentas**.
3. Confira a linha `Nome · ferramentas` abaixo do formulário.

Detalhes: [etapa 50](../ciclo-3/etapa-50.md). Para revogar, autorize de novo sem as ferramentas desejadas (não confirmado em teste dedicado).

## Função 4 · Distribuição automática e fila

**Distribuição automática (worker).** Quando alguém clica **Solicitar · Analista** (ou outra especialidade) dentro de uma demanda, o servidor escolhe um agente `Executor` da mesma função, `Ativo` e validado, abaixo da capacidade: maior **Prioridade** primeiro, depois quem tem menos tarefas. Sem candidato: 409 `Sem executor disponível`.

1. Como **Lia**, abra **Demandas** → uma demanda → bloco **Agentes simulados** (**Agentes**, fora da simulação) → **Solicitar · Analista**.
2. Acompanhe em **Agentes** (menu principal): `D01 v1 · Analista #id`, estado, tentativas, tempo medido.

3. Quando concluir, abra **Fontes usadas** no resultado. Cada fonte traz versão e trecho.
4. Fora da simulação, o bloco diz quem responde em cada especialidade. Sem provedor apto, o trabalho fica em **aguardando** com o motivo. Depois de conectar um provedor, use **retomar** ([quem responde](02-homologacao.md#quem-responde-como-agente)).

**Fila de coordenação (líder/orquestrador).**

- **Pré-requisitos:** líder ou orquestrador `Ativo` com a mesma função da tarefa; política de seleção com candidato elegível ([06](06-ia-conhecimento.md#função-4--políticas-de-seleção-sessão-e-agente)).
- **Caminho:** **Cadastros da fábrica → Orquestradores → aba Delegações**.
- **Campos de Enfileirar:** **Demanda**; **Competência** (`Analista` ou `Programador`); **Prioridade** (1–5); **Prazo em minutos** (1–1440); **Política**; **Dependência** (opcional); **Vaga** (`Comum` ou `Emergência`).
- **Exemplo:** Demanda `D01`, Competência `Programador`, Prioridade `3`, Prazo `60`, Política `Rota Aurora`, Vaga `Comum`.

1. Como Ana, preencha e clique **Enfileirar**.
2. Abra a tarefa (`D01 · Programador · Fila`) e, em **Destinatário**, escolha `Atlas Lider`; clique **Atribuir**. Só a tarefa mais prioritária pode ser atribuída.
3. Para repassar: **Delegar** a outro agente da mesma função. Cadeia acima de 3 ou circular vira `Ciclo interrompido`.
4. Para concluir: **Entregar** com **Evidência**. A entrega não é aprovação.

- **Limites:** 8 passos, 6 créditos, 512 bytes de resumo e o prazo; ao estourar, a tarefa vai para `Limite atingido`.
- **Logs/auditoria:** **Caixa de mensagens** (resumo, destinatário, contexto) e Auditoria do módulo.

## Função 5 · Pausa, transferência, inativação e retomada

- **Perfil:** Administrador (Ana/Bia).
- **Caminho:** Cadastros da fábrica → Agentes → (agente).
- **Campo:** **Substituto** (agente `Ativo`, mesma função e nível). É exigido sempre que o agente tem tarefas abertas e em **Transferir**.
- **Exemplo:** pausar `Maria Clara` com Substituto `Caio`.

| Botão | Efeito | Status final |
|---|---|---|
| **Pausar** | Para de receber; tarefas abertas vão para o substituto | Pausado |
| **Drenar** | Termina o que está executando; o resto vai ao substituto | Drenando |
| **Transferir** | Move todas as tarefas abertas ao substituto | inalterado |
| **Inativar** | Move tarefas, revoga serviço e referência Git, exige nova validação | Inativo |
| **Ativar** | Volta a receber trabalho (após pausa/drenagem) | Ativo |
| **Revalidar permissões** | Necessário antes de **Ativar** um agente `Inativo` | — |

1. Abra o agente, escolha **Substituto** quando pedido e clique o botão (confirmação).
2. Para retomar: **Ativar** (se Pausado/Drenando) ou **Revalidar permissões** + **Ativar** (se Inativo).
3. Na Coordenação, tarefa `Pausada` ou em `Intervenção humana` volta com **Retomar** (exige contexto idêntico).

- **Verificar:** **Tarefas** do substituto passa a listar os códigos transferidos; Caixa de mensagens registra `Responsabilidade transferida`.
- **Logs/auditoria:** Auditoria de Pessoas e agentes (`pause`, `drain`, `transfer`, `disable`, com `target`) e de Coordenação.

## Onde acompanhar

- **Agentes** (menu principal): execuções, tentativas, falhas, bytes de saída. "Consumo · indisponível (tokens reais)".
- **Acompanhar → Fábrica ao vivo → aba Escritório**: mesas por agente; só aparece digitando quando há execução real ([MANUAL §14](../MANUAL.md#14-operação-e-fábrica-ao-vivo)).
- **Demandas → (demanda) → Contexto, evidências e tentativas**: histórico do job, com o agente designado.

## Erros comuns

| Mensagem | Causa | Correção |
|---|---|---|
| `Acesso negado` | Sem Gerenciar modelo, ou não é o responsável humano do agente | Use Ana/Bia ou o humano indicado |
| 409 ao cadastrar | Nome já existe | Escolha outro nome fictício |
| 422 ao cadastrar | Superior com nível igual/abaixo, função inválida, nome fora do padrão | Crie o superior de nível acima primeiro |
| `Revalide as permissões` | Ativar sem validação | **Revalidar permissões** e depois **Ativar** |
| `Último responsável. Cadastre substituto.` | Não há outro agente ativo de mesma função e nível | Cadastre e ative um substituto |
| `Selecione substituto habilitado` | Substituto vazio ou incompatível | Escolha agente Ativo de mesma função e nível |
| `Sem executor disponível` | Todos pausados, inativos ou na capacidade | Ative um executor ou aumente a capacidade em novo cadastro |
| `Há outra tarefa prioritária` | Atribuir fora da ordem | Atribua primeiro a tarefa do topo |
| `Aguardar configuração permitida` | Política sem candidato elegível | Ajuste política e perfil em [06](06-ia-conhecimento.md) |
| `Outro responsável alterou a fila` (409) | Concorrência | **Atualizar módulo** |

## Como desativar ou desfazer

- Agente: **Inativar** com substituto; o histórico permanece no diário. Para voltar, **Revalidar permissões** e **Ativar**.
- Tarefa de coordenação: **Pausar**, **Informar falha** ou **Escalar** (encaminha ao humano). Não há exclusão.

Referências: [etapa 17](../refatoracao/etapa-17.md) · [etapa 26](../refatoracao/etapa-26.md) · [etapa 35](../ciclo-3/etapa-35.md) · [etapa 50](../ciclo-3/etapa-50.md).
