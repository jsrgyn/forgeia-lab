# Origem e licença das peças

Os arquivos marcados abaixo como adaptados vêm do repositório público [TailGrids/tailgrids](https://github.com/TailGrids/tailgrids), com licença MIT.

- Revisão: `e3ccf6af42f1f8fb5bed463a74cd2b02d455d22f`.
- Pacote baixado em 29/12/2026, SHA-256 `93e17b0dd17541d8042dc957d33ee1d6720058a23824d49eb51c597acd18748c`.
- Pasta de origem: `apps/docs/src/registry/ui`.
- Nada veio do site, dos blocos Pro ou do template File Manager. O arquivo `pro-blocks.reference.css` do repositório não foi usado.

## Arquivos

| Aqui | Origem | O que mudou |
|---|---|---|
| `cn.js` | `packages/cli/src/templates/utils/cn.ts` | Sem tipos |
| `base.jsx` | `button`, `input`, `text-area`, `native-select`, `checkbox`, `radio-input` | Controles nativos no lugar dos de `react-aria-components`; foco com contorno de 3 px no lugar do halo claro; alvo de 44 px; texto quebra entre palavras; o passar do mouse não clareia mais o fundo, o que derrubava o contraste |
| `selo.jsx` | `badge` | Borda na cor da situação e texto na cor comum, para manter o contraste |
| `cartao.jsx` | `card` | Sem largura mínima fixa |
| `aviso.jsx` | `alert` | Papel `note` por padrão; `alert` só quando é urgente |
| `avatar.jsx` | `avatar` | Só iniciais, sem `@base-ui/react`, que não foi aprovada |
| `tabela.jsx` | `table` | A área que rola tem nome e recebe foco |
| `esqueleto.jsx` | `skeleton` | Escondido do leitor de tela |
| `progresso.jsx` | `progress` | Papel, valor e nome ARIA na própria barra; nome obrigatório |
| `paginacao.jsx` | `pagination` | Botões, com a página atual em texto |
| `caminho.jsx` | `breadcrumbs` | Ligações da plataforma e nome em português |
| `abas.jsx` | `tabs` | Teclado próprio: setas, Home e End; quebra em linhas no lugar de rolar |
| `menu.jsx`, `menuaberto.jsx` | `dropdown` | O botão é nativo; a lista só é baixada ao abrir; ação parada diz o motivo |
| `dica.jsx`, `dicaaberta.jsx` | `tooltip` | O texto também vai na descrição do controle |
| `arquivo.jsx`, `linhatempo.jsx`, `arvore.jsx` | — | Escritos aqui. O TailGrids não tem estas peças |

O diálogo, a gaveta e a escolha com busca continuam com o código da plataforma ([Dialogo.jsx](../Dialogo.jsx), [Casca.jsx](../Casca.jsx) e [Pecas.jsx](../Pecas.jsx)): usam `<dialog>` do navegador e busca no servidor. Só a aparência mudou.

Os ícones são do pacote `lucide-react`, licença ISC.

## Licença do TailGrids

MIT License

Copyright (c) 2025 Tailgrids, <hello@tailgrids.com>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
