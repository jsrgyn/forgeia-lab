# 05 · Equipe virtual

Cada agente é cadastrado como um profissional: tem nome, profissão, setor, chefia, responsável humano, conhecimento e ferramentas próprias. Este guia vai do primeiro cadastro à inativação. Base conceitual: [MANUAL §4 Pessoas e agentes](../MANUAL.md#4-pessoas-e-agentes) e [MANUAL §11 Coordenação](../MANUAL.md#11-coordenação-de-líderes-e-especialistas).

Antes: [04 · Primeira administração](04-primeira-administracao.md). Depois: [06 · IA e conhecimento](06-ia-conhecimento.md) · [07 · Processos e aprovações](07-processos-aprovacoes.md).

> Regra de ouro: agente organiza e executa, **não aprova**. Aprovação é sempre de uma pessoa ([decisoes.md](../decisoes.md)).

## Situação

| Recurso | Situação | Observação |
|---|---|---|
| Identidade única | **Real** | O código `AG-XXXXXX` identifica o agente em listas, filas, conversas e custos. O nome pode se repetir |
| Profissão | **Real** | Diz o que ele faz e que trabalho a fila entrega. A plataforma traz 17; a fábrica cria outras |
| Hierarquia e organograma | **Real** | Executor responde a líder ou orquestrador; líder responde a orquestrador |
| Persona, habilidades e documentos | **Real** | Orientam o trabalho. Não dão acesso a nada |
| Ferramentas | **Real** | Ele só usa as marcadas no cadastro dele. Qualquer outra é recusada |
| Bases de conhecimento | **Real** | A ligação pedida no cadastro só vale depois que outra pessoa aprova |
| Exercício antes de ativar | **Real** | Prova com as mesmas regras do trabalho de verdade, sem gravar demanda |
| Versões | **Real** | Mudança em quem trabalha espera a próxima versão. Trabalho começado termina com a versão em que começou |
| Autonomia e aprovações | **Real** | Só restringem o que a política da fábrica permite |
| Motor de IA preferido | **Preferência** | Vale quando o motor escolhido estiver ligado aos trabalhos. Hoje os trabalhos usam o motor local por regras |
| Instruções livres | **Só registro** | Ficam na versão usada em cada trabalho. Os motores de hoje seguem as regras aprovadas da fábrica e ainda não leem este texto |
| Turno | **Só descrição** | O servidor não usa o turno para distribuir |
| Identidade Git | **Simulado** | Autor de exemplo, sem acesso a repositório |

## Permissões envolvidas

| Ação | Exige | Quem tem na semente |
|---|---|---|
| Ver agentes, organograma e profissões | **Ler** em Agentes | quem tem perfil para isso |
| Cadastrar, exercitar, ativar, pausar, encerrar, passar trabalhos, inativar | **Gerenciar modelo** em Agentes (Administrador e responsáveis) | Ana (Aurora), Bia (Boreal) |
| Criar profissão ou tirar de uso | ser administrador | Ana, Bia |
| Enfileirar e operar tarefas na Coordenação | **Executar**; com IA, também **Usar conexão** | Operadores |
| Atribuir/delegar/transferir para um agente | ser o **Responsável humano** do agente ou Administrador | Ana/Bia, ou o humano indicado |
| Vaga de emergência | **Aprovar entrega** | Davi (Aurora), Teo (Boreal) |
| Autorizar ferramentas por agente | função Produto em QA e evidências | Ana, Bia |

---

## Função 1 · Conferir Maria e João

- **Pré-requisitos:** simulação em http://127.0.0.1:4232.
- **Caminho:** **Cadastros da fábrica → Agentes**.

1. Escolha **Ana** em **SIMULAÇÃO · PERFIL LOCAL**.
2. Procure e abra `Maria` e `João`.
3. Em João, abra **Detalhes técnicos**: ali ficam o identificador e a autoria. A autoria é só um nome de exemplo e o repositório é `fixtures/clientes`, somente leitura. Ela não dá acesso a nada.
4. Na aba **Equipe e trabalhos**, veja quem responde a ele e o que está em andamento.

Outro agente pode se chamar `Maria`. As listas mostram o código abaixo do nome, e a busca aceita o código. Onde só cabe uma linha, o nome repetido aparece com profissão, setor e código.

## Função 2 · Criar orquestrador, líder e executores

- **Pré-requisitos:** nenhum. Se faltar setor, orquestrador ou responsável, a tela diz o quê e leva você a criar sem perder o que escreveu ([Roteiro](roteiro-implantacao.md#criar-e-voltar)).
- **Perfil e permissão:** **Gerenciar modelo** em Agentes: Ana ou Bia.
- **Caminho:** Cadastros da fábrica → Agentes → **Novo agente**.

O cadastro tem sete passos. Cada **Salvar e continuar** guarda o rascunho, e você pode parar e voltar depois.

| Passo | O que preencher | Obrigatório |
|---|---|---|
| Quem é | Nome, profissão, nível, cor do avatar e apresentação | nome, profissão, nível e cor |
| Onde trabalha | Setor, turno, capacidade (1 a 100 trabalhos) e prioridade (0 a 10, o maior recebe primeiro) | todos já vêm preenchidos, menos o setor |
| A quem responde | Orquestrador ou líder ativo, e a pessoa responsável | os dois. O primeiro orquestrador do setor não precisa de chefia |
| O que sabe | Persona, especialidades, habilidades, bases e documentos | não |
| O que usa | Ferramentas publicadas e motor de IA | não |
| Como age | O que ele faz, instruções, o que não pode fazer, autonomia e o que sempre exige aprovação | o que não pode fazer e autonomia |
| Conferência | Resumo, o que falta, acesso efetivo e exercício | — |

A profissão sugere persona, habilidades e ferramentas. Nada é marcado sem você usar **Marcar as sugestões**.

**Exemplo fictício (Aurora), na ordem:**

| Nome | Profissão | Nível | Responsável | Orquestrador ou líder | Capacidade | Prioridade |
|---|---|---|---|---|---|---|
| Nexo Orquestra | Orquestrador de equipe | Orquestrador | Ana | — | 4 | 5 |
| Atlas Lider | Programador | Líder | Rui | Nexo Orquestra | 6 | 5 |
| Maria | Analista de requisitos | Executor | Ana | Nexo Orquestra | 3 | 8 |
| João | Programador | Executor | Rui | Atlas Lider | 3 | 8 |

1. Como Ana, clique em **Novo agente** e siga os passos da primeira linha.
2. Em **Conferência**, resolva o que aparecer em **O que falta**. O botão **Resolver** abre o passo certo.
3. Leia **Acesso efetivo**: é o que ele vai alcançar.
4. Clique em **Fazer o exercício**. Se algo não passar, a linha diz o que corrigir.
5. Clique em **Ativar**. Ele começa a receber trabalho.
6. Repita para as outras linhas.

- **Verificar:** a aba **Organograma** mostra `Atlas Lider` abaixo de `Nexo Orquestra`, e `João` abaixo de `Atlas Lider`.
- **Histórico:** a aba **Histórico** do agente mostra quem fez o quê.
- **Mudar dados:** nome, cor, apresentação, setor, chefia, responsável, turno, capacidade e prioridade valem na hora. O que muda o trabalho (profissão, nível, conhecimento, ferramentas, instruções, limites, autonomia) fica guardado como próxima versão. Ela só vale depois de **Conferir mudança**, exercício e **Pôr a versão em uso**. **Descartar mudança** desfaz.
- **Duplicar:** cria um rascunho com os mesmos dados e outro código. Credencial, histórico, exercício e aprovações não vão junto.
- **Excluir:** não existe. **Inativar** tira do trabalho e mantém o histórico.

### Profissões

Em **Agentes → aba Profissões** estão as da plataforma, que não mudam, e as da fábrica. Um administrador cria outra com **Nova profissão**: nome, tipo de execução (que trabalho a fila entrega), nível mais comum, o que faz e as sugestões. **Tirar de uso** some com ela dos cadastros novos; quem já a tem continua.

## Função 3 · Ferramentas por agente

- **Pré-requisitos:** ferramenta publicada para o tipo de execução do agente.
- **Caminho:** Cadastros da fábrica → Agentes → (agente) → **Mudar dados** → passo **O que usa**.

1. Marque as ferramentas e clique em **Salvar e continuar** até a **Conferência**.
2. Faça o exercício. Ele prova que as marcadas são aceitas e que uma não marcada é recusada.
3. Clique em **Pôr a versão em uso**.
4. Confira na aba **Acesso** do agente.

A persona e a profissão nunca concedem ferramenta. O que elas sugerem e você não marcou aparece na aba **Acesso** como não concedido.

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
- **Campo:** **Quem assume os trabalhos** (agente ativo, mesma função e nível). É exigido quando o agente tem trabalho em andamento e em **Passar trabalhos**. Sem outro agente igual ativo, cadastre um substituto antes.
- **Exemplo:** pausar `Maria Clara` e passar os trabalhos a `Caio`.

| Botão | Efeito | Situação final |
|---|---|---|
| **Pausar** | Para de receber; o que está aberto vai para o substituto | Pausado |
| **Encerrar** | Termina o que está fazendo e não recebe trabalho novo; o resto vai ao substituto | Encerrando |
| **Passar trabalhos** | Move tudo o que está aberto ao substituto | não muda |
| **Inativar** | Move os trabalhos e revoga a credencial de serviço | Inativo |
| **Voltar ao trabalho** | Confere de novo o cadastro e o responsável | Ativo |

1. Abra o agente e clique no botão. A janela mostra o que depende dele e os passos do roteiro que voltam a pendente.
2. Escolha quem assume, se for pedido, e confirme.
3. Para retomar quem está pausado ou encerrando, use **Voltar ao trabalho**. Quem foi inativado passa pelo exercício e por **Ativar**.
4. Em **Delegações**, tarefa `Pausada` ou em `Intervenção humana` volta com **Retomar** (exige contexto idêntico).

- **Verificar:** **Equipe e trabalhos** do substituto passa a listar os códigos transferidos; Caixa de mensagens registra `Responsabilidade transferida`.
- **Logs/auditoria:** aba **Histórico** do agente (`pause`, `drain`, `transfer`, `disable`, com `target`) e de Coordenação.

### Quando o responsável perde o acesso

O agente continua com o trabalho em andamento, mas não pode ser ativado de novo. **Roteiro de implantação → aba Prontidão** mostra **Agente sem responsável ativo**, e a ficha mostra **Precisa de correção**. Escolha outra pessoa no passo **A quem responde**.

## Onde acompanhar

- **Agentes** (menu principal): execuções, tentativas, falhas, bytes de saída. "Consumo · indisponível (tokens reais)".
- **Acompanhar → Fábrica ao vivo → aba Escritório**: mesas por agente; só aparece digitando quando há execução real ([MANUAL §14](../MANUAL.md#14-operação-e-fábrica-ao-vivo)).
- **Demandas → (demanda) → Contexto, evidências e tentativas**: histórico do job, com o agente designado.

## Erros comuns

| Mensagem | Causa | Correção |
|---|---|---|
| `Acesso negado` | Sem Gerenciar modelo, ou não é o responsável humano do agente | Use Ana/Bia ou o humano indicado |
| **Ativar** parado | Falta algo no cadastro ou no exercício | Veja **O que falta** e clique em **Resolver** |
| `… está sem acesso agora e não pode responder pelo agente` | O responsável foi suspenso ou inativado | Escolha outra pessoa em **A quem responde** |
| Nome serve a mais de um agente | Uma tela pediu o agente pelo nome, e há homônimos | Escreva o código `AG-…` |
| Outra pessoa mudou este registro | Duas pessoas editaram ao mesmo tempo | Compare e escolha reaplicar ou recarregar |
| `Último responsável. Cadastre substituto.` | Não há outro agente ativo de mesma função e nível | Cadastre e ative um substituto |
| `Selecione substituto habilitado` | Substituto vazio ou incompatível | Escolha agente Ativo de mesma função e nível |
| `Sem executor disponível` | Todos pausados, inativos ou na capacidade | Ative um executor ou aumente a capacidade no passo **Onde trabalha** |
| `Há outra tarefa prioritária` | Atribuir fora da ordem | Atribua primeiro a tarefa do topo |
| `Aguardar configuração permitida` | Política sem candidato elegível | Ajuste política e perfil em [06](06-ia-conhecimento.md) |
| `Outro responsável alterou a fila` (409) | Concorrência | **Atualizar módulo** |

## Como desativar ou desfazer

- Agente: **Inativar** com substituto; o histórico permanece no diário. Para voltar, faça o exercício e use **Ativar**.
- Tarefa de coordenação: **Pausar**, **Informar falha** ou **Escalar** (encaminha ao humano). Não há exclusão.

Referências: [etapa 17](../refatoracao/etapa-17.md) · [etapa 26](../refatoracao/etapa-26.md) · [etapa 35](../ciclo-3/etapa-35.md) · [etapa 50](../ciclo-3/etapa-50.md).
