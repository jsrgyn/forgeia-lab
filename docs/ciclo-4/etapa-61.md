# 61 · Gateway multimodal

Base 2fb50ed4690c100df5acba3f1fc2390c3b093d06 conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: apps/api/{admin,gateway61}.py, apps/web/{Admin,Gateway}.jsx, tests/gateway61.py e tests/tela61.mjs.

## Operação, evidências e roteiro para a etapa 80

Ana cria uma referência em Central de APIs e cadastra dois simuladores em Administração → Gateway de IA → Provedores e orçamento. Definir limites por provedor da organização. Lia escolhe modalidade, pedido, semente, classificação Interna e alternativa autorizada. Enfileirar, cancelar ou retomar, atualizar estado e consultar proveniência. Davi aprova. Só então o download local é liberado. Sem envio externo. Operação humana, sem alterar permissões, personas ou skills. Não há ferramenta autoconcedida a agentes.

O perfil Simulação, o seletor routing.choose e a serialização providers.encode são reutilizados. O diário PostgreSQL mantém os jobs, as reservas e os bytes em base64. Após interrupção, o autor retoma o job em fila. O número da tentativa impede liquidar uma execução obsoleta. A assinatura usa a etapa 41 e receptor HTTP em loopback. O filtro de termos e padrões é limitado a dados de ensaio. A revisão humana continua obrigatória.

Após aguardar a API ficar saudável durante a reconstrução, ensaio 7173c1 passou nas cinco modalidades, cancelamento, retomada, recusa de orçamento, cota, provedor inativo, classificação restrita, contato pessoal e moderação. A alternativa autorizada recebeu os pedidos. Cinco callbacks 202. Exportação sem aprovação e tentativa de Boreal recusadas. Dez créditos simulados liquidados e zero reservado. Verificados bytes determinísticos e SHA-256 de texto, SVG, animação SVG, WAV e vetor JSON. São ativos sintéticos, sem inferência de modelo ou verificação de provedor externo. Regressão de webhooks passou inclusive rotação e fila de falhas.

Playwright sim-1797991669866 cadastrou simulador, enfileirou pedido, observou conclusão e recusa de aprovação pela autora. Capturas .local/tmp/tela61-{390,1280}.png sem transbordamento. Sem migração.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python - < tests/gateway61.py
node tests/tela61.mjs
docker exec -i forgeia33-simulation-api-1 python - < tests/webhooks41.py
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.
