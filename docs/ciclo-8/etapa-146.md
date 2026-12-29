# 146 · Base visual com componentes livres

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `9c997ec`, branch `forgeia/ciclo-8-143-171`.
- Sem migração. Nenhuma operação do servidor mudou.

O pedido fala em “fase 2 de 8”. O ciclo tem seis fases. Foi executada a fase 2.

## O que mudou

| Item | Onde |
|---|---|
| Aprovação dos dez pacotes pelo usuário, em 29/12/2026 | [decisoes.md](../decisoes.md) |
| Oito pacotes instalados na web, itens 1 a 8 da lista. Os itens 9 e 10 ficam para as etapas que os usam | [package.json](../../apps/web/package.json) |
| Peças adaptadas do TailGrids, com revisão, hash do pacote e licença | [LICENCA.md](../../apps/web/componentes/LICENCA.md) |
| Tailwind na construção, lendo a paleta que já existia. Não há segunda paleta | [estilo.css](../../apps/web/estilo.css), [tokens.css](../../apps/web/tokens.css) |
| Interior das peças trocado, com as mesmas propriedades. As telas mudaram só o nome do elemento | `apps/web/*.jsx` |
| Todas as peças e estados, nos dois temas e em coluna estreita | **Sistema → Peças da interface** |
| Teste de pacotes, licenças e origem; teste das peças | [pacotes146.py](../../tests/pacotes146.py), [tela146.mjs](../../tests/tela146.mjs) |

### O que continua nativo

Campo, seleção, data, marcação, diálogo e gaveta usam os controles do navegador. O `react-aria-components` entra só no menu e na dica, e é baixado quando alguém os abre.

### Um pacote a mais na construção

`@tailwindcss/vite`, item 2, depende de `lightningcss` 1.33.0, licença MPL-2.0. A lista da 143 citava só parte do que o item 2 traz. Ele transforma o CSS na construção e não vai para a tela. A MPL-2.0 exige publicar mudanças feitas no próprio pacote, e nenhuma foi feita.

## Pronto quando

| Critério | Resultado |
|---|---|
| Construção sem rede e repetível | OK. Duas construções com `--network none` deram os mesmos 107 arquivos da imagem `f62c60f12679`. As imagens seguintes desta etapa também foram construídas sem rede, sem a comparação dupla |
| Dependência aprovada, com hash e licença | OK. 8 pacotes da lista, 258 no total. O teste acusa pacote intruso, versão solta, hash fraco e licença fora da lista |
| Roteiros de tela | OK. Na primeira rodada, 63 de 67 passaram. Os quatro restantes passaram depois das correções abaixo |
| Peças: contraste, nome, teclado e foco nos dois temas | OK. `tela146`, três vezes seguidas |
| JS inicial cresce no máximo 15% | OK. De 308.367 para 350.603 bytes, 13,7% a mais |
| Nada do template pago | OK. A busca não achou nome, endereço nem arquivo |

### O que a primeira rodada achou

| Tela | Causa | Correção |
|---|---|---|
| `tela34` | Caixa de marcar encolhida em formulários antigos | Regra de largura deixou de valer para marcação |
| `tela69` | O teste trazia a cor de fundo escura antiga | Valor do teste atualizado; a paleta mudou de propósito |
| `tela128` | Nomes repetidos entre a página de peças e as amostras novas | Amostras com nomes próprios |
| `tela131` | A cor dos botões mudava aos poucos na troca de tema e ficava ilegível por um instante; tabela de oito colunas passava 20 px da tela em 800 px | Troca de cor imediata; a tabela vira cartões um pouco antes |

O foco também se perdia, às vezes, ao fechar um menu. Agora ele volta ao botão depois que o menu sai da tela.

As 67 telas não foram repetidas inteiras depois dessas correções. A rodada completa volta a ser feita na etapa 147 e no fechamento da fase.

## Como repetir

```sh
. ./engine.sh
python3 -B tests/pacotes146.py --construcao
node tests/tela146.mjs                        # com sh lab32 portal aberto em outro terminal
sh tests/suite.sh $(sed -n 's/^tela //p' tests/simulacao141.txt)
```

## Limites

- A construção sem rede usa os pacotes já baixados na camada anterior da imagem. O primeiro `npm ci` precisa da rede e confere cada pacote pelo hash.
- A construção usa mais de 1 GB de memória.
- Três vezes consultei, por engano, o motor `default` do Colima, que não é do laboratório. Foram só leituras (`docker system df`, `docker info`, `docker images` e `colima ls`). Nada mudou lá.
- As quebras de texto da interface ainda são as antigas. A etapa 148 trata delas.

## Reversão

`git revert` do commit desta etapa e nova construção da web.
