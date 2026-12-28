# Mapa de conhecimento

Mostra como demandas, documentos, agentes, tabelas e sistemas se ligam. Serve para achar o que é afetado por uma mudança.

Menu: **Conhecimento → Mapa de conhecimento**. Situação: real. O mapa começa vazio e só mostra o que foi carregado.

## Quem pode

| Perfil ou função | Consultar | Atualizar |
|---|---|---|
| Quem lê conhecimento: Administrador, Curador de conhecimento, Operador, Suporte, Auditor | sim | não basta |
| Função Produto, Engenharia ou QA, com perfil Administrador ou Curador de conhecimento | sim | sim |

Cada pessoa vê só os nós que o acesso dela permite ler.

## Passos

### Trazer os registros da fábrica

1. Abra **Conhecimento → Mapa de conhecimento**.
2. Na parte de atualização, escolha **Ler registros do projeto**.
3. Espere o resumo com a quantidade de nós e relações.

São lidos requisitos, casos de teste, decisões de arquitetura aceitas, consultas SQL publicadas, manuais regulados e commits. Repita depois de mudanças. O mapa não se atualiza sozinho.

### Carregar relações de um arquivo

1. Escolha **Carregar arquivo**.
2. Cole um JSON com duas listas: `nodes` e `edges`.
3. Envie.

Cada origem aceita até 500 nós e 2.000 relações.

### Olhar o mapa

1. Procure um nó pelo nome.
2. Clique nele para levá-lo ao centro.
3. Escolha a distância, de 1 a 3.
4. Marque **Só observadas** para esconder relações deduzidas.

| No desenho | Significado |
|---|---|
| Seta de A para B | A depende de B |
| Linha contínua | relação observada |
| Linha tracejada | relação deduzida, com confiança menor que 1 |

A mesma informação aparece em **Relações em lista**.

### Fazer uma consulta

| Consulta | Responde |
|---|---|
| **Ver vizinhança** | o que está perto deste nó, a até 6 passos |
| **Achar rota** | como um nó chega a outro |
| **Procurar ciclos** | dependências que voltam ao início |

### Corrigir

- **Ligar nós** cria uma relação à mão.
- **Retirar relação** apaga uma relação errada.

## Resultado

Ao procurar uma tabela, você vê consultas, telas e documentos ligados a ela. A lista mostra a origem de cada relação.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| O mapa está vazio | nada foi carregado | leia os registros do projeto |
| Não há rota entre dois nós | falta relação, ou há no caminho um nó que você não pode ver | peça a alguém com mais acesso para conferir |
| Falta um nó no desenho | o desenho mostra os 300 nós mais ligados e 12 por coluna | procure pelo nome ou use a lista |
| Função exigida | sua função não atualiza o mapa | peça a Produto, Engenharia ou QA |

## Limites

- Uma relação ausente no mapa não prova que ela não existe.
- O mapa não muda documentos, tabelas nem demandas.

## Veja também

- [Dados e SQL](../engenharia/dados.md)
- [Bases de conhecimento](bases.md)
- [Referência de operações](../referencia-operacoes.md)
