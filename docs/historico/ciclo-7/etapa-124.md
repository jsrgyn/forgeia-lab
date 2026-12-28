# 124 · Login, sessão e senha

- Estado: validada localmente em 2026-12-25T18:53:07-03:00.
- Base: commit da etapa 123, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Sessão no banco, por resumo, com inatividade, prazo total e identificador novo a cada entrada | migração `0019`, [sessao.py](../../../apps/api/sessao.py) |
| Espera crescente por conta e limite da instância. Navegador conhecido conta à parte | [tentativas.py](../../../apps/api/tentativas.py) |
| Entrar, retomar, sair, trocar de fábrica, senha, sessões, regras e recuperação | [conta.py](../../../apps/api/conta.py) |
| `/entrar` com volta ao destino, `/recuperar`, senha provisória e entrada por cima da tela quando a sessão termina | [Acesso.jsx](../../../apps/web/Acesso.jsx), [main.jsx](../../../apps/web/main.jsx) |
| `/minha-conta` | [Conta.jsx](../../../apps/web/Conta.jsx) |
| `sh lab32 recuperar`, só em terminal | [entrada.py](../../../entrada.py) |
| Exibição de TV usa sessão própria no banco, só de leitura | [admin.py](../../../apps/api/admin.py) |
| Sai o limite de 30 entradas por minuto na instância inteira. Ele fica só para convite e código | [operations33.py](../../../apps/api/operations33.py) |

## Decisões

- O CSRF deriva do cookie. Não precisa ser guardado e volta quando a página recarrega.
- Chamada automática leva um aviso e não renova a sessão. Sem isso, uma tela esquecida nunca expiraria.
- Só `/` e `/minha-conta` valem como destino depois de entrar. Qualquer outro vira o início.
- Em espera, nem a senha certa entra, para não servir de confirmação. O dono tem duas saídas: o navegador conhecido e o código do terminal.
- Na simulação, o seletor de pessoas de exemplo fica em `/entrar` e continua no topo do painel, para trocar de pessoa. Fora dela não existe, nem na API.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/sessao124.py ensaio
node tests/tela124.mjs ensaio
sh instancia criar staging passagem
python3 -B tests/passagem124.py passagem
sh tests/suite.sh operations33
```

## Resultado observado

| Critério | Resultado |
|---|---|
| Login, e-mail e maiúsculas | Entram. Conta inexistente e senha errada: mesma resposta e tempo parecido (1,17 s e 1,15 s, medidos com a chamada) |
| Sair, expirar, bloquear e trocar senha | Encerram na chamada seguinte |
| Reinício da API | Sessão continua |
| Resumo tirado da tabela | Não abre sessão |
| Destino externo no retorno | Recusado ou trocado pelo início |
| Rajada de 24 senhas erradas simultâneas | Até 5 calculadas, as demais em espera. Outra pessoa entrou, e a própria pessoa entrou pelo navegador conhecido |
| Sessão terminada com texto digitado | Entrada por cima da tela; o texto continuou |
| Base antiga com exemplos, em instância descartável | Subir manteve 10 pessoas e recusou convite. `--zerar` terminou em `/primeiro-acesso`, vazia. Homologação do usuário com o mesmo volume, marcador e contagens |
| Segredo em claro | Nenhum em tabela ou log |

## Regressão

| Rodada | Resultado |
|---|---|
| Homologação descartável | `vazio121`, `zerar121`, `essencial122`, `trabalho122`, `tela122`, `convite123`, `tela123`, `sessao124` e `tela124` passaram |
| Produção descartável | `vazio121`, `essencial122` e `sessao124` passaram. `convite123` falhou pela razão abaixo e não foi repetido em produção: a correção é só no teste |
| Simulação, testes que passam pela sessão | `a2a111`, `access14`, `backlog`, `chat110`, `live24`, `operations33`, `portal114`, `support51`, `api59`, `gov116`, `service40`, `kits57`, `mcp43` e `webhooks41` passaram |
| Simulação, telas | `tela34`, `tela35`, `tela84`, `tela110`, `tela114` e `telas-evo` (31 áreas) passaram |
| Cópia e restauração | 35 tabelas na cópia, 36 comparações iguais no banco restaurado, com sessões, tentativas, códigos e regras |

- `convite123` esperava um cookie novo depois de criar a fábrica. A sessão agora continua a mesma, então o teste passou a usar o cookie que já tinha.
- `support51` falhou uma vez, ao lado dos testes de instância, e passou sozinho.
- `catalog` não se aplica: procura o endereço de um ensaio antigo, na porta 4173, que não existe na simulação.
- A regressão completa de serviços e telas é a do fechamento da fase.

## Para o usuário fazer

Os cinco passos estão em [Começar a homologação do zero](../manuais-anteriores/acesso.md#começar-a-homologação-do-zero). Sem `--zerar`, a base atual com os exemplos é mantida e não terá o primeiro acesso. Nada disso foi executado na homologação em uso.

## Pendências

- Segundo fator e login corporativo.
- O prazo total novo vale para sessões abertas depois da mudança.

## Reversão

`git revert` do commit e a cópia feita antes da migração `0019`. Sessões abertas deixam de valer.
