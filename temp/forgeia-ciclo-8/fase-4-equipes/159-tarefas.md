# 159 · Tarefas e critério de pronto

Fase 4 · Depende de: 157 e 158 · Pedido 9

## Objetivo

Descrever o que fazer e, principalmente, o que entregar. A saída esperada é o critério de pronto e é conferida.

## Ponto de partida

- `orch58.py` tem tarefa com critérios, verificador simples, revisor, dependência e três tentativas. `delegation.py` tem outra tarefa, com posse e escalada. `atividades.py` reúne as decisões humanas.

## Construir

1. **Campos da tarefa**: nome, descrição, **saída esperada**, agente ou "o gerente escolhe", tarefas de que depende, contexto recebido de outras, ferramentas permitidas (nunca além das do agente), tipo de saída, ao mesmo tempo ou em sequência, conferências, tentativas de correção (padrão 3), entrada humana, prazo, gasto e aviso ao concluir.
2. **Saída esperada com itens verificáveis.** A tela ajuda a escrever e acusa critério vago, como "um bom relatório". Cada item é conferido por regra, por esquema, por agente conferente ou por pessoa.
3. **Tipo de saída**: texto, Markdown, JSON com esquema montado por campos, tabela ou arquivo. Saída fora do tipo volta para correção com o motivo.
4. **Dependência** por grafo, com ciclo recusado. A tarefa recebe só a saída das que declarou, e não toda a conversa.
5. **Ao mesmo tempo**: tarefas independentes correm juntas nas vagas da 154. Quem depende espera todas. Falha em uma segue a regra escolhida: parar, esperar pessoa ou continuar sem ela, com aviso.
6. **Entrada humana** antes, no meio ou depois: aprovar, corrigir, escolher ou responder. Vai para **Minhas atividades**, com prazo, substituto e o que acontece se ninguém responder. Nunca aprova sozinha por tempo esgotado. Quem pode responder vem da regra cadastrada na plataforma.
7. **Ao concluir**: aviso, gravação na memória com critério, próxima tarefa ou ferramenta permitida. Não aceita código livre nem endereço digitado.
8. **Entrega** com versão, hash, itens conferidos, fontes, agente, modelo e custo.

## Pronto quando

- Cada campo do item 1 tem teste que prova o efeito.
- Uma tarefa cuja saída não atende um item volta, é corrigida e passa. Outra, que nunca atende, para no limite com os itens que faltaram.
- Três tarefas independentes ocupam vagas ao mesmo tempo, comprovado pelos fatos gravados, e a quarta só começa depois delas.
- Pausa para pessoa sobrevive a reinício de todos os serviços e a mais de 24 horas, com relógio controlado.
- Quem pediu ou produziu não aprova. Responder com versão antiga dá conflito.
- Planos e delegações antigos continuam legíveis e podem terminar.

## Commit

`feat(equipes): [159] descrever tarefas com saída esperada conferida`
