# Painel

Mostra os números das demandas da fábrica em um só lugar. Serve para ver o que anda, o que está bloqueado e quanto demora.

Menu: **Início → Painel**. Situação: real. Os números saem das demandas gravadas.

## Quem pode

| Perfil | Ver |
|---|---|
| Quem lê Demandas e execuções | Sim, dentro do seu alcance |
| Usuário, Responsável por agentes | Não |

O painel é só leitura. Quem cuida de alguns escritórios ou setores vê apenas as demandas deles. Veja [Perfis e permissões](../cadastros/perfis.md).

## Antes de começar

O painel fica sem números até existir a primeira [demanda](../trabalho/demandas.md).

## Passos

### Ver um período

1. Preencha **De** e **Até**.
2. Se quiser, escolha **Prioridade** ou **Responsável**.
3. Use **Buscar** para procurar por texto.
4. Volte ao total com **Limpar filtros**.

A tela se atualiza a cada 30 segundos. Para não esperar, use **Atualizar**.

### Sair do número para as demandas

1. Clique em um cartão, como **Bloqueadas**.
2. A tela [Demandas](../trabalho/demandas.md) abre com o filtro já aplicado.

## O que cada número diz

| Cartão | Significado |
|---|---|
| **Com atividade** | Demandas com algum fato no período. |
| **Na minha fila** | Demandas que esperam uma ação sua. |
| **Bloqueadas** | Falta uma regra, uma resposta ou uma dependência. |
| **Com alertas** | Demandas paradas, sem regra, com dependência não publicada, com falha ou com defeito. |
| **Criação até publicação** | Tempo médio entre criar e publicar. |
| **Espera por aprovação** | Tempo parado à espera de decisão. |
| **Retrabalho de QA** | Devoluções feitas por QA. |
| **Defeitos pós-versão** | Defeitos registrados depois da publicação. |

A tela mostra também as demandas concluídas por semana, até 26 semanas, e a tabela **Demandas por setor**.

## Resultado

Um cartão com “Sem dados” indica que nenhum fato do período permite o cálculo. Não quer dizer zero.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| “A data inicial deve vir antes da final” | Datas trocadas. | Corrija o período. |
| Todos os cartões vazios | Filtro estreito ou fábrica sem demandas. | Limpe os filtros. |
| Total menor que o esperado | Seu alcance é limitado. | Confira seu acesso com um administrador. |

## Limites

- Publicação é um registro da plataforma. Ela não prova instalação em um sistema de fora.
- O trabalho dos agentes não aparece aqui. Use o [Monitor de agentes](../acompanhar/agentes.md).
- Tempo de ciclo, vazão e simulações ficam em [Métricas](../acompanhar/metricas.md).

## Veja também

- [Minhas atividades](../trabalho/atividades.md)
- [Relatórios](../acompanhar/relatorios.md)
