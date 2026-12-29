# 163 · Fluxos: controle por fora, equipe por dentro

Fase 5 · Depende de: 160 · Pedidos 14 e 19

## Objetivo

Um processo fixo e testável, desenhado por pessoa, que chama agente ou equipe só nas etapas que precisam de julgamento, para por horas ou dias à espera de aprovação e mostra depois o que aconteceu em cada passo.

## Ponto de partida

- `designer.py` tem grafo versionado com condição e aprovação. `durable.py` guarda o efeito como ponto de retomada. `scheduler.py` cuida da fila. `pipe94.py` é o pipeline de código, outro assunto. A demanda tem máquina de estados própria, em `transicoes.md`, que não muda.

## Construir

1. **Um motor de fluxo**, estendendo `designer` e `durable`. Não crie um terceiro.
2. **Nós**: início (manual, demanda, agenda, evento ou API), tarefa de agente, equipe, ferramenta, regra de cálculo, decisão, **roteador**, divisão, junção, espera por tempo ou evento, aprovação humana, subfluxo, compensação e fim.
3. **Escuta**: um nó começa quando termina outro, quando terminam todos ou quando termina qualquer um de um grupo.
4. **Roteador**: condição sobre o estado, em linguagem pequena e fechada, sem código. Rota por resposta de modelo só entre opções declaradas, com caminho para "nenhuma". Todo caminho tem destino.
5. **Estado compartilhado** com esquema, versão, identificador e origem de cada campo. Cada nó declara o que lê e o que escreve. Dois nós ao mesmo tempo não escrevem o mesmo campo sem regra de junção.
6. **Persistência e retomada**: ponto gravado após cada nó. Retomar, repetir a partir de um ponto e abrir uma cópia para teste. Efeito externo não se repete.
7. **Aprovação** com pessoa ou função, prazo, lembrete, substituto, escalada e o que mostrar. Fica presa ao hash do que foi visto. Mudou, pede de novo.
8. **Editor visual** com alternativa em lista, para teclado e celular, e YAML equivalente. A conferência acusa nó solto, ciclo sem limite, campo sem origem, etapa de risco sem aprovação e permissão que falta.
9. **Teste do fluxo** com respostas fixas para os nós de agente: mesmo estado e mesma entrada dão o mesmo caminho. Casos ficam guardados e rodam antes de publicar.
10. **Ajuda para escolher**: protótipo rápido, equipe; processo crítico ou auditável, fluxo com equipe dentro; debate, conversa. A tela explica com uma pergunta de cada vez, e a equipe pronta pode ser levada para dentro de um fluxo sem refazer.
11. **Registro da execução** que se lê como história: entrada, caminho escolhido e por quê, quem aprovou, versão de tudo, custo. Exporta.

## Pronto quando

- Um fluxo com roteador, divisão, junção, equipe, ferramenta e aprovação conclui nos três ambientes.
- Parar todos os serviços em cada ponto do fluxo e religar conclui sem repetir efeito.
- Espera de cinco dias, com relógio controlado, retoma com o estado certo, mesmo depois de atualizar a versão da plataforma.
- Publicar versão nova não muda a execução em curso.
- Os testes do fluxo dão o mesmo caminho em 20 repetições.
- Um auditor, sem ajuda, responde pelo registro: o que entrou, o que decidiu o caminho e quem aprovou.
- Processos existentes abrem e funcionam no motor.

## Commit

`feat(fluxos): [163] controlar processos com estado, rotas, aprovação e retomada`
