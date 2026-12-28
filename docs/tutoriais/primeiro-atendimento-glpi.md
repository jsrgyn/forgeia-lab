# Primeiro atendimento com GLPI

Você vai receber um chamado do GLPI de ensaio, resolver e responder.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoas: Davi, de Operações, e Lia, que fez o pedido.
- O GLPI deste exercício é um servidor local de teste, disponível só na simulação. Nenhum GLPI real é acessado.

## Passos

### Conectar

1. Como Davi, abra **Atendimento → Incidentes e mudanças → Incidentes e problemas**.
2. Em **Conexões GLPI → Nova conexão**, use nome `GLPI ensaio 01` e endereço `contrato local`. Marque `consultar`, `acompanhar` e `comentar`.
3. No cartão da conexão, clique em **Testar sem escrita**.
4. Nos formulários de mapeamento do cartão, ligue a entidade `Matriz` a `Aurora` e o usuário `lia.ficticia` a `Lia`.
5. Clique em **Ativar**.

### Receber

1. Em **Ensaio do GLPI → Executar no servidor de contrato**, escolha `novo chamado` e escreva `Impressão travada 01`.
2. No cartão da conexão, clique em **Sincronizar**.

### Atender

1. Abra **Atendimento → Chamados → Atendimento**.
2. No cartão `Impressão travada 01`, use **Registrar diagnóstico** com `Fila de impressão parada`.
3. Use **Resolver** com `Fila reiniciada pelo atendente`.

### Responder no GLPI

1. Volte a **Incidentes e problemas** e abra **Ferramentas do chamado → Comentar**.
2. Escolha a conexão, o chamado e a visibilidade Pública. Escreva `Pode imprimir novamente`.
3. No cartão da conexão, clique em **Enviar pendentes**.

## Resultado esperado

- A sincronização mostra um chamado recebido. Repetir não cria outro.
- O cartão do chamado mostra "Resolvido".
- Como Lia, em **Meu trabalho → Meus pedidos**, a solução e a nota pública aparecem. O diagnóstico interno não aparece.

## Se não der certo

Se a mensagem disser que a ferramenta não foi concedida à conexão, ela não foi marcada no cadastro. Crie outra conexão.

## Limpeza

Clique em **Desativar** na conexão. O chamado fica no histórico.

As telas completas estão em [Incidentes e mudanças](../manuais/atendimento/incidentes.md) e [Chamados](../manuais/atendimento/chamados.md).
