# Fábrica, escritórios e setores

Para quem cuida da fábrica. Aqui você diz quem responde por cada lugar, em que horário ele trabalha e quem assume quando alguém está fora.

**Onde:** Cadastros da fábrica → Fábrica, escritórios e setores.

| Aba | Para quê | Quem vê |
|---|---|---|
| Estrutura | Escritórios, setores, áreas, equipes e projetos | Quem tem leitura em **Estrutura** |
| Fábricas | Ficha, fuso, responsável e situação de cada fábrica | Administrador da instância |
| Afastamentos | Férias e ausências, com substituto | Quem tem leitura em **Estrutura** |
| Novo escritório por modelo | Escritório e processo prontos | Quem gerencia modelos |

## Fábrica

1. Na aba **Fábricas**, use **Nova fábrica**.
2. Preencha **Nome** e **Fuso horário**. **Ramo** e **Descrição** são opcionais.
3. Clique em **Criar fábrica**. Ela nasce com um escritório e cinco setores de exemplo, e você como responsável.

O **fuso** vale para prazos, telas e relatórios daquela fábrica. Duas fábricas podem ter fusos diferentes: o mesmo instante aparece com a hora de cada uma.

**Inativar** uma fábrica suspende trabalhos novos. Nada é apagado: a consulta e o histórico continuam, e uma faixa avisa em todas as telas. **Reativar** volta ao normal.

## Lugares

| Tipo | Fica em |
|---|---|
| Escritório | Direto na fábrica |
| Setor | Escritório ou outro setor |
| Área | Setor ou outra área |
| Equipe | Área ou setor |
| Projeto | Equipe ou escritório |

1. Na aba **Estrutura**, use **Novo lugar** e escolha o tipo.
2. Preencha **Nome**, **Fica em** e **Responsável**.
3. Setores e equipes têm também **Finalidade**, **Substituto**, **Orquestrador** e horário de trabalho.
4. Clique em **Criar**.

**Lista** serve para buscar e filtrar. **Árvore** mostra o que fica dentro do quê. Nas duas, o registro abre ao lado. O quadro **O que falta** diz o que ainda não foi preenchido.

## Responsável

O responsável é sempre uma pessoa com acesso ativo nesta fábrica. Quando ela muda de nome, o cadastro acompanha.

Responder por um lugar **não dá acesso** às telas dele. Se a pessoa ainda não vê o lugar, a ficha avisa. Um administrador usa **Conceder o perfil** ali mesmo. Ninguém concede acesso a si próprio.

Se o responsável perder o acesso, a aba Estrutura avisa no topo e a [prontidão](roteiro-implantacao.md) mostra o setor.

## Férias e ausências

1. Na aba **Afastamentos**, use **Registrar afastamento**.
2. Escolha **Quem sai** e **Quem substitui**, o **Primeiro dia** e o **Último dia**.
3. Clique em **Registrar**.

No primeiro dia as responsabilidades passam ao substituto. No dia seguinte ao último elas voltam. Os dias seguem o fuso da fábrica. Os itens que passaram ficam listados.

**Antecipar a volta** devolve tudo agora. Se alguém trocou o responsável de um item durante o período, a troca é mantida e esse item não volta. Uma pessoa não substitui outra enquanto ela mesma estiver fora.

## Mudar de lugar e inativar

**Mudar de lugar** mostra o que vai junto antes de confirmar.

**Inativar** lista o que está dentro: lugares, demandas abertas e agentes. Escolha **Para onde vai o que está aqui**. Sem destino, a mudança é recusada. **Reativar** devolve o lugar às escolhas, mas o que saiu não volta.

## Mensagens

| A tela diz | O que fazer |
|---|---|
| "Chefia incompatível" ou "Destino incompatível" | O tipo não cabe naquele lugar. Veja a tabela de lugares |
| "Ciclo de chefia" | Um lugar não pode ficar dentro dele mesmo |
| "Outra pessoa mudou este item enquanto você editava" | Compare e use **Reaplicar o que escrevi** |
| "Esta pessoa já tem um afastamento neste período" | Encerre o outro ou mude as datas |
| "Esta fábrica está inativa" | Um administrador da instância reativa na aba **Fábricas** |
