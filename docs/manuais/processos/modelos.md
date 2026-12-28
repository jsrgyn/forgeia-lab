# Modelos de processo

Defina por quais etapas um trabalho passa e quem libera cada uma. Depois inicie trabalhos com esse modelo.

Menu: **Processos e projetos → Modelos de processo**. Situação: a aba Processos é real. Na aba Fábrica de software, o processo criado é uma simulação.

## Quem pode

| Perfil | Ver | Iniciar trabalho e decidir | Montar, publicar e ativar |
|---|---|---|---|
| Administrador | sim | sim | sim |
| Operador, Responsável por escritório, Responsável por setor | sim | sim | não |
| Suporte, Curador de conhecimento, monitores, Auditor | sim | não | não |

Para decidir uma etapa, a pessoa também precisa ser a indicada em **Quem decide**, o substituto, ou ter a função exigida.

## Antes de começar

- Cadastre as pessoas e dê uma função a cada uma. Veja [Usuários](../cadastros/usuarios.md).
- Tenha ao menos um agente ativo. Veja [Agentes](../cadastros/agentes.md).

## Aba Processos

### Criar e ativar

1. Abra **Processos e projetos → Modelos de processo → Processos** e escolha **Novo processo**.
2. Dê um nome e inclua as etapas, até 32.
3. Em cada etapa, preencha o nome, o tipo, quem decide e depois de qual ela começa.
4. Escolha **Salvar rascunho**.
5. Escolha **Conferir** e corrija o que a tela apontar.
6. Escolha **Publicar** e depois **Ativar**.

Para partir de um exemplo, use **Modelos prontos**, que leva ao [Roteiro de implantação](../inicio/roteiro.md).

| Campo | Regra |
|---|---|
| Quem decide | a função precisa combinar com o tipo. Especificação pede Produto. Plano e revisão técnica pedem Engenharia. QA pede QA. Implantação pede Operações |
| **Pessoas que precisam aprovar** | uma ou duas |
| **Prazo em horas** | 1 a 720, padrão 24 |
| **Quem libera** | uma pessoa. Líder ou orquestrador só em triagem e distribuição de baixo risco |
| **Devoluções permitidas** | 0 a 3 |

As oito portas de desenvolvimento andam juntas: Especificação, Viabilidade, Plano, Código, Revisão técnica, QA, Documentação e Implantação. Se o processo usa uma, precisa usar todas, nessa ordem.

### Iniciar e decidir um trabalho

1. No processo ativo, escolha **Iniciar trabalho**.
2. Escreva **O que será entregue**.
3. Quem decide abre o trabalho e vê a etapa atual.
4. A pessoa escreve o motivo e aprova, devolve, rejeita ou escalona.
5. O trabalho segue até a situação **Concluída**.

Quem abriu o trabalho não decide as etapas que exigem função. Essa pessoa pode mudar a entrega ou cancelar o trabalho.

### Mudar um processo em uso

1. Crie outra versão do processo.
2. Edite o rascunho, confira, publique e ative.
3. Para parar de usar um processo, conclua ou cancele os trabalhos abertos e depois arquive.

## Aba Fábrica de software

Mostra o caminho completo de um software, da análise ao suporte.

1. Abra **Processos e projetos → Modelos de processo → Fábrica de software**.
2. Leia as etapas e quem responde por elas.
3. Para ter um desenho inicial, escolha **Criar simulação no Designer**. Exige perfil Administrador e uma pessoa em cada função.

O processo aparece na aba Processos com a situação **Simulado**.

## Resultado

O processo aparece como **Ativo** e aceita trabalhos. Cada decisão fica no histórico, com pessoa, hora e motivo.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Falta porta obrigatória | o processo usa só parte das oito portas | inclua as que faltam |
| Etapa inalcançável | nenhuma etapa leva até ela | corrija de onde ela começa |
| Ciclo ou dependência ausente | uma etapa depende de si mesma ou de uma que não existe | refaça a ordem |
| Só um rascunho pode ser editado. Crie uma nova versão | o processo já foi publicado | crie outra versão |
| Há trabalho aberto neste processo. Conclua ou cancele antes de arquivar | existem trabalhos em andamento | encerre os trabalhos |
| Prazo expirado | a etapa passou do prazo | escalone ou peça ao substituto |
| Entrega obsoleta | a entrega mudou depois que você abriu | atualize e leia de novo |

## Limites

- Quem tem perfil limitado a um escritório ou setor vê nesta tela só o que a própria pessoa gravou.
- O processo registra decisões. Ele não implanta software e não move uma demanda.
- A lista de demandas da aba Fábrica de software mostra só os códigos D01 a D04. Para ver todas, use [Demandas](../trabalho/demandas.md).

## Veja também

- [Primeiro projeto](../../tutoriais/primeiro-projeto.md)
- [Minhas atividades](../trabalho/atividades.md)
- [Referência de operações](../referencia-operacoes.md)
