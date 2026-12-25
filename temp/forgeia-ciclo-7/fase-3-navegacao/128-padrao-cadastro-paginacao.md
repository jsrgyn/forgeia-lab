# 128 · Padrão de cadastro, formulário e paginação

Fase 3 · Depende de: 127 · Pedidos 6, 9, 13, 17 e 23

## Objetivo

Criar uma vez as peças de listar, ver, criar, alterar e inativar, para que toda tela se comporte do mesmo jeito.

## Ponto de partida

- `Field` e `Form` em `Admin.jsx` e `EvoForm` em `Evo.jsx` atendem quase todas as telas, em linha e sem agrupamento.
- As operações usam `window.confirm`. Muitas telas mostram `JSON.stringify`.
- As listas saem inteiras de `admin_log`, que só cresce.

## Construir

**Lista**
1. Tabela com busca, filtros, ordenação, colunas essenciais, situação em texto e ações por linha. Em celular, vira cartões.
2. Paginação no servidor com 10, 25, 50 ou 100 por página, padrão 25 e máximo imposto na API. Mostra total e intervalo. Busca, filtro e página ficam no endereço.
3. Contrato comum de consulta: página, tamanho, busca, filtros, ordem e total. Ordem estável com desempate pela chave. Para o diário e os registros técnicos, use cursor.
4. Consulta eficiente sobre `admin_log`: índices ou projeção do estado atual. Compare com a leitura completa para provar que o resultado é igual.

**Registro**
5. Ao abrir, a lista continua à vista em telas largas, com o registro em painel lateral ou página própria quando for grande. Abas para dados, vínculos e histórico.
6. Ver, alterar, duplicar, inativar e reativar em posição fixa. **Inativar** é o padrão; excluir só existe onde a regra já permite.

**Formulário**
7. Rótulo acima, ajuda abaixo, obrigatório indicado em texto, no máximo duas colunas, grupos com título e barra fixa com Salvar e Cancelar.
8. Erro por campo, foco no primeiro erro e nada digitado se perde. Conflito 409 mostra o que mudou e oferece recarregar ou reaplicar.
9. Aviso ao sair com alteração pendente. Envio repetido por clique duplo não duplica.
10. Campos próprios: usuário (etapa 126), data, número com unidade, escolha com busca, escolha múltipla, arquivo e texto longo.
11. **Introdução** recolhível no topo de todo cadastro técnico: o que é, para que serve, quando usar, como configurar e um exemplo preenchido. O texto fica em arquivo de conteúdo, não dentro do componente. Lembre a preferência de quem recolheu.
12. Configuração avançada em seção separada, com valor padrão seguro e explicado.

**Comum**
13. Selo de natureza com regra: **Cadastro** cria e altera; **Operação** muda o andamento de um trabalho; **Somente leitura** consulta; **Padrão da plataforma** faz parte da arquitetura e não muda pela tela.
14. Diálogo de confirmação com o efeito, avisos de resultado, estado vazio, erro, carregando e sem permissão.
15. **Leve primeiro para o padrão** Usuários, Estrutura e Demandas, como prova. As demais telas são da etapa 131.
16. `Field`, `Form` e `EvoForm` passam a usar as peças novas por dentro, o que já melhora as telas não migradas.

## Pronto quando

- As três telas de prova usam somente as peças comuns e cobrem criar, ver, alterar, inativar, reativar, buscar, filtrar e paginar.
- Com 5.000 registros de teste, a página responde em até um segundo e a API recusa tamanho acima do máximo.
- Registro criado por outra pessoa durante a navegação não causa erro nem linha repetida na mesma página.
- Duas pessoas alterando o mesmo registro: a segunda vê o conflito e não perde o texto.
- Nenhum `window.confirm` nas telas de prova. Axe ou verificação equivalente sem falha séria, usando só ferramenta já disponível.
- Uma página interna de demonstração mostra todas as peças e estados, disponível só na simulação.

## Commit

`feat(portal): [128] criar padrão de cadastro, formulário e paginação no servidor`
