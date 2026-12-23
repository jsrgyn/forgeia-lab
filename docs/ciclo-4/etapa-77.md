# 77 · Direção

Base 7fb46f1884aca951e7622f6adcdac1526fe6bfc9 conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: admin, Admin, ceo77, DirectionKit e teste ceo77.

## Operação, evidências e roteiro para a etapa 80

No perfil local, Administração → Kit de Direção. Lia prepara e avalia, Ana cria o agente. Em Personas e kits, Lia submete, Ana aprova e Davi ativa. Ana atribui o kit à persona e a persona ao agente. Sem integração externa ativa.

Helena usa planejamento-trimestral e planejar77. Lia escolhe trimestre de 2027 e orçamento, abre as evidências e baixa JSON. Ana seleciona cenário com motivo. A leitura agrega os últimos estados por registro do projeto e ambiente. O plano congela a base de metas cumulativas e os cenários de 60%, 80% e 95%. Prioridade por volume de pendências, capacidade configurada e créditos simulados de tarefas concluídas. Corrigido filtro que confundia provedores com tarefas. Sem decisão pelo agente.

Plano 246fb08399, 2027-T1, orçamento R$ 25.000, reserva base R$ 5.000, três OKRs e nove áreas com evidências. Capacidade 228, consumo 25 créditos. As 466 linhas de origem permaneceram idênticas antes e depois da geração e da decisão. Autoria, motivo vazio e decisão repetida recusados, Boreal sem planos de Aurora. Cenários, link e decisão legíveis em 390 px, teste também aprovado em 1280 px.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
cat tests/area_kit.py tests/ceo77.py | docker exec -i forgeia33-simulation-api-1 python -B -u - 'Kit de Direção'
node tests/tela-area.mjs 77 'Direção' '' 'Baixar relatório de diretoria'
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.
