# 154 · Motor dos agentes

Fase 3 · Depende de: 151 e 152 · Pedidos 4, 6 e 13

## Objetivo

O agente passa a trabalhar com o modelo escolhido para ele. É aqui que a plataforma deixa de montar texto por regra e começa a produzir.

## Ponto de partida

- `worker/main.py` chama `providers.run`, que monta a saída em `agents.simulate`. `providers.engine` barra tudo o que não é Analista ou Conhecimento fora da simulação.
- `comp106.py` escolhe o menor modelo aprovado. `selection`, `routing.py` e `gateway61.choose` também escolhem. `prompt104` versiona prompts, `fin112` controla gasto e cache, e `durable.py` guarda o efeito.

## Construir

1. **Laço do agente**, uma vez só para toda a plataforma: monta o contexto, chama o modelo, executa a ferramenta permitida, devolve o resultado, confere a saída e termina. Cada volta é gravada antes da próxima, para retomar sem pagar de novo pelo que já foi feito.
2. **Tetos por execução**, resolvidos pela 144: voltas (padrão 20), chamadas, tokens, tempo e dinheiro. A mesma chamada de ferramenta com o mesmo resultado três vezes interrompe o laço.
3. **Montagem do contexto** em ordem fixa: regras da plataforma, regras da fábrica, persona, tarefa, conhecimento, memória e mensagens. Cada parte tem limite e origem. O que não coube é informado.
4. **Escolha do modelo** em um só lugar. Junte as políticas existentes: fixo por agente, por perfil de trabalho (julgamento usa modelo forte; volume usa modelo barato) ou automático entre os aprovados. Classe de dado e provedor permitido eliminam antes de custo e qualidade.
5. **Vários provedores na mesma equipe.** Cada agente usa a sua conexão. Uma reserva de modelo só vale se tiver sido escolhida pela pessoa e tiver a mesma permissão de dados. A troca aparece no resultado.
6. **Reserva de gasto** antes de cada chamada e acerto depois. Sem saldo, o trabalho espera e avisa quem responde pelo teto.
7. **Cache** de resposta só quando a pessoa liga, para a mesma entrada, modelo, fontes e permissão. O resultado diz que veio do cache.
8. **Modo verboso** para depurar: passos, ferramentas, contexto usado e resumo do raciocínio quando o provedor o fornecer. Só para quem tem permissão, com prazo de guarda. Raciocínio escondido pelo provedor não é inventado.
9. **Simulação** usa o mesmo laço com o motor simulado. Homologação e produção sem conexão continuam com o motor local por regras, para o que ele sabe fazer, e o restante espera com o motivo e o atalho para conectar.
10. **Vagas do worker configuráveis**, com limite por fábrica, por provedor e por setor, para uma fábrica não ocupar tudo. Meça na VM e defina o padrão pelo que a memória suporta. A vaga de emergência continua reservada.

## Pronto quando

- Contra o servidor de contrato, cada especialidade de `agents.py` vai do pedido à entrega, com ferramenta, saída estruturada e custo lançado.
- Matar o worker entre duas voltas e religar continua da última gravada, sem repetir chamada nem ferramenta com efeito.
- Teto de voltas, de tempo e de dinheiro param o trabalho com o que já foi produzido e o motivo na tela.
- Uma equipe com agentes em três provedores diferentes conclui, e o relatório mostra quem usou o quê.
- Trocar o texto do provedor por uma falha nunca produz entrega com aparência de real.
- Quatro fábricas com fila cheia recebem vaga de forma equilibrada, com números.
- A simulação mantém os resultados e os testes de `jobs`, `durable`, `monitor139` e `atividades137`.

## Commit

`feat(agentes): [154] executar agentes com o modelo configurado`
