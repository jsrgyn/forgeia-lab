# 40 · Métricas, relatórios e painéis

- **Para quem:** liderança, Produto e Operações.
- **Menus:** **Métricas e capacidade**, **Relatórios e painéis**.
- **Situação:** real, com dados fictícios. O envio fica no portal: nenhum e-mail sai.
- **Comece por:** [tutorial 16 · Primeiro relatório com painel](../tutoriais/16-primeiro-relatorio.md).

## Ler as métricas

A seção **Observado** traz 11 métricas: lead time, cycle time, throughput, WIP, atendimento, recuperação, frequência de implantação, falha de mudanças, defeitos, capacidade e gargalo. **Definições** mostra fórmula, unidade, fonte, responsável e amostra de cada uma.

"Sem dado" quer dizer que não houve amostra. Não é zero.

**Qualidade da IA** usa **Ver por outra visão** para agrupar por modelo, prompt, agente ou setor. Toda taxa traz a contagem.

## Simular a capacidade

1. Use **Comparar equipes** com demandas por dia, pessoas e horas em cada etapa.
2. Compare a fila, a espera e o gargalo.

O resultado é sempre marcado como "Simulado". Ele supõe chegada aleatória e atendimento por ordem.

## Montar um relatório

1. Em **Construtor**, informe o título e a fonte. Inclua grupos, medidas e filtros.
2. Clique em **Ver prévia** e depois em **Gravar relatório**.
3. No cartão, **Enviar para revisão**. Carla usa **Revisar**.
4. Ana clica em **Publicar**.
5. **Exportar** gera PDF, XLSX ou CSV com os mesmos totais da tela.

**Criar os três modelos** traz capacidade e filas, qualidade de código e releases, e incidentes com SLA. Não há SQL livre: a fórmula aceita só contas de uma lista.

## Montar um painel

1. Em **Novo painel**, dê um nome, marque os blocos e clique em **Criar painel**.
2. Mova com **Mover depois** e **Mover antes**, ou arraste.
3. Troque o **Período**. Clique em um valor da tabela para ver as linhas.
4. **Modo TV** abre em tela cheia. As pessoas aparecem mascaradas. Pressione Esc para sair.

As animações param se o sistema pedir menos movimento. O escritório animado tem [guia próprio](10-fabrica-animada.md).

## Distribuir

**Distribuir** agenda diário, semanal ou mensal. Alguém precisa clicar em **Entregar o que venceu**. O acesso de cada pessoa é conferido na entrega e de novo ao baixar.

## Quem vê o quê

Nomes de pessoas e títulos aparecem só para Produto e Operações. Os demais veem "restrito". Não coloque nome de cliente no título do painel: ele aparece na TV.

## Desativar

**Encerrar envio** interrompe a distribuição. **Voltar versão** recupera a versão anterior do relatório.
