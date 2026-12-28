# 46 — Serviços e Git

Base d6683ca90d5774f85a08a3d2ad6957b9a9d64f03. Roteiro no índice. adapters46.py implementa os contratos locais por provedor. admin.py, Admin.jsx e Services.jsx expõem a interface. git46.py é transporte separado para destino file exclusivo. Sem publicação em provedores.

## Operação

1. Preparar conforme 43 e executar `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up` e `FORGEIA_ENV=simulation sh lab32 portal`. Em 127.0.0.1 porta 4232 acessar Administração → Serviços e Git com Usar conexão. Somente simulação e homologação locais.
2. Como Lia selecionar GLPI ou Trello, Consultar contrato, Sincronizar o ID e Registrar retorno. Conferir código na fila. O retorno é um comentário no contrato local sem envio. Buscar revisão 2. Se a tarefa mudou, escolher manter a referência local ou aceitar a marca de atualização externa. A resolução não sobrescreve a ficha. Deduplicação por organização, ambiente, responsável, provedor e ID, com descarte de revisões anteriores e eco ForgeIA.
3. Como Ana consultar Wiki, selecionar manual ou operacao, buscar privado e conferir fonte. Repetir como Lia para verificar a restrição de Acesso. Em ambos os Ads consultar campanhas e cliques, avançar pela Próxima página. A paginação é da projeção local.
4. Na raiz executar `python3 -B git46.py D01`. A política verifica destino novo em .local/bare46, prazo de 120 segundos, ramo tarefa/D01, escopo Aurora, revisão de caminho único e proteção de main. O transporte permite apenas file, com autor e bot de commit distintos. Sem autenticação remota. Conferir SHA e recibo emitido. Em GitHub ou Forgejo informar D01 e SHA e propor PR local. É uma associação declarada com proposta pendente. Nenhuma PR é aberta. A base main é a referência protegida do bare vazio.
5. Para reverter voltar às imagens da 45. Manter os registros e bare isolado. Revisar manualmente tarefas abertas no portal.

## Operações e requisitos de homologação

Detecção por metadados do contrato de ensaio e rejeição de versão incompatível. Sem sondagem de instalações reais. Cada implementação lê respostas sintéticas no formato do provedor. Não há transporte de rede desses provedores ou credenciais. Antes de ativar seria necessário validar versão efetiva, escopos, paginação nativa e autenticação na instalação autorizada.

- [Trello Cloud REST 1](https://developer.atlassian.com/cloud/trello/rest/api-group-boards/) cartões, data de atividade e [comentário](https://developer.atlassian.com/cloud/trello/rest/api-group-cards/) local. Exigiria acesso ao quadro e permissão de comentário.
- [GLPI 10 V1](https://help.glpi-project.org/documentation/modules/configuration/general/api/api.md) Ticket, date_mod e contrato de ITILFollowup, dependente de sessão e perfil autorizado. V2 não implementada.
- [Google Ads v26](https://developers.google.com/google-ads/api/rest/common/search) consulta GAQL de campanha e cliques. Exigiria OAuth e developer token. [Meta Ads v27.0](https://developers.facebook.com/docs/marketing-api/insights) insights agregados por campanha. Exigiria ads_read. Sem operações de orçamento.
- [MediaWiki Action API](https://www.mediawiki.org/wiki/API:Search) respostas query.search de fontes predefinidas com controle local de artigo privado. Outras APIs Wiki exigem adaptador.
- [GitHub](https://docs.github.com/en/rest/branches/branches) REST 2022-11-28 e [Forgejo API v1](https://forgejo.org/docs/latest/user/api-usage/) leem referências e indicador de proteção no contrato. Apenas [proposta](https://docs.github.com/en/rest/pulls/pulls) local. Exigiriam autorização restrita ao repositório e revisão de proteções reais.
- [Git](https://git-scm.com/docs/git-push) 2.54.0 Apple Git-157 no processo isolado. Commit, push normal, comparação e leitura do bare reais. Destinos de rede e force push indisponíveis.

## Evidência

SHA do ensaio `06430f61e23298256387b8c760b01d5102fea6ff`, única referência em .local/bare46/Aurora-qxy468d9/origin.git. Diretório do projeto, main e ausência de revisão recusados. Após `. ./engine.sh` executar `docker exec -i forgeia33-simulation-api-1 python -u - SHA < tests/adapters46.py` substituindo SHA pelo do ensaio e rodar `node tests/tela46.mjs`. Sete contratos passaram com duas páginas e versão inválida recusada. Uma tarefa e um comentário em cada serviço de chamados e cartões. Eco ignorado, conflito resolvido, acesso privado filtrado, escrita em Ads recusada, propostas de PR e vínculo ao SHA conferidos em transação revertida. Chromium verificou artigo privado e segunda página em 390 px.

Regressão passou com notify45.py, metrics.mjs, rls.py, connectors39.py, tela34.mjs, tela32.mjs e profiles32.py. Sete dimensões sem falhas e três bancos isolados.
