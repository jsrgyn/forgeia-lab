# Minhas atividades

Reúne em uma lista tudo o que espera decisão ou está em andamento. Serve para decidir sem procurar em cada tela.

Menu: **Meu trabalho → Minhas atividades**. Situação: real. A lista se atualiza a cada 30 segundos.

## Quem pode

| Perfil ou função | Ver | Decidir |
|---|---|---|
| Quem lê Demandas e execuções | Sim, no seu alcance | Só com permissão e função certas |
| Função Produto | Sim | Especificação |
| Função Engenharia | Sim | Plano, código e planos de orquestrador |
| Função QA | Sim | Qualidade e validação final |
| Função Operações | Sim | Implantação, execuções e entrega final |
| Responsável pelo agente | Sim | Delegações do agente |
| Quem tem Aprovar entrega | Sim | Entregas de equipe que outra pessoa pediu |
| Quem pediu a equipe | Sim | Perguntas e escolhas da tarefa |

Quem escreveu ou enviou algo não aprova o próprio trabalho. A tela diz qual função falta.

## O que aparece

A lista junta demandas, execuções, planos, tarefas de plano, delegações, tarefas de equipe e arquivos em ajuste ou revisão.

| Visão | Conteúdo |
|---|---|
| **Para eu decidir** | O que espera por você. |
| **Meus setores e agentes** | O que está sob sua responsabilidade. |
| **Tudo** | O que seu perfil alcança. |

Use **Lista** ou **Quadro**. O quadro mostra até 20 itens por coluna. Os filtros são situação, tipo, setor, agente, responsável e prazo.

## Passos

### Decidir uma atividade

1. Abra **Para eu decidir** e escolha o item.
2. Leia as abas **Pedido** e **Resultado**.
3. Se houver, compare em **Versão anterior**.
4. Escolha a decisão. A janela diz o que acontece e o que não tem volta.
5. Escreva o motivo quando for pedido, com 3 a 350 caracteres. Em tarefa de equipe, o limite é maior.
6. Confirme.

| Decisão | Quando usar |
|---|---|
| **Aprovar** | Está certo e pode seguir. |
| **Devolver para revisão** | Precisa de correção. |
| **Reprovar** | Não deve seguir. |
| **Responder dúvida** | O agente fez uma pergunta. |
| **Corrigir e reenviar** | Você muda o pedido e manda de volta. |
| **Pausar** / **Retomar** | O trabalho precisa esperar ou voltar. |
| **Cancelar** | O trabalho não é mais necessário. |
| **Aprovar entrega final** | Fecha um plano de orquestrador. |

Só aparecem as decisões que cabem naquele item e que você pode tomar.

### Responder a uma tarefa de equipe

1. Abra o item do tipo Tarefa de equipe. O código começa com EQ.
2. Leia a pergunta, a entrega e os itens cumpridos.
3. Responda, escolha uma opção, aprove, devolva ou mande a **Entrega corrigida**.

Na correção, os itens de regra são conferidos de novo. Se outra pessoa respondeu antes, a tela avisa e nada é gravado. Veja [Equipes de IA](../cadastros/equipes.md).

### Decidir o trabalho de um setor

1. Abra o item do tipo Trabalho de setor. O código começa com TR.
2. Leia a entrega, os itens do padrão e o trecho que prova cada um. A tela avisa quando o trecho citado não está na entrega.
3. Aprove, devolva com o que corrigir ou reprove.

Quando a entrega chega de outro setor, aprovar significa receber e reprovar significa recusar a passagem. A recusa volta ao setor anterior com o seu motivo. Veja [Trabalho dos setores](demandas.md#trabalho-dos-setores).

### Decidir várias de uma vez

1. Marque atividades do mesmo tipo.
2. Escolha aprovar, pausar ou retomar.
3. Confira a lista e confirme.

O lote aceita até 20 itens de baixo risco. Os demais pedem decisão no próprio item.

### Combinar um prazo

1. Abra uma demanda.
2. Escolha **Combinar prazo** ou **Mudar prazo**.
3. Preencha **Entregar até** e confirme.

Só as funções Produto e Autoria combinam prazo.

### Ir à origem

Use **Abrir na origem** para ver o registro completo na tela dele. Em itens de arquivo, use **Abrir o arquivo**.

## Resultado

A atividade muda de situação e sai da sua fila. A aba **Linha do tempo** guarda quem decidiu, quando e por quê.

## Avisos

Os avisos chegam por decisão pendente, resposta de agente, prazo e alerta de agente. Eles também aparecem em [Mensagens](../integracoes/mensagens.md).

Durante um [afastamento](../cadastros/estrutura.md#afastamentos), quem substitui vê as pendências da pessoa ausente. A função no processo não é passada.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Você escreveu esta demanda. Outra pessoa com a função…” | A regra separa autor e aprovador. | Avise quem tem a função. |
| “Quem decide esta etapa tem a função…” | Sua função é outra. | Aguarde ou avise a pessoa certa. |
| “Seu perfil só consulta as atividades” | Falta a permissão. | Fale com um administrador. |
| “Escolha atividades do mesmo tipo para decidir juntas.” | O lote mistura tipos. | Separe a seleção. |
| “Esta atividade não é de baixo risco. Decida nela mesma” | O item não cabe em lote. | Abra o item e decida. |

## Limites

- Só a função Operações reprocessa uma execução que falhou.
- Retomar não apaga tentativas anteriores.
- Prazo vencido gera aviso. Ele não cancela o trabalho.

## Veja também

- [Demandas](demandas.md)
- [Arquivos produzidos](arquivos.md)
- [Orquestradores](../cadastros/orquestradores.md)
