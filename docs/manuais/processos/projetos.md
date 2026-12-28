# Projetos e planejamento

Planeje o trabalho em itens, quadro, sprints e cronograma. Desenhe também fluxogramas.

Menu: **Processos e projetos → Projetos e planejamento**. Situação: real nos três ambientes.

## Quem pode

| Perfil ou função | Ver | Criar e mover itens | Decidir |
|---|---|---|---|
| Administrador, Operador, responsáveis por escritório ou setor | sim | sim | não |
| Um desses perfis, com função Produto | sim | sim | sprint, linha de base e conclusão de requisito |
| Suporte, Curador de conhecimento, monitores, Auditor | sim | não | não |

## Passos

### Criar um plano

1. Abra **Processos e projetos → Projetos e planejamento**.
2. Na parte **Novo plano**, preencha o nome, o início, os dias úteis e os feriados.
3. Ajuste o **Limite em andamento** (padrão 3) e o **Limite em revisão** (padrão 2).
4. Escolha **Criar plano**.

### Incluir itens

1. Na parte **Backlog e roadmap**, preencha título, tipo e duração.
2. Informe os critérios de aceite. Um requisito sem critério não pode ser concluído.
3. Escolha **Salvar item**.

Os tipos são Épico, História, Requisito, Tarefa e Marco. Escreva a dependência com o número do item. Por exemplo, `3, 5+2` significa depois do item 3 e dois dias depois do item 5.

### Dividir um requisito

1. Use **Dividir requisito em tarefas**.
2. Escreva uma tarefa por linha, neste formato: `título | dias | responsável | linhas anteriores`.
3. Confira os itens criados.

### Trabalhar no quadro

Na parte **Quadro Kanban**, mova o cartão entre A fazer, Em andamento, Em revisão e Concluído. A tarefa precisa ser iniciada antes de ser concluída. História, requisito e épico só são concluídos por uma pessoa com função Produto.

### Fazer uma sprint

1. Uma pessoa com função Produto cria a sprint, com até 60 dias e uma capacidade em pontos.
2. Inclua os itens.
3. Inicie a sprint. Só uma fica ativa em cada plano.
4. Encerre. Os itens não concluídos voltam ao backlog.

### Comparar o plano com o combinado

1. Uma pessoa com função Produto escolhe **Gravar linha de base**.
2. Mais tarde, use **Comparar planejado e real**.

### Trocar com o Microsoft Project

1. Para enviar, use **Exportar plano** e escolha XML ou CSV.
2. Para receber, use a importação de XML, na parte Novo plano. Ela sempre cria outro plano.

O XML pode ter até 1 MB. Ele não leva critérios de aceite, pontos, raia, sprint, coluna nem tipo. Arquivo MPP não é lido.

### Desenhar um fluxograma

1. Na parte **Fluxogramas**, informe um identificador.
2. Inclua as etapas e as ligações.
3. Salve o rascunho e publique.

Para publicar, o desenho precisa ter início, fim e saídas em cada decisão.

## Resultado

O cronograma mostra as datas calculadas com os dias úteis e feriados do plano. O quadro mostra a coluna atual de cada item.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Limite atingido: conclua um cartão antes | a coluna está cheia | termine um cartão |
| Há tarefas abertas neste item | o requisito tem tarefas pendentes | conclua as tarefas |
| Sem critério de aceite não há como concluir | faltam critérios | edite o item |
| Inicie a tarefa antes de concluir | o cartão pulou uma coluna | mova para Em andamento |
| Cartão movido por outra pessoa. Atualize e repita. | duas pessoas mexeram juntas | atualize a tela |
| Ciclo de dependências entre os itens | um item depende dele mesmo por outro caminho | corrija a dependência |

## Limites

- Quem tem perfil limitado a um escritório ou setor vê nesta tela só o que a própria pessoa gravou.
- Cada plano aceita até 300 itens.
- A tela não tem campo para informar datas reais nem para arquivar um plano.
- Um item do plano não cria uma demanda. Para isso, use [Demandas](../trabalho/demandas.md).

## Veja também

- [Primeiro projeto](../../tutoriais/primeiro-projeto.md)
- [Modelos de processo](modelos.md)
- [Referência de operações](../referencia-operacoes.md)
