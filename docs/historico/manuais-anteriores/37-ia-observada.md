# 37 · IA observada: traces, prompts, avaliações, modelos e custos

- **Para quem:** quem opera, avalia ou paga por respostas de IA.
- **Menus:** **Observabilidade de IA**, **Engenharia de prompts**, **Avaliações de IA**, **Comparação e roteamento**, **Custos e orçamento**.
- **Situação:** controles reais. O motor local copia frases das fontes autorizadas e não é um modelo de linguagem. Os provedores "simulados" não representam nenhum produto comercial.
- **Comece por:** [tutorial 10 · Primeira avaliação](../../tutoriais/primeira-avaliacao.md).

## Entender uma resposta

1. Em **Observabilidade de IA**, use **Fazer pergunta de ensaio**.
2. O cartão mostra a cascata: autorização, busca, chamada, tentativas e resposta.
3. **Ver detalhes** traz fontes citadas, custo e versão do prompt.
4. Use **Avaliar** para dizer se está correta. Quem perguntou não avalia.

HTTP 200 só diz que o serviço respondeu. Uma resposta errada continua marcada como 200, com a avaliação ao lado.

O trace não guarda a pergunta nem a resposta. Ele guarda identificadores, tempos, contagens e versões. **Seguir** parte de um trace, uma demanda, um commit, uma versão ou um chamado e mostra a história.

## Objetivos e alertas

1. Davi ou Rui usa **Definir objetivo**: disponibilidade, latência ou correção, com meta, período, responsável e procedimento.
2. **Conferir alertas** abre ou encerra os alertas. Não há conferência automática.

O orçamento de erro mostra quanto da margem já foi gasto. Com 100 pedidos, 3 falhas e meta de 99%, o consumo é 300%.

## Enviar traces para outra ferramenta

É opcional e começa desligado. Se o destino cair, as respostas continuam.

1. Davi usa **Cadastrar destino**: OTLP, Langfuse, Arize Phoenix ou LangSmith.
2. **Testar com dado sintético**, depois **Ativar**.
3. **Amostragem e retenção** define quantos traces levam detalhe e por quantos dias eles aparecem.
4. **Desativar** interrompe na hora.

Na simulação só `coletor local` é aceito. Veja o [tutorial 12](../../tutoriais/opentelemetry.md).

## Trabalhar com prompts

| Etapa | Botão | Quem |
|---|---|---|
| Criar | **Criar prompt**, **Nova versão** | todos |
| Aprovar | **Revisar versão** | outra pessoa de Produto, Engenharia ou QA |
| Avaliar | **Avaliar com a suíte** | Autoria, Engenharia ou QA |
| Entender um bloqueio | **Ver por que está bloqueada** | todos |
| Liberar | **Promover** para laboratório, homologação e produção | Produto, Engenharia ou Operações |
| Voltar | **Revogar versão** | Produto ou Operações |

"Produção" aqui é um canal dentro da simulação. A promoção exige aprovação de outra pessoa e avaliação aprovada do mesmo texto, modelo, busca e suíte. Mudar qualquer um pede nova avaliação.

Uma sessão aberta continua na versão em que começou. Só a revogação crítica a troca. O **teste cego** compara duas versões sem mostrar qual é qual até o fim.

O valor de uma variável entra como dado. Ele nunca muda permissão, ferramenta ou escopo.

## Casos de ouro e avaliação

Um caso de ouro tem pergunta, fontes, o que a resposta deve ter e o que não pode ter. Inclua casos em que a resposta certa é "não sei".

1. Carla usa **Registrar suíte**. Vazio, o campo usa os 16 casos iniciais.
2. Outra pessoa usa **Revisar**.
3. **Executar suíte** mede e decide. **Comparar duas execuções** mostra o que piorou.
4. **Conferir uma resposta** registra a opinião humana e mostra a concordância.

Reprovam: falha em caso crítico, nota abaixo do mínimo, queda acima do combinado e amostra pequena. Média alta não compensa uma falha crítica. Sem amostra aparece "sem amostra", nunca zero.

100% nesta suíte prova que a regressão funciona. Não mede perguntas novas.

Para Ragas e Promptfoo, veja o [tutorial 13](../../tutoriais/ragas-promptfoo.md).

## Escolher o modelo

1. **Comparar modelos** executa a mesma suíte em cada um.
2. **Pedir habilitação** e **Decidir** liberam o modelo para tarefas simples ou complexas.
3. **Ver escolha sem executar** explica qual seria usado e por que os outros saíram.
4. **Perguntar com roteamento** usa o menor modelo que passou.

Conteúdo interno não vai a fornecedor externo. Se a resposta falhar na conferência, há uma tentativa com um modelo maior. Depois disso, vai para uma pessoa.

GPT, Claude, Gemini, DeepSeek e Qwen não foram medidos: não há credencial neste ciclo.

## Controlar o gasto

| Quero… | Como |
|---|---|
| Limitar o total de cada sessão, tarefa ou agente | **Definir limite**; no nome, `*` vale para cada um |
| Limitar uma chamada grande | Use o alcance Sessão ou Tarefa com teto de tokens |
| Saber o preço | **Cadastrar preço** ou **Cadastrar tarifa**, com moeda e fonte |
| Reservar antes de chamar fora | **Reservar saldo**, depois **Conciliar** |
| Reaproveitar respostas | **Definir cache**, só para classes e usos escolhidos |

O saldo é conferido antes de cada tentativa. Sem saldo, a resposta é 402 e nada é gasto. Gasto sem tarifa aparece como desconhecido, nunca como zero. O cache começa desligado e não atravessa organização, classe, fonte, prompt ou modelo.

Passo a passo: [tutorial 14](../../tutoriais/orcamento-e-cache.md).

## Mudar a IA aos poucos

1. **Integração e entrega contínuas** → **Propor versão** registra a mudança.
2. A avaliação entrega o resultado ao pipeline.
3. Em **Publicações** → **Mudanças de IA**, use **Preparar mudança de IA** e **Próximo estado**.
4. Na **sombra**, a versão nova responde em paralelo, sem que ninguém veja. Ferramentas com efeito são bloqueadas.
5. No **canário**, parte das sessões recebe a versão nova.
6. **Reverter** devolve a anterior.

Cada passo exige ao menos 50 amostras. Essas amostras chegam do uso, não de um botão. O [tutorial 11](../../tutoriais/regressao-e-retorno.md) mostra o percurso completo com dados inventados.

## Se algo falhar

| Sinal | Significado |
|---|---|
| 402 | Limite de gasto atingido |
| 423 | Fornecedor revogado, vencido ou parada de emergência |
| "Falta aprovação" ou "Reprovado" | Veja **Ver por que está bloqueada** |
| Abstenção | Nenhuma fonte autorizada responde; confira a [busca](diagnostico-rag.md) |
| "sem tarifa cadastrada" | Cadastre o preço antes de usar um teto em valor |

## Limites

Os tokens são estimados. A retenção esconde passos antigos, mas não os apaga do diário. As métricas de um laboratório pequeno não valem para produção.
