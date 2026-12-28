# Rastros de IA

Cada chamada a um modelo deixa um rastro: tempo, tentativas, fontes e resultado. A tela serve para descobrir por que uma resposta demorou, falhou ou saiu errada.

Menu: **Acompanhar → Rastros de IA**. Situação: o registro é real. O envio a um coletor de fora é opcional. O coletor de ensaio existe só na simulação.

## Quem pode

| Perfil ou função | O que faz |
|---|---|
| Quem lê Registros e trilhas | Abre a tela |
| Função Autoria | Vê só os próprios rastros |
| Funções QA, Produto e Engenharia | Avaliam respostas |
| Funções Operações e Engenharia | Definem objetivos |
| Função Operações | Cuida de destinos, tarifas e retenção |

## Antes de começar

Os rastros surgem quando alguém usa um modelo. Para criar um, use **Testar uma pergunta** nesta tela.

## O que cada seção mostra

| Seção | Conteúdo |
|---|---|
| **Traces** | As chamadas, uma por cartão. |
| **Seguir uma história** | O caminho entre demanda, código, versão e chamado. |
| **Objetivos e alertas** | A meta e o quanto já foi gasto dela. |
| **Por agente** | Volume e falhas de cada agente. |
| **Fontes de conhecimento** | Textos usados nas perguntas de teste. |
| **Conectores e política** | Destinos, tarifas e guarda. |

## Passos

### Investigar uma resposta

1. Em **Traces**, escolha **Filtrar** e informe situação, uso ou modelo.
2. No cartão, escolha **Ver detalhes**.
3. Leia a duração de cada passo e as fontes.
4. Se for QA, Produto ou Engenharia, use **Avaliar** para registrar se a resposta serve.

As situações são ok, abstenção, recusada e falhou. Abstenção quer dizer que não havia fonte suficiente.

### Seguir uma história

1. Abra **Seguir uma história**.
2. Informe um código: rastro, demanda, commit, versão ou chamado.
3. Escolha **Seguir**.

### Definir um objetivo

1. Escolha **Definir objetivo**.
2. Escolha o indicador: disponibilidade, latência ou correção.
3. Informe a meta, a janela, a pessoa responsável e o que fazer se ela não for cumprida.
4. Use **Conferir alertas** quando quiser avaliar.

### Enviar rastros a um coletor

1. Guarde a credencial no cofre. Veja [Sistemas e APIs](../integracoes/sistemas.md).
2. Escolha **Cadastrar destino** e informe endereço, usos e a referência da credencial.
3. Use **Testar com dado sintético**. O teste não leva dado da fábrica.
4. Só depois use **Ativar**.

Se o destino cair, as respostas continuam. Use **Reenviar** quando ele voltar.

### Definir guarda e amostra

1. Escolha **Amostragem e retenção**.
2. Informe a porcentagem com detalhes, de 0 a 100.
3. Informe os dias de consulta, de 1 a 365.

## Resultado

O detalhe mostra o modelo, a revisão, os passos e o custo. O texto da pergunta e da resposta não é guardado no rastro.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| “Credencial ausente no cofre” | A referência não existe. | Cadastre a credencial antes. |
| “sem tarifa cadastrada” | O modelo não tem preço. | Use **Cadastrar tarifa**. |
| Destino recusado | Fora da simulação, o endereço precisa ser https. | Corrija o endereço. |
| Lista curta demais | Autoria vê só os próprios. | Peça a QA ou Operações. |

## Limites

- A lista mostra os 200 rastros mais recentes. As contagens usam até 5.000.
- A quantidade de tokens é uma estimativa.
- Os modelos locais de teste escolhem trechos das fontes. Eles não são modelos de linguagem.
- Conferir alertas é uma ação manual.

## Veja também

- [Tutorial: OpenTelemetry](../../tutoriais/opentelemetry.md)
- [Avaliação de IA](../qualidade/avaliacao-ia.md)
- [Custos](../inteligencia/custos.md)
