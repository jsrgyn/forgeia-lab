# Fase 2 · Interface

- Etapas: 146, 147, 148 e 149.
- Fechamento: 29/12/2026, 12:13 (UTC−3).
- Nada foi enviado a servidor remoto nesta retomada. Homologação e produção do usuário não foram atualizadas; elas não existem neste computador.

## 1. Etapas

| Etapa | Registro | Pronto quando |
|---|---|---|
| 146 | [Base visual com componentes livres](etapa-146.md) | Conferido item a item no registro |
| 147 | [Casca, coleções e painel de detalhe](etapa-147.md) | Conferido item a item |
| 148 | [Leitura e dispositivos](etapa-148.md) | Conferido item a item. Aparelhos só por emulação |
| 149 | [Todas as telas no layout novo](etapa-149.md) | Conferido item a item |

## 2. Regressão

Rodada neste Mac, com base nova, e com o código das etapas 148 e 149 juntas. A árvore só com a 148 não foi testada em separado.

| Grupo | Resultado |
|---|---|
| Telas | 71 de 71 no código final: 67 da linha de base e `tela146` a `tela149` |
| Telas em instância descartável | `tela127`, `tela138`, `tela139`, `tela140`, `tela144`, `tela145` e `colecao147` aprovadas |
| Serviços dentro da API | 71 da lista. 52 na primeira rodada; os outros 19 pediam dados que a base nova não tinha e passaram na repetição. Rodados antes dos últimos ajustes da web. Depois deles só mudou `fin112.py`, e `fin112` foi repetido |
| `devkit68` | Aprovado, rodado sozinho em base nova. Falhava nas fases anteriores. Junto com outras suítes, passou do tempo do banco |
| `qa50` | Aprovado pelo roteiro próprio, `sh tests/qa50.sh` |
| Isolamento no banco | `escopos144`, `cofre145` e `alcance147` aprovados em instância descartável |
| Inventário | 1.372 itens guardados, nenhum ausente |

`memoria141`, que falhava por capacidade na fase 1, não foi repetido: a base nova é pequena e não serviria de comparação.

## 3. Revisão independente

Uma sessão de agente revisou a fase inteira só lendo o código. Os achados e as correções estão no registro da [149](etapa-149.md#revisão-por-outra-sessão).

## 4. Cópia e restauração

Não houve migração na fase. A cópia da simulação foi feita e verificada, com 52 tabelas. Não houve restauração.

## 5. Ensaio pela tela

`ensaio149`, em instância descartável, a 390 px e por toque: recusa do passo vazio, rascunho recuperado depois de recarregar, resumo e envio. O banco mostrou uma só gravação.

## Real, contrato e simulação

| Tipo | O que entrou |
|---|---|
| Serviço real na internet | Nenhum pelo produto. Os pacotes e as imagens foram baixados na preparação do Mac |
| Servidor de contrato, na máquina | `cofre145` e `tela145`, com chave inventada |
| Só simulação | As 71 telas e os testes de serviço |
| Provedor de IA | Nenhum. Nenhum gasto |

## Decisões que dependem do usuário

1. Abrir ou não o portal para a rede local, para ver em celular, tablet ou TV de verdade. Riscos no registro da [148](etapa-148.md#relógio-celular-e-tv-foram-por-emulação).
2. Manter ou não `temp.zip` no histórico do repositório remoto. Tirar exige envio forçado, que as regras proíbem hoje.
