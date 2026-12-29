# 167 · Da demanda à revisão por agente

Fase 5 · Depende de: 162, 164 e 166 · Pedidos 4, 19, 20 e 21

## Objetivo

Fechar a volta: a demanda chega ao setor, o chefe distribui, os agentes fazem, outro agente confere a qualidade e a pessoa decide. Tudo o que o ciclo construiu trabalha junto, com o que já existia.

## Ponto de partida

- A demanda tem fluxo com Produto, Engenharia, QA e Operações e trabalho por especialidade. Processos, equipes e fluxos ainda não estão ligados a ela de ponta a ponta. `qual96` e `aval105` cuidam de qualidade.

## Construir

1. **Porta de entrada**: a demanda chega por pessoa, pedido do portal, API, e-mail, Slack, agenda ou outro setor. A triagem sugere setor e fluxo, e a regra da fábrica ou uma pessoa confirma.
2. **Orquestrador do setor** recebe, escolhe a equipe entre as disponíveis e acompanha prazo, carga e gasto. Orquestrador da fábrica cuida do que passa por mais de um setor. Cada um só manda no que é seu.
3. **Passagem entre setores** com entrega, critério de aceite, responsável e recusa com motivo. O setor de destino só recebe o que a passagem autoriza.
4. **Revisão por agente**: padrão de qualidade do setor (lista de critérios, casos e tolerância), agente revisor diferente do autor e, de preferência, com outro modelo. Resultado por item: atende, não atende ou não foi possível conferir, com evidência. O que não atende volta ao autor, até o limite.
5. **O revisor não aprova.** Ele prepara a decisão da pessoa. A fábrica pode dispensar a pessoa só para trabalho de baixo risco, por política de `gov116` com prazo e amostragem. As decisões que hoje exigem pessoa continuam exigindo.
6. **Concordância**: compare o parecer do agente com a decisão da pessoa, e mostre quando o revisor deixa passar ou reprova demais.
7. **Combinações com sentido.** Percorra os módulos atuais e ligue-os onde há uso: chamado vira demanda, incidente chama um fluxo, conversa gera tarefa, relatório é entrega de equipe. Registre o que ficou separado e por quê.
8. **Roteiro de implantação** atualizado: fábrica, setor, pessoas, conexão, agentes ou kit, equipe, fluxo e primeira demanda, cada passo com atalho.
9. **Fábrica de exemplo completa** na simulação: três fábricas de ramos diferentes, com setores, chefes, equipes, fluxos e demandas em andamento.

## Pronto quando

- Uma demanda atravessa dois setores, com duas equipes, revisão por agente, uma devolução, uma recusa de passagem e a decisão humana, na simulação e em homologação descartável contra o servidor de contrato.
- Entrega com defeito plantado é barrada pelo revisor, com o item apontado.
- O autor nunca é o revisor, nem por delegação, substituição ou troca de nome.
- Setor sem equipe apta deixa a demanda esperando com motivo e atalho.
- Uma pessoa segue o roteiro do zero à primeira entrega em instância vazia.
- As transições de `docs/tecnica/transicoes.md` continuam iguais, provadas pelos testes atuais.

## Commit

`feat(trabalho): [167] levar a demanda do setor à revisão e à decisão`
