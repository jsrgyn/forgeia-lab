# Navegação, listas, formulários e conta

Este guia explica o que é igual em todas as telas: entrar, achar uma tela, usar listas, preencher formulários e cuidar da própria conta. Os guias de cada tela partem daqui.

Situação: real nos três ambientes. Na simulação a entrada é diferente: você escolhe uma pessoa de exemplo e não há senha.

## Entrar

| Ambiente | Endereço | Como entra |
|---|---|---|
| Simulação | http://127.0.0.1:4232 | Escolhe a pessoa e o projeto no topo. Sem senha. |
| Homologação | https://127.0.0.1:4233 | Login ou e-mail e senha. |
| Produção local | https://127.0.0.1:4234 | Login ou e-mail e senha. |

Os três endereços só abrem no próprio computador. Veja a [comparação dos ambientes](../instalacao/README.md).

### Primeira entrada, com o convite

A homologação e a produção local nascem vazias. Um convite único cria a conta de quem será dono da instância.

1. Abra o endereço do ambiente.
2. Preencha **Convite**, **Nome completo**, **E-mail**, **Login** e **Senha**.
3. Repita a senha e escolha **Criar conta e entrar**.
4. Na página de boas-vindas, preencha **Nome da fábrica** e **Sua função no processo**.
5. Escolha **Criar a primeira fábrica**.

O convite vale 24 horas, serve uma vez e aceita 10 tentativas. As demais pessoas entram pela tela [Usuários](cadastros/usuarios.md), sem convite.

### Entrar no dia a dia

1. Preencha **Login ou e-mail** e **Senha**.
2. Use **Mostrar** se quiser conferir o que digitou.
3. Escolha **Entrar**.

Quem recebeu senha provisória escolhe a própria senha na primeira entrada, em **Salvar senha e continuar**.

### Perdi a senha

- Pessoa comum: peça uma senha provisória a um administrador. A plataforma não envia e-mail de recuperação.
- Dono da instância: rode `sh lab32 recuperar` no computador da instalação. O comando mostra um código que vale 1 hora e serve uma vez. Na tela de entrada, use **Tenho um código de recuperação**.

### Regras da senha

- De 12 a 128 caracteres. Espaços e acentos valem.
- Não há símbolo obrigatório.
- São recusadas: senhas comuns, sequências, poucos caracteres diferentes e senhas com seu nome, login ou e-mail.

## Achar uma tela

### Menu lateral

- As categorias abrem e fecham. A da tela atual fica aberta.
- O menu só mostra o que seu perfil abre. Se falta uma tela, veja [Perfis e permissões](cadastros/perfis.md).
- O número ao lado de **Minhas atividades** conta decisões que esperam por você.
- Um item com a palavra “indisponível” existe, mas não funciona neste ambiente. A tela explica o que falta.
- No alto do menu está a fábrica ativa. Quem participa de mais de uma troca por ali. Os dados de uma fábrica não aparecem na outra.
- **Recolher o menu** deixa só os ícones. A escolha fica guardada.
- **Favoritos e recentes** traz as telas que você marcou com a estrela do topo e as últimas que você abriu.
- Em telas estreitas, o menu vira uma gaveta. Use **Fechar menu** para sair dela.

### Busca do topo

1. Aperte Ctrl+K, ou ⌘K no Mac. Também dá para clicar no campo do topo.
2. Escreva o que quer fazer, com palavras comuns. Exemplo: “custo”.
3. Use as setas para escolher e Enter para abrir. Esc fecha.

A busca procura telas, não registros. Ela mostra até 12 resultados. Para achar um registro, use a busca da lista dentro da tela.

### Página inicial

A página **Início** reúne:

| Bloco | O que mostra |
|---|---|
| **Agora** | Decisões suas, equipes em execução, falhas dos últimos 7 dias e gasto do mês contra o teto. Cada número diz de onde veio. |
| **Espera por você** | Decisões suas. |
| **Parado** | O que não anda. |
| **Pediram um cadastro a você** | Avisos de quem depende de um cadastro seu. |
| **Implantar a fábrica** | O que falta para a fábrica trabalhar, para quem cuida disso. |
| **Atalhos do seu trabalho** | Até seis telas do seu perfil. |
| **Tudo o que você pode abrir** | A lista completa. |

O gasto só aparece para quem vê custos da fábrica inteira. Os números de **Agora** se atualizam a cada minuto.

