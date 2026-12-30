# Dados, versões e migrações

O banco é PostgreSQL 17. Ele tem 66 tabelas. Cada item abaixo diz onde a informação fica e como a versão funciona.

## Onde fica cada informação

### Pessoas e acesso

| Informação | Tabela | Observação |
|---|---|---|
| Pessoas da instância | `people` | chave imutável; nome, login e e-mail podem mudar |
| Fábricas | `projects`, `factories` | chave imutável, nome livre, ramo, fuso, responsável e situação |
| Vínculo com a fábrica | `queue_members` | função, situação e quem responde por ela |
| Senhas | `credentials` | só o resumo scrypt, com sal e parâmetros |
| Convite do dono | `invites` | só o resumo; um vigente por vez e um usado por base |
| Sessões | `sessions` | só o resumo do identificador |
| Tentativas de entrada | `login_tries` | por conta e por navegador conhecido; some em um dia |
| Código de recuperação do dono | `recovery_codes` | só o resumo; um vigente por vez, por uma hora |
| Regras de entrada | `instance_settings` | minutos sem uso e horas no total |
| Registro da instância | `instance_log` | só recebe linhas |
| Perfis de cada pessoa | `principals`, `grants_lab` | por fábrica, com o alcance e as exceções |
| Perfis próprios | `profiles` | versão por perfil; os prontos ficam em `matriz.py` |
| Último uso e senhas erradas | `last_use`, `login_failures` | acessos e falhas somem depois de 90 dias; o último uso fica |

### Estrutura e agentes

| Informação | Tabela | Observação |
|---|---|---|
| Escritórios, setores e equipes | `nodes` | com responsável, substituto e horário |
| Quem está em cada lugar | `affiliations`, `assignments` | pessoas e agentes |
| Lugar do agente | `agent_nodes` | sem linha, o agente é da fábrica inteira |
| Afastamentos | `absences` | período, substituto e o que passou e voltou |
| Configuração por nível | `scope_settings` | valor, quem definiu e se está fixado; a organização zero guarda o que vale na instância |
| Setor de origem de um item | `item_homes` | sem linha, o item é da fábrica inteira |
| Compartilhamento entre setores | `sector_shares` | pedido, decisão, prazo e fim; nunca é apagado |
| Responsável atual de item com autoria | `stewards` | troca o responsável sem mudar o registro original |

### Trabalho

| Informação | Tabela | Observação |
|---|---|---|
| Demandas | `demand_events` | um evento por versão, encadeado por hash |
| Trabalho dos setores | `sector_works`, `sector_legs`, `sector_events` | um trabalho, um trecho por setor e a história, que só recebe. O pedido original fica no trecho zero, fora do alcance do setor seguinte |
| Trabalhos dos agentes | `jobs`, `effects` | situação, tentativas e entrega gravada uma vez |
| Fatos de cada agente | `agent_facts` | fases, na ordem de gravação |
| Defeitos | `defects` | ligados à versão publicada |
| Avisos já enviados | `activity_notices` | evitam repetir o aviso |
| Mensagens, páginas e envios dos canais | `channel_msgs` | rascunho, situação do envio e o que chegou; o conteúdo some no prazo do canal |
| Eventos para fora e para o painel | `event_outbox`, `live_events` | alimentam avisos e webhooks |
| Arquivos produzidos | `files`, `file_requests`, `file_events` | versões, pedidos de revisão e trilha |
| Conteúdo dos arquivos | `file_blobs` | uma vez por hash e organização |

### Conhecimento e cadastros de apoio

| Informação | Tabela | Observação |
|---|---|---|
| Documentos, consultas, conexões e cadastros dos módulos | `admin_log` | um evento por versão, sem apagar a anterior |
| Bases, fontes, índice e vínculos | `rag81` | versão por fonte, com a geração atual e a anterior |
| Texto que pode ser apagado | `conteudo107` | memória, manual, prova, mensagem, anexo e cache; o diário guarda só o hash |

### Fora do banco

| Informação | Local | Observação |
|---|---|---|
| Resultado de consulta SQL | memória da API | some em dez minutos |
| Credencial da API pública | memória da API | some ao vencer ou ao reiniciar |
| Rascunho do editor, favoritos e recentes | navegador | não entram na cópia |

## O diário

`admin_log` guarda organização, sequência, pessoa, área, ação e conteúdo. Ele só recebe linhas. A maioria dos itens leva também a fábrica e o ambiente. A tela monta o estado atual a partir dos eventos.

