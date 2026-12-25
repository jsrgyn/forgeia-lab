# Dados, versões e migrações

## Onde fica cada informação

| Informação | Local | Versão |
|---|---|---|
| Documentos editoriais, consultas, perfis, conexões | eventos em `admin_log` | número por item, sem apagar o anterior |
| Bases, fontes, índice e vínculos | tabela `rag81` | versão por fonte e geração atual e anterior |
| Resultado de consulta SQL | memória da API | expira em dez minutos |
| Rascunho do editor, favoritos e recentes | navegador | não entram no backup |

`admin_log` guarda organização, sequência, pessoa, área, ação e `info`. Os itens das etapas 85 em diante levam também projeto e ambiente, para que simulação e homologação não se misturem.

## Concorrência

A tela envia a versão que leu. Se outra pessoa gravou antes, a API devolve 409 e nada é alterado. Uma trava por organização ordena as gravações.

## Migrações

| Revisão | Conteúdo | Retorno |
|---|---|---|
| 0013 | cria `rag81` com política por organização e projeto | sem downgrade: desative as bases e mantenha a tabela |

As etapas 82 a 86 não acrescentam tabela. Para voltar o código, reverta o commit da etapa: os eventos novos permanecem e são ignorados.

## Backup e restauração

```sh
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 list
FORGEIA_ENV=simulation sh recovery38 test ID
FORGEIA_ENV=simulation sh recovery38 restore ID
```

O backup inclui 25 tabelas. `test` confere a assinatura e a recusa de arquivo truncado ou chave ausente, sem restaurar. `restore` cria um banco isolado, sem rede, e compara o conteúdo de cada tabela com a origem. O banco restaurado fica parado para inspeção. Nenhum dos dois cobre a perda da máquina.
