# 17 · Escolher onde hospedar

Você vai comparar Docker, Kubernetes, Vercel e Cloudflare para cada parte do sistema.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfil Rui. Nada é contratado nem criado.

## Passos

1. Abra **Infraestrutura → Escolha de hospedagem**.
2. Em **Recomendar**, informe `20` pessoas simultâneas, marque **Há filas ou tarefas longas** e classe Interna.
3. Leia a tabela por componente e os cartões de limites.

## Prova

A recomendação é Docker Compose, com a justificativa e a alternativa. O custo aparece como "desconhecido" quando não há preço conferido.

## Como decidir

| Critério | Docker Compose | Kubernetes | Vercel | Cloudflare |
|---|---|---|---|---|
| Portal web | bom | bom | bom | bom |
| API com sessão e tempo real | bom | bom | conferir limites | conferir limites |
| Worker e fila sem prazo | bom | bom | não indicado | não indicado em Workers |
| PostgreSQL | no servidor ou gerenciado | gerenciado de preferência | externo | externo |
| Alta disponibilidade | um servidor só | sim, com equipe | do fornecedor | do fornecedor |
| Equipe necessária | pequena | dedicada a cluster | pequena | pequena |
| Dados internos ou pessoais | no seu ambiente | no seu ambiente | exige revisão | exige revisão |
| Testado neste projeto | sim | só análise de arquivo | não | não |
| Voltar versão | digest anterior | revisão anterior | [implantação anterior](https://vercel.com/docs/deployments) | [versão anterior](https://developers.cloudflare.com/workers/platform/limits/) |

Limites do Cloudflare Workers consultados em 25/12/2026: 128 MB de memória e, por pedido, 10 ms de CPU no plano gratuito e até 5 minutos no pago, com padrão de 30 segundos. Na Vercel, promover uma prévia gera uma nova compilação; por isso, o pacote testado e o publicado não são o mesmo arquivo.

Para começar pequeno, use Compose em um servidor próprio. Considere Kubernetes quando precisar de mais de um servidor e houver quem o opere.

## Limpeza

Nada a desfazer. Era só uma consulta.
