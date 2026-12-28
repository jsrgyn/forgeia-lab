# Relatório final do ciclo 3 (etapas 31–55)

Branch `forgeia/ciclo-3-31-55`, base b1258c0c8aa66e0afa384be5f558c3d0a24ded96. Laboratório local e exclusivo (VM Colima forgeia-lab, contexto colima-forgeia-lab), dados fictícios, sem serviços pagos, contas externas ou produção real. Não há CI configurada no repositório (nenhum workflow), por isso cada etapa registra "sem CI obrigatória".

## Matriz das etapas

| Etapa | Entrega | Estado | Commit |
|---|---|---|---|
| 31 | Auditoria e linha de base | VALIDADA | 36892f3bc5420ebda66f496e7e50e0f673154a7a |
| 32 | Três perfis isolados (simulação, homologação, produção) | VALIDADA, corrigida na 55 | e9e48d09956c4b008b003ae3da44ed11c0fc4c1f · correções 4a5091d321785290282457b7c449a25a15cc2ce0 e 3f42be65b2725829f262723f0cc465dcd3e91180 |
| 33 | Segurança, operação e implantação reproduzível | VALIDADA | d68f3440252fee13e913a623e2fae14289c03e5e |
| 34 | Interface responsiva e modo TV | VALIDADA | edc44ef263b648af4f37217813292fff17aa6437 |
| 35 | Escritório virtual em qualquer tela | VALIDADA | 32c285bdeea1038a5839ae851ac24881e8e44eb6 |
| 36 | Exportação seletiva em ZIP assinado | VALIDADA | 6a8fb67f29e96d06e2b88d27aa5012235bf2813a |
| 37 | Importação, comparação e promoção | VALIDADA | 17e34675547b7bf29ca306f5088f49226f570b01 |
| 38 | Backup, restauração e recuperação | VALIDADA | 2c56508d79d6b107b369fd27fe99a42c99b56dd1 |
| 39 | Catálogo de conectores | VALIDADA | 66d66cce1b4b5a3ef8378088ebbc5c127e6cb88c |
| 40 | API REST e GraphQL | VALIDADA | bba7e4a4f8ff22ef0b94ac97e4c9df7101e3d9e5 |
| 41 | Webhooks de saída e n8n | VALIDADA | 0542ec2463c956b17a3073d94cd294bea7d7306f |
| 42 | Entrada e triagem de incidentes | VALIDADA | abc0537b02acf27fb0020e37a1f7f7367ac78870 |
| 43 | Servidor MCP | VALIDADA, teste corrigido na 55 | 4dd36d537ca7ae9380a77e1410ae7b7657af9db3 · correção 179f056be810dc2f88dd4dab8a379a79303a86b3 |
| 44 | Contas de e-mail e modelos | VALIDADA | 95a9827d95bcc66a64669deae622b9d8d368f3f4 |
| 45 | Notificações e escalonamento | VALIDADA | d6683ca90d5774f85a08a3d2ad6957b9a9d64f03 |
| 46 | Trello, Ads, GLPI, Wiki e Git | VALIDADA | de49d0f7fa0693c9de56ed66add5e4b53ffaf957 |
| 47 | Editor Markdown, DNA e documentação | VALIDADA | 2be57a70bb425355563ee99aaf61d5ebe8a63395 |
| 48 | Bancos de dados e aliases | VALIDADA | da8290eb135bf42004a638ad7b02b70a739ab51d |
| 49 | Design, UX, UI e usabilidade | VALIDADA | 5eb79536c0ad0b063fe9b29195b9ea9a1581c22b |
| 50 | QA e evidências | VALIDADA, teste corrigido na 54 | a809e2eb9626d19226a02415155b0d2c05495558 |
| 51 | Suporte, logs e incidentes | VALIDADA | 352e96382ba64326c767e8b82fb53dc7493153fb |
| 52 | Analistas de dados e BI | VALIDADA | afebf9a4f188f05fd6f4c9a249b963339685da7d |
| 53 | Runtimes isolados e formatos | VALIDADA | 94f546926891128ad1b606cf26631dd27c15cd8a |
| 54 | Ensaio geral e decisão de prontidão | VALIDADA | 54cd79c8f43af91f9742c198b0a8145fbc1ac7c6 |
| 55 | README, manuais e relatório final | Este commit | registrado no índice após o envio |

Totais por estado: 24 etapas VALIDADA (31–54), a 55 publicada neste commit; 0 BLOQUEADA; 0 PENDENTE no índice. Três correções publicadas durante a 55 como correções das etapas de origem (32 duas vezes e 43).

## Regressão final

Comando `sh tests/ensaio54.sh` (57 itens em cinco grupos). Rodada final `.local/share/33/ensaio54/20261222T014152.tsv` sobre 179f056: **57/57 OK**.

| Grupo | Itens | Tempo somado | Destaques |
|---|---|---|---|
| base | 8 | 26,8 s | saúde, mesma imagem, rede interna sem saída, perfis, inventário, operação, RLS, Agência de Marketing |
| fluxo | 16 | 103,8 s | incidente, suporte, Git, editorial, QA (2000 requisições, p95 4,05 ms), design, BI, runtimes (simulação e homologação), MCP, REST/GraphQL, webhooks com reenvio, e-mail, notificações, conectores, aliases |
| portab | 7 | 40,6 s | exportação, pacotes, rejeição, promoção simulação ↔ homologação, negativos, produção descartável sem rede, tela |
| recup | 6 | 76,5 s | banco e worker com retomada, backup, controles negativos, restauração (forgeia38-6c3ea4eb814c), cópia higienizada (forgeia38-c6c91403f47c), saturação (25 logins aceitos, 15 recusados com 429 e Retry-After 60) |
| ui | 20 | 30,0 s | telas 32–53 e métricas em Chromium 390 px |

