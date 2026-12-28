# Etapa 57 — Personas, skills e kits de ferramentas

Estado: VALIDADA (ver progresso.md). Base: 6ca189a (etapa 56).

## Requisitos e como foram atendidos

| Requisito | Entrega |
|---|---|
| Separar Persona, Skill, Ferramenta e Kit | apps/api/kits57.py: cinco tipos versionados (área, persona, skill, ferramenta, kit). Persona tem papel, área, tom, responsabilidades, limites, critério de excelência, revisor (outra persona) e responsável humano. Skill tem instruções, entradas, saídas, exemplos e testes. Ferramenta tem esquema JSON de entrada e saída (validado com Draft 2020-12), classe de risco (leitura, escrita local, efeito externo), executor, escopos, limites, custo, origem e licença. Kit reúne skills e ferramentas ativas de uma área |
| Kit → persona → agente com herança | Atribuição de persona a agente (roster) e de kit a persona por escopo organização, setor ou projeto, modo conceder ou negar |
| Sobreposição explícita e resolução determinística | Ordem fixa: organização < setor < projeto e, dentro do escopo, número de sequência do diário. O escopo mais específico vence; negar remove o kit |
| Reaproveitar sem quebrar contratos | Estado em admin_log por snapshots (sem tabela nova). Ferramentas publicadas na Biblioteca (etapa 15) são importadas em rascunho pela migração. skills.py, roster e catálogo seguem intactos. API v1 ganhou os recursos `kits` e `permissions`; MCP ganhou a visão `permissoes`, sem mudar recursos anteriores |
| 10 áreas com personas do CATALOGO em rascunho | Migração `c4-57`: Programação/Téo, Design/Lia, Marketing/Rui, Social & Conteúdo/Bia, Vendas/Caio, Dados/Vera, Finanças/Otávio, Operações/Nina, Jurídico/Dora, Direção/Helena. Personas em Rascunho |
| Ciclo de vida com aprovador distinto | Rascunho → Em revisão → Aprovado → Ativo → Suspenso → Revogado. Só o autor envia; aprovar e ativar exigem pessoa diferente do autor e permissão Autorizar ferramenta ou Aprovar entrega. Suspender e revogar exigem motivo. Editar cria nova versão em Rascunho. Skill só vai para revisão se os testes passarem contra os exemplos |
| Agente nunca concede ferramenta a si mesmo | Todas as operações exigem pessoa do laboratório com permissão no servidor; agentes não têm sessão de escrita neste módulo |
| Tela de comparar versões, permissões efetivas e simulação | apps/web/Kits.jsx (Administração → Personas e kits). A simulação valida a entrada contra o esquema e responde `effect: nenhum` com saída de exemplo e aviso de confirmação quando o risco não é leitura |
| Ponto único de autorização | `kits57.authorize(c, org, project, agent, tool)` recusa com motivo: agente fora da organização, ferramenta fora da organização, ferramenta não ativa, sem persona ativa, kit suspenso, ferramenta fora do kit |
| Flag e migração reversível | Interruptor `flag` por organização e ambiente: ligado por padrão só em simulation; staging e production desligados (operações recusadas com 403, dados preservados). `migrate` e `rollback` (revoga os itens criados; recusa se algum já avançou no ciclo de vida) |

## Arquivos alterados

- apps/api/kits57.py (novo): modelo, ciclo de vida, resolução e autorização.
- apps/api/admin.py: despacho da área Personas e kits.
- apps/api/service40.py: recursos `kits` e `permissions` na API v1 (REST e GraphQL).
- apps/api/assistant43.py: visão `permissoes` no MCP.
- apps/web/Kits.jsx (novo) e apps/web/Admin.jsx: painel responsivo.
- tests/kits57.py, tests/migracao57.py, tests/migracao57.sh, tests/tela57.mjs (novos).
- tests/tela50.mjs: reteste escolhe a execução v2 mais recente (correção de fragilidade com SHA repetido).

## Testes reais e resultados (simulação, 2026-12-22)

