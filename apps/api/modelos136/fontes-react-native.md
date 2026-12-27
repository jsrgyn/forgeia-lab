# React Native: fontes oficiais e o que elas mudam no trabalho

Texto próprio, feito a partir da documentação oficial consultada em 27/12/2026. Confira a página antes de decidir por versão.

## Versão

- A versão mais nova é a 0.89, com documentação de dezembro de 2026: https://reactnative.dev/versions
- O Expo SDK 58 usa React Native 0.88 e React 19.3: https://docs.expo.dev/versions/latest/
- `SafeAreaView` e `ImageBackground` saíram do pacote principal na 0.89: https://reactnative.dev/docs/components-and-apis

## Tela, lista e teclado

- Estilo é objeto e a área de toque não passa do elemento pai: https://reactnative.dev/docs/style
- `FlatList` desenha por lotes. `keyExtractor` e `getItemLayout` ajudam: https://reactnative.dev/docs/optimizing-flatlist-configuration
- `KeyboardAvoidingView` pede `behavior` nos dois sistemas: https://reactnative.dev/docs/keyboardavoidingview
- React Navigation é o caminho comum da comunidade: https://reactnative.dev/docs/navigation

## Aparelho e segurança

- Segredo não vai no pacote e `AsyncStorage` não é cifrado: https://reactnative.dev/docs/security
- O cofre do aparelho guarda valores pequenos: https://docs.expo.dev/versions/latest/sdk/securestore/
- iOS exige HTTPS e o Android recusa o contrário desde a API 28: https://reactnative.dev/docs/network
- Permissão perigosa se pede em uso e pode ser negada para sempre: https://reactnative.dev/docs/permissionsandroid
- Aviso passa pelos serviços do Android e da Apple: https://docs.expo.dev/push-notifications/overview/
- Gravar no aparelho primeiro e sincronizar depois: https://docs.expo.dev/guides/local-first/

## Sistemas, acesso, testes e lojas

- Arquivos por sistema usam `.ios` e `.android` no nome: https://reactnative.dev/docs/platform-specific-code
- Papel, nome e estado de cada controle: https://reactnative.dev/docs/accessibility
- Teste de componente não cobre o código nativo: https://reactnative.dev/docs/testing-overview
- Android pede pacote AAB assinado: https://reactnative.dev/docs/signed-apk-android
- iOS pede Xcode e conta de desenvolvedor: https://reactnative.dev/docs/publishing-to-app-store
