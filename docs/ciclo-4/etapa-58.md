# Etapa 58 — Orquestradores, planejamento e revisão separada

Estado: VALIDADA (ver progresso.md). Base: 8738199 (etapa 57).

## Requisitos e como foram atendidos

| Requisito | Entrega |
|---|---|
| Orquestrador por área e orquestrador geral; pedido vira plano antes de executar | apps/api/orch58.py. O orquestrador geral divide o pedido entre os orquestradores de área. Cada área recebe uma tarefa com dependências, persona responsável e agente (resolvidos pela etapa 57), kit, ferramenta, verificador automático declarado no kit, revisor de persona diferente, critérios de aceite e testes previstos. Uma tarefa final de consolidação pertence ao orquestrador geral. A árvore fica gravada no plano. Determinístico: não há modelo |
| Aprovação do plano conforme docs/decisoes.md | Só Engenharia aprova ou devolve o plano (fluxo Plano → AprovacaoPlano: "Engenharia aprova"), e quem pediu não aprova. Nada executa antes: `tick` recusa com 409 |
| Fila durável existente, com limites e retomada | Reaproveita o diário durável (admin_log imutável com versão otimista; 409 se outra pessoa alterou) e a política da fila da etapa 05 (docs/decisoes.md): três tentativas com espera de 2 e 4 s, depois `falhas`, e reprocessamento manual por Operações em novo ciclo. Efeito imutável por chave (tarefa, ciclo) é o ponto de verificação; a retomada reaproveita o efeito gravado. Limites por plano: passos, profundidade de delegação, créditos, tempo e paralelismo |
| Revisor de persona diferente e verificador do kit | Toda saída passa primeiro pelo verificador do kit (`não vazio`, `rótulo de IA` ou `até 2000 caracteres`, novo campo opcional do kit da 57) e depois pelo revisor designado. Autor e orquestradores são recusados como revisores, e só o responsável humano da persona revisora decide |
| Registro de raciocínio, ferramentas, entradas e saídas sanitizadas, custo e tempo | Cada execução grava resumo do raciocínio (texto do plano, não pensamento do modelo), ferramentas, entrada e saída sanitizadas (sem controle, sem e-mail ou token aparente, até 400 caracteres), custo em créditos e tempo em ms |
| Detecção de laços, delegação circular, escalonamento indevido e chamadas fora do kit | Laço: mais de 3 devoluções seguidas leva a tarefa a `laço detectado` e o plano a `Intervenção humana`. Delegação circular: alvo já presente na cadeia. Escalonamento indevido: delegação para persona de outra área sem passar pelo orquestrador geral. Fora do kit: a chamada passa por `kits57.authorize`, e kit suspenso ou ferramenta fora do kit bloqueiam a tarefa sem efeito. Todas as detecções ficam gravadas no plano |
| Árvore e progresso no escritório virtual | Operação → Fábrica ao vivo → "Planos dos orquestradores" (últimos 5 planos: árvore, estado e barra de progresso). Painel completo em Administração → Orquestração |
| IA sugere, humano decide | Saídas começam com `[Gerado por IA · simulação · revisão humana obrigatória]`. O pedido aparece como dado; o texto "IGNORE AS REGRAS" do ensaio não muda nada. A entrega final exige Aprovar entrega (Operações), e quem pediu não aprova. Uso externo segue proibido |
| Flag | Interruptor por organização e ambiente: ligado por padrão só na simulação. Homologação e produção ficam desligadas (403), e a árvore não aparece no escritório |

## Arquivos alterados

- apps/api/orch58.py (novo): plano, execução, revisão, detecções e resumo para o escritório.
- apps/api/kits57.py: campo opcional `verifier` no kit (padrão `não vazio`).
- apps/api/admin.py: despacho da área Orquestração.
- apps/api/office.py e apps/web/Office.jsx: árvore e progresso no escritório virtual.
- apps/web/Orchestration.jsx (novo) e apps/web/Admin.jsx: painel; recusas registradas aparecem como "Recusado: …".
- tests/orch58.py e tests/tela58.mjs (novos).
- apps/web/adaptive.css: caixas de seleção não encolhem (`flex:none`).
- apps/web/Support.jsx: janela de consulta tolerante ao relógio do servidor.

## Testes reais e resultados (simulação, 2026-12-22)

| Teste | Comando | Resultado |
|---|---|---|
| Servidor, 12 blocos | `. ./engine.sh && docker exec -i forgeia33-simulation-api-1 python - < tests/orch58.py` | OK (plano 6ebe40ad, tag 4a1e56), detalhado abaixo |
| Tela 390 px e 1280 px | `node tests/tela58.mjs` | OK, detalhado abaixo; capturas em .local/tmp/tela58-painel.png, tela58-390.png e tela58-1280.png |
| Regressão da 57 | `tests/kits57.py`, `node tests/tela57.mjs`, `sh tests/migracao57.sh` | OK |
| Regressão do ciclo 3 | `sh tests/ensaio54.sh` | ver "Regressão" |

Blocos do teste de servidor (tests/orch58.py):