Os testes das etapas 11–30 rodam na pilha `lab-ciclo` (porta 4175) e não foram repetidos neste ciclo. A última evidência deles é a regressão 46/46 da etapa 30.

Durante a 55, duas rodadas anteriores expuseram falhas que foram corrigidas na origem:

1. **Ponte `lab32 portal` (32):** o processo de ponte encerrava com `process.exit()` no fechamento do socket, antes de drenar o stdout. Respostas grandes podiam chegar truncadas (`IncompleteRead`), o que explica a intermitência da promoção registrada na 54. Agora encerra só depois de `finish` do stdout.
2. **Mensagem de perfil não preparado (32):** `validate` antes de `prepare` terminava em traceback. Agora informa o comando a executar.
3. **Teste MCP (43):** procurava Maria só na primeira página da visão `ocupacao`. Com agentes de teste acumulados, Maria passou para a segunda página. O teste agora percorre todas as páginas.

## Validação da documentação

- Cópia limpa descartável por `git clone` local em `.local/tmp/clean55-*` (sem remoto): sintaxe de todos os scripts citados (`lab32`, `lab53`, `qa50`, `recovery38`, `transfer37`, `prepare`, `prepare40`, `prepare43`, `start-vm`, `tests/ensaio54.sh`), presença dos exemplos (`docs/ciclo-3/cliente40.py`, `colecao40.json`, `fixtures/runtimes53/project.json`) e mensagem para perfil não preparado conferidas.
- README e 17 arquivos em `docs/manuais/`: 401 links relativos e âncoras verificados, 19 blocos JSON válidos. O único alerta restante é um exemplo literal dentro de código no manual 06 (`[Anexo](anexos/info.txt)`), que não é link.
- Varredura de segredos (chaves privadas, tokens de provedores, e-mails pessoais) sem ocorrências.
- Rotas, menus, módulos, comandos e variáveis cruzados com o código no [manual 16](../manuais-anteriores/16-inventario-recursos.md).
- Os três perfis em isolamento: `lab32 validate` e `health` OK em simulation, staging e production, mesma imagem nos três, redes internas sem saída.

Não executado na validação: instalação completa a partir do zero em host novo, já que exigiria nova VM e downloads. A sequência está descrita no [manual 01](../manuais-anteriores/01-instalacao-simulacao.md) a partir dos scripts.

## Decisão de prontidão (da etapa 54)

| Ambiente | Decisão | Motivo principal |
|---|---|---|
| Simulação | APTO PARA ENSAIO | Regressão integrada aprovada, isolamento, recuperação em volume novo e Agência de Marketing configurável |
| Homologação | PENDENTE | Sem provedor de identidade oficial com MFA, chave de aprovador do transfer37 não cadastrada, integrações externas não verificadas, recuperação não ensaiada no próprio perfil |
| Produção | BLOQUEADO | Login recusado por desenho, só instância descartável sem rede ensaiada, sem recuperação comprovada em infraestrutura real; produção real não autorizada |

## Integrações por classe

| Classe | Itens |
|---|---|
| Real no laboratório (software local) | PostgreSQL, SQLite, Git com repositório bare local, runner de QA isolado, Playwright, Python, Node.js, TypeScript e SQL em runtimes isolados, MCP e API em loopback, servidores SMTP/IMAP/POP3 temporários locais |
| Contrato local, externo não verificado | Figma, Canva, Jira, Xray, Zephyr Scale, TestRail, Qase, Trello, GLPI, Wiki, Google Ads, Meta Ads, GitHub, Forgejo, Power BI, Tableau, Looker, Qlik, Loki, OpenSearch, Elasticsearch, Gmail |
| Intercâmbio por arquivo | n8n (fluxo JSON inativo), Sketch, Lunacy, Framer, ferramentas de mockup, k6, JMeter, Jenkins, Postman, Insomnia |
| Não suportado ou ausente | Grafana, Zephyr Squad, Web Push no navegador, WhatsApp e SMS reais, Java, C, C++, Pascal, R, Delphi com VCL/FireMonkey, renovação de token, criação de organização pela interface |

## Documentação entregue

- [README.md](../manuais-anteriores/README-raiz.md): propósito, recursos por situação, início rápido em simulação, URLs, primeiro login seguro, diferenças entre perfis, saúde, testes, parada, atualização, backup e recuperação.
- [docs/manuais/README.md](../manuais-anteriores/README.md): índice por função e 16 guias.
- Este relatório, o [índice do ciclo](progresso.md) e os registros [etapa-31](etapa-31.md) a [etapa-54](etapa-54.md).

## Pendências

| Pendência | Responsável sugerido |
|---|---|
| Provedor de identidade oficial com MFA para homologação e produção | Operações e Produto |
| Cadastro de chave de aprovador independente (`approver.pub`) | Operações |
| Validação das integrações externas com contas de teste autorizadas | Responsável por integrações |
| Ensaio de recuperação nos perfis staging e production, e perda total do host | Operações |
| Auditoria de acessibilidade com leitor de tela e pessoas reais | Qualidade |
| Licença de distribuição do repositório | Produto |
| Assinatura do checklist de aprovação da [etapa 54](etapa-54.md#checklist-de-aprovação-por-responsáveis) | Ana, Bruno, Carla, Davi, Eva |
