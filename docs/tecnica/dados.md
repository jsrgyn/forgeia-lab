# Dados, versões e migrações

## Onde fica cada informação

| Informação | Local | Versão |
|---|---|---|
| Documentos editoriais, consultas, perfis, conexões | eventos em `admin_log` | número por item, sem apagar o anterior |
| Bases, fontes, índice e vínculos | tabela `rag81` | versão por fonte e geração atual e anterior |
| Resultado de consulta SQL | memória da API | expira em dez minutos |
| Rascunho do editor, favoritos e recentes | navegador | não entram no backup |

`admin_log` guarda organização, sequência, pessoa, área, ação e `info`. Os itens das etapas 85 em diante levam também projeto e ambiente, para que simulação e homologação não se misturem.

| Texto apagável de memória, manual, prova e conversa | tabela `conteudo107` | hash no diário, conteúdo só na tabela |
| Resposta em cache | tabela `conteudo107` | prazo curto e expurgo |

```mermaid
erDiagram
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

## Concorrência

A tela envia a versão que leu. Se outra pessoa gravou antes, a API devolve 409 e nada é alterado. Uma trava por organização ordena as gravações.

## Migrações

| Revisão | Conteúdo | Retorno |
|---|---|---|
| 0013 | cria `rag81` com política por organização e projeto | sem downgrade: desative as bases e mantenha a tabela |

| 0014 | cria `conteudo107`, com permissão de apagar | manter: é aditiva |
| 0015 | aceita texto de conversa na mesma tabela | manter |
| 0016 | aceita cache de resposta na mesma tabela | manter |

`alembic downgrade` é recusado de propósito. As etapas 82 a 106, 108, 109, 111 e 113 a 118 não acrescentam migração. Para voltar o código, reverta o commit da etapa: os eventos novos permanecem e são ignorados.

## Backup e restauração

```sh
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 list
FORGEIA_ENV=simulation sh recovery38 test ID
FORGEIA_ENV=simulation sh recovery38 restore ID
```

O backup inclui 26 tabelas e aceita também bancos de versões anteriores conhecidas, para que você copie **antes** de atualizar. `test` confere a assinatura e a recusa de arquivo truncado ou chave ausente, sem restaurar. `restore` cria um banco isolado, sem rede, e compara o conteúdo de cada tabela com a origem. O banco restaurado fica parado para inspeção. Nenhum dos dois cobre a perda da máquina.