```mermaid
erDiagram
    people ||--o{ queue_members : participa
    factories ||--o{ queue_members : "reúne"
    projects ||--|| factories : nomeia
    lab_orgs ||--o{ projects : possui
    projects ||--o{ demand_events : registra
    projects ||--o{ jobs : executa
    jobs ||--o{ effects : produz
    lab_orgs ||--o{ admin_log : registra
    lab_orgs ||--o{ agent_facts : registra
    files ||--o{ file_events : registra
    file_blobs ||--o{ files : "guarda o conteúdo"
    admin_log ||--o{ conteudo107 : "aponta por hash"
    projects ||--o{ rag81 : indexa
    demand_events ||--o{ event_outbox : publica
```

O diagrama mostra ligações lógicas. Nem todas são chave estrangeira.

## Isolamento

- Toda tabela com dado de fábrica tem política por linha, obrigatória também para a conta dona da tabela.
- A conta da aplicação não pode ignorar as políticas.
- Cada transação recebe a fábrica, a pessoa e o alcance. Sem esse contexto, a consulta não devolve linha.
- Gatilhos recusam alterar, apagar ou esvaziar as tabelas de eventos.
- Um comando do banco é interrompido depois de 3 segundos.

A conta da aplicação é dona das tabelas. As políticas não protegem contra quem administra o esquema.

## Pessoas e fábricas

O valor gravado em `actor`, `person` e `owner_name` é a chave da pessoa. Ela nunca muda. Por isso, o histórico continua correto depois de trocar nome, login, função ou fábrica. O mesmo vale para a chave da fábrica.

O código lê pessoas, funções e fábricas só por [people.py](../../apps/api/people.py). Um trabalho automático pede quem responde por uma função. Se houver várias pessoas e nenhuma indicada, a operação para e pede a indicação.

Os nomes de exemplo ficam em `apps/api/sementes` e só são carregados na simulação. Uma base vazia de homologação ou produção tem linhas apenas em `alembic_version` e `heartbeat`. O teste `tests/guarda120.py` falha se um nome de exemplo aparecer em outro arquivo de `apps`.

## Cofre

### Referências

A chave de cada fábrica sai da chave mestra da instância, `factory_master`, e do identificador da organização. A chave mestra não entra na cópia de segurança. Sem ela, as referências de segredo não abrem. As duas fábricas de exemplo usam arquivos próprios.

### Chaves de provedor

| Tabela | Guarda |
|---|---|
| `vault_keys` | a chave de dados de cada fábrica, cifrada pela chave mestra da saída |
| `vault_secrets` | cada versão da credencial: valor cifrado, quatro últimos caracteres, criador, uso, prazo, último uso e situação |

- A cifra é AES-GCM. Fábrica, conexão, versão e destino entram como dado autenticado. Uma linha levada para outro lugar não abre.
- A chave mestra da saída, `saida_master`, só existe no contêiner `saida`. A API guarda e transporta o valor, mas não consegue abri-lo.
- Trocar, revogar ou encerrar apaga o valor cifrado anterior. A linha continua, para a história.
- `saida_master` não entra na cópia. Em outra instalação, a conexão aparece como “Credencial precisa ser cadastrada de novo”.

## Duas pessoas ao mesmo tempo

A tela envia a versão que leu. Se outra pessoa gravou antes, a API devolve 409 e nada muda. Uma trava por organização ordena as gravações.

## Migrações

As migrações são aplicadas pelo serviço `migrate` sempre que o ambiente sobe. Subir uma versão mantém os cadastros.

| Revisões | Conteúdo |
|---|---|
| 0001 a 0007 | base do catálogo, fila, trabalhos, defeitos e seleção |
| 0008 a 0010 | estrutura, acesso e eventos ao vivo |
| 0011 e 0012 | execução durável e memória |
| 0013 | bases de conhecimento |
| 0014 a 0016 | texto apagável, conversa e cache |
| 0017 | pessoas e fábricas |
| 0018 e 0019 | convite, senhas, sessões e recuperação |
| 0020 e 0021 | perfis, lugar do agente, último uso e responsáveis |
| 0022 | afastamentos e responsáveis da estrutura |
| 0023 | avisos de atividade |
| 0024 | arquivos produzidos |
| 0025 | fatos dos agentes |
| 0026 | coluna calculada `registro` e índice em `admin_log`, para abrir um registro sem percorrer a história |
| 0027 | coluna calculada `tipo` e índice em `admin_log`, para listar uma área sem abrir as versões antigas |
| 0028 | configuração por nível, setor de origem e compartilhamento entre setores |
| 0029 | chaves de provedor, cifradas |

`alembic downgrade` é recusado de propósito. As tabelas são só acrescentadas. Para voltar a uma imagem anterior, use a cópia feita antes da atualização.

A cópia aceita também o esquema de versões anteriores conhecidas. Faça a cópia antes de atualizar. Os comandos estão em [Operação](../instalacao/operacao.md).
