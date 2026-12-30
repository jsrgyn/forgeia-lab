# Equipes de IA

Uma equipe reúne agentes e tarefas para entregar um resultado. Se um agente dá conta sozinho, prefira um agente: custa menos.

Menu: **Cadastros da fábrica → Equipes de IA**. Situação: o cadastro, o arquivo e a diferença são reais. A tradução de um projeto CrewAI só lê os arquivos. O projeto nunca é executado. Na simulação, a entrega de cada tarefa sai com o selo **Simulado**.

## Quem pode

| Perfil ou permissão | O que faz |
|---|---|
| Quem lê Agentes | Vê as equipes e baixa o arquivo |
| Quem tem Gerenciar modelo em Agentes | Cria, edita, importa, testa, ativa e pausa a equipe, no seu alcance |
| Quem tem Executar | Começa uma equipe ativa e conduz as partidas que pediu |
| Pessoa responsável pela equipe | Conduz as partidas e recebe o aviso quando a equipe para |
| Função Operações e administração | Pausa, retoma e cancela qualquer partida |
| Quem tem Aprovar entrega, menos quem pediu | Aprova e corrige entregas |

O arquivo não dá nada que a pessoa não possa dar pela tela.

## Antes de começar

Cadastre os [agentes](agentes.md) e ponha cada um em uso. Uma equipe aponta para eles e não guarda cópia.

## Equipes

### Decidir se precisa de uma

1. Abra **Preciso de uma equipe?** e responda às quatro perguntas.
2. Escolha **Ver recomendação**.

Sem nenhum “sim”, a tela sugere um agente só e diz por quê.

### Montar rápido

É o caminho mais curto para quem está começando.

