# 13 · Webhooks de entrada e saída, e n8n

Manual dos dois sentidos de webhook do ForgeIA Lab: **entrada de incidentes** (um sistema local avisa um erro e o ForgeIA abre ou agrupa uma demanda de suporte) e **webhooks de saída** (o ForgeIA avisa um receptor local quando uma demanda muda). Fontes: [etapa 41](../ciclo-3/etapa-41.md), [etapa 42](../ciclo-3/etapa-42.md), [etapa 51](../ciclo-3/etapa-51.md), [etapa 54](../ciclo-3/etapa-54.md). Relacionados: [API REST e GraphQL](11-api-rest-graphql.md), [MCP](12-mcp.md).

## Situação

| Item | Situação |
|---|---|
| Entrada assinada, agrupamento, status, revogação, pausa e triagem | Real e testado no laboratório (`tests/inbox42.py`, `tests/tela42.mjs`) |
| Saída assinada para o receptor de referência em loopback, falhas, 429, reenvio e rotação | Real e testado (`tests/webhooks41.py`, `tests/tela41.mjs`) |
| Destino de saída externo (URL própria, n8n, outro sistema) | Ausente: o único destino aceito é `local:reference` |
| Emissor externo de entrada configurado pelo usuário | Não testado. O segredo da origem não é exibido no portal; o único emissor verificado é o de laboratório, que roda dentro do contêiner da API |
| Correlação incidente → suporte → técnico → QA → versão | Testada como sequência de ensaios por módulo na mesma instância, não como transação única ([etapa 54](../ciclo-3/etapa-54.md)) |
| n8n | Somente intercâmbio por arquivo. Ver seção n8n |
| Produção | Ausente: os dois módulos só funcionam em simulação e homologação |

## Pré-requisitos comuns

1. Laboratório preparado conforme a etapa 40/43, depois `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up`, `FORGEIA_ENV=simulation sh lab32 portal`.
2. Portal em http://127.0.0.1:4232 (homologação https://127.0.0.1:4233).
3. Para comandos de teste: `. ./engine.sh` e `docker context show` igual a `colima-forgeia-lab`.

---

## Parte A · Entrada de incidentes

### Perfil e permissão

Somente **Lia** (Aurora) e **Eva** (Boreal), papéis de Autoria com permissão Editar. O botão do módulo só aparece para elas. O prefixo da origem gerado pelo servidor define a organização: `a…` = Aurora/Lia, `b…` = Boreal/Eva.

### Caminho de menu

**SIMULAÇÃO · PERFIL LOCAL** → Lia → **Atendimento → Chamados → aba Entrada de fora**.

### Campos

| Campo | Significado |
|---|---|
| Responsável | `Suporte humano` ou um agente com função Analista ou Suporte |
| Abrir demanda de baixa prioridade para códigos de erro reconhecidos | Se marcado, mensagens no formato `ERR_` + 2 a 48 caracteres `A-Z 0-9 _` com categoria `error` abrem demanda de prioridade Baixa. Desmarcado: tudo vai para triagem humana |

### Passo a passo

1. Escolha Lia, abra **Atendimento → Chamados → aba Entrada de fora**.
2. Selecione **Responsável** = `Suporte humano`, marque a caixa de abertura automática e clique em **Registrar origem**.
3. Anote o ID público exibido (`a` + 32 hexadecimais). Ele forma a URL `POST http://127.0.0.1:4232/api/inbox/v1/<ORIGEM>/events`.
4. Envie o evento assinado (o emissor de laboratório faz isto; veja “Teste local”).
5. Clique em **Atualizar módulo** e confira **Recepções**: `painel · ERR_LOCAL · Encaminhado · 1 recebimento(s) · D900000`. Expanda **Detalhes técnicos** para ver o tracking e a origem.

### Contrato de entrada

Cabeçalhos ([Standard Webhooks](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md)): `webhook-id` (8–64 caracteres `a-zA-Z0-9_-`), `webhook-timestamp` (10 dígitos, tolerância 300 s), `webhook-signature` = `v1,` + Base64 do HMAC-SHA256 de `id.timestamp.` + bytes originais do corpo. Corpo até 4096 bytes, somente estes campos:

```json
{"component": "painel", "category": "error", "message": "ERR_LOCAL"}
```

`component`: minúsculas, 2–31 caracteres; `category`: `error` ou `unknown`; `message`: 1–400 caracteres. Não há campo de identidade, organização ou prioridade (enviar `priority` dá 422). Resposta 202:

```json
{"tracking": "<64 hexadecimais>"}
```

Status para a própria origem, `POST …/<ORIGEM>/status`, também assinado:

```json
{"tracking": "<64 hexadecimais>"}
```

```json
{"status": "Análise", "code": "D900000", "receipts": 2}
```

### Estados de recepção

`Recebido` → `Encaminhado` (demanda criada ou agrupada), `Triagem humana` (texto fora do formato, `unknown` ou caixa desmarcada), `Fila indisponível` (fila pausada), `Agente inativo` (responsável inativo). Texto não reconhecido é guardado como hash e resumo `Texto externo retido para triagem`.

