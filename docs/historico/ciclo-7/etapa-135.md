# 135 · Editor visual de Markdown

- Estado: validada localmente em 2026-12-26 (America/Sao_Paulo).
- Base: commit da etapa 133, branch `forgeia/ciclo-7-119-142`.

## Escolha do componente

Os três candidatos leram e regravaram por inteiro os mesmos 242 documentos deste repositório.

| Componente | Versão | Licença | Mesmo sentido | Sentido alterado | Não abriu | Tamanho (comprimido) |
|---|---|---|---|---|---|---|
| **Milkdown** | 7.27.0 | MIT | 242 | 0 | 0 | 502 KB (154 KB) |
| MDXEditor | 5.0.4 | MIT | 211 | 25 | 6 | 2,7 MB (920 KB) |
| Tiptap com `@tiptap/markdown`, ainda beta | 3.35.3 | MIT | 223 | 19 | 0 | 521 KB (165 KB) |

Ficou o Milkdown, usado sem a aparência dele. A decisão 4 já autorizava um componente. Entraram 102 pacotes, todos MIT, com versão e hash em [package-lock.json](../../../apps/web/package-lock.json). São baixados só ao montar a imagem. O editor carrega apenas quando a tela tem um campo de texto formatado.

## O que mudou

| Item | Onde |
|---|---|
| Modos Visual e Markdown sobre o mesmo texto, barra com nome e dica, atalhos, menu `/`, tabela editável, link, imagem, código e diagrama | [Escrita.jsx](../../../apps/web/Escrita.jsx) |
| Colagem do Word, do Google Docs e da web, com imagem reduzida e guardada como anexo | [colar.js](../../../apps/web/colar.js) |
| Um só desenho do texto para prévia, leitura e arquivo HTML | [Markdown.jsx](../../../apps/web/Markdown.jsx), [arvore.js](../../../apps/web/arvore.js) |
| Estado Não salvo, Salvando e Salvo, contagem de palavras e rascunho recuperável por pessoa | Escrita.jsx, [rascunhos.js](../../../apps/web/rascunhos.js) |
| Aviso de conflito com os dois textos lado a lado | [Editorial.jsx](../../../apps/web/Editorial.jsx), [Diferenca.jsx](../../../apps/web/Diferenca.jsx) |
| Seis modelos: instrução de agente, habilidade, manual, regra, ata e procedimento | [modelos-texto.json](../../../apps/web/conteudo/modelos-texto.json) |
| O mesmo campo em documentos, agentes, habilidades, perfis, prompts, memória, propostas para bases, artigos, kits e comentários | [campos.jsx](../../../apps/web/campos.jsx), [Pecas.jsx](../../../apps/web/Pecas.jsx), [Evo.jsx](../../../apps/web/Evo.jsx) |
| Anexo de até 60 KB, 120 KB somados. Links para sites aceitos no texto; imagem de fora continua recusada | [editor47.py](../../../apps/api/editor47.py) |

O desenho em HTML que existia no servidor saiu. A exportação HTML é montada na tela pelo mesmo desenho da leitura, sem script.

## Decisões

- Abrir ou trocar de modo não altera o texto. Ao editar, só o trecho mexido é reescrito.
- O que o Visual não mostra por completo fica guardado, e um aviso leva ao modo Markdown.
- Quem revisa lê o documento e comenta, sem o editor do texto.
- Campos sem anexo não aceitam imagem e dizem para colocá-la em um documento.

## Defeitos achados e corrigidos

- Uma tabela com linha incompleta fazia o documento inteiro ser reescrito só por abrir.
- Colar vários parágrafos em uma célula criava colunas.
- Ligar Código sem texto selecionado marcava só a primeira letra.
- Não havia como escrever depois de uma tabela no fim do texto usando toque.
- Abrir, comparar, exportar ou comentar um documento era recusado se outra pessoa salvasse qualquer outro. Vinha da etapa 47.
- Um arquivo aberto acima do limite era cortado. Agora entra inteiro e a tela avisa.

## Como repetir

```sh
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python -Bu - < tests/markdown84.py   # cria a base md84-*
node tests/tela135.mjs md84-XXXXXX
node tests/corpo135.mjs
sh tests/suite.sh editor47 tela84.mjs tela47.mjs
```

## Resultado observado

| Critério | Resultado |
|---|---|
| Documentos reais passam pelo Visual e voltam | 273 documentos e um texto com toda a sintaxe: 274 abrem idênticos e 274 mantêm o sentido depois de editados (`corpo135`) |
| Diferenças de formatação listadas | Em 2 documentos, tabelas com linha incompleta foram completadas com célula vazia e realinhadas |
| Texto sem suporte preservado e sinalizado | Aprovado (`corpo135`, `tela135`) |
| Título, lista, tabela, imagem colada, código e link sem digitar sintaxe; salvar, enviar, publicar por outra pessoa e aparecer na busca do agente | Aprovado (`tela135`) |
| Colagem maliciosa não executa nem vai à rede | Aprovado: script, evento, moldura, formulário, endereço `javascript:` e imagem de fora (`tela135`) |
| Teclado, nomes, contraste e alvos nas cinco larguras | Aprovado (`tela135`) |
| Sem rede | Nenhum pedido saiu do endereço local |
| Versões, comparação, rascunho e exportação | Aprovado (`markdown84`, `tela84`, `tela47`) |
| Serviços | editor47, prompt104, glpi101, mem107, obs103, profiles83, kits57, library83, rag81, design49, mcp43; em instância vazia, saberes134 e agentes133 |
| Telas | 43, 44, 47, 48, 49, 52, 53, 57, 58, 60, 81, 82, 83, 83b, 84, 85, 86, 88, 89, 101, 103, 104, 107, 110, 115, 129, 134; em instância vazia, 130 e 133 |

`tela85` falhou uma vez porque esperava um item de uma lista recolhida; o roteiro agora procura o item visível.

## Limites

- A leitura por programa de voz foi conferida pelos nomes, papéis e estados dos controles, não com um leitor de tela real.
- A colagem foi testada com trechos no formato que o Word e o Google Docs geram, não com os programas abertos.
- O rascunho fica no navegador. Quem troca de computador não o encontra.
- O modo Visual não edita os dados entre `---` no início do documento.
- As telas antigas dos ciclos anteriores não foram adaptadas.

## Reversão

`git revert` do commit desta etapa. Os textos continuam em Markdown e abrem na versão anterior. Anexo acima de 16 KB continua guardado, mas a versão anterior recusa uma nova revisão com ele.
