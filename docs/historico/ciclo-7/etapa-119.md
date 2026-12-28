# 119 · Linha de base, cópias e decisões

- Estado: validada localmente em 2026-12-25T15:19:52-03:00.
- Base: `025b5c1`, branch `forgeia/ciclo-7-119-142`.
- Escopo: documentação e um script de inventário em `tests/`. Nenhum código do aplicativo mudou.

## Entregue

| Item | Onde |
|---|---|
| Tabela das etapas 119 a 142 | [progresso](progresso.md) |
| Decisões do ciclo e o que substituem | [decisões](../../decisoes.md) |
| ADRs 14 a 17: identidade local, fábrica pela interface, rotas do portal e padrão de cadastro | [decisões técnicas](../../tecnica/adrs.md) |
| Dependência de pessoa, fábrica, `ROLES`, `profiles` e ambiente, por arquivo e classe | [acoplamento](acoplamento.md) |
| Operações, permissões, perfis e testes de cada tela | [telas](telas.md) |

## Cópias

| Ambiente | Referência | Tabelas | Cópia | Restauração isolada |
|---|---|---|---|---|
| Simulação | `1798220668040730000` | 26 | 7,2 s | 27 comparações iguais em 7,7 s, volume `forgeia38-eec640d9845d` |
| Homologação | `1798220683942275000` | 26 | 0,3 s | 27 comparações iguais em 2,0 s, volume `forgeia38-0bc29aef6dd8` |

A 27ª comparação é a das políticas de acesso. Arquivo truncado e chave ausente foram recusados nos dois ambientes. Os dois volumes restaurados ficam parados, sem rede.

Contagens no momento da cópia:

| Volume | Fábricas | Pessoas | Eventos de demanda | Eventos do catálogo | Eventos da organização | Execuções |
|---|---|---|---|---|---|---|
| `forgeia33-simulation_pgdata` | 2 | 10 | 266 | 52 | 266 | 25 |
| `forgeia33-staging_pgdata` | 2 | 10 | 13 | 24 | 13 | 0 |
| `forgeia33-production_pgdata` | não contado: o perfil está parado e não foi iniciado | | | | | |

Os testes desta etapa acrescentaram eventos na simulação. A homologação não recebeu teste e mantém a contagem.

Memória da VM: 4.095.643.648 bytes, 2 CPUs. Em repouso a simulação usa cerca de 1.140 MiB e a homologação cerca de 260 MiB.

## Comandos

```sh
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 test REF
FORGEIA_ENV=simulation sh recovery38 restore REF
python3 -B tests/inventario119.py acoplamento
python3 -B tests/inventario119.py telas --volume
JOBS=3 sh tests/suite.sh NOMES
```

Os testes de kit precisam do nome do kit: `cat tests/area_kit.py tests/sales72.py | docker exec -i forgeia33-simulation-api-1 python -B -u - 'Kit de Vendas'`.

## O que já falha hoje

Só estas falhas permaneceram depois de repetir cada caso sozinho. Nenhuma vem deste ciclo.

| Teste | Causa |
|---|---|
| `devkit68`, `qa50.sh`, `campaign79` (Programação) | Defeito `8d746295`, "API-003 recusar cliente sem nome", aberto na simulação em 25/12 e nunca retestado. A liberação fica bloqueada, como deve |
| `roster17` | Supõe que Rosa seja a próxima programadora. Um agente criado depois pela simulação tem prioridade maior |
| `recover25` | Só vale logo após a interrupção provocada por `worker25.sh`, na pilha antiga `lab-ciclo` |
| `vault15` | Procura um item suspenso da biblioteca que só existe na pilha antiga `lab-ciclo` |
| `tela32` | Exige a produção no ar, e ela está parada |
| `tela37`, `tela79` | Exigem argumento que a execução em lote não passa |
| `tela36` | O roteiro lê a resposta depois que a página já mudou. É do teste, não da tela |
| `tela84` | Cada execução deixa um documento quase igual na mesma base. Os trechos empatam e só cinco cabem na resposta; o recém-criado fica de fora |
Falharam no lote e passaram sozinhos:

| Teste | Causa da falha no lote |
|---|---|
| `sec97`, `fluxoD117` | Limite de 3 s por consulta com várias suítes ao mesmo tempo |
| `bi113` | Outra suíte invalidou o cache entre duas leituras |
| `markdown84` | Outra suíte mudou a versão do mesmo registro |
| `adapters46` | Exige o commit como argumento |
| `sales72`, `data73`, `finance74`, `ops75`, `legal76`, `ceo77` | Exigem o nome do kit como argumento |
| `tela46`, `tela53`, `tela70` | O portal aceita 30 entradas por minuto e os roteiros antigos não esperam |

As demais suítes de serviço, RLS, migração, processos e telas passaram, além de `offline78`, `package78`, `links` e `docs118`.

## Limites

- `profiles32` e `ensaio54.sh` não rodaram: precisam da produção no ar.
- No inventário de telas, cria, altera e inativa vêm do verbo da operação. Confira o módulo antes de decidir o destino dele.

## Reversão

Reverta o commit. As cópias continuam em `.local/recovery` e as chaves em `.local/recovery-keys`.
