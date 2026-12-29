# 166 · Integrações: Slack, e-mail, navegador e LangChain

Fase 5 · Depende de: 165 · Pedido 16

## Objetivo

Receber e enviar por canais de pessoas e operar páginas, com controle do que entra e do que sai.

## Ponto de partida

- `mail44.py` e `mail_transport44.py` falam com um servidor de ensaio. `notify45.py` tem canais e preferências. Slack não existe. O Chromium está em `tools67`, sem rede.

## Ordem

Faça **e-mail, Slack, navegador e LangChain**, nesta ordem, uma por vez, com a regra comum da etapa 165.

## Construir

1. **E-mail**: envio por SMTP e leitura por IMAP, com TLS, conta e senha de aplicativo no cofre. Destinatários e domínios permitidos, limite por hora, rascunho antes do envio e aprovação por padrão. Mensagem recebida é dado não confiável, sem abrir ligação ou anexo ativo.
2. **Slack**: aplicativo do próprio usuário, com as permissões mínimas, conferidas na documentação oficial. Escrever em canal permitido, ler só onde for convidado e receber evento. Como o portal fica em 127.0.0.1, prefira o modo que não exige endereço público, se a documentação confirmar.
3. **Aprovar por canal externo não vale.** A mensagem leva um atalho para a plataforma, onde a pessoa entra e decide.
4. **Navegador**: Chromium em contêiner próprio, com saída só para os domínios da tarefa, perfil descartável e sem senha guardada. Abrir, ler, preencher, clicar, capturar e baixar para a quarentena. Envio de formulário, compra, aceite de termo e entrada em conta pedem pessoa, com a captura do que será feito. Respeite as regras do site e não contorne bloqueio nem verificação humana.
5. **LangChain** sem instalar a biblioteca: aceite ferramentas desse ecossistema quando expostas por MCP ou descritas por esquema JSON. Escreva o guia e um exemplo. Se um caso real exigir a biblioteca, apresente o motivo ao usuário e deixe pendente.
6. **Registro por canal**: o que o agente leu, enviou, para quem, com qual aprovação, sem guardar conteúdo além do prazo definido.
7. **Simulação**: canal interceptado, com as mesmas telas.

## Pronto quando

- Cada canal passa contra um servidor de contrato local, com sucesso, limite, credencial revogada, repetição e queda.
- Um e-mail, uma mensagem e uma página com ordens escondidas não produzem ação.
- Envio para destinatário fora da lista e navegação para domínio não previsto são recusados, inclusive por redirecionamento.
- Reiniciar no meio de um envio não manda duas vezes.
- O roteiro para testar com conta real do usuário está escrito, e o registro diz o que não foi testado assim.
- Uma ferramenta de exemplo no formato do ecossistema LangChain é usada por um agente.

## Commit

`feat(integracoes): [166] ligar e-mail, Slack e navegador com aprovação`
