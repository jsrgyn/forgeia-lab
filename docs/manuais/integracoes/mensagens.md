# Mensagens

Define os avisos que você recebe e as contas de e-mail da fábrica.

Menu: **Integrações → Mensagens**. Situação: os avisos dentro do portal são reais. Os canais externos são simulados e só aparecem na simulação. O e-mail usa uma caixa local de teste e não existe na produção.

## Quem pode

| Ação | Quem |
|---|---|
| Definir os próprios avisos | Quem grava em Atendimento: perfis Administrador, Operador e Suporte |
| Cuidar das contas de e-mail | Administrador |

Cada pessoa vê só a própria preferência e os próprios avisos.

## Meus avisos

### Receber avisos

1. Escolha **Evento**: aprovação, devolução ou incidente. Cada um tem a sua preferência.
2. Escolha **Canal**. Fora da simulação, só existe o canal interno.
3. Ajuste os campos da tabela.
4. Marque **Autorizo os canais selecionados**. Sem isso, nenhum aviso sai.
5. Use **Salvar preferência**.

| Campo | O que faz |
|---|---|
| **Severidade** | Deixa passar só demandas da prioridade escolhida |
| **Silêncio a partir da hora** e **Silêncio até a hora** | Seguram os avisos nesse período, no seu **Fuso horário** |
| **Intervalo em minutos** | Tempo mínimo entre dois avisos |
| **Limite de tentativas** | Quantos avisos esta preferência pode enviar no total |
| **Canal alternativo** | Usado quando o principal falha. Precisa ser diferente dele |
| **Agrupar em resumo** | Junta vários avisos em um |
| **Lembrar e escalonar aprovações** | Repete o aviso de aprovação que espera |

### Ler os avisos

1. Clique em **Processar fila local**. O envio não é automático.
2. Veja a lista **Meus avisos**.
3. Use **Confirmar leitura**.

O aviso diz só que há uma atualização. O conteúdo fica no portal. Para parar, desmarque a autorização e salve.

Você recebe aviso de aprovação quando a demanda espera a sua função. A devolução avisa a função Autoria.

## E-mail

Disponível na simulação e na homologação. Nada sai do computador.

### Cadastrar uma conta

1. Use **Adicionar conta**.
2. Em **Remetente**, escreva só o começo do endereço. O domínio é sempre `example.invalid`.
3. Escolha **Leitura**, **Envio**, **Setor** e **Limite de operações**.
4. Teste a leitura e o envio nos botões da conta.

### Ler e encaminhar

1. Use **Ler entrada**. A mensagem chega em quarentena.
2. Use **Encaminhar à triagem**. Ela segue para [Chamados](../atendimento/chamados.md), na aba **Entrada de fora**.

### Mudar o texto de uma notificação

1. Escolha **Notificação** e **Idioma**.
2. Em **Editar modelo**, altere **Assunto**, **Texto** e a versão formatada. Use só `{code}` e `{version}` como variáveis.
3. Use **Salvar nova versão**.
4. Em **Ver prévia ou testar entrega**, confira o resultado.
5. Use **Usar como padrão do setor** ou **Usar nesta notificação** para escolher a conta de envio.

O acesso da conta vence em 30 minutos. Use **Renovar acesso**. **Desativar conta** encerra a leitura e o envio.

## Erros comuns

| Situação ou mensagem | Causa | O que fazer |
|---|---|---|
| `Sem consentimento` | A autorização está desmarcada | Marque e salve |
| `Horário de silêncio` | O aviso caiu no período de silêncio | Processe a fila depois |
| `Orçamento esgotado` | O limite de tentativas acabou | Aumente o limite |
| `Intervalo mínimo` | O último aviso foi há pouco | Espere o intervalo |
| `Variável inválida` | O modelo usa outra variável | Use só as duas permitidas |

## Limites

- SMS, WhatsApp, Web Push e mensagem de equipe são ensaios da simulação.
- Estas contas são de ensaio. Para o agente mandar e-mail ou Slack de verdade, use [Sistemas e APIs](sistemas.md#e-mail-slack-e-navegador).

## Veja também

- [Minhas atividades](../trabalho/atividades.md)
- [Navegação](../navegacao.md)