### Topo da página

- O caminho mostra onde você está. O selo do lado diz qual é o ambiente.
- A estrela marca a tela como favorita.
- O botão de tema alterna entre claro e escuro.
- O sinal da situação mostra se os serviços estão no ar. Ele abre a página **Status**.
- **Avisos** lista as notificações por ler.
- O menu da conta tem **Minha conta**, **Aparência**, **Modo TV** e **Sair**.

Cada tela tem uma ajuda própria em **O que é e como usar**. Se você a recolher, ela continua recolhida nas próximas visitas.

## Usar uma lista

1. Escreva na busca da lista. Acentos não fazem diferença.
2. Abra **Filtros** para combinar condições.
3. Clique no título de uma coluna para ordenar. Clique outra vez para inverter.
4. Em **Por página**, escolha 10, 25, 50 ou 100 linhas.
5. Clique em um item para abrir o registro. Em telas largas ele fica ao lado da lista.
6. Use **Fechar registro** para voltar.

### Grade ou lista

O botão **Ver em grade** troca a tabela por cartões. **Ver em lista** volta. A troca mantém busca, filtros, página e itens escolhidos. Cada tela lembra a sua escolha.

### Vários de uma vez

1. Use **Escolher vários**.
2. Marque os itens. **Escolher a página** marca todos os que estão à vista.
3. Escolha a ação na barra que aparece embaixo, como **Copiar endereços**.

### Registro aberto

No alto do registro ficam o título, a situação e uma ação principal. As demais estão no menu ao lado. O **Resumo** traz os responsáveis, as últimas ações e os atalhos. Ao fechar, você volta ao mesmo ponto da lista.

### Endereço

Busca, filtros, página e registro ficam no endereço. Você pode guardar o endereço ou enviá-lo a um colega que tenha o mesmo acesso.

Quando não há resultado, use **Limpar busca e filtros**.

Algumas telas mostram os registros em blocos que abrem e fecham, com tabelas de 25 linhas por página. Nelas, a maior parte das ações pede confirmação.

## Preencher um formulário

- Campo obrigatório traz a palavra “obrigatório”. O erro aparece ao lado do campo.
- **Configuração avançada** e **Mais opções** começam fechadas. Só abra se precisar.
- Textos longos ficam guardados como rascunho no seu navegador até você salvar.
- Ao sair com mudanças, a tela pergunta. Escolha **Sair sem salvar** ou **Continuar editando**.
- Se falta um cadastro anterior, a tela mostra o que falta e abre a tela certa. Ao terminar, você volta ao formulário com o que já tinha escrito. Esse retorno vale por 2 horas, na mesma aba do navegador.
- Se você não pode criar o que falta, a tela diz quem pode e oferece avisar essa pessoa. O aviso sai uma vez por dia.

### Formulário longo, em passos

Um formulário com muitos campos vem dividido em passos.

1. Preencha o passo e escolha **Continuar**. Se faltar algo, a tela mostra o campo e não avança.
2. Use **Voltar um passo** para rever. Nada do que você escreveu se perde.
3. No último passo, confira o resumo e envie.

Prefere tudo na mesma página? Escolha **Ver tudo de uma vez**. O navegador guarda a escolha. **Preencher em passos** volta ao modo anterior.

O que você digita fica guardado neste navegador até enviar. Se a página fechar, ao voltar escolha **Recuperar** ou **Descartar**. Senha, chave e arquivo nunca entram no rascunho. Nas telas de módulo, itens escolhidos por busca e textos do editor não entram neste rascunho. Na nova demanda, o código é sugerido de novo.

### Outra pessoa salvou antes

A tela mostra três valores: como estava, como está e o que você escreveu.

1. Compare os valores.
2. Escolha **Reaplicar o que escrevi** para manter seu texto sobre a versão atual, ou **Recarregar e descartar o meu**.
3. Confira e salve.

## Em cada tamanho de tela

| Tela | Largura | O que muda |
|---|---|---|
| Relógio | até 280 px | Aberto já nesse tamanho, só as pendências, uma por vez. **Abrir** mostra a pendência. **Abrir a tela completa** traz o resto |
| Celular | 281 a 640 px | Menu em gaveta, listas em cartões, botão principal embaixo e registro na tela inteira |
| Tablet | 641 a 1100 px | Menu só com ícones, lista e registro lado a lado |
| Computador | 1101 a 1920 px | Menu, lista e registro |
| Tela grande e TV | acima de 1920 px | Letra maior. Em **Modo TV**, painel que se atualiza sozinho e aceita as setas |

