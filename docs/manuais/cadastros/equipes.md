# Equipes de IA

Uma equipe reúne agentes para entregar um resultado. Se um agente dá conta sozinho, prefira um agente: custa menos.

Menu: **Cadastros da fábrica → Equipes de IA**. Situação: o cadastro, o arquivo e a diferença são reais. A tradução de um projeto CrewAI só lê os arquivos. O projeto nunca é executado.

## Quem pode

| Perfil ou permissão | O que faz |
|---|---|
| Quem lê Agentes | Vê as equipes e baixa o arquivo |
| Quem tem Gerenciar modelo em Agentes | Cria, edita e importa, no seu alcance |

O arquivo não dá nada que a pessoa não possa dar pela tela.

## Antes de começar

Cadastre os [agentes](agentes.md). Uma equipe aponta para eles e não guarda cópia.

## Equipes

### Criar pela tela

1. Abra **Montar uma equipe**.
2. Preencha **Nome da equipe** e, se quiser, **Objetivo**.
3. Marque os **Agentes**.
4. Deixe **Gerente** vazio para as tarefas correrem em sequência. É o recomendado.
5. Escolha **Criar equipe**.

A equipe nasce como Rascunho.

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
  - nome: levantar
    agente: iris
    descricao: Levante as regras do cadastro
    saida:
      descricao: Lista de regras numeradas
```

Conexões, modelos, ferramentas e bases entram pelo nome. Senha, chave e token são recusados.

## Resultado

A equipe aparece com a versão, quem a mudou, os agentes e a situação de cada um.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Linha 3: …” | Campo desconhecido, valor fora do limite ou nome que não existe aqui. | Corrija a linha indicada. |
| “âncora” ou “etiqueta” na mensagem | O arquivo usa um recurso do YAML que não é aceito. | Escreva o valor por extenso. |

## Limites

- O arquivo aceita até 60 mil letras.
- Só os campos conhecidos são lidos. Variável de ambiente e código não funcionam.

## Veja também

- [Agentes](agentes.md)
- [Personas e especialidades](personas.md)
- [Avaliação de IA](../qualidade/avaliacao-ia.md)
