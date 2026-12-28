# 123 · Convite único e dono da instância

- Estado: validada localmente em 2026-12-25T18:36:31-03:00.
- Base: `8a34fcf`, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| `sh lab32 convite`, só em terminal, em homologação e produção | [entrada.py](../../../entrada.py), [profiles32.py](../../../profiles32.py), `sh instancia convite NOME` |
| Um convite vigente e um convite usado por base, garantidos por índice. Resumo, 24 horas e dez tentativas | migração `0018`, [convite.py](../../../apps/api/convite.py) |
| Senha com scrypt, sal individual e parâmetros guardados. Dois cálculos por vez | [senha.py](../../../apps/api/senha.py) |
| Primeiro acesso, entrar, sair, primeira fábrica e propriedade | [conta.py](../../../apps/api/conta.py) |
| Telas `/primeiro-acesso`, `/entrar` e boas-vindas | [Acesso.jsx](../../../apps/web/Acesso.jsx) |
| Dono protegido no serviço e por gatilho no banco | migração `0018` |
| Saem o botão e a operação de convite por pessoa, o comando de `access.py` e a recusa de login em produção | `access.py`, `operations33.py`, `Admin.jsx`, `Catalog.jsx` |
| Cópia e restauração com `credentials`, `invites` e `instance_log` | [recovery38.py](../../../recovery38.py) |
| Cookie com nome próprio em instância descartável, porque o navegador não separa por porta | `catalog.py` |

## Decisões

- O resumo do convite inclui o destino do banco. Uma cópia restaurada em outro destino não aceita o convite.
- Os campos são validados antes do convite. Errar a senha não gasta tentativa.
- A recusa de senha comum usa lista própria e regras de sequência e repetição. Nenhum serviço externo é consultado.
- Uma base antiga com as pessoas de exemplo já tem dono. O comando recusa.
- A transferência de propriedade existe no servidor. A tela dela chega com Minha conta, na 124.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/convite123.py ensaio
sh instancia criar production ensaioprod
python3 -B tests/convite123.py ensaioprod
sh instancia criar staging ensaiotela
node tests/tela123.mjs ensaiotela
```

## Resultado observado

| Critério | Resultado |
|---|---|
| Gerar, cadastrar, entrar e tentar outro convite | Homologação e produção: segundo convite recusado |
| Convite errado, vencido, trocado e usado | Mesma situação e mesma mensagem |
| Vinte envios simultâneos | Um dono, uma sessão, dezenove recusas iguais |
| Reiniciar a API e restaurar a cópia | Convite segue usado; nenhum vigente na base restaurada |
| Segredo em claro | Nenhum em log de API, portal, worker e banco, nas tabelas, no registro e nos arquivos da cópia |
| Teclado e 390 px | Fluxo completo só com teclado; cinco tamanhos sem rolagem lateral |
| Dono | Banco recusou suspender, apagar, rebaixar e criar segundo dono sem convite |
| Tempo do cálculo | 0,25 s no contêiner, com 32 MB |

## Regressão

Simulação com esta versão, suítes de serviço e testes isolados: tudo passou, menos `devkit68`, que já falhava antes do ciclo por um defeito de ensaio aberto na base. Dez suítes falharam na rodada em paralelo e passaram quando repetidas sozinhas:

- por tempo de espera ou edição concorrente: `aval105`, `cat115`, `databases48`, `design49`, `graph108`, `maturidade87`, `rag81` e `sec97`. A base da simulação tem 82 mil registros e a máquina virtual, dois processadores;
- por limite de webhooks: `webhooks41` e `gov116`. O teste `gov116` deixava uma inscrição aberta a cada rodada, até chegar ao limite de dez. Agora ele a pausa no fim. As dez que sobraram foram pausadas, sem apagar nada.

`rag81` passou a rodar em série.

Telas: 62 rodadas, 61 passaram ao fim. `tela36` já falhava antes do ciclo. `tela34` usava o campo de convite que saiu do portal e foi adaptada: mede o mesmo na busca de módulos. `tela82` depende da base criada pela `tela81` e passou ao receber o nome dela. `telas-evo` passou com a lista de módulos desta etapa.

`vazio121`, `zerar121`, `essencial122` e `tela122` em instância nova são repetidas no fechamento da fase.

## Limites

- Segundo fator e login corporativo não existem.
- A sessão ainda fica na memória da API e cai ao reiniciar. A 124 a leva para o banco.
- Uma cópia feita com convite vigente, restaurada no mesmo destino em até 24 horas, ainda aceita aquele convite, porque também não tem dono.

## Reversão

`git revert` do commit da etapa e a cópia feita antes da migração `0018`. A migração só acrescenta tabelas e regras.
