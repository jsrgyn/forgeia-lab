# Modelo de aplicativo em React Native

Aplicativo pequeno com lista, detalhe, formulário, estado vazio, erro e testes. Os dados são inventados e ficam na memória.

| Onde | O que tem |
|---|---|
| `src/tipos.ts` | Os tipos do domínio |
| `src/servico.ts` | O acesso aos dados. Troque aqui pela sua API |
| `src/App.tsx` | Qual tela aparece e os estados de carga e erro |
| `src/telas/` | Lista, detalhe e formulário |
| `src/App.test.tsx` | Os testes de componente |

## Antes de mudar

1. Use só componentes nativos: `View`, `Text`, `Pressable`, `TextInput`, `FlatList`. Elemento da web não existe no aparelho.
2. Todo texto fica dentro de `Text`.
3. Não coloque senha nem chave no código: qualquer pessoa abre o pacote do aplicativo.
4. Compilar para Android pede o SDK e uma chave de assinatura. Para iOS, pede macOS, Xcode e conta de desenvolvedor.

O modelo não traz as pastas `android` e `ios`. Elas nascem quando a pessoa responsável prepara a compilação nativa.
