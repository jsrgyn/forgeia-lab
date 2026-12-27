# 38 · Memória, provas, grafo e impacto no ERP

- **Para quem:** Autoria, Engenharia, QA e quem responde por assuntos regulados.
- **Menus:** **Memória** (abas **Memórias** e **Respostas com prova**), **Grafo de conhecimento**, **Impacto no ERP**.
- **Situação:** real na simulação, com catálogos inventados. Nenhum ERP foi acessado.
- **Campos:** [memória](31-referencia-operacoes.md#memória-e-provas), [grafo](31-referencia-operacoes.md#grafo-de-conhecimento) e [impacto](31-referencia-operacoes.md#impacto-no-erp).

## Memória

Há oito tipos: curta, sessão, longo prazo, episódio, projeto, equipe, decisão e erro com solução. Ela vale para você, para a equipe ou para a fábrica.

1. Use **Propor memória** com assunto, o que se aprendeu, de onde veio e quem confere. Dado pessoal exige base ou consentimento.
2. A pessoa indicada usa **Decidir**. Se já valer outra com o mesmo assunto, a tela mostra as duas para comparar.
3. **O que seria lembrado** mostra só o que está em vigor, no prazo e ao seu alcance.
4. **Contestar** suspende uma memória duvidosa. Alguém usa **Começar revisão** e decide.
5. **Esquecer** apaga o texto, o índice e as provas derivadas.

Vencido o prazo, a memória é apagada sozinha. A lista filtra por situação, tipo e alcance.

**Como confirmar:** depois de esquecer, a busca não devolve o texto. O diário guarda apenas que houve a exclusão.

## Manuais e provas

Fica na aba **Respostas com prova**.

1. **Nova revisão** registra um manual com `#` antes de cada seção e as equipes que leem. Outra pessoa revisa.
2. Operações usa **Definir regime** para o assunto regulado.
3. **Perguntar** devolve a resposta com documento, revisão, seção, trecho e hora.
4. **Reabrir prova** compara com o documento original. "Divergente" indica que algo mudou.
5. Perguntas sem fonte aparecem em **Revisão humana**. Use **Registrar tratamento**.

O regime guarda evidência. Ele não certifica conformidade.

## Grafo

O mapa liga sistemas, tabelas, campos, telas, consultas, Helps, relatórios, requisitos, testes, commits e manuais.

1. Clique em **Ler registros do projeto** ou envie um arquivo em **Carregar arquivo**.
2. Em **Procurar nó**, escreva o nome. Se houver muitos resultados, escolha antes o **Tipo**.
3. Ajuste a **Distância** e marque **Só observadas** para esconder suposições.
4. **Achar rota** mostra o caminho entre dois nós. **Procurar ciclos** aponta voltas.

Exemplo de arquivo:

```json
{"nodes":[{"id":"ent.cliente01","kind":"entidade","name":"Cliente 01"},
          {"id":"tab.cliente01","kind":"tabela","name":"CLIENTE_01"}],
 "edges":[{"from":"tab.cliente01","rel":"representa","to":"ent.cliente01"}]}
```

A direção é "de depende de para". A lista de relações aceitas está em **Ligar nós**. Quem não pode ler um nó não o vê, e ele não serve de ponte entre dois outros. O mapa desenha os 300 nós mais ligados. As consultas usam todos.

## Impacto no ERP

1. Use **Registrar artefato** para esquema, metamodelo, consulta, código, Help, relatório, exportação, tela, teste e manual. O conteúdo é texto. Nada é executado.
2. Use **Analisar mudança de campo**: tamanho, tipo, nome ou remoção.
3. O plano separa o impacto **confirmado**, **provável** e **desconhecido**, com caminho e evidência.
4. Investigue cada ponto sem prova e use **Registrar investigação**.
5. **Conferir com gabarito** compara com a lista que a equipe conhece.
6. Outra pessoa da Engenharia usa **Decidir plano**.

A sugestão segue a ordem configuração, extensão e código específico. Para o seu ERP, registre como texto o metamodelo, as consultas e os Helps que você já usa.

Se um artefato mudar depois da análise, a liberação é recusada. Refaça a análise.

## Limites

O leitor de esquema entende `CREATE TABLE` do MySQL. Views, procedures e `ALTER TABLE` não são lidos. A busca é por texto, então um campo com nome comum pode gerar um falso provável. SQL montado em tempo de execução aparece como ponto sem prova.
