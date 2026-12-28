# 21 · Roteamento por evento, sessão e orçamento

Prompt SHA-256 c023e1c6f38e313fb014bba5ed1a5daf77d8b2d6a804d93eb5ff1af67a26c411

## 2026-12-17T00:00:31-03:00 · EM EXECUÇÃO

Conferir contratos, permissões, interface e regressão na pilha isolada.

### Política no laboratório

- apps/api/{routing,admin}.py, apps/web/{Routing,Admin}.jsx, tests/{ciclo21.py,tela21.mjs}. Reutiliza trava transacional e diário imutável por organização. Uma unidade sintética por chamada, sucesso ou timeout consome a reserva, falha libera. Cota por política, reconciliação única. Prazo conferido ao reconciliar, sem expiração automática de reservas abandonadas. Dois erros bloqueiam o candidato por 30 s. Só fake executável. Nenhuma inferência comercial. A simulação não faz fallback de rede.
- Elegibilidade obrigatória antes da preferência. Fixo considera apenas o primeiro. Sessão autorizada, atividade, evento, etapa, agente, processo, setor, fábrica e padrão em ordem. Regras referem-se ao contexto da política escolhida. Empate obrigatório exige intervenção. Automático maximiza qualidade × fração de acertos menos custo × preço e latência × milissegundos, usando a bateria sintética. Sem medição exigida exclui o candidato. A escolha da atividade fica fixada e a alternativa é reavaliada em falha ou revogação. A preferência do orquestrador não muda o conjunto permitido.
- sh lab-ciclo build, python3 -B tests/ciclo21.py, node tests/tela21.mjs. Duas requisições HTTP simultâneas de sessões distintas disputaram um crédito, só uma obteve reserva. Repetir liquidação recebeu 409. Nuvem padrão rejeitada com dados restritos. Dois timeouts levaram à alternativa autorizada. Revogação impediu concluir com sucesso. Empate, custo ausente com peso positivo e modo fixo sem candidato aguardaram intervenção. Em 127.0.0.1:4175 abra Ana → Administração → IA · Políticas de seleção, expanda Rota, simule D01 restrita e confira rejected. Captura .local/ciclo/tela-21.png. Reverta revogando candidatos e reconciliando reservas.

## 2026-12-17T00:02:32-03:00 · VALIDADA

Fixação independente por sessão passou, incluindo duas sessões do mesmo ator. Regressão API e Chromium 20 e 21 passou. Seguir para 22.
