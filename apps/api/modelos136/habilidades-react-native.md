=== React Native: componentes nativos e estilo
finalidade: Montar telas de aplicativo só com componentes nativos
fontes: https://reactnative.dev/docs/components-and-apis · https://reactnative.dev/docs/style
instrucoes:
1. Use `View`, `Text`, `Pressable`, `TextInput`, `ScrollView` e `FlatList`. Elemento da web não existe no aparelho.
2. Todo texto fica dentro de `Text`. Texto solto derruba a tela.
3. Estilo é objeto. Crie com `StyleSheet.create`, com nomes que dizem o papel.
4. Toque de 48 pontos ou mais. A área de toque não passa da borda do elemento pai.
5. Respeite recorte de tela e barra do sistema. O `SafeAreaView` saiu do pacote principal na versão 0.89.
6. Não fixe largura. Teste aparelho pequeno, grande e deitado.
exemplos: Botão: `Pressable` com `accessibilityRole` igual a `button`, altura mínima de 48 e o texto em `Text`.
testes: O verificador recusa elemento da web e texto fora de `Text`. Confira a tela com a fonte do sistema ampliada.
=== React Native: navegação
finalidade: Levar a pessoa entre telas do aplicativo sem perder o caminho
fontes: https://reactnative.dev/docs/navigation · https://reactnative.dev/docs/backhandler
instrucoes:
1. O botão voltar do Android sai da tela atual antes de sair do aplicativo.
2. Passe identificadores entre telas, não o registro inteiro.
3. Cada tela tem título anunciado pelo leitor.
4. React Navigation é o caminho comum da comunidade. Pacote novo pede autorização antes.
5. Link que abre o aplicativo não leva dado sensível, e o destino confere a permissão.
exemplos: Lista abre detalhe pelo identificador. Se o item sumiu, a tela explica e oferece voltar.
testes: Entre no detalhe, volte pelo botão do sistema, gire o aparelho e reabra pelo link.
=== React Native: listas longas
finalidade: Mostrar muitas linhas no aplicativo sem travar
fontes: https://reactnative.dev/docs/optimizing-flatlist-configuration · https://reactnative.dev/docs/flatlist
instrucoes:
1. Use `FlatList` ou `SectionList`. `ScrollView` com muitos itens monta tudo de uma vez.
2. Dê `keyExtractor` com o identificador do item.
3. Linha de altura fixa: informe `getItemLayout`.
4. Mantenha a linha leve e com `memo` quando ela redesenha sem mudar.
5. Peça os dados por página e mostre o fim da lista.
6. Ajuste `initialNumToRender` e `windowSize` só depois de medir em aparelho simples.
exemplos: Mil pedidos: páginas de 50, próxima página perto do fim e aviso de lista vazia em `ListEmptyComponent`.
testes: Role rápido mil itens em aparelho simples. Procure espaço em branco e memória que só cresce.
=== React Native: formulários e teclado
finalidade: Fazer formulários de aplicativo que o teclado não atrapalha
fontes: https://reactnative.dev/docs/keyboardavoidingview · https://reactnative.dev/docs/textinput
instrucoes:
1. Envolva a tela em `KeyboardAvoidingView` e defina `behavior` nos dois sistemas.
2. Use `keyboardShouldPersistTaps` igual a `handled` para o primeiro toque no botão valer.
3. Escolha o teclado do dado com `inputMode` e o preenchimento com `autoComplete`.
4. Senha usa `secureTextEntry` e nunca vai para registro.
5. O campo tem rótulo visível e `accessibilityLabel` igual.
6. Falha no envio mantém o texto digitado.
exemplos: Quantidade: `inputMode` igual a `numeric`, conferência ao enviar e mensagem abaixo do campo.
testes: Preencha no aparelho pequeno com o teclado aberto. O campo e o botão precisam continuar alcançáveis.
=== React Native: armazenamento e segredo no aparelho
finalidade: Guardar dados no aparelho sem expor segredo
fontes: https://reactnative.dev/docs/security · https://docs.expo.dev/versions/latest/sdk/securestore/
instrucoes:
1. Nenhum segredo vai no código: qualquer pessoa abre o pacote do aplicativo.
2. `AsyncStorage` não é cifrado. Sirva-se dele só para preferência e dado sem valor.
3. Sessão fica no Keychain do iOS e no Keystore do Android.
4. Guarde pouco. Valor grande pode ser recusado pelo cofre do aparelho.
5. No iOS o cofre pode sobreviver à reinstalação. Limpe na primeira abertura.
6. Chave de serviço de terceiros fica em um servidor seu, que faz a chamada.
exemplos: Mapa pago: o aplicativo pede ao seu servidor, e o servidor usa a chave.
testes: Procure no pacote gerado por chaves e endereços internos. Saia da conta e confira o cofre vazio.
=== React Native: uso sem conexão
finalidade: Manter o aplicativo útil sem conexão e sem perder trabalho
fontes: https://docs.expo.dev/guides/local-first/ · https://reactnative.dev/docs/network
instrucoes:
1. Grave primeiro no aparelho e envie depois.
2. Mostre a situação de cada registro: na fila, enviando, aceito ou recusado.
3. Cada envio tem um código único, para repetir sem duplicar.
4. Decida antes o que vale quando duas pessoas mudam o mesmo registro.
5. Tente de novo com espera crescente e limite.
6. Tráfego só por HTTPS. O iOS exige e o Android recusa o contrário desde a API 28.
exemplos: Vistoria no campo: salva no aparelho com “na fila” e muda para “aceito” quando o servidor confirma.
testes: Corte a rede no meio do envio, feche o aplicativo e volte. Nada pode sumir nem duplicar.
=== React Native: permissões
finalidade: Pedir permissão do aparelho na hora certa e aceitar a recusa
fontes: https://reactnative.dev/docs/permissionsandroid
instrucoes:
1. Peça só quando a pessoa usa o recurso, com uma frase que explica o motivo.
2. Trate três respostas no Android: concedida, negada e não perguntar mais.
3. Sem permissão, ofereça outro caminho.
4. Declare no iOS o texto de motivo de cada permissão.
5. Peça a menor permissão que resolve.
6. A pessoa pode retirar a permissão depois. Confira a cada uso.
exemplos: Foto da muda: pede a câmera ao tocar em fotografar. Se negada, oferece escolher da galeria.
testes: Negue, negue para sempre e retire nas configurações. A tela precisa explicar e seguir.
=== React Native: notificações
finalidade: Enviar avisos ao aparelho com permissão, utilidade e segurança
fontes: https://docs.expo.dev/push-notifications/overview/
instrucoes:
1. Explique o valor do aviso antes de pedir a permissão.
2. O envio passa pelos serviços do Android e da Apple, com credenciais no servidor.
3. O texto do aviso aparece com a tela bloqueada. Não leve dado sensível.
4. Tocar no aviso abre a tela certa depois de conferir a sessão.
5. O endereço do aparelho muda. Atualize e apague o que falhou.
6. Deixe a pessoa escolher os tipos de aviso.
exemplos: “Um pedido espera por você” em vez do nome do cliente e do valor.
testes: Receba com o aplicativo aberto, em segundo plano e fechado. Isso exige aparelho e conta.
=== React Native: diferenças entre Android e iOS
finalidade: Tratar o que muda entre Android e iOS sem dividir o aplicativo
fontes: https://reactnative.dev/docs/platform-specific-code
instrucoes:
1. Comece com o código comum e separe só o que muda.
2. Diferença pequena: `Platform.select`. Diferença grande: arquivos `.ios.tsx` e `.android.tsx` com o mesmo contrato.
3. Lembre do voltar do Android, da sombra, da fonte e da barra do sistema.
4. Não deduza o recurso pela marca do aparelho. Pergunte à interface.
5. Todo teste diz em qual sistema rodou.
exemplos: Escolha de data: um componente com o mesmo contrato e um arquivo por sistema.
testes: Rode o mesmo roteiro nos dois sistemas. Resultado de um não vale para o outro.
=== React Native: acessibilidade móvel
finalidade: Tornar o aplicativo usável com leitor de tela e fonte ampliada
fontes: https://reactnative.dev/docs/accessibility
instrucoes:
1. Tudo o que se toca tem `accessibilityRole` e nome.
2. Diga o estado com `accessibilityState`: marcado, aberto, desligado.
3. Anuncie mudança importante com `accessibilityLiveRegion` no Android e com aviso do sistema no iOS.
4. Esconda do leitor o que é só enfeite.
5. Deixe a fonte crescer com a do sistema.
6. Gesto sempre tem botão equivalente.
exemplos: Estrela de favorito: papel de botão, nome “Favoritar Ipê-amarelo” e estado marcado.
testes: Percorra com TalkBack e VoiceOver e com a maior fonte. O verificador recusa toque sem papel e campo sem nome.
=== React Native: testes
finalidade: Provar o aplicativo por camadas e dizer o que cada uma não cobre
fontes: https://reactnative.dev/docs/testing-overview
instrucoes:
1. Regra de negócio fora do componente, com teste próprio.
2. Componente com Jest e React Native Testing Library, procurando por papel e texto.
3. Troque rede, relógio e recurso do aparelho por versões de mentira.
4. Teste de componente não executa código nativo. Câmera, teclado e aviso pedem aparelho.
5. Registre sistema, versão e aparelho de cada teste manual.
exemplos: “Formulário recusa campo errado”: escreve, toca em salvar e procura a mensagem.
testes: Quebre a regra e veja o teste falhar. Escreva o que ainda depende de aparelho.
=== React Native: preparação para lojas
finalidade: Preparar o aplicativo para as lojas sem publicar
fontes: https://reactnative.dev/docs/signed-apk-android · https://reactnative.dev/docs/publishing-to-app-store
instrucoes:
1. Pacote de JavaScript pronto não é aplicativo pronto. Falta a compilação nativa.
2. Android pede SDK e pacote AAB assinado com a chave de envio. Guarde a chave fora do projeto.
3. iOS pede macOS, Xcode e conta de desenvolvedor.
4. Suba o número da versão a cada envio.
5. Prepare ícone, capturas, política de privacidade e lista de dados coletados.
6. Publicar é decisão de uma pessoa, fora do ForgeIA.
exemplos: Situação honesta: “Pacote de JavaScript gerado. Compilação nativa pendente: falta SDK e assinatura.”
testes: Confira versão, identificador, permissões e textos. Instale o pacote assinado em aparelho real antes de enviar.
