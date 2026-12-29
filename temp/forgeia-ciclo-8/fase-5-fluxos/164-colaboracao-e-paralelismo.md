# 164 · Colaboração e trabalho em paralelo

Fase 5 · Depende de: 163 · Pedidos 15, 16 e 19

## Objetivo

Agentes que conversam com propósito e muitos trabalhos ao mesmo tempo, sem travar a fábrica nem gastar à toa.

## Ponto de partida

- `chat110.py` tem conversa com limite e prevenção de ciclo. `a2a111.py` liga agente de fora. A fila aceita uma vaga por especialidade em cada classe.

## Construir

1. **Padrões prontos**, cada um com quando usar e quando não usar: linha de produção, gerente e especialistas, autor e revisor, painel de especialistas com síntese, debate que converge, votação e dividir para juntar.
2. **Mensagem entre agentes** com remetente, destino, intenção, tarefa, conteúdo curto e referência a arquivo. Só dentro da execução e do alcance. Mensagem é dado: não concede permissão nem vale como aprovação.
3. **Debate** com pauta, papéis, número máximo de rodadas, critério de convergência e pessoa que decide se não convergir. A ata separa acordo, divergência e evidência.
4. **Persona e habilidade por sessão**: em cada etapa do fluxo, o agente usa só a persona e as habilidades previstas para ela.
5. **Fila para muitos pedidos**: prioridade, prazo, justiça entre fábricas e setores, limite por provedor e por ferramenta. Retire a restrição de uma vaga por especialidade onde ela não protege nada, e explique onde fica.
6. **Mais de um worker**, com posse segura, testado com dois. A quantidade é configuração.
7. **Espera sem ocupar vaga**: quem aguarda pessoa, vídeo ou limite do provedor devolve a vaga.
8. **Economia**: junte pedidos iguais em curso, use lote quando o provedor oferecer desconto e a pessoa aceitar a demora, e mostre o que cada agente acrescentou ao resultado e ao custo.
9. **Alerta de enfeite**: equipe em que um agente não muda o resultado em execuções seguidas recebe a sugestão de ser simplificada.

## Pronto quando

- Cada padrão tem um exemplo que roda na simulação e um teste.
- Um debate que não converge para no limite e chega à pessoa com a divergência escrita.
- Cem execuções de cinco fábricas concluem com dois workers, sem trabalho perdido, repetido ou fora da vez. Tempo, memória e espera ficam registrados.
- Matar um worker no meio passa o trabalho ao outro.
- Vinte trabalhos esperando aprovação não ocupam nenhuma vaga.
- As telas continuam nos tempos da tabela de desempenho durante a carga, ou a diferença está registrada e explicada.

## Commit

`feat(equipes): [164] colaborar com padrões e processar em paralelo`
