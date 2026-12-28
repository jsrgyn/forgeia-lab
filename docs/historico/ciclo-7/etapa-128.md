# 128 · Padrão de cadastro, formulário e paginação

- Estado: validada localmente em 2026-12-26T06:12:00-03:00.
- Base: commit da etapa 127, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Contrato único de lista: página, tamanho, busca, filtros, ordem, total e desempate estável | [listas.py](../../../apps/api/listas.py) |
| Demandas, versões e suporte paginados no banco, com os cortes do painel | [filas.py](../../../apps/api/filas.py) |
| Estrutura com lista, registro, reativação, versão por registro e envio que não duplica | [structure.py](../../../apps/api/structure.py), [admin.py](../../../apps/api/admin.py) |
| Usuários no mesmo contrato | [usuarios.py](../../../apps/api/usuarios.py) |
| Peças: lista, ficha, formulário, campos, estados, janela e introdução | [Lista.jsx](../../../apps/web/Lista.jsx), [Ficha.jsx](../../../apps/web/Ficha.jsx), [Formulario.jsx](../../../apps/web/Formulario.jsx), [Pecas.jsx](../../../apps/web/Pecas.jsx), [Dialogo.jsx](../../../apps/web/Dialogo.jsx), [pecas.css](../../../apps/web/pecas.css) |
| Textos de introdução em um arquivo | [introducoes.json](../../../apps/web/conteudo/introducoes.json) |
| Telas de prova | [Usuarios.jsx](../../../apps/web/Usuarios.jsx), [Estrutura.jsx](../../../apps/web/Estrutura.jsx), [Demandas.jsx](../../../apps/web/Demandas.jsx) |
| Peças e estados em uma página, só na simulação: `/sistema/pecas` | [Demonstracao.jsx](../../../apps/web/Demonstracao.jsx) |
| Formulários dos módulos ainda não migrados: erro no campo, envio único e confirmação própria | [campos.jsx](../../../apps/web/campos.jsx), [Evo.jsx](../../../apps/web/Evo.jsx) |

## Decisões

- Nenhuma tabela nem índice novo. O índice por módulo e sequência do diário já responde 5.000 registros com três versões em 0,02 s.
- Em Demandas, inativar e reativar são **Bloquear** e **Retomar**, que já existiam no processo. Cancelar continua sendo o fim.
- O conflito é por registro. Mudar um setor não impede quem edita outro.
- Quem tem Editar mas não tem a permissão Estrutura via botões que o servidor recusava. A tela e a gravação agora leem a mesma tabela.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/usuarios126.py ensaio
node tests/tela126.mjs ensaio
node tests/tela127.mjs ensaio
python3 -B tests/listas128.py ensaio
sh instancia remover ensaio
node tests/tela128.mjs          # simulação; aceita estrutura, demandas ou pecas
```

As telas antigas com gravação precisam rodar em série: a versão delas é global, e duas ao mesmo tempo dão conflito falso.

## Resultado

| Conferência | Resultado |
|---|---|
| Tamanho, filtro e ordem inválidos | Recusados com o nome do campo |
| Estrutura com 5.007 lugares | Pior página em 0,036 s; soma das páginas igual à leitura inteira |
| Demandas com 5.000 fichas e 15.000 eventos | Pior corte em 0,803 s; pior página em 0,091 s |
| Três envios iguais ao mesmo tempo | Um registro criado |
| `tela128` na simulação | Criar, ver, alterar, inativar, reativar, buscar, filtrar, paginar, conflito entre duas pessoas e saída com texto por salvar |
| Acessibilidade de 17 estados, temas claro e escuro | Nomes, ids, referências, alvo mínimo e contraste sem falha, por conferência própria |
| 390×850, 850×390, 800×850, 1280×850 e 1920×1080 | Sem rolagem lateral |
| `sessao124`, `tela124`, `matriz125`, `tela125`, `usuarios126`, `tela126`, `tela127`, `menu127`, `status127`, `essencial122`, `trabalho122` | Aprovados em instâncias descartáveis |
| 59 roteiros antigos de tela | Aprovados na simulação |

## Falhas encontradas e corrigidas

- O aviso fixo no rodapé cobria o botão de salvar. Foi para o topo e não intercepta cliques.
- Títulos de coluna quebravam no meio da palavra, e a seta de ordenação entrava no nome lido do botão.
- `tela127` dependia de uma senha que só existia em uma instância antiga. Agora prepara a própria pessoa.

## Limites

- Os outros módulos usam as peças de campo e janela, mas mantêm o desenho antigo até a etapa 131.
- Não há operação para encerrar um vínculo da Estrutura antes do prazo. Fica para a etapa 132.
- A conferência de acessibilidade é própria. Leitor de tela real não foi usado.

## Reversão

`git revert` do commit desta etapa. Não há mudança de dados.
