# 120 · Pessoas e fábricas saem do código

- Estado: validada localmente em 2026-12-25T15:59:37-03:00.
- Base: `b2c912d`, branch `forgeia/ciclo-7-119-142`.
- Decisão aplicada: [ADRs 14 e 15](../../tecnica/adrs.md).

## O que mudou

| Item | Onde |
|---|---|
| Usuários da instância (`people`) e vínculo com a fábrica (`queue_members`): função opcional, perfis, responsável pela função, encerramento | migração `0017`, [people.py](../../../apps/api/people.py) |
| Fábrica com chave técnica só de letras e nome livre (`factories`), módulo padrão e chave de cofre | migração `0017`, `create_factory` |
| Ponto único de consulta. `ROLES` e `profiles` deixaram de existir | [people.py](../../../apps/api/people.py) |
| Chave mestra da instância (`factory_master`) para o cofre das fábricas novas | [profiles32.py](../../../profiles32.py) |
| Exemplos em uma pasta só | `apps/api/sementes` |
| Fábrica sem regras diz quais documentos faltam | `jobs.pinned`, `catalog.run` |
| RLS por fábrica ativa e leitura mínima no login | migração `0017`, [permissões](../../tecnica/permissoes.md) |
| Cópia e restauração com as tabelas novas | [recovery38.py](../../../recovery38.py) |
| Guarda permanente de nomes | `tests/guarda120.py` |

Regra que dependia de "a primeira pessoa com a função" agora usa a pessoa marcada como responsável. Se houver várias e nenhuma marcada, a operação pede que se indique uma.

## Como repetir

```sh
python3 -B tests/guarda120.py
i=$(sh tests/descartavel120.sh abrir copia | tail -1)
sh tests/descartavel120.sh rodar "$i" tests/pessoas120.py
sh tests/descartavel120.sh fechar "$i"
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 restore REF
JOBS=3 sh tests/suite.sh NOMES
```

`descartavel120.sh` abre um PostgreSQL sem rede, com cópia da simulação, e não toca nos três perfis.

## Resultado observado

| Critério | Resultado |
|---|---|
| Guarda | 12 nomes procurados, nenhum fora das sementes. `ROLES` fixo não existe |
| Fábrica "São João" | Criada e levada por demanda, evento, cofre e worker até o trabalho concluído |
| Duas pessoas na mesma função | Funcionam. Quem fez não aprova, mesmo depois de trocar de função |
| Pessoa em duas fábricas | Vê só a ativa. Leitura e escrita cruzadas recusadas pelo RLS na mesma conexão |
| Hashes antigos | Idênticos antes e depois da migração: 293 eventos de demanda, 52 do catálogo, 293 da organização, 60.573 administrativos e 29 execuções |
| Cópia nova | Referência `1798224639113542000` restaurada em destino isolado: 29 comparações iguais |
| Cópia anterior à mudança | Referência `1798220668040730000` restaurada: 27 comparações iguais |
| Regressão de serviços | 46 suítes novas e 32 antigas passaram. 4 falharam por disputa em paralelo e passaram sozinhas. `operations33` foi adaptado |
| Regressão isolada | 6 kits de área, `adapters46`, 4 fluxos, migrações 57 e 68, processos 66 e 70, BI e runtimes passaram |
| Regressão de telas | 61 de 62 passaram. 6 delas falharam na sequência e passaram com intervalo entre elas, o que aponta para o limite de 30 entradas por minuto |
| Falhas que já existiam na [119](etapa-119.md) | `devkit68` e `tela36`. Não repetidas: `tela32`, `tela37`, `tela79`, `roster17`, `recover25` e `vault15` |

Antes de atualizar a simulação foi feita a cópia `1798222816745682000`.

## Encontrado e corrigido no caminho

- A política de leitura de `people` usava `IN` com expressões. O PostgreSQL a grava de outra forma depois de restaurar, e a comparação da cópia acusava diferença. A política foi reescrita com `OR`. Na base da simulação, já migrada, o mesmo texto foi aplicado por `ALTER POLICY`.
- Os testes `operations33`, `bi113` e `referencia118` liam as estruturas antigas e foram adaptados.

## Limites

- Criar fábrica e pessoa ainda é operação interna, sem tela.
- A chave mestra não entra na cópia. Sem ela, o cofre das fábricas criadas não abre.
- A homologação do usuário não foi atualizada e continua no esquema `0016`.

## Reversão

Reverta o commit e recupere a cópia. A migração não tem caminho de volta.
