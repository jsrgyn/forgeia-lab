# Roteiro de implantação

Mostra a ordem certa para montar a fábrica e o que ainda impede o trabalho. Serve para sair de uma instância vazia e chegar à primeira entrega aceita.

Menu: **Início → Roteiro de implantação**. Situação: real. Cada item é conferido nos cadastros gravados.

## Quem pode

| Perfil ou permissão | O que faz |
|---|---|
| Quem lê Estrutura | Vê o roteiro e a prontidão, dentro do seu alcance |
| Quem tem a permissão de cada cadastro | Abre a tela e resolve o item |
| Quem cuida da fábrica inteira, com as ações Estrutura e Gerenciar modelo | Aplica um modelo pronto |

## Roteiro

São 15 passos. Onze são obrigatórios e quatro são recomendados.

| Ordem | Passo | Onde se faz |
|---|---|---|
| 1 | Criar a fábrica | [Fábrica, escritórios e setores](../cadastros/estrutura.md) |
| 2 | Criar escritórios e setores | [Fábrica, escritórios e setores](../cadastros/estrutura.md) |
| 3 | Cadastrar usuários e responsáveis | [Usuários](../cadastros/usuarios.md) |
| 4 | Escrever as regras da fábrica | [Regras da fábrica](../conhecimento/regras.md) |
| 5 | Conectar ou escolher o motor de IA | [Conexões e modelos](../inteligencia/modelos.md) |
| 6 | Cadastrar documentos e bases (recomendado) | [Bases de conhecimento](../conhecimento/bases.md) |
| 7 | Cadastrar ferramentas e habilidades (recomendado) | [Ferramentas e habilidades](../cadastros/ferramentas.md) |
| 8 | Cadastrar o orquestrador do setor | [Agentes](../cadastros/agentes.md) |
| 9 | Cadastrar agentes | [Agentes](../cadastros/agentes.md) |
| 10 | Montar uma equipe ou instalar um kit | [Equipes de IA](../cadastros/equipes.md) ou [Kits de trabalho](../producao/kits.md) |
| 11 | Escrever o padrão do setor (recomendado) | [Trabalho dos setores](../trabalho/demandas.md#preparar-um-setor) |
| 12 | Desenhar um fluxo (recomendado) | Fluxos |
| 13 | Montar o processo | [Modelos de processo](../processos/modelos.md) |
| 14 | Abrir a primeira demanda | [Demandas](../trabalho/demandas.md) |
| 15 | Levar o primeiro trabalho a um setor | [Trabalho dos setores](../trabalho/demandas.md#levar-um-pedido-a-um-setor) |

### Seguir o roteiro

1. Abra a aba **Roteiro**.
2. Procure o primeiro passo em **Pendente**. Um passo em **Falta algo antes** depende de outro.
3. Escolha **Abrir a tela** e faça o cadastro.
4. Volte e use **Conferir de novo**.

O passo da equipe termina quando ela está em uso e tem um setor. O último passo termina com a primeira entrega aceita por uma pessoa.

Quando tudo que é obrigatório está feito, a tela diz “A fábrica está implantada.” Um passo feito volta a **Pendente** se o cadastro deixar de valer. Exemplo: o único agente foi inativado.

## Prontidão

A aba **Prontidão** lista o que impede o trabalho de andar agora. Exemplos:

- setor sem responsável ativo;
- agente sem chefia, sem responsável ou com cadastro incompleto;
- função do processo sem nenhuma pessoa;
- base sem documento publicado;
- motor de IA indisponível;
- afastamento que não pode passar os trabalhos.

### Resolver um impedimento

1. Leia a causa e a lista de nomes.
2. Escolha **Resolver**. A tela certa se abre.
3. Corrija e volte à aba.

A tela diz “Nada impede o trabalho de andar” quando a lista fica vazia.

## Modelos prontos

Um modelo cria um ponto de partida de uma vez.

| Modelo | Setores | Agentes |
|---|---|---|
| Fábrica de software | Requisitos, Técnico, QA, Implantação e Suporte | 5 |
| Agência de marketing | Atendimento, Criação e Revisão | 4 |

### Aplicar um modelo

1. Abra a aba **Modelos prontos**.
2. Escolha **Ver o que será criado**.
3. Confira o que já existe com o mesmo nome. Isso não muda.
4. Escolha **Criar rascunhos**.
5. Complete os rascunhos: responsável, conhecimento e ferramentas.
6. Faça o exercício e ative cada [agente](../cadastros/agentes.md).
7. Preencha as pessoas do processo e publique em [Modelos de processo](../processos/modelos.md).

O modelo não cria pessoas, não ativa agentes e não publica o processo. O que nasce fica em nome de quem aplicou.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Só quem cuida da fábrica inteira aplica um modelo” | Seu alcance é de alguns lugares. | Peça a quem tem alcance de fábrica. |
| “Para usar um modelo você precisa ter uma função no processo” | Seu usuário não tem função. | Peça a um administrador em [Usuários](../cadastros/usuarios.md). |
| “Quem cuida da fábrica inteira vê o que falta.” | Você só vê parte da fábrica. | Peça a essa pessoa para conferir. |

## Limites

- Cada impedimento mostra até 50 nomes.
- O roteiro confere cadastros. Ele não julga a qualidade das regras nem dos documentos.
- Reaplicar um modelo não duplica o que já existe, mas também não corrige o que mudou.

## Veja também

- [Do convite à primeira entrega](../../tutoriais/do-convite-a-primeira-entrega.md)
- [Guia do dono](../papeis/dono.md)
