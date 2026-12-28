# 118 · README, manuais, tutoriais e entrega final

- Estado: validada localmente em 2026-12-25T10:40:38-03:00.
- Escopo: documentação e testes de documentação. Nenhum código do aplicativo mudou.
- Integração na `main`: concluída em 25/12/2026, no commit `5a2bb7ec27ff`. Veja o [relatório final](relatorio-final.md#integração).

## Entregue

| Item | Onde |
|---|---|
| Abertura do README com situação, início rápido e tabela 87–118 | [README](../manuais-anteriores/README-raiz.md) |
| Índice por tarefa e função | [manuais](../manuais-anteriores/README.md) |
| Dez guias por área e a referência de operações | manuais 31 a 41 |
| Guias separados de simulação, homologação e produção | manuais [01](../manuais-anteriores/01-instalacao-simulacao.md), [02](../manuais-anteriores/02-homologacao.md) e [03](../manuais-anteriores/03-producao.md) |
| Arquitetura, dados, contratos, permissões, estados, decisões, falhas e continuidade | [documentação técnica](../../tecnica/README.md) |
| Onze tutoriais com prova e limpeza | [tutoriais](../../tutoriais/README.md) 7 a 17 |
| Evidências, matriz, riscos e commits | [relatório final](relatorio-final.md) |

## Verificação

```sh
sh tests/suite.sh fluxoA117 fluxoD117
node tests/tutoriais118.mjs
(. ./engine.sh; python3 -B tests/referencia118.py --conferir)
python3 -B tests/docs118.py
sh tests/limpa118.sh
```

Os tutoriais exigem a simulação no ar, o portal em 4232 e os dois fluxos antes. `limpa118.sh` lê o índice do Git: use `git add` antes.

| Verificação | Resultado |
|---|---|
| Tutoriais 7 a 17 pela tela | Aprovados em uma passada |
| Referência contra o aplicativo | 31 módulos iguais |
| Links, âncoras, comandos e nomes de tela | Sem problemas |
| Cópia limpa | Imagens compiladas sem rede e banco vazio migrado até `0016`, com 26 tabelas |

## Limites

- A cópia limpa reaproveitou pacotes e imagens de base já baixados. Uma máquina nova não foi testada.
- O teste de documentos confere nomes e caminhos. Ele não avalia se a explicação é clara.
- 26 links de registros antigos apontam para evidência que não vai para o Git.
- Não há integração contínua no repositório.

## Reversão

Reverta o commit. Não há mudança de dados nem de imagem.
