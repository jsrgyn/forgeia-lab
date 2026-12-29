# 148 · Leitura e dispositivos

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `241ba4d`, com o trabalho em andamento de `1d85c8c`. Branch `forgeia/ciclo-8-143-171`.
- Sem migração.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Quebra de texto | Só entre palavras. Endereço, impressão e identificador longo são marcados e podem quebrar | [Pecas.jsx](../../apps/web/Pecas.jsx) |
| Listas | A lista mede a própria largura e passa de tabela a menos colunas ou cartões. Quando esconde coluna, avisa. Tabela dentro de registro vira cartões e não perde coluna | [Lista.jsx](../../apps/web/Lista.jsx), [pecas.css](../../apps/web/pecas.css) |
| Relógio, até 280 px | Uma pendência por vez. Só vale para quem abre já nesse tamanho | [Relogio.jsx](../../apps/web/Relogio.jsx), [Casca.jsx](../../apps/web/Casca.jsx) |
| Celular | Ação principal embaixo, registro na tela toda, alvos de 44 px | [pecas.css](../../apps/web/pecas.css) |
| Tablet | Menu recolhido, lista e registro lado a lado | [casca.css](../../apps/web/casca.css) |
| Tela grande e TV | Letra maior acima de 1920 px; painel de TV recalculado | [monitor.css](../../apps/web/monitor.css) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Teste de leitura em todas as telas | OK. `leitura148`: 117 telas e abas e 78 abas de registro aberto, sete larguras, nenhum defeito. As telas também em dois temas e com texto longo. A primeira medição desta retomada acusou 227 |
| O teste falha com defeito plantado | OK. Com `--defeito`, acusou de 111 a 207 vezes em cada uma das seis partes |
| Capturas antes e depois | Em `.local/tmp/148-antes-*` e `148-depois-*`: Demandas e Estrutura a 390, 800 e 1280 px. Fora do Git |
| Criar demanda, decidir pendência e abrir arquivo a 390 px | OK só por toque e só por teclado |
| TV legível a 3 m, sem dado pessoal | OK. Menor letra de 41 px a 1920 e 83 px a 3840. A maiúscula equivale a 14,8 mm |
| Zoom, relógio e tablet | OK |

O teste também exige que, no celular em pé, o conteúdo fique com pelo menos 40% da altura. A faixa de escolher perfil, que só existe na simulação, não entra nessa conta. Essa regra vale para o texto real, não para o texto longo de mentira.

### Defeitos achados no fechamento

| Defeito | Como apareceu | Correção |
|---|---|---|
| No celular, o cabeçalho deixava 20% da altura para o conteúdo | Revisão por outra sessão | Regra de estilo corrigida; o medidor passou a conferir a altura |
| Tabela do monitor passava da tela a 390 px | `tela139` | Vira cartões; o medidor passou a abrir registros e abas |
| A página rolava para o vazio, sobretudo com o celular deitado | `tela140` | Texto só para leitor de tela preso à área que rola; o medidor passou a conferir |
| A lista escondia coluna sem avisar | `tela139` | Aviso embaixo da lista |

## Relógio, celular e TV foram por emulação

Nenhum aparelho de verdade foi usado. As telas foram abertas no navegador de teste com o tamanho e o toque de cada aparelho. O portal só atende no próprio computador.

Abrir para a rede local é decisão do usuário. Riscos: qualquer aparelho da rede alcança a tela de entrada; sem certificado aceito pelos aparelhos, senha e sessão podem ser lidas no caminho; a simulação troca de perfil sem senha e não pode ser aberta.

## Ambiente desta etapa

O projeto mudou de computador. Por decisão do usuário, a raiz oficial passou a ser `/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab`, e o ambiente foi montado do zero neste Mac pelo guia de [preparação](../instalacao/preparacao.md).

- A máquina virtual fica em `/Volumes/Dados/johnathansilvaresende/.forgeia`. No lugar antigo, o endereço do socket passaria do limite do macOS.
- `profiles32.py` falhava na primeira validação de uma máquina nova. Corrigido.
- `temp.zip` saiu do versionamento. O arquivo continua no disco e no commit `1d85c8c`, que já está no repositório remoto. Tirá-lo do histórico exige envio forçado, que as regras proíbem.
- Uma parada anterior, às 10:16, declarou bloqueio. Foi engano: o guia de preparação resolvia.

## Como repetir

```sh
. ./engine.sh
FORGEIA_ENV=simulation sh lab32 portal                                   # em outro terminal
for i in 1 2 3 4 5 6; do node tests/leitura148.mjs $i/6 & done; wait     # cerca de 1 min
node tests/leitura148.mjs --defeito 1/6
node tests/tela148.mjs
```

## Limites

- Nenhum leitor de tela nem aparelho físico foi usado.
- A tela de relógio só aparece para quem abre o portal já pequeno. Quem aumenta o zoom no meio de um cadastro continua no cadastro.
- A regressão rodou com o código final das etapas 148 e 149 juntas. `tela148` já percorre os passos da 149.

## Reversão

`git revert` do commit desta etapa e nova construção da web. Reverter antes a 149, que depende dela.
