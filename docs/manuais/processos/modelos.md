# Modelos de processo

Defina por quais etapas um trabalho passa e quem libera cada uma. Depois inicie trabalhos com esse modelo.

Menu: **Processos e projetos → Modelos de processo**. Situação: as abas Fluxos e Processos são reais. Na simulação, a parte dos agentes sai com o selo **Simulado**. Na aba Fábrica de software, o processo criado é uma simulação.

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

## Aba Fluxos

Um fluxo é um caminho com ordem certa. Ele junta agentes, equipes, ferramentas, contas, decisões e aprovações, e guarda o porquê de cada passo.

### Escolher entre equipe, fluxo e conversa

1. Abra **Equipe, fluxo ou conversa?** e escolha **Me ajude a escolher**.
2. Responda **Sim** ou **Não**, uma pergunta por vez.

| Situação | Use |
|---|---|
| Quer experimentar rápido | Equipe |
| Precisa de ordem certa, aprovação e registro | Fluxo com equipe |
| Quer ouvir opiniões e chegar a uma conclusão | Conversa |

### Criar um fluxo

Abra **Novo fluxo** e escolha um começo.

| Começo | O que faz |
|---|---|
| **Usar o exemplo pronto** | Um pedido com valor, uma decisão e uma aprovação |
| **Criar em branco** | Início, uma aprovação e fim |
| **Levar uma equipe para um fluxo** | A equipe entra pronta, como uma etapa, e uma pessoa confere no fim |
| **Abrir um processo de aprovações como fluxo** | Cada etapa do processo vira uma aprovação, com as mesmas pessoas e prazos |
| **Trazer de um arquivo** | Cole o arquivo YAML e veja o que falta antes de gravar |

O resultado é sempre um rascunho.

### Desenhar

1. No cartão do fluxo, escolha **Abrir o desenho**.
2. Use **Desenho** ou **Lista**. Os dois fazem o mesmo. A lista é melhor no celular e no teclado.
3. Em **Dados**, diga o que o fluxo recebe e o que ele produz.
4. Escolha uma etapa para mudar. Para uma nova, escolha o tipo e **Incluir etapa**.
5. Em **Casos**, guarde ao menos um caso de teste.
6. Escolha **Conferir** e acerte o que a tela apontar.
7. Escolha **Gravar como rascunho**.

| Tipo de etapa | Para que serve |
|---|---|
| Tarefa de agente, Equipe | Fazem o trabalho e escrevem dados do fluxo. Na tarefa de agente, a persona e as habilidades valem só naquela etapa |
| Ferramenta | Usa uma ferramenta liberada para o agente |
| Regra de cálculo | Faz contas com os dados, sem modelo |
| Decisão | Segue por sim ou não, por uma condição |
| Roteador | Escolhe entre vários caminhos, por condição ou por um agente. Sempre tem **nenhuma das opções** |
| Divisão, Junção | Abrem caminhos ao mesmo tempo e esperam todos ou qualquer um |
| Espera | Aguarda um tempo ou um evento de outro sistema |
| Aprovação humana | Uma pessoa vê os dados escolhidos e decide |
| Subfluxo | Chama outro fluxo |
| Compensação | Desfaz uma etapa quando o fluxo para |

Condições usam os nomes dos dados. Exemplo: `total > 500 e area = "compras"`.

### Publicar e começar

1. Escolha **Publicar**. Os casos guardados rodam na hora. Se um falhar, nada muda.
2. Abra **Começar**, preencha os dados e confirme.
3. Acompanhe em **Corridas**. Cada corrida tem um código como FL-12.

Publicar outra versão não muda as corridas que já começaram. **Testar** corre a versão mais nova sem enviar nada para fora.

Um fluxo também pode começar por demanda, horário marcado, evento ou API. Marque isso na etapa Início.

### Decidir uma aprovação

A decisão aparece em [Minhas atividades](../trabalho/atividades.md), com os dados que você precisa ver.

- Quem começou o fluxo não aprova, salvo se o desenho permitir.
- A aprovação vale só para o conteúdo que você viu. Se ele mudar, a decisão é pedida de novo.
- Antes de uma etapa que muda algo fora do fluxo, a aprovação precisa mostrar todos os dados que vão sair. Sem isso, o fluxo não é publicado.
- Prazo vencido nunca vira aprovação. O substituto é chamado e, depois, a função de escalada.

### Repetir e ler a história

- **Repetir a partir de uma etapa** aproveita o que veio antes. O que já foi feito fora da plataforma, com os mesmos dados, não se repete. O que foi desfeito é feito de novo. Quem aprovou uma etapa anterior não repete a corrida, porque passaria a aprovar o próprio pedido.
- **Abrir cópia de teste** faz o mesmo sem enviar nada.
- **Ver a história** mostra o que entrou, o que decidiu o caminho, quem aprovou, as versões e o custo.
- **Baixar a história** gera um arquivo de texto.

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
| Falta acertar, na aba Fluxos | há etapa solta, volta sem limite, dado sem origem, etapa de risco sem aprovação ou permissão que falta | escolha a etapa indicada e corrija |
| Não começou sozinho | um evento ou horário chamou o fluxo e faltou algo | leia o motivo no cartão do fluxo e corrija |
| Pode ter acontecido e ninguém conferiu | a chamada caiu no meio e o fluxo parou | confira no outro sistema |
| Só você pode decidir | a aprovação é sua e foi você quem começou | peça a outra pessoa para começar ou ponha um substituto |
| A chamada começou antes de uma queda e pode já ter acontecido | a plataforma parou no meio de uma ferramenta | confira no sistema de destino e responda |
| Falta porta obrigatória | o processo usa só parte das oito portas | inclua as que faltam |
| Etapa inalcançável | nenhuma etapa leva até ela | corrija de onde ela começa |
| Ciclo ou dependência ausente | uma etapa depende de si mesma ou de uma que não existe | refaça a ordem |
| Só um rascunho pode ser editado. Crie uma nova versão | o processo já foi publicado | crie outra versão |
| Há trabalho aberto neste processo. Conclua ou cancele antes de arquivar | existem trabalhos em andamento | encerre os trabalhos |
| Prazo expirado | a etapa passou do prazo | escalone ou peça ao substituto |
| Entrega obsoleta | a entrega mudou depois que você abriu | atualize e leia de novo |

## Limites

- Um fluxo tem até 60 etapas, 30 casos e 20 repetições por volta.
- Um processo aberto como fluxo é uma cópia. O processo e os trabalhos já abertos nele continuam como estavam.
- Um horário marcado perdido por parada ainda começa até três horas depois.
- Quem tem perfil limitado a um escritório ou setor vê nesta tela só o que a própria pessoa gravou.
- O processo registra decisões. Ele não implanta software e não move uma demanda.
- A lista de demandas da aba Fábrica de software mostra só os códigos D01 a D04. Para ver todas, use [Demandas](../trabalho/demandas.md).

## Veja também

- [Primeiro projeto](../../tutoriais/primeiro-projeto.md)
- [Minhas atividades](../trabalho/atividades.md)
- [Referência de operações](../referencia-operacoes.md)
