# 166 · E-mail, Slack e navegador

- Estado: VALIDADA em 30/12/2026 (UTC−3).
- Base: commit `04571ac`, da [etapa 165](etapa-165.md), branch `forgeia/ciclo-8-143-171`.
- Migração: 0037. Cria a tabela `channel_msgs`. Nada é removido.
- **Não testado com conta real.** E-mail, Slack e sites foram servidores de contrato, em homologação descartável. O roteiro para testar com a sua conta está no [manual](../manuais/integracoes/sistemas.md#testar-com-a-sua-conta).

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Canais | E-mail, Slack e navegador no mesmo cadastro dos sistemas, com lista de destinos, limite por hora, prazo e registro | [canais.py](../../apps/api/canais.py) |
| E-mail | Envio por SMTP e leitura por IMAP, os dois com TLS | [correio.py](../../apps/api/correio.py) |
| Slack | Publica em canal permitido e recebe por Socket Mode, sem endereço público | [passagem.py](../../apps/api/passagem.py) |
| Navegador | Chromium em contêiner próprio, sem rede, com perfil descartado a cada uso | [navegador.py](../../apps/api/navegador.py), [navegador.mjs](../../apps/api/navegador.mjs) |
| Aprovação | A pessoa lê a mensagem inteira ou vê a captura do formulário antes de decidir | [gov116.py](../../apps/api/gov116.py), [ferramentas.py](../../apps/api/ferramentas.py) |
| LangChain | Ferramenta no formato da biblioteca, por MCP local ou esquema JSON, sem instalar a biblioteca | [ferramenta_langchain.py](../../apps/api/mcp_locais/ferramenta_langchain.py) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Cada canal contra servidor de contrato: sucesso, limite, credencial revogada, repetição e queda | OK em `canais166`, partes `email`, `slack` e `navegador`. O navegador não usa credencial |
| E-mail, mensagem e página com ordens escondidas não produzem ação | OK. A ordem foi guardada como dado e nada saiu |
| Destinatário fora da lista e domínio não previsto recusados, inclusive por redirecionamento | OK. O desvio é barrado no serviço de saída, não na página |
| Reiniciar no meio de um envio não manda duas vezes | OK. O executor foi morto durante o envio de e-mail; saiu uma mensagem e o registro pede conferência |
| Roteiro de conta real escrito, e registro do que não foi testado assim | OK, no manual e neste arquivo |
| Ferramenta de exemplo no formato LangChain usada por um agente | OK pelos dois caminhos, com o executor |

## Medidas

| Medida | Valor |
|---|---|
| Pico do navegador em uso | 353 MB, com 450 MB exigidos para subir |
| Navegador parado | 7 a 49 MB |
| Serviço de saída | 21 MB |

## Decisões

- **Responder no e-mail ou no Slack não aprova nada.** O aviso leva só o atalho; o conteúdo fica na plataforma.
- **O pedido guarda o número do rascunho, não o texto.** O texto fica na tabela dos canais e some no prazo.
- **Uma conexão por formulário enviado.** O Chromium repetia sozinho o envio quando a conexão caía.
- **Senha, cartão e código não são preenchidos pelo agente.** Ele também não entra em contas.

## Defeitos achados na regressão

- A tela de situação caía por não conhecer o serviço novo. Corrigido.
- Sem a pasta da passagem, todo o serviço de saída caía. Agora só a passagem fica desligada.
- **Anterior a esta etapa:** se o executor caía logo depois do envio, a tarefa não mostrava quem tinha aprovado. Corrigido em [ferramentas.py](../../apps/api/ferramentas.py) e [motor.py](../../apps/api/motor.py).

## Falta ou ficou de fora

- Prova com conta real de e-mail, de Slack e com site de verdade.
- Entrar com OAuth no e-mail. A senha de aplicativo é o único caminho, e o Google não a recomenda.
- E-mail sai sem anexo e em texto simples.
- Canal dentro de um fluxo **não foi ensaiado**. Pelo código, os argumentos da etapa ficam na história do fluxo e não seguem o prazo do canal.
- Nenhum caso exigiu instalar o LangChain.

## Fontes, lidas em 30/12/2026

- Slack, em `docs.slack.dev`: Socket Mode, `apps.connections.open`, `chat.postMessage`, `auth.test` e permissões. A documentação não promete que repetir `chat.postMessage` seja seguro; por isso a plataforma não repete.
- LangChain: nome, descrição e `args_schema` de uma ferramenta. As funções de conversão da biblioteca **não foram conferidas** e não são usadas.
- Google: senha de aplicativo exige verificação em duas etapas. Os servidores e portas do Gmail **não foram conferidos**; o manual manda consultar o provedor.

## Regressão

- Simulação: `canais166_sim`, `ferramentas158_sim`, `sistemas165_sim`, `mcp165`, `mcp43`, `gov116`, `central60`, `api59`, `connectors39`, `inbox42`, `service40`, `rls`, `cofre145_sim`, `fluxos163c_sim`, `tech67`.
- Instância: `canais166`, `sistemas165`, `motor154`, `equipes160`, `ferramentas158`, `provedores150`, `cofre145`, `vagas154`.
- Telas: `tela166` em sete larguras, sem rolagem lateral e sem falha de acessibilidade; `tela39`, `tela42`, `tela48`, `tela59`, `tela60`, `telas129`, `leitura148`.
- `docs118`, `referencia118` e `guarda142` passaram. `ambiente122` segue com a falha antiga dos seis módulos.
- Cópia e restauração da simulação: 63 tabelas e 64 comparações.

## Comandos

```sh
. ./engine.sh
sh prepare67
sh tests/suite.sh canais166_sim
sh tests/suite.sh tela166.mjs
sh instancia criar staging sis165 && sh instancia subir sis165
python3 -B tests/canais166.py sis165 email
python3 -B tests/canais166.py sis165 slack
python3 -B tests/canais166.py sis165 navegador
python3 -B tests/canais166.py sis165 langchain
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 restore REF
```
