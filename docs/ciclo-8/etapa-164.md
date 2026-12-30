# 164 · Colaboração e trabalho em paralelo

- Estado: VALIDADA em 30/12/2026 (UTC−3).
- Base: commit `2532ba7`, da [etapa 163](etapa-163.md), branch `forgeia/ciclo-8-143-171`.
- Migração: 0035, aditiva. Seis colunas em `jobs`, nenhuma tabela nova.
- **Não testado com o serviço real.** A prova usou o servidor de contrato e o Simulador. O desconto do lote vem da documentação da Anthropic, lida em 30/12/2026.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Padrões | Sete jeitos prontos, com quando usar e quando não usar | [modelos_equipe.py](../../apps/api/modelos_equipe.py) |
| Debate, votação e divisão | Rodadas, critério, ata, corte sem perda e decisão de pessoa quando não há acordo | [colaborar.py](../../apps/api/colaborar.py) |
| Recados | Remetente, destino, intenção, tarefa e arquivo citado. Chegam ao agente como dado | [colaborar.py](../../apps/api/colaborar.py) |
| Contribuição e enfeite | Parte do resultado e custo por agente; aviso depois de três partidas iguais | [colaborar.py](../../apps/api/colaborar.py) |
| Fila | Prazo, prioridade, justiça entre fábricas e setores, limite por conexão e por ferramenta contado no banco | [scheduler.py](../../apps/api/scheduler.py) |
| Espera sem vaga | Pessoa, vídeo, lote e limite do provedor devolvem a vaga | [motor.py](../../apps/api/motor.py) |
| Lote e pedidos iguais | Metade do preço quando a pessoa aceita a demora; o igual em curso é aproveitado | [chamada.py](../../apps/api/chamada.py) |
| Executores | De 1 a 4, por configuração | [profiles32.py](../../profiles32.py), [instancia.py](../../instancia.py) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Cada padrão tem exemplo e teste | OK em `padroes164_sim`: os sete, do modelo pronto à entrega |
| Debate sem acordo para no limite e chega à pessoa com a divergência escrita | OK em `padroes164b_sim` |
| Cem execuções de cinco fábricas com dois executores | OK em `paralelo164`: 200 tarefas, uma entrega cada, nenhuma fora da vez |
| Matar um executor no meio | OK. Seis tarefas estavam com ele e o outro as terminou. O provedor recebeu 402 pedidos, para 400 necessários |
| Vinte esperas por aprovação sem vaga | OK, antes e depois da carga |
| Telas nos tempos da tabela durante a carga | **Mais lentas**, com a explicação abaixo |

### Medidas da carga

| Medida | Valor |
|---|---|
| Tempo total, contando 68 s para pedir as cem partidas e a queda de um executor | 350 s |
| Espera na fila | metade até 32 s, 95% até 67 s |
| Pico de memória | API 123 MB, banco 129 MB, executores 118 e 110 MB |
| Trabalhos ao mesmo tempo | 10 na instalação e 4 por fábrica, os limites configurados |

| Tela | Sem carga | Com carga | Tabela do ciclo 7, homologação |
|---|---|---|---|
| Minhas atividades | 283 ms | 787 ms | 196 ms |
| Demandas | 126 ms | 909 ms | 109 ms |
| Agentes | 132 ms | 448 ms | 26 ms |
| Monitor de agentes | 230 ms | 1.152 ms | 268 ms |
| Fábrica ao vivo | 211 ms | 801 ms | 149 ms |

A diferença durante a carga vem da máquina de ensaio. API, banco, dois executores, simulação e servidor de contrato dividiam a mesma máquina virtual de 4 GB. A tabela do ciclo 7 foi medida sem trabalho de agente em curso e com outro volume de dados, por isso a comparação é só uma referência. A causa não foi isolada tela a tela.

## Decisões

- **Vaga única por especialidade** ficou só na simulação, para os ensaios darem o mesmo resultado. Nos outros ambientes ela não protegia nada que os limites de agente, setor, fábrica, conexão e ferramenta já não protejam.
- **Lote só na Anthropic.** A OpenAI exige enviar um arquivo antes, e isso fica fora. Conexão criada antes desta etapa não oferece lote.
- **Juntar pedidos iguais** segue o ajuste que já existia, **Reaproveitar resposta igual**, desligado de início. Votos e pareceres independentes não podem ser juntados sem a pessoa querer.
- **Cancelar uma partida** não cancela o pedido que já está no lote do provedor.
- **Agente conferente** não usa lote.

## Defeitos achados e corrigidos

- Um trabalho interrompido por tempo esgotado no banco prendia o executor para sempre, e a fila parava. O defeito era anterior. `executor164` prova a correção, também para gravação recusada.
- A tela de equipes relia as personas a cada tarefa. Com 261 equipes, levava quase 7 segundos.
- Depois do limite do provedor, o trabalho demorava até 42 segundos para voltar, em vez do tempo pedido. Agora volta para a fila com a hora marcada.
- A persona escolhida na etapa do fluxo era aceita e ignorada.
- `ferramentas158_sim` deixava uma restrição de pasta ligada e derrubava outras suítes. Só o teste mudou.

## Regressão

- Passaram: `jobs`, `rls`, `equipes157_sim`, `equipes160_sim`, `tarefas159_sim`, `ferramentas158_sim`, `service40`, `design49`, `design69`, `orch58`, `gov116`, `midia155_sim`, `fluxos163_sim`, `fluxos163b_sim`, `fluxos163c_sim`, `tela160`, `tela163`, e, em instância, `motor154`, `vagas154`, `equipes160` e `tela154`.
- Cópia e restauração da simulação conferidas com 62 tabelas e 63 comparações.
- `tela164` conferiu cinco telas em sete larguras, sem rolagem lateral e sem falha de acessibilidade.

## Comandos

```sh
. ./engine.sh
sh tests/suite.sh padroes164_sim padroes164b_sim tela164.mjs
sh instancia criar staging par164 && sh instancia workers par164 2 && sh instancia subir par164
python3 -B tests/paralelo164.py par164
python3 -B tests/lote164.py par164
python3 -B tests/executor164.py par164
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 restore REF
python3 -B tests/docs118.py
```
