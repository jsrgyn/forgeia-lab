# 82 · Conhecimento autorizado na execução dos agentes

Estado: validada localmente em 2026-12-23 (-03:00). Base 2dcec3f (etapa 81). Envio ao servidor não realizado nesta etapa (AGENTS.md proíbe push; o usuário havia autorizado substituir push e CI por commits e testes locais até a 86).

## O que foi entregue

- `apps/api/bindings82.py`: vínculos por base com 19 escopos (Global → Sessão), modos Herdar, Desativado, Automático, Obrigatório, Condicional e Documentos fixos, prioridade, orçamento de contexto, estratégia, citações, negação e permissão de sugerir. Vínculo só vale após aprovação de outra pessoa com "Aprovar entrega" (Operações). Fontes obrigatórias são fixadas por versão e hash na criação do vínculo.
- Resolução: escopos ordenados do geral para o específico; o mais específico define modo e parâmetros, empate por prioridade e identificador. Negação de qualquer escopo permanece. Fixações divergentes geram conflito e bloqueiam. Regras obrigatórias entram antes da busca e não dependem de similaridade nem de o provedor de busca estar disponível.
- Antes da chamada: agente ativo, permissão de quem solicita, política de privacidade da base (só provedor local `fake` recebe conteúdo), orçamento total de 2200 bytes reservado primeiro para regras, revalidação de versão e hash. Falta de regra obrigatória, regra alterada, negação de fonte obrigatória ou mudança de contexto da mesma atividade retornam 409 "Esclarecimento necessário".
- Integração: `orch58.execute` (orquestrador por área) e `apps/worker/main.py` (fila) chamam a resolução antes do provedor. O recibo registra apenas impressões digitais de pergunta, fontes, entrada e resposta, versões, avisos, bytes e latência. Nenhum trecho de conteúdo vai ao log.
- Propostas de documento, correção, regra, DNA e skill exigem vínculo com sugestão permitida e são publicadas na base por outra pessoa.
- Tela Administração → Conhecimento e RAG e botão "Conhecimento e RAG" na ficha do agente (Pessoas e agentes). Mostra configuração efetiva com a origem de cada valor e motivo de bloqueio.
- Correção no painel de Administração: resposta tardia de um módulo trocado durante a carga não sobrescreve mais o módulo aberto.

## Verificação

```sh
. ./engine.sh
docker info --format '{{.Name}}'            # colima-forgeia-lab
sh lab32 build && FORGEIA_ENV=simulation sh lab32 up
for t in rag81 rag82; do docker exec -i forgeia33-simulation-api-1 python -Bu - < tests/$t.py || exit 1; done
alias=$(node tests/tela81.mjs | tail -1 | cut -d' ' -f1)
node tests/tela82.mjs "$alias"
sh tests/regression79.sh
grep -v "Plano sem área" tests/orch58.py | docker exec -i forgeia33-simulation-api-1 python -Bu -
```

Resultados observados:

- `tests/rag82.py`: mesma pergunta para Rui agente (3 fontes, 398 bytes, regra obrigatória primeiro) e Téo agente (0 fontes, "Acesso negado"); impressões digitais de entrada diferentes. Negação prevalece sobre vínculo permissivo posterior. Provedor de busca indisponível: só a regra obrigatória chega, com aviso. Repetição da atividade é idempotente. Worker: 3 trechos; provedor não local recusado. Negação no escopo do orquestrador de Marketing bloqueia só nele. Documentos fixos por etapa. Regra alterada bloqueia. Revogação pede esclarecimento à atividade anterior e deixa as novas sem contexto. Proposta sem permissão recusada, autora não publica, Davi publica. Boreal não vê bases de Aurora. Log sem conteúdo.
- `tests/tela82.mjs`: Ana vincula pela ficha do agente, autoria recusada na aprovação, Davi aprova, Ana testa o contexto (impressão digital, sem conteúdo), Davi revoga. Sem rolagem horizontal em 390×850, 850×390, 800 e 1280 px. Capturas em `.local/tmp/rag82-*.png` (não versionadas).
- Regressão: service40, webhooks41, mcp43, bi52, api59, central60, gateway61, text62, image63, video64, documents66 e tech67 OK; rag81 OK; orch58 OK; cliente worker78 OK.

## Falhas anteriores, não causadas por esta etapa

- `tests/orch58.py` espera recusa "Sem persona" para Jurídico, mas a etapa 76 cadastrou persona jurídica. O restante da bateria passa.
- `tests/jobs.py` falha na linha 90 (contrato do QA em `agents.simulate`), código não alterado nesta etapa.

## Limites

Cada base continua pertencendo a um agente (modelo da 81); os escopos restringem ou ajustam o uso dessa base. O escopo Líder depende de agentes com nível Líder; o roster atual só tem executores, então foi validado por orquestrador e etapa. Custo monetário indisponível. Consumo é medido em bytes.

## Reversão

Revogar os vínculos na tela (o histórico permanece). Para o código, reverter o commit da etapa; os vínculos ficam no estado JSON da base e são ignorados pela 81.
