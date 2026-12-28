# Escolher onde hospedar

Você vai comparar Docker Compose, Kubernetes, Vercel e Cloudflare para cada parte do sistema.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoa: Rui, da Engenharia.
- É só uma consulta. Nada é contratado nem criado.

## Passos

1. Abra **Engenharia → Integração e entrega → Infraestrutura** e a seção **Escolha de hospedagem**.
2. Em **Recomendar**, informe `20` em **Pessoas simultâneas**.
3. Marque **Há filas ou tarefas longas** e escolha a classe Interna.
4. Envie e leia a recomendação.
5. Leia a tabela por componente e os cartões de limites.

## Resultado esperado

A recomendação é Docker Compose, com a justificativa.

## Como decidir

| Critério | Docker Compose | Kubernetes | Vercel | Cloudflare |
|---|---|---|---|---|
| Portal web | bom | bom | bom | bom |
| API com sessão e tempo real | bom | bom | conferir limites | conferir limites |
| Fila e tarefa longa | bom | bom | não indicado | não indicado em Workers |
| PostgreSQL | no servidor ou gerenciado | gerenciado de preferência | externo | externo |
| Alta disponibilidade | um servidor só | sim, com equipe | do fornecedor | do fornecedor |
| Equipe necessária | pequena | dedicada a cluster | pequena | pequena |
| Dados internos ou pessoais | no seu ambiente | no seu ambiente | exige revisão | exige revisão |
| Testado neste projeto | sim | só análise de arquivo | não | não |

Limites e preços dos fornecedores mudam. Os cartões da tela trazem os valores registrados na plataforma e as páginas de origem. Confira a página oficial antes de decidir:

- [limites das funções da Vercel](https://vercel.com/docs/functions/limitations);
- [limites do Cloudflare Workers](https://developers.cloudflare.com/workers/platform/limits/).

Para começar pequeno, use Compose em um servidor próprio. Considere Kubernetes quando precisar de mais de um servidor e houver quem o opere.

Este laboratório publica portas só na própria máquina. Hospedar fora dele depende de uma decisão humana. Veja [produção](../../SUBIR-PRODUCAO.md).

## Limpeza

Nada a desfazer.

A tela completa está em [Integração e entrega](../manuais/engenharia/entrega.md).
