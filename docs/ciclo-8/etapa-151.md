# 151 · Adaptadores de texto

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `b8be2d3`, da [etapa 150](etapa-150.md), branch `forgeia/ciclo-8-143-171`.
- Sem migração.
- **Não testado com o serviço real.** Toda prova usou o servidor de contrato ou o simulador, sem chave verdadeira e sem gasto.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Contrato interno | Um pedido e uma resposta para todos os provedores: texto, imagem de entrada, ferramentas, esquema, limites e consumo | [conversa.py](../../apps/api/conversa.py) |
| Três famílias | Compatível com OpenAI, Anthropic e Gemini, inteiras ou em partes | [conversa.py](../../apps/api/conversa.py) |
| Envio | Até três tentativas, correção de formato até duas vezes, cancelamento e identificador de repetição | [chamada.py](../../apps/api/chamada.py) |
| Corte | O serviço de saída encerra um pedido só, sem tocar nos outros | [saida.py](../../apps/api/saida.py), [cofre.py](../../apps/api/cofre.py) |
| Custo | Consumo parcial entra como estimado. O desconto do cache aparece em Custos | [fin112.py](../../apps/api/fin112.py) |
| Testar modelo | Pergunta, resposta aos poucos, tempo, tokens, custo e **Parar** | [bancada.py](../../apps/api/bancada.py), [Connections.jsx](../../apps/web/Connections.jsx) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Suíte única nas três famílias e no simulador | OK. Os mesmos casos, em `texto151_casos`, rodam nos 10 provedores de texto e no simulador, com o mesmo resultado |
| Ferramentas, inclusive duas juntas | OK nas três famílias, contra o servidor de contrato |
| Queda no meio | OK. Falha clara, sem repetir o que já apareceu, e consumo parcial lançado como estimado |
| Dez ao mesmo tempo param no teto | OK. 2 atendidos, 8 barrados, gasto de 0,0011 em teto de 0,002 |
| Roteiro de teste real | Escrito em [modelos.md](../manuais/inteligencia/modelos.md), seção **Testar com o serviço real**. Três envios, abaixo de 3 centavos de dólar nos preços declarados lá. Falta o usuário rodar |

## Outras provas

- **Parar** responde em menos de 3 s, também com o provedor em silêncio, e o servidor de contrato vê a conexão fechar.
- Com o provedor em silêncio, o valor estimado fica reservado como **Sem resposta**, porque ele ainda pode cobrar.
- `provedores150`, `cofre145` e `tela150` passam com o código novo.
- Na simulação passaram `fin112`, `sec97`, `obs103`, `gov116`, `text62`, `gateway61`, `comp106`, `gravar131`, `tela61`, `tela112` e `telas129`.

## Testes ajustados

- `contrato150` conta o texto do assistente na família Anthropic.
- `tela150` cobre **Testar modelo** e **Parar**.
- `cofre145` passa as chaves cifradas pela entrada padrão. Em instância com muitas conexões, a variável de ambiente estourava o limite do sistema.

## Comandos

```sh
. ./engine.sh
sh lab32 build
sh instancia criar staging f151
python3 -B tests/texto151.py f151
python3 -B tests/provedores150.py f151
python3 -B tests/cofre145.py f151      # um por vez: a rede de contrato usa uma faixa fixa
sh tests/suite.sh host:texto151_sim
```

## Limites

- A regra de cada provedor vem da documentação lida em 29/12/2026. Só o teste com chave confirma.
- Resposta que já apareceu em parte na tela não é repetida sozinha.

## Volta

Reverter o commit. Não há dado novo a desfazer.
