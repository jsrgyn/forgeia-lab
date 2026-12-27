# Dados, versões e migrações

## Onde fica cada informação

| Informação | Local | Versão |
|---|---|---|
| Documentos editoriais, consultas, perfis, conexões | eventos em `admin_log` | número por item, sem apagar o anterior |
| Bases, fontes, índice e vínculos | tabela `rag81` | versão por fonte e geração atual e anterior |
| Pessoas da instância | tabela `people` | chave imutável; nome, login e e-mail podem mudar |
| Fábricas | tabela `factories` | chave imutável, nome livre, módulo padrão, ramo, fuso, responsável e situação |
| Afastamentos | tabela `absences` | período, substituto e a lista do que passou e voltou |
| Vínculo com a fábrica | tabela `queue_members` | função, situação e quem responde por ela |
| Senhas | tabela `credentials` | só o resumo scrypt com sal e parâmetros; cada linha abre apenas para a conferência daquela pessoa |
| Convite do dono | tabela `invites` | só o resumo; índices garantem um vigente por vez e um usado por base |
| Sessões | tabela `sessions` | só o resumo do identificador; termina por inatividade, prazo, saída ou troca de senha |
| Tentativas de entrada | tabela `login_tries` | chave em resumo, por conta e por navegador conhecido; some em um dia |
| Código de recuperação do dono | tabela `recovery_codes` | só o resumo; um vigente por vez, 1 hora |
| Regras de entrada | tabela `instance_settings` | minutos sem uso e horas no total |
| Registro da instância | tabela `instance_log` | só recebe linhas: convite, dono, fábrica e propriedade |
| Perfis de cada pessoa | tabela `principals` | por fábrica, com o alcance de cada perfil |
| Perfis próprios da instância | tabela `profiles` | número por perfil; os prontos ficam em `matriz.py` |
| Último uso e senhas erradas | tabelas `last_use` e `login_failures` | acessos e falhas somem depois de 90 dias; o último uso fica |
| Responsável atual de item com autoria | tabela `stewards` | troca de responsável sem alterar o registro original |
| Lugar do agente | tabela `agent_nodes` | sem linha, o agente é da fábrica inteira |
| Resultado de consulta SQL | memória da API | expira em dez minutos |
| Rascunho do editor, favoritos e recentes | navegador | não entram no backup |

`admin_log` guarda organização, sequência, pessoa, área, ação e `info`. Os itens das etapas 85 em diante levam também projeto e ambiente, para que simulação e homologação não se misturem.

| Texto apagável de memória, manual, prova e conversa | tabela `conteudo107` | hash no diário, conteúdo só na tabela |
| Resposta em cache | tabela `conteudo107` | prazo curto e expurgo |

```mermaid
erDiagram
    people ||--o{ queue_members : participa
    factories ||--o{ queue_members : reúne
    projects ||--|| factories : nomeia
    lab_orgs ||--o{ projects : possui
    projects ||--o{ demand_events : registra
    projects ||--o{ jobs : executa
    jobs ||--o{ effects : produz
    lab_orgs ||--o{ admin_log : registra
    admin_log ||--o{ conteudo107 : "aponta por hash"
    projects ||--o{ rag81 : indexa
    demand_events ||--o{ event_outbox : publica
```

O diagrama mostra as ligações lógicas. Nem todas são chave estrangeira.

## Pessoas e fábricas

O valor gravado em `actor`, `person` e `owner_name` é a chave da pessoa. Ela nunca muda, então o histórico continua correto depois de trocar nome, login, função ou fábrica. O mesmo vale para a chave da fábrica, usada em rotas e políticas.

O código lê pessoas, funções e fábricas só por [people.py](../../apps/api/people.py). `enter` define o contexto e faz uma leitura por transação; as demais consultas usam esse resultado. Trabalhos automáticos pedem quem responde por uma função com `holder`. Se houver várias pessoas e nenhuma indicada, a operação para e pede a indicação.

Nomes de exemplo ficam em `apps/api/sementes`. A carga só roda na simulação. Homologação e produção novas têm linha apenas em `alembic_version` e `heartbeat`; uma base já migrada mantém o que tinha. O teste `tests/guarda120.py` falha se um deles aparecer em outro arquivo de `apps`.

## Cofre

A chave de cada fábrica criada sai da chave mestra da instância (`factory_master`) e do identificador da organização. As duas fábricas de exemplo usam arquivos próprios. A chave mestra não entra no backup: sem ela, as referências das fábricas criadas não abrem.

## Concorrência

A tela envia a versão que leu. Se outra pessoa gravou antes, a API devolve 409 e nada é alterado. Uma trava por organização ordena as gravações.

## Migrações

| Revisão | Conteúdo | Retorno |
|---|---|---|
| 0013 | cria `rag81` com política por organização e projeto | sem downgrade: desative as bases e mantenha a tabela |

| 0014 | cria `conteudo107`, com permissão de apagar | manter: é aditiva |
| 0015 | aceita texto de conversa na mesma tabela | manter |
| 0016 | aceita cache de resposta na mesma tabela | manter |
| 0017 | cria `people` e `factories`, amplia `queue_members` e revisa as políticas | manter: não altera eventos; a imagem anterior exige a cópia feita antes |
| 0018 | cria `invites`, `credentials` e `instance_log` e protege o dono | manter: a imagem anterior exige a cópia feita antes |
| 0019 | cria `sessions`, `login_tries`, `recovery_codes` e `instance_settings` | manter: a imagem anterior exige a cópia feita antes |
| 0020 | cria `profiles` e `agent_nodes`, converte os papéis e aplica o alcance nas políticas | manter: a imagem anterior exige a cópia feita antes |
| 0021 | cria `last_use`, `login_failures` e `stewards`, com a situação Inativo | manter: a imagem anterior exige a cópia feita antes |
| 0022 | cria `absences`, amplia `factories` e `nodes` e troca o nome do responsável pela chave da pessoa | manter: a imagem anterior exige a cópia feita antes |
| 0023 | cria `activity_notices` | manter: a imagem anterior exige a cópia feita antes |
| 0024 | cria `files`, `file_blobs`, `file_requests` e `file_events` | manter: a imagem anterior exige a cópia feita antes |
| 0025 | cria `agent_facts`, com os fatos de cada agente, e converte o histórico das execuções | manter: a imagem anterior exige a cópia feita antes |

`alembic downgrade` é recusado de propósito. As etapas 82 a 106, 108, 109, 111 e 113 a 118 não acrescentam migração. Para voltar o código, reverta o commit da etapa: os eventos novos permanecem e são ignorados.

## Backup e restauração

```sh
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 list
FORGEIA_ENV=simulation sh recovery38 test ID
FORGEIA_ENV=simulation sh recovery38 restore ID
```

O backup inclui 47 tabelas e aceita também bancos de versões anteriores conhecidas, para que você copie **antes** de atualizar. `test` confere a assinatura e a recusa de arquivo truncado ou chave ausente, sem restaurar. `restore` cria um banco isolado, sem rede, e compara o conteúdo de cada tabela com a origem. O banco restaurado fica parado para inspeção. Nenhum dos dois cobre a perda da máquina.