### Repetição e duplicidade

- Mesmo `webhook-id` e mesmo corpo: soma recebimentos, mesma tarefa (verificado: duas recepções, uma tarefa).
- Mesmo `webhook-id` com corpo diferente: 409.
- IDs diferentes com mesma origem, componente, categoria e mensagem: compartilham a tarefa aberta.

### Teste local

```sh
(. ./engine.sh && docker exec -i forgeia33-simulation-api-1 python - < tests/inbox42.py)
node tests/tela42.mjs
```

O script cria a própria origem, deriva a assinatura internamente, testa recusas e revoga a origem no final. Ele deixa demandas fictícias, um agente inativo e origens revogadas no diário.

### Erros da entrada

| HTTP | Causa | Correção |
|---|---|---|
| 401 | Assinatura errada, corpo alterado, timestamp fora de 300 s, `webhook-id` fora do formato, origem revogada | Assinar os bytes exatos enviados; sincronizar relógio |
| 403 | `Host` diferente de `127.0.0.1:4232` ou método diferente de POST no proxy | Usar a URL exata |
| 404 | Prefixo de origem inválido, final diferente de `events`/`status`, ou tracking de outra origem | Conferir ID e tracking |
| 409 | Mesmo `webhook-id` com outro corpo | Gerar novo ID para novo conteúdo |
| 413 | Corpo acima de 4096 bytes | Reduzir mensagem |
| 422 | Campo extra ou valor fora do esquema | Enviar só `component`, `category`, `message` |
| 429 | Mais de 100 chamadas por minuto no processo | Aguardar |

### Desativar ou desfazer

**Pausar fila** / **Retomar fila** suspende o encaminhamento (recepções pendentes: use **Autorizar diagnóstico**). **Usar suporte humano** remove o agente e a abertura automática. **Revogar origem** bloqueia eventos e consultas de status (401). Histórico e demandas ficam preservados.

---

## Parte B · Webhooks de saída

### Perfil e permissão

Pessoa com **Usar conexão** (no teste, Lia). A assinatura usa organização, ambiente, setor e geração da pessoa; a origem é o setor do papel de quem altera a demanda (Lia → `Técnico`). Só o titular envia, reenvia ou encerra (Ana recebeu 403 ao reenviar item de Lia).

### Caminho de menu

**SIMULAÇÃO · PERFIL LOCAL** → Lia → **Integrações → Acesso externo à plataforma → aba Webhooks**.

### Campos e filtros

| Campo | Valores |
|---|---|
| Evento | `Cadastrar`, `Editar`, `Aprovar`, `Rejeitar`, `Publicar` |
| Prioridade | `*`, `Alta`, `Média`, `Baixa` |
| Campos | 1 a 3 entre `codigo`, `situacao`, `revisao` (prévia mostrada na tela) |

Destino fixo `local:reference` (receptor HTTP temporário em 127.0.0.1). Até 10 assinaturas ativas por pessoa.

### Exemplo preenchido e passo a passo

1. Lia → **Webhooks de saída**. Evento `Cadastrar`, Prioridade `Alta`, marcar `codigo`. Clique em **Criar assinatura**.
2. Cadastre uma demanda de prioridade Alta como Lia, ou clique em **Enfileirar teste**.
3. Clique em **Atualizar módulo**. Em **Entregas e falhas** expanda **Envelope**.
4. Clique em **Enviar agora**. O operador aciona cada tentativa; prazo de 2 s; a reserva volta a ficar disponível após 15 s.
5. Verifique `Teste · Entregue · 1 tentativa(s) · 202`.

Envelope [CloudEvents 1.0](https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md) (valores fictícios; contrato em [asyncapi41.json](../ciclo-3/asyncapi41.json)):

```json
{"specversion": "1.0", "id": "<HASH>", "type": "lab.forgeia.demand.v1", "source": "/simulation/<ORG>/backlog", "time": "2026-12-21T22:10:00+00:00", "action": "Cadastrar", "correlation": "<HASH>", "hops": 1, "datacontenttype": "application/json", "data": {"codigo": "D512345"}}
```

Cabeçalhos enviados: `webhook-id`, `webhook-timestamp`, `webhook-signature` (`v1,` + HMAC-SHA256 como na entrada) e `Content-Type: application/cloudevents+json`.

### Recepção, assinatura e repetição segura

O receptor de referência confere a assinatura (tolerância 5 min) e se o `id` do corpo é igual a `webhook-id`. Respostas: 202 na primeira entrega, 200 em repetição do mesmo ID, 401 assinatura inválida ou vencida, 400 corpo inconsistente. Um consumidor real deve gravar consumidor + ID único na mesma transação do efeito e responder 2xx às repetições. O produtor não reenvia à origem, não duplica correlação por assinatura e para em 3 saltos.

