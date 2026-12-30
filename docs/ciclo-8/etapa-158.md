# 158 · Ferramentas e permissões

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `02eec28`, da [etapa 157](etapa-157.md), branch `forgeia/ciclo-8-143-171`.
- Migração: nenhuma. Liberações, revisões e chamadas usam o registro com versão que já existia.
- **Não testado com o serviço real.** A prova usou o servidor de contrato e o Simulador.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Contrato | Uma classe para toda ferramenta: esquema de entrada e saída, risco, alcance, tempo, tamanho, custo e se pode repetir | [ferramentas.py](../../apps/api/ferramentas.py), [esquema.py](../../apps/api/esquema.py) |
| Registro | Prontas, próprias, kits, biblioteca e habilidades numa lista. Cada cadastro continua no lugar dele | [ferramentas.py](../../apps/api/ferramentas.py), [library.py](../../apps/api/library.py) |
| Permissão | Sete camadas conferidas a cada chamada, com limite por argumento | [ferramentas.py](../../apps/api/ferramentas.py) |
| Aprovação | O trabalho pausa, mostra os argumentos exatos e a decisão vale para uma chamada | [motor.py](../../apps/api/motor.py), [gov116.py](../../apps/api/gov116.py) |
| Código | Python e JavaScript no contêiner sem rede, com arquivos, sistema e memória fechados | [tools67.py](../../apps/api/tools67.py) |
| Própria | Um arquivo na pasta do projeto, com teste. Preso à impressão do conteúdo revisado | [contar_palavras.py](../../apps/api/proprias/contar_palavras.py) |
| Tela | Aba **Liberação para agentes** em Ferramentas e habilidades | [caixa.py](../../apps/api/caixa.py) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Ferramenta própria criada, testada, revisada, liberada e usada; o colega do setor não a usa | OK em `ferramentas158` |
| Cada camada nega sozinha, com o motivo certo | OK em `ferramentas158_sim`. A base passa e só uma coisa muda por vez |
| Descrição ou pedido do modelo não libera nada | OK nas duas provas |
| `..`, atalho para fora, rede, laço sem fim e saída enorme contidos | OK. Vinte tentativas em `cerca158`, treze caminhos na simulação e cinco fugas pedidas pelo modelo |
| Repetir a chamada depois de uma queda não repete efeito | OK. O executor foi derrubado depois de gravar e antes de registrar: um arquivo, versão 1 |
| Ferramentas dos kits e da biblioteca seguem pelo registro único | OK. `kits57`, `library83`, `tech67`, `connectors39`, `central60` e `api59` |

## Decisões

- **Ler não é agir.** A autonomia do agente não impede leitura com ferramenta liberada. Uma política própria ainda impede. `escopos144` prova os dois casos.
- **Gravar na área da tarefa é sugerir.** Um agente com autonomia “sugerir” pode gravar ali. Nada sai da tarefa.
- **Revisão de código próprio** segue a regra da Biblioteca: função Engenharia, diferente de quem pediu.
- **Registro sem conteúdo de fora.** Quando o modelo já leu conteúdo externo, o registro mostra caminho e opção da lista, e só o tamanho do resto. O texto pode ter sido ditado por um ataque.

## Defeitos achados e corrigidos

- O executor não alcançava o contêiner de ferramentas: só a API tinha o canal. Ajustado em [servicos122.py](../../servicos122.py).
- Aprovar a gravação de um agente com autonomia “sugerir” dava “A política mudou”.
- O registro novo da chamada repetia o texto do ataque. Achado por `protecao156`.
- A ação em destaque da tela era suspender. Passou a ser liberar.

## Comandos

```sh
. ./engine.sh
sh prepare67
sh tests/suite.sh ferramentas158_sim kits57 library83 gov116 equipes157_sim profiles83 tela158.mjs telas129.mjs
python3 -B tests/ferramentas158.py INSTANCIA
python3 -B tests/protecao156.py INSTANCIA
python3 -B tests/motor154.py INSTANCIA
python3 -B tests/escopos144.py INSTANCIA
python3 -B tests/agentes133.py INSTANCIA
python3 -B tests/agentes157.py INSTANCIA
python3 -B tests/docs118.py
```

Passaram também `ops90`, `pipe94`, `orch58`, `personas88` e `aval105`. `profiles83` esgotou o tempo de espera uma vez, com três suítes e a instância rodando juntas. Sozinha passa em 3 segundos.

## Conferência visual

Larguras de 200 a 3840, sem rolagem lateral e sem falha de acessibilidade: início, liberar, revisar e conferir.

## Limites

- MCP, API, banco, navegador e mensagem aparecem como indisponíveis, com o motivo. Entram nas etapas 165 e 166.
- Delegar e perguntar a um colega entram na etapa 160.
- A decisão de uma chamada fica em **Autonomia e emergência**. Ainda não aparece em Minhas atividades.
- A homologação do usuário precisa de `sh prepare67` e de subir de novo para rodar código.

## Reversão

Reverta o commit, rode `sh prepare67` e suba de novo. As liberações gravadas ficam no histórico e são ignoradas pela versão anterior.
