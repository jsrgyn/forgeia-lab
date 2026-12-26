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

## Achar uma tela

Escreva o que quer fazer em **O que você quer fazer?**, por exemplo "suspender acesso" ou "custo". Use as setas e Enter, ou clique. O atalho é Ctrl+K, ou ⌘K no Mac. A busca só mostra o que o seu perfil abre.

## Início

O **Início** reúne o que espera por você, o que está parado e atalhos do seu trabalho. Quem só acompanha vê os números da fábrica.

## Conta e aparência

Abra o seu nome no topo para ver **Minha conta**, escolher a aparência (como no sistema, clara ou escura), abrir o **Modo TV** ou sair.

## Situação dos serviços

O indicador no topo diz **No ar**, a quantidade de avisos ou **Com problema**. Ele abre a página `/status`, que também funciona sem entrar.

| Quem abre | O que vê |
|---|---|
| Qualquer pessoa | Operacional ou indisponível |
| Administrador, operador e suporte | Servidor, banco, executor de trabalhos e serviços opcionais, com versão, última verificação e o que fazer quando algo falha |

Quando o executor de trabalhos para, os cadastros continuam abertos e a fila dos agentes espera. O mesmo resultado pode ser lido por programa em `/api/health` e `/api/readiness`, sem detalhe técnico.
