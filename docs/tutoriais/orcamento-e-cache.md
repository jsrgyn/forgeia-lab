# Orçamento e cache

Você vai limitar as chamadas de um agente e ver a terceira ser recusada.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoas: Davi, de Operações, e Lia.

## Passos

1. Como Davi, abra **Inteligência artificial → Custos**.
2. Em **Limites → Definir limite**, escolha o alcance Agente, o nome `Recepção 01`, o período `total` e `2` chamadas.
3. Como Lia, abra **Acompanhar → Rastros de IA**. Em **Traces → Fazer pergunta de ensaio**, pergunte `Qual o prazo de troca?` e escreva `Recepção 01` em **Agente**.
4. Repita mais duas vezes.
5. Como Davi, volte a **Custos**. Em **Cache de respostas → Definir cache**, marque **Ligado** e use validade `60`. Deixe só a classe Pública e o uso `chat`.

## Resultado esperado

- As duas primeiras perguntas respondem.
- A terceira traz o código 402 e não consome nada.
- Em **Consumo do mês**, o cartão do cache mostra "Ligado".

## Como decidir a política de cache

| Situação | Recomendação |
|---|---|
| Resposta pública que se repete | Ligar, com prazo menor que o da fonte |
| Conteúdo interno | Ligar só com motivo |
| Dado pessoal ou de saúde | Não usar |
| Prompt em mudança | Desligar durante o teste |

O cache vale só para o mesmo acesso, prompt, modelo e revisão das fontes.

## Limites úteis

| Risco | Limite |
|---|---|
| Uma conversa que não para | Alcance Sessão, nome `*`, com teto de chamadas |
| Uma tarefa cara | Alcance Tarefa, nome `*`, com teto de tokens ou valor |
| Conta do mês | Alcance Organização, período `mês`, com teto em valor |
| Fornecedor em teste | Alcance Fornecedor, com teto baixo |

O nome `*` aplica o limite a cada um, separadamente. Teto em valor depende de tarifa cadastrada. A fatura final é a do fornecedor.

## Limpeza

1. Clique em **Encerrar limite**.
2. Em **Definir cache**, desmarque **Ligado**.
3. Use **Expurgar cache**.

A tela completa está em [Custos](../manuais/inteligencia/custos.md).
