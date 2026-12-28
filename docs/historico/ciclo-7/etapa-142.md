# 142 · Manuais e entrega

- Estado: VALIDADA em 28/12/2026
- Base: commit da etapa 141, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| README curto, com imagem feita com dados inventados | [README.md](../../../README.md) |
| Instalação dos três ambientes, operação e escolha entre manter e zerar | [instalacao](../../instalacao/README.md) |
| Especificação do produto e técnica | [produto](../../especificacao/produto.md), [técnica](../../especificacao/tecnica.md) |
| Um guia por tela do menu, na mesma ordem, e um por papel | [manuais](../../manuais/README.md) |
| Referência gerada das operações | [referência](../../manuais/referencia-operacoes.md) |
| Tutoriais sem número de etapa | [tutoriais](../../tutoriais/README.md) |
| Relatórios, progresso e manuais antigos, guardados | [histórico](../README.md) |
| Decisões vigentes separadas das substituídas | [decisoes.md](../../decisoes.md) |
| Ajuda da tela aponta o guia certo; textos de tela sem etapa nem ciclo | `apps/web/Pecas.jsx`, `apps/web/main.jsx`, `apps/web/conteudo/introducoes.json` e módulos |
| `sh lab32 build --rede` para a primeira construção em máquina nova | `lab32` |

## Conferências automáticas

| Teste | O que garante |
|---|---|
| [guarda142.py](../../../tests/guarda142.py) | Recusa etapa, ciclo, commit e data de validação nos textos do produto. O próprio teste planta uma citação e exige a recusa |
| [docs118.py](../../../tests/docs118.py) | Links, âncoras, comandos, nomes de tela, e um guia para cada item do menu e o contrário |
| [historico142.py](../../../tests/historico142.py) | Cada arquivo antigo está no lugar novo, com o mesmo conteúdo, salvo o endereço dos links |
| [manual142.py](../../../tests/manual142.py) | Executa os comandos do manual como estão escritos |

```sh
python3 -B tests/guarda142.py
python3 -B tests/docs118.py
python3 -B tests/historico142.py
. ./engine.sh
sh instancia criar staging manualh && python3 -B tests/manual142.py homologacao manualh
sh instancia criar production manualp && python3 -B tests/manual142.py producao manualp
python3 -B tests/manual142.py simulacao
```

## Resultado

Tudo abaixo rodou com as imagens construídas já com os textos desta etapa.

| Conferência | Resultado |
|---|---|
| Guarda dos textos | Aprovada. A citação plantada foi recusada |
| Manuais | 332 documentos, 2.206 links, 147 comandos e 51 telas com guia, sem problema |
| Histórico | 227 arquivos no lugar novo. 226 iguais, salvo o endereço dos links; o outro é o índice de progresso |
| Referência das operações | Igual ao código, 32 módulos |
| Manual da homologação, manter e zerar | Seguido como escrito em instância descartável, 54 s |
| Manual da produção | Seguido como escrito em instância descartável, 26 s |
| Manual da simulação | Seguido como escrito, 14 s |
| Tutoriais 7 a 17 | Percorridos na tela |
| Serviços na simulação | 71 de 71 |
| Telas na simulação | 67 de 67. `tela50` e `tela135` só passaram depois de corrigido o roteiro |
| Bases vazias | `tela122`, `usuarios126` com `tela127`, `cena140` com `tela140`, e `tela141` |
| Kits fora da lista do ensaio | `design69`, `marketing70`, `social71`, `sales72`, `data73`, `finance74`, `ops75`, `legal76` e `ceo77` aprovados |
| Cópia limpa do Git | `limpa118.sh` aprovado: imagens compiladas sem rede e banco vazio até o esquema 0027 |

### O que falhou no caminho

- **Ponte antiga:** `tela128` e `tela129` falharam pela ponte aberta antes desta versão. Todas as telas foram repetidas por uma ponte nova. Quem já tem o portal aberto precisa fechar e abrir de novo.
- **`tela50`:** com mais de 100 execuções na base, o campo vira busca, e o roteiro só sabia usar a lista.
- **`tela135`:** uma execução interrompida deixou uma ligação aberta. O roteiro agora encerra a sobra antes de começar.
- **`marketing70` e `social71`:** exigiam a frase "Não reconferido online", que virou "Sem conferência automática com a fonte". O teste passou a exigir a frase nova.
- **`devkit68`:** continua falhando. A mensagem de commit, única parte dele que mudou aqui, passa. O teste para depois, na liberação: a simulação tem cinco defeitos de ensaio abertos, e o bloqueio é o esperado. É assim desde a [linha de base](etapa-119.md).

## Limites

- A pasta do laboratório é fixa nos comandos. Por isso o manual foi seguido em instâncias descartáveis nesta mesma pasta, e não em uma cópia em outro lugar.
- Os tutoriais 7 a 17 foram percorridos na tela. Nos demais, só os comandos e os nomes foram conferidos.
- Os limites do produto estão no [relatório final](relatorio-final.md#limites-conhecidos-do-produto).

## Reversão

`git revert` do commit desta etapa devolve os documentos antigos ao lugar anterior. Não há migração de banco.
