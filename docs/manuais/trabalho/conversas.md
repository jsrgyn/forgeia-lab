# Conversas

Salas de texto entre pessoas e agentes, com custo e tempo limitados. Servem para discutir, pedir opinião e registrar decisões.

Menu: **Meu trabalho → Conversas**. Situação: as salas são reais e ficam dentro da plataforma. A resposta do especialista depende do motor de IA do ambiente. Nada vai para um aplicativo de mensagens de fora.

## Quem pode

| Quem | O que faz |
|---|---|
| Quem lê Atendimento | Vê as salas de que participa |
| Quem edita Atendimento | Abre salas e envia mensagens |
| Quem responde pela sala | Convida, convoca especialista, transfere e encerra |
| Funções Engenharia, Operações e QA | Decidem formalmente |
| Funções Produto e QA | Validam a proposta de um agente |

## Antes de começar

- Para convocar um especialista, tenha um [agente ativo](../cadastros/agentes.md).
- Para uma sala de demanda, tenha o código da [demanda](demandas.md).

## Campos

| Campo | O que escrever | Regra |
|---|---|---|
| **Tipo** | Setor, Demanda, Reunião ou Direta | Reunião exige pauta. |
| **Setor** | A função do processo | A lista mostra funções, como QA, e convida quem as tem. |
| **Limite de mensagens** | Quantas mensagens a sala aceita | De 2 a 500. Começa em 200. |
| **Teto em BRL** | Gasto máximo com modelos | Vazio, sem teto. |
| **Guardar por (dias)** | Prazo de guarda | De 1 a 365. Começa em 90. |

O limite de chamadas a modelos vai de 0 a 200. Começa em 40.

## Passos

### Abrir uma sala

1. Escolha **Abrir sala**.
2. Preencha nome, tipo e pessoas.
3. Em reunião, escreva a pauta, um item por linha.
4. Confirme.

### Conversar

1. Escreva em **Enviar mensagem**. Use @ e o nome para chamar alguém.
2. Se precisar, anexe um arquivo md, txt, csv, json ou log de até 200 KB.
3. Use **Marcar como lidas** ao terminar.

### Convocar um especialista

1. Escolha **Convocar especialista**.
2. Escolha o agente e o nome dele na conversa.
3. Marque o que ele pode: analisar, propor ou validar.
4. Indique a pessoa responsável.
5. Chame-o com @ e o nome.

O agente só lê o que todas as pessoas da sala podem ler. Um agente pode repassar a outro no máximo quatro vezes.

### Transformar uma mensagem em trabalho

Use **Levar mensagem a um setor** e escolha a mensagem. Só ela vai, sem o resto da conversa. Veja [Trabalho dos setores](demandas.md#trabalho-dos-setores).

### Registrar uma decisão

1. Escolha **Decidir formalmente**.
2. Escreva a decisão e o motivo.
3. Confira em **Histórico de decisões**.

Para comparar caminhos, use **Discutir alternativas** com 2 a 6 opções.

### Fechar uma reunião

1. Escolha **Gerar ata**.
2. Outra pessoa confere e usa **Aprovar ata**.
3. Quem responde pela sala usa **Encerrar sala**.

## Resultado

A sala guarda mensagens, decisões, custo e quem participou, pelo prazo escolhido.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Reunião exige pauta” | Pauta vazia. | Escreva ao menos um item. |
| “Demanda inexistente neste projeto” | Código errado. | Confira em [Demandas](demandas.md). |
| “Só quem responde pela sala convida” | Você é participante. | Peça a quem responde. |
| “Limite de mensagens da sala atingido” | A sala chegou ao teto. | Abra outra sala. |
| “Custo desconhecido com teto definido” | O modelo não tem preço cadastrado. | Cadastre o preço em [Custos](../inteligencia/custos.md) ou tire o teto. |

## Limites

- Mensagem nunca vale como aprovação. Só a decisão formal fica registrada como decisão da sala.
- Decisão na sala não muda a etapa da demanda. Para isso, use [Demandas](demandas.md).
- Não escreva senhas nem dados pessoais nas mensagens.

## Veja também

- [Mensagens](../integracoes/mensagens.md), para avisos e e-mail
- [Orquestradores](../cadastros/orquestradores.md), para dividir trabalho entre agentes
