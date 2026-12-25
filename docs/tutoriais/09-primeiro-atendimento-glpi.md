# 9 · Primeiro atendimento GLPI

Você vai receber um chamado do GLPI de ensaio, resolver e responder.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfil Davi (Operações).
- O "GLPI" é um servidor local de teste. Nenhum GLPI real é acessado.

## Passos

1. Abra **Incidentes e problemas → Conexões GLPI → Nova conexão**. Nome `GLPI ensaio 01`, endereço `contrato local`. Marque `consultar`, `acompanhar` e `comentar`.
2. No cartão da conexão, clique em **Testar sem escrita**.
3. Use **Mapear entidade**: `Matriz` para `Aurora`. Use **Mapear usuário**: `lia.ficticia` para `Lia`.
4. Clique em **Ativar**.
5. Em **Ensaio do GLPI → Executar no servidor de contrato**, escolha `novo chamado` e escreva `Impressão travada 01`.
6. Clique em **Sincronizar**.
7. Abra **Central de atendimento → Chamados**. No cartão `Impressão travada 01`, use **Registrar diagnóstico** com `Fila de impressão parada`.
8. Use **Resolver** com `Fila reiniciada pelo atendente`.
9. Volte a **Incidentes e problemas → Ferramentas do chamado → Comentar**. Escolha a conexão e o chamado, visibilidade Pública e texto `Pode imprimir novamente`.

## Prova

O resultado da sincronização mostra um chamado novo. O cartão mostra "Resolvido". Sincronizar de novo não cria outro.

Entre como Lia e abra **Portal do solicitante → Minhas solicitações**: ela vê a solução e a nota pública, mas não o diagnóstico interno.

## Se não der certo

"Ferramenta não concedida a esta conexão" indica que a ferramenta não foi marcada no passo 1. Crie outra conexão.

## Limpeza

Clique em **Desativar** na conexão. O chamado fica no histórico.

Continue no [guia 36](../manuais/36-atendimento.md).