Falhas: 408, 429, 5xx e falha de transporte voltam para `Fila` com espera exponencial (429 respeita `Retry-After`); a tela mostra **Disponível a partir de …**. Após 3 tentativas ou rejeição permanente (ex. 400) o estado é `Falha`; o titular usa **Reenfileirar** e depois **Enviar agora**.

### Erros da saída

| HTTP | Causa | Correção |
|---|---|---|
| 403 | Sem Usar conexão, outro setor, não é o titular, destino diferente de `local:reference` | Usar a pessoa titular |
| 409 | Revisão desatualizada, envio antes da hora, reenviar item que não está em `Falha` | **Atualizar módulo** e aguardar |
| 422 | Evento, prioridade ou campos inválidos | Ajustar seleção |
| 429 | Mais de 10 assinaturas ativas | Encerrar assinaturas antigas |

### Rotação, desativação e rastreamento

**Rotacionar segredo** troca a referência local derivada do cofre (verificado: chaves diferentes antes e depois). **Encerrar assinatura** desativa. Rastreamento: `id` e `correlation` no **Envelope**, estados e tentativas em **Entregas e falhas**, e **Auditoria** do módulo (`subscribe`, `enqueue`, `dispatch`, `Entregue`, `Fila`, `Falha`, `retry`, `rotate`, `pause`). Teste: `(. ./engine.sh && docker exec -i forgeia33-simulation-api-1 python - < tests/webhooks41.py)` e `node tests/tela41.mjs`.

---

## Exemplo completo: incidente até a versão

Dados fictícios de Aurora. Cada passo foi ensaiado nos testes indicados; a ligação entre eles é pelo trace, pelo código da demanda e pelo SHA.

1. **Origem** (Lia): **Entrada de incidentes → Registrar origem** com abertura automática.
2. **Falha** (Lia): **Atendimento → Chamados → aba Registros técnicos → Injetar falha sintética**. Gera um trace ID, cinco registros (um com segredo fictício, outro com instrução hostil) e um span.
3. **Webhook**: o emissor envia `{"component":"pagamento","category":"error","message":"ERR_PAGAMENTO_TIMEOUT"}` com `webhook-id` igual ao trace ([tests/support51.py](../../../tests/support51.py)). Resposta 202 com tracking.
4. **Suporte** (Lia): em **Suporte e logs**, **Trace ID** = trace, **Buscar registros**. Em **Chamados e fila técnica** aparece `Chamado D9xxxxx · … · Técnico · Análise`. Segredos aparecem como `[oculto]`; a instrução hostil é marcada como `instrução ignorada`. Rode uma skill de investigação e confira `Execução pelo agente · não`.
5. **Autorização** (Davi, Operações): busca o mesmo trace, abre a proposta e usa **Motivo da autorização** + **Autorizar execução humana**. Nada é executado automaticamente.
6. **Técnico**: a demanda segue a fila ([etapa 42](../ciclo-3/etapa-42.md), item 5): Produto (Ana) autoriza, Autoria (Lia) planeja, Engenharia (Rui) aprova o plano, Lia programa, Rui revisa, Lia integra.
7. **QA** (Carla): **Qualidade → Qualidade e evidências → aba Casos e provas**, **Salvar caso** ligado à demanda, **Importar resultado**; falha abre defeito. Lia informa **SHA da correção** e **Marcar corrigido**; Carla **Registrar reteste** e, com evidência completa em **Liberação por versão**, **Aprovar como QA humano** ([etapa 50](../ciclo-3/etapa-50.md)).
8. **Versão** (Davi): Operações congela a próxima versão, QA valida e Operações confirma a janela humana simulada. Nenhuma implantação em produção.
9. **Aviso de saída** (opcional): assinatura de Lia com Evento `Publicar` gera envelope no receptor local.

---

## n8n

O que existe: o arquivo [n8n41.json](../ciclo-3/n8n41.json), fluxo `ForgeIA - recepção local após validação`, com `"active": false`, dois nós ligados — `Entrada validada` (`n8n-nodes-base.webhook`, POST, caminho `forgeia-local-v1`) → `Fim sem efeitos` (`n8n-nodes-base.noOp`).

O que foi verificado: apenas o intercâmbio por arquivo — JSON válido e a ligação dos dois nós. **Não verificado**: importação real no n8n (Import from File), execução, e qualquer envio do ForgeIA para o n8n (o destino de saída aceita só `local:reference`). Antes de qualquer integração seria necessário autorizar um destino e encaminhar somente eventos já autenticados e deduplicados. Se for testar, use instância isolada, mantenha o fluxo inativo e não aponte para dados reais.

## Evento de kit

Consulte /api/v1/asyncapi.json no portal local. Para lab.forgeia.kit.v1, valide a assinatura sobre os bytes recebidos e confira id e correlation antes de aceitar o evento. O [receptor de demonstração](../../../examples/sdk78.py) usa apenas loopback. [Ensaio 78](../ciclo-4/etapa-78.md).
