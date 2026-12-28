# Navegação

Cada tela tem endereço próprio. Você pode recarregar, voltar pelo navegador, guardar nos favoritos e mandar o endereço a um colega. Quem não tem permissão vê a explicação e o nome de quem pode conceder. Quem não entrou faz o login e volta para a tela pedida.

## Partes da tela

| Parte | Para que serve |
|---|---|
| Topo | Ambiente, fábrica em uso, busca de telas, situação dos serviços, avisos e sua conta |
| Menu lateral | Telas que o seu perfil abre, por categoria. O botão no canto do topo recolhe o menu para ícones; a escolha fica guardada no navegador |
| Título | Nome da tela, a natureza dela (Cadastro, Operação, Somente leitura ou Padrão da plataforma) e o botão principal. Fica à vista enquanto o conteúdo rola |
| Conteúdo | O trabalho da tela |

No celular o menu abre como gaveta pelo botão do topo.

## Categorias e abas

O menu segue o trabalho: primeiro o que você faz, depois o que você configura. Quando vários recursos tratam do mesmo assunto, eles ficam em abas de uma só tela. **Bases de conhecimento**, por exemplo, tem **Bases**, **Conteúdo**, **Quem usa** e **Testar**.

| Natureza | O que esperar |
|---|---|
| Cadastro | Você cria e altera registros |
| Operação | Você muda o andamento de um trabalho |
| Somente leitura | Você só consulta |
| Padrão da plataforma | Vem pronto e não muda pela tela |

O administrador vê todas as telas, com filtro por natureza, em **Sistema → Padrões da plataforma → aba Todas as telas**.

## Achar uma tela

Escreva o que quer fazer em **O que você quer fazer?**, por exemplo "suspender acesso" ou "custo". Use as setas e Enter, ou clique. O atalho é Ctrl+K, ou ⌘K no Mac. A busca também acha pelo nome antigo da tela e só mostra o que o seu perfil abre. Endereço antigo guardado nos favoritos leva à tela nova.

## Início

O **Início** reúne o que espera por você, o que está parado e atalhos do seu trabalho. Quem só acompanha vê os números da fábrica.

Enquanto falta algo para a fábrica funcionar, o Início mostra o próximo passo do [Roteiro de implantação](roteiro-implantacao.md). Pedidos de cadastro enviados a você também aparecem ali.

## Listas e registros

Todas as telas funcionam do mesmo jeito.

- **Buscar:** escreva parte do nome, com ou sem acento. O filtro e a página ficam no endereço, e você pode mandar a lista filtrada a um colega.
- **Mais itens:** a lista traz os mais novos. Use as páginas ou a busca para chegar aos outros.
- **Criar ou agir:** a operação fica recolhida, com o nome do que ela faz. Abra, preencha e confirme. Quando o efeito é difícil de desfazer, a tela diz o que vai acontecer antes.
- **Escolher em lista longa:** o campo vira busca. Escreva parte do nome.
- **Detalhes técnicos:** código, impressão e dados para suporte ficam ali, com botão de copiar.
- **Filtrar e ordenar:** use **Filtros** e clique no título da coluna. **Limpar** volta ao começo.
- **Abrir:** clique no nome. O registro abre ao lado da lista, com abas. Na janela estreita, ocupa a tela toda.
- **Salvar:** o erro aparece junto do campo. Se você sair com texto por salvar, a tela pergunta antes.
- **Duas pessoas no mesmo registro:** quem salva depois vê o que mudou. **Reaplicar o que escrevi** junta o seu texto ao registro atual; **Recarregar e descartar o meu** fica com o que está salvo.
- **Inativar:** tira o registro das listas de escolha e mantém o histórico. **Reativar** desfaz.
- **O que é e como usar:** explica a tela, com um exemplo preenchido. Depois de recolhida, a explicação fica recolhida neste navegador.

## Conta e aparência

Abra o seu nome no topo para ver **Minha conta**, escolher a aparência (como no sistema, clara ou escura), abrir o **Modo TV** ou sair.

## Situação dos serviços

O indicador no topo diz **No ar**, a quantidade de avisos ou **Com problema**. Ele abre a página `/status`, que também funciona sem entrar.

| Quem abre | O que vê |
|---|---|
| Qualquer pessoa | Operacional ou indisponível |
| Administrador, operador e suporte | Servidor, banco, executor de trabalhos e serviços opcionais, com versão, última verificação e o que fazer quando algo falha |

Quando o executor de trabalhos para, os cadastros continuam abertos e a fila dos agentes espera. O mesmo resultado pode ser lido por programa em `/api/health` e `/api/readiness`, sem detalhe técnico.
