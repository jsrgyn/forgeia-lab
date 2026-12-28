# 122 · Módulos essenciais fora da simulação

- Estado: validada localmente em 2026-12-25T17:22:36-03:00.
- Base: `1217095`, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Tabela única de disponibilidade: 93 módulos, 15 operações e 5 campos de ensaio, 2 serviços à parte | [ambiente.py](../../../apps/api/ambiente.py) |
| Documentos e ferramentas técnicas nos três ambientes, sem rede e com os mesmos limites. Fora da simulação são opcionais | [servicos122.py](../../../servicos122.py) |
| Conhecimento entregue ao agente em todos os ambientes, com fonte, versão e trecho no resultado. Espera artificial só na simulação | [worker](../../../apps/worker/main.py) |
| Quem responde em cada especialidade. Sem provedor apto, o trabalho espera com o motivo e sem gastar tentativa | [providers.py](../../../apps/api/providers.py) |
| Fábrica nova escreve as próprias regras, com aprovação de outra pessoa | [catalog.py](../../../apps/api/catalog.py), Conhecimento → DNA |
| Menu marca o módulo como indisponível. A tela mostra o motivo e o que falta | `Admin.jsx` |
| Aviso de vazio nas telas que mostravam só o formulário | `evo.py`, Clientes da API, Webhooks, E-mail, Pessoas e agentes, Personalidades |
| A ponte do portal reabre logo depois de fechar | [profiles32.py](../../../profiles32.py) |

A tabela para o usuário está em [O que funciona em cada ambiente](../manuais-anteriores/02-homologacao.md#o-que-funciona-em-cada-ambiente).

## Decisões

- Os kits de área prontos continuam só na simulação. Eles trazem clientes, contratos e números inventados no próprio código.
- E-mail e webhooks abrem na homologação com canal interceptado. Em produção ficam fechados até haver canal autorizado.
- Central de APIs e Google Workspace permitem cadastro e revisão. A rede sem saída continua barrando a chamada externa.
- O motor local por regras atende só **Analista** e **Conhecimento**. Ele copia regra aprovada e cita a fonte. Não é um modelo de IA.
- Nenhum modelo foi contratado, instalado ou chamado.

## Como repetir

```sh
. ./engine.sh
python3 -B tests/ambiente122.py
sh instancia criar staging ensaio
python3 -B tests/vazio121.py ensaio
node tests/tela122.mjs ensaio
python3 -B tests/essencial122.py ensaio
node tests/trabalho122.mjs ensaio
sh instancia criar production ensaioprod
python3 -B tests/vazio121.py ensaioprod
python3 -B tests/essencial122.py ensaioprod
sh instancia remover ensaioprod
sh instancia remover ensaio
```

## Resultado observado

| Critério | Homologação vazia | Produção vazia |
|---|---|---|
| Cadastrar regras, agente, base, documento, vínculo e demanda pelo serviço | Sim | Sim |
| Analista conclui citando a fonte, com versão e trecho | Sim, em 4,9 s | Sim, em 1,9 s |
| Suporte, sem provedor apto | Aguardou com o motivo, zero tentativas | Aguardou com o motivo, zero tentativas |
| Operações de ensaio | Recusadas | Recusadas |
| Módulos fechados, com motivo e o que falta | 21 | 24 |
| Documentos e ferramentas técnicas | No ar | No ar |

- Guarda: nenhuma comparação de ambiente fora da tabela, das sementes e da configuração de início.
- Telas da homologação vazia: 97 percorridas em 390×850, 850×390, 800×850, 1280×850 e 1920×1080. Sem rolagem lateral, sem erro 500, sem exemplo e sem botão de ensaio. Todas têm aviso de vazio ou motivo, menos duas: Suporte abre na busca e Estrutura já traz os setores padrão.
- Tela do trabalho nos mesmos cinco tamanhos: Analista mostra quem respondeu e as fontes, Suporte mostra a espera com o motivo.
- O portal aceita 30 entradas por minuto. Espere um minuto entre os testes de tela e o `essencial122`.
- Na produção a entrada é recusada por desenho. A prova usou o mesmo aplicativo em outro processo do contêiner, sem essa trava.

| Regressão da simulação, com as imagens desta etapa | Resultado |
|---|---|
| Serviços | 46 suítes novas, 32 antigas, `bi113`, `sec97`, `markdown84`, 4 fluxos, `adapters46`, 6 kits de área e 6 roteiros passaram |
| Repetidos sozinhos | `aval105`, `cat115`, `ciclo86`, `databases48`, `editor47` e `rag81` falharam em paralelo e passaram isolados |
| Telas, em sequência | 61 de 62 passaram |
| Falhas que já existiam na [119](etapa-119.md) | `devkit68` e `tela36` |

`tela108` escolhia sempre o último grafo de teste. Com 675 nós acumulados, o mapa, que mostra os 300 mais ligados, cortava parte dele. O teste agora procura uma tabela com a vizinhança inteira. O módulo não mudou.

## Memória

VM com 3.906 MiB. Uso medido por contêiner, em MiB.

| Serviço | Limite | Homologação descartável | Simulação, durante a regressão |
|---|---|---|---|
| api | 384 (768 na simulação) | 98 | 248 |
| worker | 384 | 80 | 87 |
| db | 384 | 30 | 158 |
| web | 384 | 18 | 46 |
| office66 · documentos | 512 | 37 | 210 |
| tools67 · ferramentas | 1.024 | 8 | 154 |
| data48 · base de exemplo | 192 | não existe | 67 |
| mcp60 · contrato local | 384 | não existe | 67 |
| **Total** | | **271** | **1.037** |

A homologação do usuário, ainda na versão anterior, usa 270 MiB. Simulação, homologação do usuário e duas instâncias descartáveis couberam juntas, com cerca de 1.860 MiB medidos. A carga dos serviços à parte em homologação foi leve. Por isso eles só sobem com 300 MiB livres cada, além de uma reserva de 400 MiB. Se não couber, o ambiente sobe sem eles e avisa.

## Limites

- Sem modelo conectado, só Analista e Conhecimento concluem trabalho em homologação e produção.
- Quem está em duas fábricas e entra por convite cai na primeira. A etapa 124 refaz a entrada.
- Pessoa criada depois da etapa 120 tem uma chave técnica. Telas antigas, como Estrutura e Auditoria, ainda mostram a chave no lugar do nome. Hoje isso só aparece em teste, porque não há tela para criar pessoa. Fica para as etapas 126 e 131.
- A homologação do usuário não foi atualizada.

## Reversão

Reverta o commit, rode `sh lab32 build` e suba o ambiente. Não há migração nesta etapa.