1. Abra **Montagem rápida**.
2. Escolha **Usar modelo pronto** ou **Descrever o trabalho**.
3. No cartão da equipe, escolha **Preparar agentes**, se o botão aparecer.
4. Siga para [Testar e ativar](#testar-e-ativar).

| Modelo pronto | O que entrega |
|---|---|
| Levantar e conferir um pedido | Regras, riscos e casos de teste em um documento |
| Escrever e revisar um documento | Texto revisado, com aprovação de uma pessoa |
| Responder com números | Resposta com a conta, refeita por outro agente |
| Preparar resposta a um chamado | Sintoma, causa provável e resposta para corrigir |

O resultado é sempre um rascunho. Agente novo entra sem ferramenta e sem base. Na simulação, a descrição leva ao modelo pronto mais parecido. Em homologação e produção, um modelo liberado escreve a sugestão, com o custo à mostra.

### Criar pela tela

1. Abra **Montar uma equipe**.
2. Preencha **Nome da equipe** e, se quiser, **Objetivo**.
3. Marque os **Agentes**.
4. Deixe **Gerente** vazio para as tarefas correrem em sequência. É o recomendado.
5. Escolha o **Setor** e a **Pessoa responsável**, se quiser.
6. Escolha **Criar equipe**.

A equipe nasce como Rascunho. Em **Ajustar equipe** você muda o nome, o que varia a cada caso, os tetos e o gerente.

Em **O que muda a cada caso**, escreva uma informação por linha: `publico, texto opcional, Quem vai ler`. A palavra `opcional` deixa a equipe começar sem ela. Um setor só entrega o texto do pedido: para trabalhar em um setor, a equipe pode exigir apenas uma informação de texto.

### Escrever uma tarefa

1. No cartão da equipe, abra **Nova tarefa**. Para alterar, abra **Mudar tarefa**.
2. Preencha **Nome da tarefa**, **O que fazer** e **Quem faz**.
3. Em **O que a entrega precisa ter**, escreva um item por linha.
4. Escolha o **Tipo da entrega**: Texto, Markdown, JSON com campos, Tabela ou Arquivo.
5. Grave. Os outros campos já têm um valor que serve.

Os itens são o critério de pronto. A entrega só é aceita quando cumpre todos.

| Como escrever o item | Quem confere |
|---|---|
| `contém: prazo` ou `não contém: talvez` | Regra |
| `mínimo de letras: 200`, `máximo de letras: 900` | Regra |
| `mínimo de itens: 3`, `cita a fonte`, `campo preenchido: nome` | Regra |
| `campos no formato` | Esquema dos campos |
| `explica quem é atendido` | Agente conferente |
| `iris confere: explica quem é atendido` | O agente da equipe com esse apelido |
| `pessoa: o valor bate com o contrato` | Uma pessoa |

Item vago, como “um bom relatório”, é recusado. Sem modelo para o agente conferente, o item espera uma pessoa.

### Ligar uma tarefa à outra

| Campo | O que faz |
|---|---|
| **Recebe a entrega de** | A tarefa lê essas entregas, e só elas. |
| **Só começa depois de** | Espera a outra terminar. Sem nada no campo de cima, também recebe a entrega dela. |
| **Pode correr junto com outras** | Não espera as que vêm antes na lista. |
| **Só estas ferramentas** | Reduz o que o agente já tem. Nunca aumenta. |
| **Correções antes de parar** | Quantas vezes a entrega pode voltar. O padrão é 3. |
| **Persona nesta tarefa** | O agente usa esta persona só aqui. Vazio: a do cadastro dele. |
| **Habilidades desta tarefa** | O agente recebe só estas habilidades enquanto faz a tarefa. Vazio: usa as do cadastro dele. |
| **Minutos de trabalho**, **Teto de gasto** | Limites desta tarefa. Vale o menor entre eles, os do agente e os da equipe. Tarefas que correm juntas dividem o que resta da equipe. |
| **Se a tarefa falhar** | Parar a equipe, esperar uma pessoa ou continuar sem ela, com aviso. |

### Pôr uma pessoa na tarefa

1. Em **Uma pessoa entra**, escolha antes, no meio ou depois.
2. Em **O que a pessoa faz**, escolha aprovar, corrigir, escolher ou responder.
3. Preencha **Prazo da pessoa, em horas** e **Se ninguém responder no prazo**.

O pedido chega em [Minhas atividades](../trabalho/atividades.md). O prazo vencido nunca aprova sozinho: a tarefa continua esperando. **Abre para quem substitui** deixa responder quem tem Aprovar entrega.

Escolher uma função reduz quem recebe o pedido. Para aprovar ou corrigir, a pessoa também precisa ter Aprovar entrega.

### Decidir o que acontece ao concluir

- **Avisar quem pediu ao concluir** manda um aviso.
- **Propor como memória ao concluir** cria uma proposta. Outra pessoa decide se ela entra.
- **Ferramenta ao concluir** entrega o texto a uma ferramenta que o agente já pode usar. As permissões são as mesmas de sempre.

### Testar e ativar

1. No cartão, abra **Testar**. Os campos vazios usam o exemplo de cada entrada.
2. Escolha **Ver custo e prazo** e depois **Começar o teste**.
3. Espere a partida ficar Concluída.
4. Escolha **Ativar**.

O teste tem teto baixo e não envia nada para fora. Só a versão testada até o fim entra em uso. Se um agente ou uma habilidade mudar depois do teste, faça outro. Mudar a equipe cria uma versão nova em rascunho, e a versão em uso continua valendo até você ativar a outra.

| Situação | O que significa |
|---|---|
| Rascunho | Ainda não foi testada |
| Em avaliação | O teste desta versão começou |
| Ativa | Pode receber casos |
| Pausada | Não começa caso novo. Os que estão em curso terminam |
| Encerrada | Saiu de uso de vez. O histórico fica |

### Começar um caso

1. No cartão de uma equipe ativa, abra **Começar** e preencha as entradas.
2. Escolha **Ver custo e prazo**. A tela mostra custo, limite, prazo e quem decide.
3. Escolha **Começar agora**. A execução aparece em **Partidas**, com um código como EQ-12.

| Campo | O que faz |
|---|---|
| **Precisa até** | Entre trabalhos de mesma prioridade, o prazo mais perto vai antes. |
| **Prioridade** | Muda a vez dentro da sua fábrica. Não passa na frente de outra fábrica. |
| **Pode demorar até um dia, para custar menos** | Usa o lote com desconto do provedor. Hoje vale para conexões Anthropic. Nas outras, corre normalmente. |

| Outro jeito | Como |
|---|---|
| De uma demanda | **Começar de uma demanda**, com o código. O pedido preenche as entradas. A mesma versão da demanda não começa duas vezes. |
| Vários casos | **Começar em lote**, uma linha por caso. Tudo é conferido antes. Repetir o mesmo texto não duplica. |
| Outro sistema | Pela [API](../integracoes/externo.md), com o escopo `teams-run`. O conteúdo recebido é tratado como externo. |

O jeito mais comum é o setor chamar a equipe dele. Escolha o setor da equipe e leve o pedido em [Trabalho dos setores](../trabalho/demandas.md#trabalho-dos-setores).

### Acompanhar e repetir

1. Veja a situação, os itens cumpridos e o custo de cada tarefa.
2. Use **Pausar**, **Retomar** ou **Cancelar** quando precisar. Pausar guarda o que já foi feito.
3. Abra **Ver entregas** ou **Ver histórico**.
4. Terminou e quer refazer um pedaço? Use **Repetir a partir de uma tarefa**. O que veio antes é aproveitado, sem gasto.

Equipe pausada ou encerrada não repete.

Se uma regra crítica da fábrica mudar no meio, a partida para e diz o motivo. Confira a regra e repita a partir da tarefa que parou.

O que foi combinado no começo não muda no meio, com uma exceção: ferramenta retirada do agente para de valer na hora. Alterar a equipe vale para a próxima partida.

### Escolher um jeito de trabalhar junto

Abra **Jeitos de trabalhar junto**. A tabela diz quando cada um serve e quando não serve. Escolha o **Padrão** e depois **Usar padrão**. A equipe entra como rascunho, com um exemplo preenchido.

| Padrão | Use quando | Não use quando |
|---|---|---|
| Linha de produção | A ordem é conhecida e cada passo usa o anterior | Um agente faz tudo de uma vez |
| Gerente e especialistas | A ordem muda a cada caso | A ordem é conhecida |
| Autor e revisor | Um erro custa caro e quem escreve não o vê | Uma regra já confere |
| Painel de especialistas | A decisão pede olhares diferentes | Todos diriam o mesmo |
| Debate que converge | Há poucas saídas, com bons argumentos | A resposta é um fato |
| Votação | A escolha é fechada | Os votos vêm do mesmo modelo com o mesmo papel |
| Dividir para juntar | O material é grande e as partes não dependem umas das outras | O sentido depende do texto inteiro |

### Fazer uma tarefa virar debate ou votação

1. Abra **Nova tarefa** ou **Mudar tarefa**.
2. Em **Quem debate ou vota**, marque dois agentes ou mais.
3. Em **Posições possíveis**, escreva uma por linha.
4. Preencha **Rodadas de debate**. Com 1, cada agente vota uma vez, sem ver os outros.
5. Em **O debate termina quando**, escolha maioria ou todos.

O debate para no limite de rodadas. Sem acordo, uma pessoa recebe a ata, com o acordo, a divergência e a evidência de cada lado, e decide.

### Dividir um material grande

Na tarefa, escolha **Dividir esta entrada em partes** e **Quantas partes**. A plataforma corta entre linhas, sem perder texto. As partes correm ao mesmo tempo.

### Deixar os agentes trocarem recados

Em **Ajustar equipe**, marque **Os agentes podem trocar recados**. Um recado diz quem mandou, para quem, por quê e sobre qual tarefa. Ele é só informação: não dá ordem, não aprova e não sai da partida.

### Ver o que cada agente acrescentou

No cartão da partida, escolha **Ver o que cada agente acrescentou**. A tela mostra as entregas, a parte do resultado e o custo de cada um. A conta compara palavras. Ela não mede qualidade.

Quando um agente não muda o resultado em três partidas seguidas, o cartão da equipe avisa. Teste uma versão sem ele.

### Trabalhar com gerente

O gerente é um agente da equipe que distribui as tarefas, pede correção e junta o resultado. **Custa mais e varia mais.** Use quando a ordem do trabalho não puder ser prevista.

1. Em **Ajustar equipe**, escolha o **Gerente** e o **Teto de gasto do gerente**.
2. Fora da simulação, escolha também um modelo no cadastro dele.
3. Em cada tarefa, deixe **O gerente escolhe** ou diga quem faz.

O gerente só usa agentes da equipe. Ele não cria agente, não muda permissão e não aprova no lugar de uma pessoa. Cada decisão fica no histórico. Três recusas seguidas param a equipe.

### Pedir a um colega

Um agente com **Pode delegar** pode passar parte do trabalho a um colega da mesma equipe, ou fazer uma pergunta. O pedido aparece no quadro com “↳”. Ninguém pede a quem já está na mesma corrente de pedidos, e a profundidade tem limite. O colega gasta do teto de quem pediu e só usa as ferramentas que a tarefa permite.

### Editar como arquivo

A tela e o arquivo mostram o mesmo registro. Mudar um muda o outro.

1. No cartão da equipe, abra **Editar como arquivo**.
2. Altere o texto.
3. Escolha **Ver o que muda** e leia a diferença.
4. Escolha **Gravar como rascunho**.

O arquivo sai sempre na mesma ordem. Comentários não são guardados, e a tela avisa quando houver algum.

### Trazer de um arquivo

1. Abra **Trazer de um arquivo** e cole o texto ou escolha o arquivo.
2. Decida se quer **Usar o agente que já existe com o mesmo nome**. Desmarcado, todos entram como agentes novos.
3. Escolha **Ver o que muda** e depois **Gravar como rascunho**.

Agentes novos entram como rascunho e pedem o [exercício](agentes.md#cadastrar) antes de trabalhar.

### Trazer de um projeto CrewAI

1. Abra **Trazer de um projeto CrewAI**.
2. Cole `agents.yaml` e `tasks.yaml`.
3. Escolha **Traduzir** e leia a lista do que não tem equivalente.
4. Ajuste o arquivo e escolha **Ver o que muda**.

### Comparar versões de uma equipe

Use **Comparar versões** no cartão. O resultado mostra o que mudou entre as duas.

## O arquivo

```yaml
versao: 1
nome: cadastro-clientes
titulo: Cadastro de clientes
objetivo: Descrever e propor o cadastro
agentes:
  - apelido: iris
    nome: Íris
    profissao: Analista de requisitos
    papel: Analista de cadastro
    objetivo: Entender o pedido
    temperatura: 0.3
tarefas:
  - apelido: levantar
    nome: Levantar as regras
    descricao: Levante as regras do cadastro
    saida:
      tipo: markdown
      itens:
        - texto: "mínimo de itens: 3"
          confere: regra
          regra: minimo_itens
          valor: 3
        - texto: explica quem é atendido
    agente: iris
```

Conexões, modelos, ferramentas e bases entram pelo nome. Senha, chave e token são recusados.

## Resultado

A equipe aparece com a versão, quem a mudou, os agentes e a situação de cada um. Cada entrega guarda versão, impressão do conteúdo, itens conferidos, fontes, agente, modelo e custo.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Linha 3: …” | Campo desconhecido, valor fora do limite ou nome que não existe aqui. | Corrija a linha indicada. |
| “este item não dá para conferir” | O critério é vago. | Diga o que precisa aparecer na entrega. |
| “Parou depois de 3 correção(ões)” | A entrega não cumpriu os itens listados. | Ajuste a descrição ou o item e comece de novo. |
| “A base obrigatória do agente não tem nada sobre esta tarefa” | O agente só trabalha com fonte, e nenhuma serviu. | Use os termos da base na descrição ou deixe a base como opcional. |
| “ninguém pode aprovar além de quem pede” | Falta uma segunda pessoa com Aprovar entrega. | Dê a permissão a outra pessoa. |
| “Teste e ative a equipe antes de começar” | A equipe ainda não tem versão em uso. | Faça o teste e escolha **Ativar**. |
| “O gerente insistiu 3 vezes no que não pode fazer” | O gerente escolheu um agente de fora ou uma tarefa que não estava pronta. | Leia o histórico, ajuste as tarefas ou use a equipe em sequência. |
| “âncora” ou “etiqueta” na mensagem | O arquivo usa um recurso do YAML que não é aceito. | Escreva o valor por extenso. |

## Limites

- O arquivo aceita até 60 mil letras.
- Uma tarefa recomeça no máximo 12 vezes.
- Uma partida para no limite da equipe: 120 minutos de trabalho, gasto 5 na moeda da conexão ou 500 mil tokens, se o arquivo não disser outro.
- Esperar uma pessoa não gasta minutos.
- O teste para em gasto 1 ou 30 minutos, se a equipe não tiver limite menor.
- Uma tarefa faz até 6 pedidos a colegas.
- Um lote tem até 50 casos.
- Cada tarefa manda até 8 recados.
- Cancelar uma partida não cancela o pedido que já está no lote do provedor.
- Só os campos conhecidos são lidos. Variável de ambiente e código não funcionam.

## Veja também

- [Agentes](agentes.md)
- [Minhas atividades](../trabalho/atividades.md)
- [Personas e especialidades](personas.md)
- [Avaliação de IA](../qualidade/avaliacao-ia.md)