| Teste | Comando | Resultado |
|---|---|---|
| Servidor: criação, aprovação distinta, recusas, sobreposição, versões, paridade tela/API/MCP | `. ./engine.sh && docker exec -i forgeia33-simulation-api-1 python - < tests/kits57.py` | OK. Lia é a autora, Ana aprova e Davi ativa, e a autoaprovação é recusada com 403. Ferramenta fora do kit, kit suspenso e agente ou ferramenta de outra organização (Boreal) são recusados com 403. Sobreposição por setor confirmada. Mesmas permissões na tela (manage), na API v1 e no MCP: `['ler-briefing-8f6d36']` |
| Migração e retorno em banco descartável | `sh tests/migracao57.sh` | OK. Cópia por pg_dumpall em Postgres sem rede e com dados em tmpfs. Migração criou 20 itens (10 áreas e 10 personas). Migração dupla recusada com 409; reversão por Eva (sem Estrutura) recusada com 403. Reversão revogou 20 itens e deixou 0 personas ativas; a reaplicação criou 20 itens. Banco descartado e simulação inalterada (migração Boreal na simulação continua `None`) |
| Tela 390 px e 1280 px | `node tests/tela57.mjs` | OK. Ana atribui a persona do ensaio a Maria pela tela. As permissões efetivas mostram `ler-briefing-8f6d36`. A atribuição é removida e aparece "Sem persona ativa". Sem rolagem horizontal. Capturas em .local/tmp/tela57-390.png e tela57-1280.png |
| Regressão do ciclo 3 | `sh tests/ensaio54.sh` | ver "Regressão" abaixo |

### Correções feitas durante a validação

- Retomar passou a dispensar motivo; motivo continua obrigatório para suspender e revogar. Na tela, Suspender só é habilitado com motivo.
- `effective()` passou a devolver sempre o mesmo formato (`agent_name`, `tool_names`), também para agente sem persona. Antes, a API v1 de `permissions` respondia 422.
- A limpeza do tests/kits57.py remove só a atribuição agente → persona e preserva o kit da persona, que o tela57 usa.

## Simulações e restrições

- A simulação de chamada é só contrato: não executa a ferramenta. Executores API (59), MCP (60) e gateway (61) são rótulos até essas etapas.
- Nenhuma integração externa foi usada. Nível alcançado: **contrato local**. Nada foi validado com serviço real.
- Personas são papéis fictícios e não pessoas do laboratório. Responsável humano e aprovadores são pessoas do laboratório (Ana, Davi, Bia…).

## Regressão

`sh tests/ensaio54.sh` (57 itens do ciclo 3), registro .local/share/33/ensaio54/20261222T020828.tsv: 54 OK e 3 falhas, todas explicadas e corrigidas:

- `base/mesma-imagem` e `base/perfis`: homologação e produção ainda rodavam a imagem anterior. Depois de `FORGEIA_ENV=staging sh lab32 up` e `FORGEIA_ENV=production sh lab32 up`, `sh tests/ensaio54.sh base` deu 8/8 OK (20261222T032258.tsv).
- `ui/tela50`: fragilidade do teste com SHA repetido. O reteste escolhia a primeira execução do SHA (`index:0`), que podia ser uma v1 de ensaio anterior. O defeito foi reaberto e ficou aberto. A correção em tests/tela50.mjs escolhe a execução v2 mais recente. O defeito remanescente foi fechado pelo fluxo normal (Lia corrigiu, Carla retestou com a execução v2). `node tests/tela50.mjs` deu OK, e não restou nenhum defeito aberto.

Após as correções, os 57 itens estão OK. Flag conferida em leitura: homologação `enabled=False`, produção `enabled=False`, simulação `enabled=True`.

## Desfazer

1. Na tela ou por API: `flag` com `enabled: false` desliga o módulo sem apagar dados, e `rollback` revoga os itens da migração.
2. Código: `git revert` do commit da etapa 57, depois `sh lab32 build` e `FORGEIA_ENV=<perfil> sh lab32 up` em cada perfil. Os snapshots em admin_log permanecem e são ignorados pelo código anterior.

## Para a etapa 80

- Configuração: nenhuma. O módulo vem ligado na simulação. Em homologação e produção, quem tem a permissão Acesso liga pelo botão "Ativar módulo".
- Uso: Administração → Personas e kits.
  1. Aplicar a migração (permissão Estrutura).
  2. Criar a ferramenta, a skill e o kit; o autor envia para revisão.
  3. Outra pessoa aprova e ativa.
  4. Atribuir o kit à persona e a persona ao agente.
  5. Conferir as permissões efetivas e simular a chamada.
- Personas afetadas: as 10 do catálogo, em rascunho. Skills e ferramentas afetadas: as ferramentas publicadas na Biblioteca são importadas em rascunho (0 na simulação atual); as fictícias de ensaio têm nomes `ler-briefing-*`, `salvar-rascunho-*`, `sem-teste-*` e `titulos-*`.
