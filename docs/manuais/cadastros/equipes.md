# Equipes de IA

Uma equipe reúne agentes e tarefas para entregar um resultado. Se um agente dá conta sozinho, prefira um agente: custa menos.

Menu: **Cadastros da fábrica → Equipes de IA**. Situação: o cadastro, o arquivo e a diferença são reais. A tradução de um projeto CrewAI só lê os arquivos. O projeto nunca é executado. Na simulação, a entrega de cada tarefa sai com o selo **Simulado**.

## Quem pode

| Perfil ou permissão | O que faz |
|---|---|
| Quem lê Agentes | Vê as equipes e baixa o arquivo |
| Quem tem Gerenciar modelo em Agentes | Cria, edita e importa, no seu alcance |
| Quem tem Executar | Começa uma equipe e conduz as partidas que pediu |
| Função Operações e administração | Pausa, retoma e cancela qualquer partida |
| Quem tem Aprovar entrega, menos quem pediu | Aprova e corrige entregas |

O arquivo não dá nada que a pessoa não possa dar pela tela.

## Antes de começar

Cadastre os [agentes](agentes.md) e ponha cada um em uso. Uma equipe aponta para eles e não guarda cópia.

## Equipes

### Criar pela tela

1. Abra **Montar uma equipe**.
2. Preencha **Nome da equipe** e, se quiser, **Objetivo**.
3. Marque os **Agentes**.
4. Deixe **Gerente** vazio para as tarefas correrem em sequência. É o recomendado.
5. Escolha **Criar equipe**.

A equipe nasce como Rascunho.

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
| **Minutos de trabalho**, **Teto de gasto** | Limites desta tarefa. Vale o menor entre eles, os do agente e os da equipe. |
| **Se a tarefa falhar** | Parar a equipe, esperar uma pessoa ou continuar sem ela, com aviso. |

### Pôr uma pessoa na tarefa

1. Em **Uma pessoa entra**, escolha antes, no meio ou depois.
2. Em **O que a pessoa faz**, escolha aprovar, corrigir, escolher ou responder.
3. Preencha **Prazo da pessoa, em horas** e **Se ninguém responder no prazo**.

O pedido chega em [Minhas atividades](../trabalho/atividades.md). O prazo vencido nunca aprova sozinho: a tarefa continua esperando. **Abre para quem substitui** deixa responder quem tem Aprovar entrega.

### Decidir o que acontece ao concluir

- **Avisar quem pediu ao concluir** manda um aviso.
- **Propor como memória ao concluir** cria uma proposta. Outra pessoa decide se ela entra.
- **Ferramenta ao concluir** entrega o texto a uma ferramenta que o agente já pode usar. As permissões são as mesmas de sempre.

### Começar e acompanhar

1. No cartão da equipe, abra **Começar** e preencha as entradas pedidas.
2. Confirme. A execução aparece em **Partidas**, com um código como EQ-12.
3. Acompanhe a situação, os itens cumpridos e o custo de cada tarefa.
4. Use **Pausar**, **Retomar** ou **Cancelar** quando precisar. Pausar guarda o que já foi feito.
5. Abra **Ver entregas** ou **Ver histórico**.

O que foi combinado no começo não muda no meio. Alterar a equipe vale para a próxima partida.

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
| “âncora” ou “etiqueta” na mensagem | O arquivo usa um recurso do YAML que não é aceito. | Escreva o valor por extenso. |

## Limites

- O arquivo aceita até 60 mil letras.
- Uma tarefa recomeça no máximo 12 vezes.
- Uma partida para no limite da equipe: 120 minutos de trabalho, gasto 5 na moeda da conexão ou 500 mil tokens, se o arquivo não disser outro.
- Esperar uma pessoa não gasta minutos.
- Só os campos conhecidos são lidos. Variável de ambiente e código não funcionam.

## Veja também

- [Agentes](agentes.md)
- [Minhas atividades](../trabalho/atividades.md)
- [Personas e especialidades](personas.md)
- [Avaliação de IA](../qualidade/avaliacao-ia.md)
