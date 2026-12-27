# Modelo de página em React

Página pequena com lista, detalhe, formulário, estado vazio, erro e testes. Os dados são inventados e ficam na memória.

| Onde | O que tem |
|---|---|
| `src/tipos.ts` | Os tipos do domínio |
| `src/servico.ts` | O acesso aos dados. Troque aqui pela sua API |
| `src/rota.ts` | A rota pelo endereço, sem biblioteca |
| `src/telas/` | Lista, detalhe e formulário |
| `src/App.test.tsx` | Os testes de componente |
| `src/apoio/teste.tsx` | O apoio dos testes. O executor usa a cópia dele |

## Antes de mudar

1. Troque o domínio em `tipos.ts` e `servico.ts`.
2. Mantenha os quatro estados de cada tela: carregando, erro, vazio e pronto.
3. Escreva o teste junto com a mudança.
4. Não coloque senha nem chave no código: tudo o que vai para o navegador é público.
