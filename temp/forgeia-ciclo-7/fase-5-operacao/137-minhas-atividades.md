# 137 · Minhas atividades

Fase 5 · Depende de: 133 · Pedido 16

## Objetivo

A pessoa abre a plataforma e vê o que precisa decidir e como anda o trabalho dos setores e agentes sob sua responsabilidade.

## Ponto de partida

O trabalho está em fontes diferentes: demandas (`backlog.py`), execuções (`jobs.py`), planos de orquestrador (`orch58.py`), delegações (`delegation.py`) e revisões dentro de cada módulo. As ações do backlog dependem da função no processo. Pausar, retomar e cancelar existem para execuções. Não há uma visão conjunta.

## Construir

1. **Projeção única de atividade**, sem criar outro motor: código, título, tipo, setor, agente, solicitante, responsável, situação, prioridade, prazo, versão e link para a origem. A origem continua mandando.
2. **Situações comuns**, com tabela de equivalência documentada e testada:

   | Situação | Quando |
   |---|---|
   | Na fila | Pronta, aguardando agente |
   | Em andamento | Agente trabalhando |
   | Com dúvida | Agente fez uma pergunta |
   | Aguardando aprovação | Falta decisão humana |
   | Devolvida | Voltou para revisão |
   | Pausada | Parada por pessoa |
   | Bloqueada | Dependência ou erro |
   | Finalizada, Cancelada | Encerradas |

3. **Três visões:** **Para eu decidir**, **Meus setores e agentes** e **Tudo**, conforme o alcance. Em lista paginada ou quadro, com filtros por setor, agente, situação, prazo e responsável, e contagem por situação.
4. **Tela da atividade:** pedido, critérios, resultado, arquivos, quem fez, fontes usadas, linha do tempo, versão anterior e o efeito de cada decisão.
5. **Decisões**, só as permitidas para aquela situação e pessoa:
   - **Aprovar**, com comentário opcional quando a regra permitir;
   - **Reprovar**, com motivo;
   - **Devolver para revisão**, com o que corrigir e para quem;
   - **Responder dúvida** do agente;
   - **Pausar** e **retomar**;
   - **Cancelar**, inclusive o que já foi aprovado e ainda não terminou.
6. **Cancelar ou pausar algo aprovado:** registra quem, quando e por quê, interrompe com segurança, impede efeitos posteriores e mostra o que já aconteceu e não volta. A aprovação original permanece no histórico.
7. **Regras mantidas:** decisão vale para a versão exata, quem fez não aprova, cada etapa exige sua função, uma devolução invalida aprovações posteriores e repetição não duplica.
8. **Avisos internos** de nova decisão, prazo próximo e resposta de agente, com contador no menu. Sem envio externo.
9. **Decisão em lote** só para itens do mesmo tipo e baixo risco, com conferência individual do resultado.
10. **Ausência:** o substituto da etapa 132 recebe as pendências do período.

## Pronto quando

- Demanda, execução e plano aparecem na mesma lista, e a contagem bate com as fontes.
- Aprovar, reprovar, devolver, responder, pausar, retomar e cancelar foram exercitados pela tela por pessoas com alcances diferentes.
- Cancelar uma atividade aprovada em execução impede a entrega e o efeito seguinte, com o worker reiniciado no meio.
- Duas pessoas decidindo juntas: uma vence e a outra vê o que aconteceu.
- Responsável de outro setor não vê nem decide, inclusive por chamada direta.
- Com 5.000 atividades, a lista responde em até um segundo.

## Commit

`feat(operacao): [137] reunir atividades e decisões humanas em uma tela`