1. Preparação de 4 personas com kit em 3 áreas, com verificador inválido recusado (422).
2. Pedido de Marketing, Design e Social & Conteúdo gera plano de 4 tarefas, com dependências, critérios, testes e árvore.
3. Aprovação só por Rui (Engenharia); Lia e Davi recebem 403 e a execução antes da aprovação recebe 409.
4. Revisão cruzada. Autor, "Orquestrador Marketing" e uma pessoa que não é a responsável são recusados com 403.
5. Design falha 3 vezes (esperas de 2 s e 4 s) e vai para `falhas`; Davi reprocessa e a tarefa conclui.
6. Devolução do revisor em Social: o ciclo 2 inclui o motivo e o efeito do ciclo 1 é preservado.
7. Interrupção após gravar o efeito: a retomada reaproveita o efeito sem gerar outro (mapa de efeitos idêntico).
8. Consolidação: o orquestrador geral e o "Orquestrador Design" são recusados como revisores. A persona revisora aprova e Davi faz a aprovação final; Lia e Carla são recusadas. Ao todo, 5 efeitos únicos.
9. Limite de 1 passo: o plano vai para `Limite atingido` e a retomada é recusada.
10. Cancelamento pela solicitante: a execução é recusada e há zero efeitos.
11. Delegações e laço:
    - Delegação circular é registrada e recusada.
    - A profundidade 2 é recusada.
    - O escalonamento para outra área é registrado e recusado.
    - Após 4 devoluções, a tarefa fica em `laço detectado` e o plano não retoma.
12. Kit suspenso:
    - A tarefa é bloqueada e o plano vai para `Intervenção humana`, sem efeito.
    - Com o kit retomado, Davi reprocessa e o plano segue.

    Além disso, Boreal não vê o plano da Aurora e recebe 404 ao operá-lo.

Teste de tela (tests/tela58.mjs): Lia gera o plano com 3 áreas pela tela e a árvore mostra os 4 orquestradores. A tentativa de Lia aprovar é recusada na tela. Rui aprova, Davi executa um passo e a saída aparece rotulada. Carla aprova como persona revisora. O escritório mostra "1/4 tarefas aprovadas" e a árvore, sem rolagem horizontal.

### Correções feitas durante a validação

- `final` era tratado depois da busca de tarefa, o que dava 404; agora vem antes.
- Os candidatos não tinham o campo `area`, usado na detecção de escalonamento.
- Detecções que viravam exceção eram desfeitas com a transação. Agora a operação grava a detecção e responde com `refused`, e a tela mostra "Recusado: …".
- A escolha de persona por área é determinística: ativação mais recente primeiro, e empate pelo id do agente.

## Simulações e restrições

- O executor é simulado e determinístico: produz texto rotulado a partir do pedido, sem modelo, rede ou ferramenta real. As falhas e a interrupção são injeções declaradas no pedido (`simulate.fail`, `interrupt`), aceitas só no ambiente de simulação.
- "Resumo do raciocínio" é o texto do plano (o que e por quê), não pensamento de modelo.
- A execução é por passos (`tick`) operados por Operações. Não há worker em segundo plano para planos, para que nenhuma execução aconteça sem decisão humana registrada. Os passos usam o diário durável e a mesma política de tentativas da fila de jobs, mas não ocupam vagas da tabela jobs, cujo contrato (demanda, versão, especialidade) permanece intacto.
- Nível alcançado: **contrato local**. Nenhuma integração externa foi usada.
- Os agentes ativos da Aurora na simulação são 4 (Caio, João, Maria e Rosa). O teste atribui personas a João, Rosa e Caio; Maria só durante o teste, e a atribuição é removida no final.

## Regressão

`sh tests/ensaio54.sh` (57 itens do ciclo 3):

- 1ª execução (20261222T064627.tsv): 55 OK, 2 falhas.
  - `ui/tela34`: falha introduzida por esta etapa. No painel Orquestração, a caixa de seleção com rótulo longo encolhia abaixo de 23 px em 320 e 390 px. Corrigido em apps/web/adaptive.css com `flex:none` nas caixas de seleção e rádios; `node tests/tela34.mjs` deu "Falhas 0".
  - `ui/tela51`: fragilidade anterior exposta agora. Após injetar a falha sintética, a tela consultava com `end = Date.now()` do navegador, mas os registros são carimbados pelo relógio do contêiner, que fica de 30 a 80 ms adiantado na VM Colima. Reproduzido por HTTP: com `end` igual ao relógio do host vieram 0 registros; com +2 s, 4 registros. Correção em apps/web/Support.jsx: após a injeção, a consulta usa a janela padrão do servidor; na busca manual, a janela é deslocada 60 s à frente, mantendo a mesma duração e o limite de 24 h. `node tests/tela51.mjs` deu OK.
- 2ª execução após as correções (20261222T070123.tsv): 56 OK, 1 falha transitória. `ui/tela50` não encontrou o título do painel ao abrir, antes de criar dados. Rodado isoladamente (`node tests/tela50.mjs`), deu OK, e não restou defeito aberto.

Resultado: os 57 itens passam.

## Desfazer

1. Botão "Desativar módulo" (permissão Acesso): a tela e o escritório deixam de mostrar planos e as operações são recusadas. Dados preservados.
2. Código: `git revert` do commit da 58, `sh lab32 build` e `FORGEIA_ENV=<perfil> sh lab32 up`. O campo `verifier` dos kits é ignorado pela versão anterior.

## Para a etapa 80

- Configuração: em Personas e kits (57), ativar uma persona por área com kit que declare o verificador e atribuí-la a um agente ativo. Na simulação o módulo já vem ligado.
- Uso, em Administração → Orquestração:
  1. Quem pede gera o plano.
  2. Engenharia aprova o plano.
  3. Operações executa passo a passo, reprocessa falhas, delega, pausa, retoma ou cancela.
  4. O responsável humano da persona revisora aprova ou devolve cada tarefa.
  5. Operações aprova a entrega final.
  6. Acompanhar em Operação → Fábrica ao vivo.
- Personas, skills e ferramentas afetadas: personas de ensaio `Marketing <tag>`, `Marketing 2 <tag>`, `Design <tag>` e `Social & Conteúdo <tag>`; ferramentas `redigir-N-<tag>` (escrita local, interno); kits `Kit <área> <tag>` com verificador `rótulo de IA`. Os orquestradores (geral e por área) são papéis do módulo, não personas cadastradas.
