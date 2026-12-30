# Meus pedidos

É o balcão de quem precisa de ajuda. Você pede um serviço, relata um problema e acompanha a resposta.

Menu: **Meu trabalho → Meus pedidos**. Situação: real. O pedido abre um chamado na própria plataforma.

## Quem pode

| Perfil ou função | O que faz |
|---|---|
| Quem tem acesso a Pedidos, como o perfil Usuário | Abre e acompanha os próprios pedidos |
| Funções Operações e Engenharia | Veem **Para a equipe**, perguntam e anexam |

Você só vê os seus pedidos. As notas internas da equipe nunca aparecem para você.

## Antes de começar

A equipe precisa ter criado as filas em [Chamados](../atendimento/chamados.md). Sem elas, a tela avisa e não abre pedido.

## Campos

| Campo | O que escrever | Regra |
|---|---|---|
| **Tipo** | Serviço, Problema ou Demanda | Demanda é uma melhoria que você quer. |
| **Assunto** | Um resumo | De 5 a 120 caracteres. |
| **Detalhes** | O que aconteceu, onde e quando | De 10 a 2.000 caracteres. |
| **Resultado esperado, para demanda** | O que você quer ver pronto | Obrigatório no tipo Demanda. |
| **Impacto** | Quanto isso atrapalha | |
| **Urgência** | Quão rápido precisa | |

Não escreva senhas. Descreva o erro com as palavras que apareceram na tela.

## Passos

### Procurar uma solução pronta

1. Escreva o que precisa em **O que você precisa**.
2. Escolha **Procurar solução pronta**.
3. Se nada resolver, faça o pedido.

### Fazer um pedido

1. Vá a **Nova solicitação**.
2. Escolha tipo e serviço.
3. Preencha assunto e detalhes.
4. Confirme.

### Acompanhar

1. Abra o pedido em “Minhas solicitações”.
2. Se a equipe perguntou algo, use **Responder dúvida**.
3. Para acrescentar uma informação, use **Enviar mensagem**.
4. Para mandar um arquivo, use **Anexar evidência**.

### Encerrar

1. Se resolveu, escolha **Confirmar atendimento**.
2. Se não resolveu, escolha **Reabrir** e diga o que falta.
3. Use **Avaliar** para dar uma nota de 1 a 5.

### Atender, se você é da equipe

1. Abra **Para a equipe**.
2. Use **Perguntar** quando faltar informação.
3. Use **Anexar para a equipe** para guardar um arquivo que a pessoa não vê.
4. Faça o atendimento em [Chamados](../atendimento/chamados.md).

O pedido também pode seguir direto a um setor, quando a fábrica tem uma regra para isso. Veja [Trabalho dos setores](demandas.md#trabalho-dos-setores).

## Resultado

O pedido mostra a situação e o que foi respondido. As mudanças aparecem em **Novidades** até você usar **Marcar como lido**.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| “A equipe ainda não criou as filas de atendimento.” | Falta configurar o atendimento. | Avise o Suporte ou um administrador. |
| Arquivo recusado | Tipo ou tamanho fora do limite. | Use txt, csv, log, md, png ou pdf de até 400 KB. |
| Pedido de um colega não aparece | Cada pessoa vê só os seus. | Peça ao colega para acompanhar. |

## Limites

- Até 8 anexos por pedido, guardados por 180 dias.
- Um pedido do tipo Demanda não cria a demanda sozinho. A equipe avalia antes.
- O pedido não sai da plataforma. A integração com GLPI é outra parte e está em [Chamados](../atendimento/chamados.md).

## Veja também

- [Guia do usuário](../papeis/usuario.md)
- [Navegação](../navegacao.md)
