# 125 · Perfis e permissões

- Estado: validada localmente em 2026-12-25T20:45:30-03:00.
- Base: commit da etapa 124, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Matriz única: 12 recursos, 11 ações, 11 perfis prontos e o recurso de cada módulo | [matriz.py](../../../apps/api/matriz.py) |
| Porta de toda operação: perfil, negação, função e alcance. Sem direito de gravar, a transação do banco fica só para leitura | [access.py](../../../apps/api/access.py), [admin.py](../../../apps/api/admin.py) |
| Alcance por escritório, setor ou agente, aplicado por política do banco | migração `0020` |
| Cadastro de perfis, cópia ajustada, prévia e o que a pessoa da sessão abre | [perfis.py](../../../apps/api/perfis.py) |
| Tela `/perfis`, menu e botões vindos da mesma resposta | [Perfis.jsx](../../../apps/web/Perfis.jsx), [permissao.js](../../../apps/web/permissao.js) |
| Módulo "Trilha de registros", com exportação para o auditor | [trilha125.py](../../../apps/api/trilha125.py) |
| Lugar do agente e alocação de demanda em um setor | [roster.py](../../../apps/api/roster.py), [structure.py](../../../apps/api/structure.py) |
| Página "Pedidos" para quem só abre solicitações | `Queue.jsx` |

## Decisões

- **Administrador** passa a ser da instância, e não de uma fábrica. Só vê dados das fábricas em que participa.
- O alcance fica no banco porque lista, contagem, busca, exportação, evento, API e MCP leem as mesmas tabelas. Uma consulta nova já nasce limitada.
- O número de versão de um módulo é o mesmo para todos. Se dependesse do alcance, quem soma dois perfis receberia conflito falso ao gravar.
- Ninguém muda o próprio perfil. O dono e o último administrador ativo são protegidos no serviço e no banco.
- Uma regra **Negar** não atinge o administrador. Sem isso, uma regra poderia tirar o último administrador.
- "Decisões do escritório ou do setor" significa ver e encaminhar as demandas do lugar. Aprovar entrega continua com a função Operações e com quem não é autor.

## Migração dos papéis antigos

Cada papel virou um perfil equivalente, com o nome "Acesso anterior", nas bases que já usavam papéis. A comparação foi feita na simulação, pessoa por pessoa, antes e depois da migração: 10 pessoas, 12 recursos, dados internos e restritos.

| Diferença | Por quê |
|---|---|
| Nenhuma ação ganha, por nenhuma pessoa | — |
| A ação Acesso passou a existir só no recurso de usuários e perfis | Já era exigida só ali |
| O recurso de usuários e perfis não tem outras ações | O módulo já recusava quem não tinha a ação Acesso |

Uma base nova não recebe perfis antigos: só os prontos.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/matriz125.py ensaio
node tests/tela125.mjs ensaio
```

`matriz125.py ensaio grade` roda só a comparação de operações. `matriz125.py ensaio alcance` roda o resto.

## Resultado observado

| Critério | Resultado |
|---|---|
| Cada perfil contra cada operação | 11.964 combinações iguais ao esperado, escrito à parte do código |
| Monitores, auditor e pessoa sem perfil | 108 gravações por pessoa recusadas pela API; tabelas iguais antes e depois |
| Setor A contra setor B | Não lê, conta, busca, exporta nem recebe evento. Contagem igual à do banco |
| Credencial da API emitida antes da troca de perfil | Passou a ver só o setor na chamada seguinte |
| Mudança de perfil | Vale na chamada seguinte, sem novo login. A lista na tela é limpa e recarregada |
| Último administrador e próprio perfil | Recusados no serviço e no banco |
| Telas | Cinco tamanhos, sem rolagem lateral. A matriz rola dentro do próprio quadro |

## Falhas encontradas e corrigidas nesta etapa

- O histórico do módulo Estrutura mostrava a quem cuidava do setor A a alocação feita no setor B. Agora a política do banco filtra também esse registro.
- Quem somava um perfil da fábrica inteira com um de setor recebia conflito de versão ao gravar.
- A cópia de um perfil não salvava se a matriz voltasse com linhas vazias.
- A resposta de Pessoas e agentes ganhou a lista de lugares com o nome `nodes`, que integrações usam para a Estrutura. `service40` acusou, e a lista passou a se chamar `lugares`.

## Regressão

| Rodada | Resultado |
|---|---|
| Simulação, serviços | As 46 suítes passaram. 14 falharam na primeira rodada e passaram repetidas uma a uma |
| Simulação, telas | `tela14` (no portal atual), `tela34`, `tela35`, `tela110` e `tela114` passaram |
| Homologação descartável | `essencial122`, `trabalho122`, `convite123`, `matriz125` e `tela125` passaram |
| Cópia e restauração | 37 tabelas na cópia, 38 comparações iguais no banco restaurado, com perfis e lugares dos agentes |

- Das 14 falhas, 12 foram consultas interrompidas por tempo e uma, `gov116`, dependia de um trabalho ainda em curso. O computador entrou em repouso no meio da rodada, o que está no registro de energia do sistema. A última foi a de `service40`, descrita acima e corrigida.
- `essencial122` usava pessoas só com o perfil Operador para aprovar regras de conhecimento e mexer em agentes. Pela matriz, Operador só lê esses módulos. O teste passou a dar o perfil que cada tarefa exige; as recusas conferidas são as mesmas.
- O diário de administração da simulação já tem 86 mil linhas e cada leitura percorre a tabela inteira, de 20 a 90 ms. Não falha, mas pesa. Fica para a próxima migração.
- `ciclo14` e `tela29` foram ajustados à nova operação, mas não rodaram: são da pilha antiga, na porta 4175, e a `tela29` exige aquela base vazia.
- A regressão completa de serviços e telas é a do fechamento da fase.

## Pendências

- `promotion37`, que compara simulação e homologação, entrava na homologação por convite de pessoa, removido na etapa 123. Ele não é rodado: a homologação em uso não recebe teste automático.
- O cadastro da pessoa ganha tela própria na etapa 126.

## Reversão

`git revert` do commit e a cópia feita antes da migração `0020`. A imagem anterior não lê os perfis novos.
