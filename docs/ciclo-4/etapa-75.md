# 75 · Operações

Base 9e6e7fe05e2001962ec9d3635dc48f2506610629 conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: admin, Admin, ops75, OpsKit e teste ops75.

## Operação, evidências e roteiro para a etapa 80

No perfil local, Administração → Kit de Operações. Lia prepara e avalia, Ana cria o agente. Em Personas e kits, Lia submete, Ana aprova e Davi ativa. Ana atribui o kit à persona e a persona ao agente. Sem integração externa ativa.

Atribuir o kit também a Ivo e vinculá-lo ao agente de QA. O componente compartilhado AreaKit e area_kit aceitam essa segunda persona. Nina usa simular75 para process-doc, incident-response, runbook, status-report, internal-comms e xlsx. Lia abre um incidente, solicita a revisão do comunicado, Carla simula POP e retorno com Ivo, Lia gera relatório e Ana aprova o pós-mortem.

Exercício sim75-3b7e276bd3cd. Triagem humana registrada em inbox42 e diagnóstico pela função analyze de support51, com identificador de evidência e execução falsa. A etapa 62 substituiu ticket por chamado. POP com três verificações e fila em quatro passos, isolada duas vezes e normal nas duas últimas conferências. Linha do tempo com cinco registros. Antes da aprovação, uma ocorrência da fonte simulada e zero aprovadas. Planilha 66 com duas horas estimadas por ocorrência, sem alegar medição de duração. Autoria impedida de executar e aprovar, correção automática recusada. Boreal sem incidentes de Aurora. Telas de Operações e Finanças passaram em 390 e 1280 px. Conferidos indicadores, risco e botão de download no celular. Não foi acionada infraestrutura nem notificação real.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
cat tests/area_kit.py tests/ops75.py | docker exec -i forgeia33-simulation-api-1 python -B -u - 'Kit de Operações'
node tests/tela-area.mjs 75 'Operações' 'Abrir controle' 'Baixar controle'
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.
