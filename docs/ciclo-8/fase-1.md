# Fase 1 · Fundação

- Etapas: 143, 144 e 145.
- Fechamento: 29/12/2026, 03:35 (UTC−3).
- Nada foi enviado a servidor remoto. A homologação e a produção do usuário não foram atualizadas.

## 1. Etapas

| Etapa | Registro | Pronto quando |
|---|---|---|
| 143 | [Linha de base e decisões](etapa-143.md) | Conferido item a item no registro |
| 144 | [Configuração por escopo](etapa-144.md) | Conferido item a item. O critério das vinte fábricas vale no ritmo de uma gravação por segundo em cada uma |
| 145 | [Cofre e saída controlada](etapa-145.md) | Conferido item a item |

## 2. Regressão

Rodada com o código final das etapas 144 e 145 juntas. Cada etapa tem o seu commit, mas a árvore só com a 144 não foi rodada em contêiner: nela foram conferidos só os textos e a documentação.

| Grupo | Resultado |
|---|---|
| Telas da linha de base | 65 de 67 na primeira rodada, em cerca de 18 min. As outras 2 passaram depois de ajuste no teste, explicado abaixo |
| Telas novas | `tela144` e `tela145` aprovadas em instância descartável |
| Serviços dentro da API | 65 rodados, dois por vez. 60 aprovados na primeira rodada; os outros 5 (`documents66`, `eng91`, `env95`, `inbox42` e `support51`) passaram rodando um por vez |
| `devkit68` | Falha, como na linha de base, com a mesma mensagem: “8 defeito(s) aberto(s)”. Não é regressão |
| Testes pelo portal | `service40`, `http111`, `limites131`, `cancela137` e `resiliencia117` aprovados. `memoria141` falha |
| Isolamento no banco | `escopos144` e `cofre145`: outra fábrica, outro setor e gravação em nome de outra pessoa recusados |

### Dois testes de tela ajustados

- `telas129` exige que todo módulo tenha uma tela própria, com lista de exceções. **Configuração por escopo** é aba de Fábricas, Estrutura e Agentes, e entrou nessa lista.
- `tela61` procurava uma lista de provedores. A simulação passou de 100 provedores de teste acumulados, e a tela troca a lista por um campo de busca, como projetado. O teste agora aceita os dois. O código dessa tela não mudou na fase.

### `fluxoC117` e a memória

Passou na regressão. Em uma repetição, com outra suíte e uma instância extra no ar, foi encerrado por falta de memória da máquina virtual de 4 GB. Rodado sozinho, passou duas vezes.

### `memoria141` falha, e não é regressão

O teste abre 80 vezes as telas mais pesadas, cinco por vez, e exige que todas respondam. Agora de 1 a 3 respondem “A plataforma está ocupada”. Não falta memória.

| Prova | Código anterior à fase | Código final |
|---|---|---|
| Mesma carga, mesma base, três rodadas alternadas de 80 | 5 recusas em 240 | 7 recusas em 240 |
| Tempo do meio | 3,63 a 3,74 s | 3,64 a 3,68 s |
| Leitura do registro com e sem a regra nova do banco | 43 a 84 ms, sem a regra | 45 a 87 ms, com a regra |

O código anterior falha igual hoje. A base da simulação só acumula: tem 200 mil registros de atividade, contra cerca de 180 mil na etapa 141. A leitura dessas telas percorre a história inteira. O teste não foi afrouxado, e o ajuste de desempenho não é desta fase.

## 3. Revisão independente

Duas outras sessões de agente receberam as mudanças e os critérios, uma para cada etapa, sem a conclusão de quem fez. Os defeitos aceitos foram corrigidos e estão listados nos registros da [144](etapa-144.md) e da [145](etapa-145.md). Os testes foram ampliados para cobri-los. As correções passaram pelos testes, mas não por uma segunda revisão independente.

## 4. Cópia e restauração

| Onde | Resultado |
|---|---|
| Instância com configuração e compartilhamento | Restauração verificada, 53 comparações iguais |
| Instância com chave guardada | Restauração verificada, 53 comparações iguais. A cópia leva só o valor cifrado |
| Simulação | Cópia em 29,3 s, com 52 tabelas. Restauração verificada em 32 s, 53 comparações iguais |

Arquivo cortado e chave ausente foram recusados.

## 5. Ensaio pela tela

Feito em instância descartável, por navegador controlado: definir um valor na fábrica e ver o setor herdar, fixar, pedir e encerrar compartilhamento; cadastrar destino e chave inventada, conferir a conexão no servidor de contrato, revogar a chave e parar o serviço de saída.

## Real, contrato e simulação

| Tipo | O que entrou |
|---|---|
| Serviço real na internet | Só um pedido a `example.com`, sem dado nenhum |
| Servidor de contrato, na máquina | Todas as provas com chave. A chave era inventada |
| Só simulação | As 67 telas e os testes de serviço |
| Provedor de IA | Nenhum. Nenhum gasto |

## Decisões que dependem do usuário

1. Aprovar, recusar ou cortar itens da [lista de 10 pacotes](etapa-143.md#lista-única-de-pacotes). Sem isso, a etapa 146 não começa.
2. Aceitar a leitura do critério das vinte fábricas: atendido no ritmo de trabalho e não no limite da máquina, por falta de processador.
