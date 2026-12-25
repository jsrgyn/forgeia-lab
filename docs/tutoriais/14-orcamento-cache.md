# 14 · Orçamento e cache

Você vai limitar as chamadas de um agente e ver a terceira ser recusada.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfis Davi (Operações) e Lia.

## Passos

1. Como Davi, abra **Custos e orçamento → Limites → Definir limite**. Alcance Agente, nome `Recepção 01`, período `total` e chamadas `2`.
2. Como Lia, abra **Observabilidade de IA → Traces → Fazer pergunta de ensaio**. Pergunte `Qual o prazo de troca?` e, em Agente, escreva `Recepção 01`.
3. Repita mais duas vezes.
4. Como Davi, em **Cache de respostas → Definir cache**, marque Ligado e validade `60`. Deixe só a classe Pública e o uso `chat`.

## Prova

As duas primeiras respondem. A terceira traz 402 e nenhum consumo. Em **Consumo do mês**, o cartão do cache mostra "Ligado".

## Como decidir a política de cache

| Situação | Recomendação |
|---|---|
| Resposta pública que se repete | Ligar, com prazo menor que o da fonte |
| Conteúdo interno | Ligar só com motivo; o acesso é conferido |
| Dado pessoal ou de saúde | Não usar. O sistema não oferece essa classe |
| Prompt em mudança | Desligar durante o teste |

## Limites úteis

| Risco | Limite |
|---|---|
| Uma conversa que não para | Alcance Sessão, nome `*`, com teto de chamadas |
| Uma tarefa cara | Alcance Tarefa, nome `*`, com teto de tokens ou valor |
| Conta do mês | Alcance Organização, período `mês`, em BRL |
| Fornecedor novo | Alcance Fornecedor, com teto baixo |

Teto em valor exige tarifa cadastrada. O teto evita novas chamadas, mas a fatura final é a do fornecedor.

## Limpeza

Clique em **Encerrar limite**. Em **Definir cache**, desmarque Ligado. Use **Expurgar cache**.
