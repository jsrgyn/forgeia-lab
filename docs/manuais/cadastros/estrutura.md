# Fábrica, escritórios e setores

Cadastra os lugares da fábrica, quem responde por eles e quem substitui uma pessoa ausente. A estrutura define quem vê o quê e quem recebe o trabalho.

Menu: **Cadastros da fábrica → Fábrica, escritórios e setores**. Situação: real.

## Quem pode

| Perfil ou permissão | O que faz |
|---|---|
| Quem lê Estrutura | Vê os lugares do seu alcance |
| Quem tem a ação Estrutura | Cria, muda e inativa lugares no seu alcance |
| Quem cuida da fábrica inteira, com a ação Estrutura | Cria escritórios e registra afastamentos |
| Quem tem as ações Estrutura e Gerenciar modelo | Usa a aba **Novo escritório por modelo** |
| Administrador | Cria e inativa fábricas |

## Antes de começar

Cadastre as [pessoas](usuarios.md) que vão responder pelos lugares.

## Estrutura

| Tipo | Fica dentro de |
|---|---|
| Escritório | Fábrica |
| Setor | Escritório ou outro setor |
| Área | Setor ou outra área |
| Equipe | Área ou setor |
| Projeto | Equipe ou escritório |

### Criar um lugar

1. Abra a aba **Estrutura** e escolha **Novo lugar**.
2. Escolha **Tipo** e escreva o nome.
3. Em **Fica em**, escolha o lugar de cima.
4. Escolha **Responsável** e, se houver, **Substituto**.
5. Em setor, preencha o que quiser de “Como trabalha”: orquestrador, dias e horários.
6. Escolha **Criar**.

Responder por um lugar não abre telas. Se a pessoa ainda não vê o lugar, a tela avisa. Um administrador usa **Conceder o perfil**.

### Mudar ou inativar

- **Mudar de lugar** leva junto tudo que está dentro.
- **Duplicar** copia a configuração.
- **Inativar** pede o destino do que está ali. O histórico fica.
- **Reativar** exige que o lugar de cima esteja ativo.

### Pôr pessoas e demandas em um lugar

1. Abra o lugar e a aba **Vínculos e trabalho**.
2. Use **Incluir vínculo** e escolha papel, pessoa e período.
3. Use **Alocar demanda** para dizer a que lugar uma demanda pertence.

A alocação decide quem, com alcance limitado, vê a demanda.

## Fábricas

A aba só aparece para administradores. Os dados de uma fábrica não aparecem em outra.

### Criar uma fábrica

1. Escolha **Nova fábrica**.
2. Preencha nome, ramo, descrição e **Fuso horário**.
3. Escolha **Sua função no processo**.
4. Escolha **Criar fábrica**.

Ela nasce com um escritório e cinco setores de partida. Você fica como responsável e entra nela.

### Inativar uma fábrica

1. Abra a fábrica e escolha **Inativar**.
2. Escreva o motivo.

Trabalho seguinte é recusado, a fila espera e o histórico continua visível. **Reativar** desfaz.

## Afastamentos

### Registrar um afastamento

1. Escolha **Registrar afastamento**.
2. Preencha **Quem sai**, **Quem substitui**, **Primeiro dia** e **Último dia**.
3. Escreva um motivo curto, sem dados de saúde.
4. Escolha **Registrar**.

No primeiro dia, setores, agentes, bases, chamados e demandas passam a quem substitui. Se o setor já tem substituto próprio, ele vem primeiro. Tudo volta depois do último dia. A virada é à meia-noite no fuso da fábrica.

Use **Cancelar afastamento** antes do início. Durante o período, use **Antecipar a volta**.

O substituto não herda perfil nem função no processo. O que foi passado a uma terceira pessoa durante o período fica com ela.

## Novo escritório por modelo

### Importar um modelo

1. Em **Modelo de escritório**, escolha um dos modelos instalados.
2. Use **Conferir prévia** e veja o que falta.
3. Use **Importar escritório**.
4. Se errou, use **Reverter**.

Cada modelo pode ter uma unidade ativa. **Exportar modelo** baixa um arquivo JSON. **Usar ou ajustar um arquivo** aceita apenas um arquivo compatível com o modelo instalado.

Para começar do zero com setores, agentes e processo, prefira os modelos do [Roteiro](../inicio/roteiro.md).

## Resultado

O lugar aparece em **Lista** e em **Árvore**. O registro mostra **O que falta** quando está incompleto.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Escolha uma pessoa ativa da fábrica” | A pessoa está suspensa ou não participa. | Confira em [Usuários](usuarios.md). |
| “Só quem cuida da fábrica inteira cria escritório” | Seu alcance é limitado. | Peça a quem tem alcance de fábrica. |
| “O substituto precisa ser outra pessoa” | É a mesma pessoa. | Escolha outra. |
| “O lugar acima deste está inativo. Reative-o antes” | A ordem importa. | Reative o de cima. |
| “Esta pessoa já tem um afastamento neste período” | As datas se sobrepõem. | Mude ou cancele o outro. |
| “Já existe fábrica com este nome” | Nome repetido. | Use outro. |
| “Cadastre quem responde por…” | Falta pessoa com a função do modelo. | Cadastre a pessoa antes. |

## Limites

- Um afastamento dura no máximo um ano.
- Se quem substitui perder o acesso, a [Prontidão](../inicio/roteiro.md) avisa. Uma pessoa precisa resolver.
- Lugares e fábricas são inativados, nunca apagados.

## Veja também

- [Guia do responsável](../papeis/responsavel.md)
- [Permissões](../../tecnica/permissoes.md)