Uma lista sem espaço esconde as colunas menos importantes e avisa embaixo. Para ver tudo, use a grade ou recolha o menu. Se ainda faltar espaço, a lista vira cartões. A palavra não quebra no meio, a não ser em código, endereço e impressão digital.

O portal só abre no próprio computador. Um celular, uma TV ou um relógio de verdade ainda não o alcançam.

## Situação dos serviços

A página **Status** abre sem login. Ela diz **Operacional** ou **Indisponível** e se atualiza a cada 15 segundos. Administrador, Operador e Suporte também veem cada parte: servidor, banco de dados e executor de trabalhos. Serviços opcionais aparecem à parte.

Se o portal não abre, siga [Operação](../instalacao/operacao.md).

## Minha conta

- **Seus dados**: nome, login e e-mail. Só um administrador corrige.
- **Trocar senha**: pede a senha atual.
- **Sessões abertas**: mostra onde sua conta está aberta. Use **Encerrar** em uma delas ou **Encerrar as outras**.
- **Seu uso**: seus acessos recentes.

O dono da instância também vê **Regras de entrada da instância** e **Propriedade da instância**.

A sessão termina após 30 minutos sem uso ou 12 horas no total. O dono pode mudar os dois limites: de 5 a 240 minutos e de 1 a 24 horas. A atualização automática das telas não conta como uso. Se a sessão terminar durante o trabalho, entre de novo na janela que aparece. O texto digitado continua lá.

## Tema

Em **Aparência**, escolha **Como no sistema**, **Claro** ou **Escuro**. A escolha vale só para o navegador atual.

## Teclado

| Tecla | Efeito |
|---|---|
| Ctrl+K ou ⌘K | Abre a busca de telas. |
| Tab | Vai ao próximo campo ou botão. O primeiro Tab oferece **Ir para o conteúdo**. |
| Setas | Percorrem os resultados da busca e as abas de um registro. |
| Esc | Fecha a janela aberta, sem confirmar. Sem janela, fecha o registro. |
| / | Vai para a busca de telas. |
| N | Usa o botão principal do cabeçalho, quase sempre **Novo**. |
| G | Alterna entre grade e lista. |
| ? | Mostra a lista de atalhos. |

As teclas sozinhas não valem enquanto você escreve em um campo. Na lista de atalhos você pode desligá-las.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Login ou senha não conferem.” | Um dos dois está errado. | Confira com **Mostrar**. |
| “Muitas tentativas. Espere…” | Cinco erros seguidos. | Aguarde o tempo indicado. Ele dobra a cada erro, até 5 minutos. |
| “A senha provisória venceu. Peça outra a um administrador” | Passaram 72 horas. | Peça outra. |
| “Você não tem acesso a esta tela” | Seu perfil não abre a tela. | Fale com quem a própria tela indica. |
| “Tela não encontrada” | Endereço errado. | Use a busca do topo. |
| “Dados alterados por outra pessoa. Atualize e repita.” | Alguém salvou antes. | Atualize a tela e refaça a mudança. |
| “Sem resposta do servidor. Confira se o portal está aberto e tente de novo” | O portal parou ou a conexão caiu. | Abra a página **Status**. |
| “Conteúdo com padrão de segredo recusado: use uma referência do cofre” | O texto parece ter senha ou chave. | Retire o segredo. |

## Limites

- Não há segundo fator de login nem entrada pela conta da empresa.
- Cada pessoa pode ter até 20 sessões abertas.
- Favoritos, recentes, menu recolhido e a escolha entre grade e lista ficam só no navegador em que você os marcou, separados por pessoa e por fábrica. Outra máquina começa sem eles.
- Os registros de entrada ficam guardados por 90 dias.
- O endereço de homologação e produção usa certificado local. O navegador pode avisar na primeira visita. Veja [Homologação](../../SUBIR-HOMOLOGACAO.md).

## Veja também

- [Índice dos manuais](README.md)
- [Do convite à primeira entrega](../tutoriais/do-convite-a-primeira-entrega.md)
- [Perfis e permissões](cadastros/perfis.md)
