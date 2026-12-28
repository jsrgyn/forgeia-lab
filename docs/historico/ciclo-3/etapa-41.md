# 41 — Webhooks de saída

Base bba7e4a4f8ff22ef0b94ac97e4c9df7101e3d9e5. Roteiro no índice. backlog.py registra no mesmo commit da demanda um evento no diário imutável com RLS. admin.py confirma a reserva antes da chamada HTTP em webhooks41.py. Admin.jsx e Webhooks.jsx apresentam configuração, fila e histórico. Sem migração.

## Operação local

1. Após preparar a 40, reconstruir com `sh lab32 build`, iniciar com `FORGEIA_ENV=simulation sh lab32 up` e abrir `FORGEIA_ENV=simulation sh lab32 portal`. Em 127.0.0.1 porta 4232 selecionar Lia e acessar Administração → Webhooks de saída. Exige Usar conexão e usa organização, ambiente, setor e geração do titular. Apenas simulação e homologação locais.
2. Escolher Cadastrar e prioridade Alta, marcar os campos desejados, conferir prévia e criar assinatura. A origem é o setor do papel de quem altera a demanda. Cadastrar uma demanda de alta prioridade como Lia ou escolher Enfileirar teste. Atualizar módulo e abrir Envelope. A seleção limita data ao código, situação e revisão com nomes em português.
3. Usar Enviar agora. O operador aciona cada tentativa no laboratório. Único destino autorizado é o receptor HTTP temporário em loopback. Prazo de dois segundos, reserva recuperável após 15 segundos. Em 408, 429, falha de transporte e 5xx, aguardar a hora indicada, atualizar e repetir. Espera exponencial com fração aleatória e Retry-After em segundos no 429. Após três tentativas ou rejeição permanente, o titular pode Reenfileirar e enviar. Consultar Auditoria.
4. Rotacionar segredo troca a referência local derivada do cofre. Enfileirar outro teste. Para desfazer, encerrar a assinatura e voltar às imagens da 40, preservando o diário.

## Contrato e alcance

[CloudEvents 1.0](https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md), [AsyncAPI 3](https://www.asyncapi.com/docs/reference/specification/v3.0.0) em [asyncapi41.json](asyncapi41.json) e [Standard Webhooks](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md). O receptor receive verifica HMAC SHA-256 v1 sobre ID, ponto, timestamp, ponto e bytes originais, com tolerância de cinco minutos. A entrega pode repetir após perda da confirmação. Persistir consumidor e ID único na mesma transação do efeito e responder 2xx às repetições. A referência local deduplica em memória até reiniciar. O produtor impede retorno à origem, duplicação da correlação por assinatura e mais de três saltos.

[n8n](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/) opcional. Em instância de teste isolada, importar [n8n41.json](n8n41.json) via Import from File, manter inativo e conferir POST seguido de fim sem efeitos. Antes de qualquer integração seria necessário autorizar um destino e encaminhar somente eventos já autenticados e deduplicados. Apenas intercâmbio por arquivo, JSON e ligação dos dois nós conferidos. Importação e execução reais não verificadas.

## Evidência

Com `. ./engine.sh`, executar `docker exec -i forgeia33-simulation-api-1 python - < tests/webhooks41.py`. Passaram rollback sem evento, confirmação com um evento, campos, ciclos, assinatura alterada e vencida recusadas, HTTP 202 e repetição 200, troca de chave, 400 permanente, recusa a outro setor, reenvio, transporte indisponível simulado, resposta local 429 e limite de três. O teste deixa uma demanda fictícia e encerra a assinatura. `node tests/tela41.mjs` confirmou criação, teste, entrega, rotação e encerramento em 390 px. Regressão da 40 com service40.py, tela40.mjs, metrics.mjs, rls.py, connectors39.py, tela34.mjs e tela32.mjs passou, incluindo sete dimensões e três perfis locais.

Regressão profiles32.py confirmou imagens iguais, três bancos distintos e restrições de rede e acesso.
