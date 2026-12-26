# 09 · Comunicação

Manual de contas de e-mail, modelos de mensagem e preferências de notificação (Web Push, SMS, WhatsApp, Equipe, Interna). Conectores de dados e serviços ficam em [08 · Ferramentas e conexões](08-ferramentas-conexoes.md); a fábrica animada em [10 · Fábrica animada](10-fabrica-animada.md).

> **Push de notificação ≠ git push.** Neste manual, “push” é **Web Push**, um aviso ao navegador (aqui apenas simulado). **git push** é o envio de commits a um repositório e só existe para um repositório bare local, descrito em [08 §3](08-ferramentas-conexoes.md#3-serviços-e-git-glpi-trello-wiki-ads-github-forgejo-git) e na [etapa 46](../ciclo-3/etapa-46.md). Nenhum dos dois sai do laboratório.

## Situação

| Recurso | Situação | Evidência |
|---|---|---|
| SMTP, IMAP, POP3 (TLS) | **Real e testado no laboratório** contra servidor temporário em loopback; nenhum provedor externo | [etapa 44](../ciclo-3/etapa-44.md), `mail_transport44.py` |
| Gmail (API e XOAUTH2) | **Simulado**: tokens sintéticos, contrato local; sem consentimento OAuth real | [etapa 44](../ciclo-3/etapa-44.md) |
| Modelos, prévia e rota por evento | Real no laboratório | `tests/mail44.py`, `tests/tela44.mjs` |
| Interna (histórico do portal) | Real no laboratório | [etapa 45](../ciclo-3/etapa-45.md) |
| E-mail como canal de notificação | Simulado (envelope fictício); envio SMTP testado à parte na 44 | [etapa 45](../ciclo-3/etapa-45.md) |
| Web Push | **Simulado**. Não há service worker nem pedido de permissão do navegador no código | `notify45.py`, `apps/web` |
| SMS | **Simulado** (contrato no formato Twilio: To, From, Body) | [etapa 45](../ciclo-3/etapa-45.md) |
| WhatsApp Business | **Simulado**; aprovação de modelo e estados simulados | [etapa 45](../ciclo-3/etapa-45.md) |
| Equipe | **Simulado** (campo `text` no formato de webhook Slack) | [etapa 45](../ciclo-3/etapa-45.md) |
| Telegram, Microsoft Teams, ligação de voz | **Ausentes** | busca no código sem ocorrência |
| Dependente de plano | Contas comerciais de SMS/WhatsApp e projeto Google com Gmail API — nenhuma usada | — |
| Agendamento automático | **Ausente**. O operador aciona o processamento | [etapa 45](../ciclo-3/etapa-45.md) |

Produção recusa os dois módulos. Decisão geral na [etapa 54](../ciclo-3/etapa-54.md#decisão-de-prontidão).

## Pré-requisitos

1. Pilha de simulação ativa (`FORGEIA_ENV=simulation sh lab32 up` e `... portal`), conforme a [etapa 54](../ciclo-3/etapa-54.md#guia-de-operação).
2. Portal http://127.0.0.1:4232, seletor **SIMULAÇÃO · PERFIL LOCAL**.
3. Endereços somente fictícios `@example.invalid`.

---

## 1. Contas de e-mail

- **Perfil e permissão:** o módulo **E-mail** só aparece para **Ana** (Aurora) e **Bia** (Boreal). Exige **Usar conexão** e **Acesso** em classificação Restrita. Só simulação e homologação.
- **Caminho:** Integrações → Mensagens → aba E-mail.

### Campos

| Campo | Significado | Regra |
|---|---|---|
| Remetente antes de @example.invalid | Alias da conta; o remetente vira `alias@example.invalid` | minúsculas, começa por letra, até 31 caracteres, único |
| Resposta | Endereço de resposta | formato `nome@example.invalid` |
| Setor | Setor dono da conta | QA ou Suporte |
| Leitura | Protocolo de entrada | IMAP, POP3, Gmail ou Desativada |
| Envio | Protocolo de saída | SMTP, Gmail ou Desativado (leitura e envio não podem ficar ambos desativados) |
| Pasta | Caixa lida | INBOX ou Archive (Archive só com IMAP) |
| Intervalo mínimo em minutos | Limita leituras manuais | 1 a 1440, padrão 5 |
| Cota de operações | Total de testes, leituras e entregas | 1 a 100, padrão 20 |

**Exemplo:** `qa-local` · `resposta@example.invalid` · QA · IMAP · SMTP · INBOX · 5 · 20. Segunda conta: `suporte-local` · Suporte · POP3 · Gmail.

### Passo a passo

1. Preencha o formulário e clique em **Adicionar conta**.
2. Em **Conta**, escolha a conta (`setor · remetente`). A linha abaixo mostra `usados/cota · pasta · intervalo`.
3. Clique em **Testar conexão IMAP · leitura** e depois em **Testar conexão SMTP · envio** (rótulo muda conforme o protocolo). O teste resolve localhost, exige destino de loopback, valida certificado TLS e autenticação, **sem enviar mensagem**.
4. **Renovar acesso** troca a referência no cofre e estende a validade de laboratório por 30 minutos.
5. **Ler entrada** busca mensagens do receptor local. Cada mensagem mostra `ID · N em quarentena` (anexos: até 3 de 8 KiB, mensagem até 64 KiB, nunca executados nem baixados).
6. **Encaminhar à triagem** envia a mensagem para **Entrada de incidentes** (visível a Lia e Eva). O texto recebido não executa ações.

## 2. Remetente por evento (rotas)

1. Em **Modelos de mensagem**, escolha **Notificação** (Pedido de aprovação, Devolução, Tarefa pronta, Incidente).
2. **Usar como padrão do setor** define a conta para todos os eventos do setor.
3. **Usar nesta notificação** define a conta só para o evento escolhido. A rota específica tem precedência sobre a padrão.
4. Confira a linha **Rota de entrega · remetente** (ou “Sem conta”).

Os botões só aparecem para contas com envio. Conta desativada bloqueia a rota até reconfigurar.

## 3. Modelos (templates)

- **Campos:** **Idioma** (pt-BR ou en), **Assunto** (1–100 caracteres, sem quebra de linha), **Texto** (até 800), **HTML** (até 1200; só `strong`, `em`, `p`, `br`, sem atributos).
- **Variáveis:** somente `{code}` (ex.: D01) e `{version}` (inteiro positivo). Qualquer outra chave é recusada (“Variável inválida”).
- **Salvar:** **Salvar nova versão** grava revisão +1; versões anteriores ficam no diário.
- **Prévia:** preencha **Demanda** e **Versão da demanda** e clique em **Prévia da versão N**. Aparece remetente, assunto, texto e um quadro **Prévia móvel** isolado. Um link fixo ao portal é acrescentado; decisões continuam exigindo login.

## 4. Entrega controlada

**Testar entrega pela rota** envia apenas para `caixa@example.invalid`, num receptor efêmero local. Confira o campo `sender` no resultado: ele deve ser a conta da rota (ex.: QA por SMTP e Suporte por Gmail têm remetentes distintos).

## Verificar, auditoria e desfazer (e-mail)

- **Auditoria** ao pé do módulo lista conta, rota, modelo, teste, leitura e encaminhamento.
- **Desativar conta** retira a conta das listas; não há exclusão. Versões e trilha permanecem. Para retirar o módulo, voltar às imagens da etapa 43.

| Erro | Causa | Correção |
|---|---|---|
| `409` ao adicionar | Alias repetido ou leitura e envio desativados | Outro alias; ativar ao menos um protocolo |
| `422` | Archive sem IMAP, resposta fora de `@example.invalid` | Ajustar campo |
| `404` em rota/entrega | Conta desativada ou setor sem rota | Definir rota com conta ativa |
| “Variável inválida” | Chave diferente de `{code}`/`{version}` | Corrigir modelo |
| Teste falha por certificado | Certificado local expirado ou destino não loopback | Refazer `lab32 up`; nunca desligar verificação |
| Acesso expirado | Validade de 30 min vencida | **Renovar acesso** |
| `429` | Cota da conta esgotada ou **Ler entrada** antes do intervalo mínimo | Aguardar o intervalo; para cota, nova conta |
| Módulo E-mail ausente | Perfil diferente de Ana/Bia | Trocar de perfil |

---

## 5. Notificações pessoais

- **Perfil e permissão:** qualquer perfil com **Ler** nos projetos habilitados. Cada pessoa vê e configura apenas as próprias preferências e o **Histórico pessoal**.
- **Caminho:** Integrações → Mensagens → aba Meus avisos.

### Campos

| Campo | Significado |
|---|---|
| Evento | Aprovação, Devolução ou Incidente (uma preferência por evento e pessoa) |
| Canal | Interna, E-mail, SMS, WhatsApp, Web Push, Equipe |
| Conta local | Rótulo da conta lógica (minúsculas, padrão `local`) |
| Alternativo autorizado | Canal de escalonamento, diferente do principal, ou Nenhum |
| Severidade | Todas, Alta, Média, Baixa |
| Idioma · Fuso | pt-BR/en · America/Sao_Paulo, UTC, Europe/Lisbon |
| Silêncio a partir da hora · Até a hora | 0–23; valores iguais desativam o silêncio |
| Intervalo em minutos | 1–1440 (padrão 30) |
| Orçamento de tentativas | 0–100 (padrão 10); trocar configuração preserva o consumo |
| Autorizo os canais selecionados | Consentimento (cobre canal e alternativo); vem desmarcado |
| Agrupar em resumo · Lembrar e escalonar aprovações | Opções |

**Exemplo:** Ana · Aprovação · Web Push · `local` · alternativo Interna · Todas · pt-BR · America/Sao_Paulo · 22 a 7 · 30 min · 10 · consentimento, resumo e lembrete marcados.

### Passo a passo

1. Escolha o **Evento**, preencha e marque **Autorizo os canais selecionados**. Clique em **Salvar preferência**.
2. Gere um evento real da fila (ex.: Lia cadastra e especifica uma demanda; Produto deve revisar).
3. Volte à Ana, escolha **Simulador** `normal` e clique em **Processar fila local**.
4. Confira o **Histórico pessoal**: `código · evento · canal · estado · motivo`. Estados: Enviado, Aceito, Entregue, Lido; também Fila, Omitido, Cancelado, Falha, Incerto.
5. Para canal Interna entregue, clique em **Confirmar leitura** (único que recebe Lido).
6. Após o intervalo, processe de novo para emitir o **lembrete**; sem decisão, o seguinte escalona ao alternativo. Aprovar ou devolver na fila cancela avisos pendentes.

### Testes de falha (Simulador)

| Cenário | Efeito |
|---|---|
| falha | Falha definitiva; permite alternativo |
| incerto | Exige conciliação manual; não gera nova tentativa |
| revogada | Só para Web Push: assinatura revogada desativa o consentimento |
| modelo ausente | Só para WhatsApp: falha “Modelo sem aprovação simulada” |

Sem consentimento ou orçamento, o aviso é **Omitido**; em horário de silêncio fica em **Fila**.

### Desfazer

Desmarque **Autorizo os canais selecionados** e salve: avisos em fila são cancelados (“Consentimento revogado”). Auditoria no pé do módulo (somente do próprio perfil).

| Erro | Causa | Correção |
|---|---|---|
| `422` ao salvar | Alternativo igual ao canal, conta fora do padrão, hora > 23 | Ajustar |
| Nada no histórico | Sem preferência para o evento ou sem evento elegível | Salvar preferência e gerar evento |
| “Sem consentimento ou canal permitido” | Consentimento desmarcado ou setor mudou | Marcar e salvar |
| “Orçamento esgotado” | Tentativas acabaram | Aumentar orçamento |
| “Intervalo mínimo” | Processado cedo demais | Aguardar o intervalo |

---

## 6. Web Push em detalhe

- **O que existe:** canal **Web Push** no contrato, com TTL de 300 s e corpo genérico (“Há uma atualização. Consulte o portal.”), sem código de demanda, pessoa ou link. Revogação simulada pelo cenário `revogada`.
- **O que não existe:** o portal **não pede permissão de notificação ao navegador**, não registra service worker, não gera inscrição (endpoint e chaves) e não envia a nenhum serviço de push. Portanto **inscrição, teste real e revogação no navegador não estão disponíveis**.
- **Requisitos reais para uma implementação futura** (não implementados aqui): contexto seguro (HTTPS ou localhost), service worker, permissão concedida pela pessoa no navegador, inscrição no serviço de push do navegador, chaves de servidor e protocolo [RFC 8030](https://www.rfc-editor.org/rfc/rfc8030); homologação de autenticação e callbacks, conforme a [etapa 45](../ciclo-3/etapa-45.md#alcance-por-canal).
- **Diagnóstico no laboratório:** use o Simulador e o Histórico pessoal; o motivo de cada estado aparece na linha.

## 7. WhatsApp, SMS, Equipe, E-mail e Interna

| Canal | Situação | Detalhe |
|---|---|---|
| WhatsApp | Simulado | Modelo `forgeia_aviso` com idioma; sem conta comercial |
| SMS | Simulado | Números de teste fictícios; sem cobrança |
| Equipe | Simulado | Campo `text` de webhook Slack; nada enviado |
| E-mail (notificação) | Simulado | Envelope fictício; envio real só pelo teste da seção 4 |
| Interna | Real no laboratório | Histórico do portal com confirmação de leitura |

Comprovantes de entrega são assinados localmente (mesmo formato dos webhooks da etapa 41).

## Pontos não confirmados

- Estados vindos de fornecedores reais (callbacks) nunca foram recebidos.
- A tela não exibe o conteúdo da carga simulada, apenas o estado; a impressão digital fica no diário.
