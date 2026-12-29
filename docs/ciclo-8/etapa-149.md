# 149 · Todas as telas no layout novo

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit da [etapa 148](etapa-148.md), branch `forgeia/ciclo-8-143-171`.
- Sem migração.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Formulário longo | Vem em passos. O erro prende no passo, voltar guarda o texto e há resumo antes de enviar | [Etapas.jsx](../../apps/web/Etapas.jsx), [Formulario.jsx](../../apps/web/Formulario.jsx) |
| Página inteira | **Ver tudo de uma vez** mostra todos os campos. O navegador guarda a escolha | [Etapas.jsx](../../apps/web/Etapas.jsx) |
| Campos opcionais | Recolhidos em **Mais opções** | [campos.jsx](../../apps/web/campos.jsx), [Evo.jsx](../../apps/web/Evo.jsx) |
| Rascunho | Guardado neste navegador e recuperado a pedido. Senha, segredo e arquivo não entram | [Etapas.jsx](../../apps/web/Etapas.jsx) |
| Definir limite | Valor, Tokens, Chamadas e Segundos ficam à vista, com o aviso de preencher pelo menos um | [fin112.py](../../apps/api/fin112.py) |
| Estilo | Tamanho e letra só pelas medidas comuns. Nenhuma classe sem uso | [estilo149.py](../../tests/estilo149.py) |

Um formulário de módulo vira passos com sete campos ou mais. Nas telas próprias, com três grupos e oito campos ou mais.

## Pronto quando

| Critério | Resultado |
|---|---|
| Captura de cada tela nas sete larguras, sem defeito de leitura | OK. 819 imagens de 117 telas e abas em `.local/tmp/capturas149`, fora do Git. `leitura148` sem defeito |
| Inventário igual ao da etapa 143 | OK. 1.372 itens guardados, nenhum ausente, 16 novos |
| Todos os roteiros de tela | OK no código final: as 67 da linha de base e `tela146` a `tela149`. Em instância descartável: `tela127`, `tela138`, `tela139`, `tela140`, `tela144`, `tela145`, `colecao147` e `usuarios126` |
| Nenhum estilo antigo | OK. `estilo149` passa e acusa os dois defeitos plantados |
| Tamanho antes e depois | Tabela abaixo |
| Tempo de abertura das 10 telas | Tabela abaixo. Diferenças de −19 a +25 ms, sem piora que se repita |
| Fábrica ao vivo, monitor, editor e processo | OK. `tela139`, `tela140` e os roteiros do editor e do processo passam. A cena retoma do mesmo ponto depois de queda da API |

### Tamanho

Antes é o commit `241ba4d`, da etapa 147. Inclui as mudanças da 148 e da 149.

| Arquivos | Antes | Depois | Compactado, antes | Compactado, depois |
|---|---|---|---|---|
| CSS | 100.486 bytes | 104.476 bytes | 19.783 | 20.881 |
| JS, total | 2.526.012 bytes | 2.537.775 bytes | 822.122 | 825.905 |
| JS inicial | 338.605 bytes | 339.694 bytes | não medido | não medido |

### Tempo de abertura

Tempo do meio em cinco aberturas completas, com as duas versões no ar, alternadas, na mesma API e na mesma base. Não há registro de uso real: as dez telas foram escolhidas por serem o caminho do dia a dia.

| Tela | Antes | Depois |
|---|---|---|
| Visão geral | 465 ms | 468 ms |
| Demandas | 459 ms | 448 ms |
| Arquivos | 449 ms | 446 ms |
| Agentes | 472 ms | 467 ms |
| Estrutura | 454 ms | 467 ms |
| Usuários | 451 ms | 464 ms |
| Fábrica ao vivo | 479 ms | 498 ms |
| Custos e orçamento | 487 ms | 512 ms |
| Minha fila | 488 ms | 469 ms |
| Operação | 471 ms | 468 ms |

Duas medidas foram feitas. Em Custos, a primeira deu 501 e 493 ms, e a segunda, 487 e 512 ms. A diferença fica no tamanho da variação de uma medida para outra.

## Como repetir

```sh
. ./engine.sh
node tests/tela149.mjs
sh instancia criar staging ens149 && node tests/ensaio149.mjs ens149 && sh instancia remover ens149
python3 -B tests/estilo149.py && python3 -B tests/estilo149.py --defeito
mkdir -p .local/tmp/capturas149
for i in 1 2 3 4 5 6; do CAPTURAS=.local/tmp/capturas149 node tests/leitura148.mjs $i/6 & done; wait
```

## Revisão por outra sessão

Outra sessão de agente leu as mudanças e os critérios, sem a conclusão de quem fez. Apontou treze itens. Os onze de código foram corrigidos; os outros dois, de teste e de registro, também foram tratados.

- O clique duplo em **Continuar** podia enviar sem conferência.
- O foco fugia para outro campo enquanto a pessoa digitava.
- A quantidade de tokens era tratada como segredo e se perdia no rascunho.
- O resumo mostrava nome técnico em campo de busca.
- O código sugerido da demanda voltava velho com o rascunho.

`tela149` cobre os três primeiros. As correções passaram pelos testes, mas não por uma segunda revisão.

## Roteiros ajustados

- `ui.mjs`, `tela128` e `tela83b` ligam a opção de página inteira.
- `tela51` e `tela92` clicam no botão de enviar, porque o formulário ganhou outro botão.
- `tela104` e `tela128` aceitam base nova, com poucos registros. `tela128` exige mais de 50 demandas.
- `tela66` usa o rótulo novo, em português.
- `tela139` confere o aviso de coluna escondida e abre a janela maior para ler a coluna.

## Limites

- Nas telas de módulo, itens escolhidos por busca e textos do editor não entram no rascunho.
- Os roteiros antigos usam a opção de página inteira. Os passos são provados por `tela148` e `tela149`.
- `estilo149` procura o nome da classe no código. Uma classe citada só em comentário passa.
- Um texto técnico vindo de módulo pode aparecer em inglês se não estiver na lista de nomes de [Pecas.jsx](../../apps/web/Pecas.jsx).

## Reversão

`git revert` do commit desta etapa e nova construção da web e da API.
