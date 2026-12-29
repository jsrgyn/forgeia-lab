# 148 · Leitura e dispositivos

- Estado: EM ANDAMENTO, interrompida pelo usuário em 29/12/2026, 07:21 (UTC−3), para continuar em outro dispositivo.
- Base: commit `241ba4d`, branch `forgeia/ciclo-8-143-171`.
- Sem migração. Não validada: não trate esta etapa como pronta.

## Já escrito

- Quebra só entre palavras. As regras antigas de `overflow-wrap:anywhere` saíram; ficaram em código, endereço, impressão e identificador (classe `codigo`).
- A lista mede a própria tabela e troca de forma: tabela, menos colunas ou cartões.
- Tela de até 280 px com uma pendência por vez ([Relogio.jsx](../../apps/web/Relogio.jsx)); celular com a ação embaixo; tablet com menu recolhido e duas colunas; letra maior acima de 1920 px; letra da TV recalculada.
- Teste que mede todas as telas ([leitura148.mjs](../../tests/leitura148.mjs)) e roteiro de dispositivos ([tela148.mjs](../../tests/tela148.mjs)).

## Medições até aqui

| Defeito acusado, em sete larguras e com texto curto e longo | Antes | Última medição |
|---|---|---|
| Palavra partida | 529 | 1 |
| Coluna estreita | 159 | 19 |
| Rolagem lateral | 35 | 26 |
| Botão cortado ou fora da tela | 19 | 21 |

Os números de antes vêm de uma versão anterior do medidor. Ele também contava texto que não aparece, por isso a sobreposição (580 antes, 1 depois) não é comparável.

Os últimos ajustes de CSS vieram depois dessa medição e **não foram medidos nem confirmados na tela**: largura mínima das grades, tabelas, etiquetas do monitor, roteiro, barras e cartões do painel.

## Falta

1. Construir a web e repetir `leitura148` até zerar; rodar também com `--defeito`.
2. Endereço em Agentes externos (A2A) deve usar a classe `codigo`. Conferir Organograma e Perfis.
3. Rodar `tela148`, que ainda não foi executado nenhuma vez.
4. Repetir as 67 telas, `tela147` e, em instância descartável, `tela127` e `tela138`.
5. Manuais, este registro, os dois progressos e o commit `fix(portal): [148] corrigir quebra de texto e adaptar telas a cada dispositivo`.
6. Depois: etapa 149 e o portão da fase 2 (`fase-2.md`), com revisão por outra sessão, regressão dos serviços e ensaio pela tela.

## Para continuar em outro dispositivo

A pasta `.local` não vai para o Git: dados da simulação, imagens, pacotes baixados, navegador dos testes e capturas ficam só neste computador. Em outro, é preciso preparar o ambiente pelos guias de instalação antes de construir e testar.

```sh
. ./engine.sh
sh lab32 build
FORGEIA_ENV=simulation sh lab32 portal
node tests/leitura148.mjs 1/3    # e 2/3, 3/3, em outros terminais
node tests/tela148.mjs
```
