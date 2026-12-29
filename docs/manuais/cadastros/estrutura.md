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

## Configuração efetiva

A aba **Configuração efetiva** responde a uma pergunta: qual valor vale aqui, e quem o definiu. Ela existe na fábrica, no escritório, no setor, na equipe e no [agente](agentes.md), sempre igual.

A ordem é: instância, fábrica, escritório, setor, equipe, orquestrador, agente e tarefa.

| Como o valor desce | Parâmetros | Regra |
|---|---|---|
| Vale o mais próximo | Modelo, modelo reserva, temperatura, idioma, persona, modo verboso, reaproveitar resposta igual | O nível mais perto do agente vence. Nível vazio é ignorado |
| Vale o mais restritivo | Teto de gasto por mês, limites por trabalho (voltas, ferramentas usadas, tokens, minutos e gasto), valor da peça de mídia que pede confirmação, ferramentas permitidas, classe de dado, autonomia, provedores, o que fazer com cada achado das [proteções dos agentes](../governanca/seguranca.md#proteções-dos-agentes) | Todos os níveis contam. O de baixo nunca amplia o de cima |

### Mudar um valor

1. Abra o lugar e a aba **Configuração efetiva**.
2. No parâmetro, escolha **Mudar**.
3. Informe o valor e escolha **Salvar**.

O valor vale na leitura seguinte. **Voltar a herdar** tira o valor deste nível. Em **Níveis e uso** aparecem todos os níveis que definiram algo e onde o valor é aplicado.

Marque **Fixar para os níveis abaixo** para impedir mudança mais perto do agente. Quem está abaixo vê o valor e quem o fixou.

Na ficha da fábrica, **Toda a instância** muda o valor de partida de todas as fábricas. Só administradores usam. O teto de gasto definido ali vale para cada fábrica, separadamente, e não para a soma delas.

### Casos que geram dúvida

- Setor inativo: deixa de definir modelo, idioma e outros valores de proximidade. O que ele proibia continua proibido.
- Agente que muda de setor: passa a valer o setor novo, na hora.
- Agente sem setor: vale o da fábrica.
- **Teto de gasto**: cada nível tem o próprio saldo do mês. O teto do setor soma os agentes que estão nele. O do orquestrador soma o gasto dele e o dos agentes que ele orquestra. O menor saldo manda.
- **Fixar** não afrouxa um limite que já estava mais apertado abaixo.

### Limites de cada trabalho

Valem quando o agente trabalha com um modelo conectado. Ao chegar a um limite, o trabalho para, mostra o motivo e o que já produziu.

| Limite | Valor de partida |
|---|---|
| Voltas | 20 |
| Ferramentas usadas | 40 |
| Tokens, entrada mais saída | 200.000 |
| Minutos trabalhando, sem contar a espera | 30 |
| Gasto, na moeda da conexão | 5 |

### Outros valores do trabalho com modelo

- **Modelo reserva**: assume quando a conexão escolhida está sem saldo ou fora do ar. Só vale se puder receber os mesmos dados. A troca aparece no resultado.
- **Reaproveitar resposta igual**: desligado de início. Pedido idêntico da mesma pessoa, com o mesmo modelo e as mesmas fontes, usa por 24 horas a resposta guardada. Trabalho que consultou ferramenta sempre chama o modelo.
- **Modo verboso**: desligado de início. Guarda por 7 dias o que foi enviado e recebido. Só quem pode gerenciar modelo lê, e a leitura fica registrada. O resumo do raciocínio só aparece quando o provedor o envia.
- **Temperatura**: só vai no pedido quando alguém a define e o provedor aceita.

## Compartilhamento

Memória, base de conhecimento, conexão e entrega podem pertencer a um setor. O que é de um setor não aparece para agente de outro. O que não tem setor vale para a fábrica inteira. Agente sem setor só alcança o que é da fábrica inteira.

A separação vale para agentes. Pessoas continuam vendo o que o [perfil](perfis.md) permite.

### Dizer de que setor é um item

- Memória: escolha **Setor de origem** ao [propor](../conhecimento/memoria.md).
- Base criada já com um agente: nasce no setor dele.
- Entrega: é do lugar em que o trabalho foi feito.
- O que já existia: abra o setor, a aba **Compartilhamento** e **Incluir item no setor**.

### Compartilhar com outro setor

1. Abra o setor e a aba **Compartilhamento**.
2. Escolha **Compartilhar com outro setor**. Se o item é de outro, use **Pedir de outro setor**.
3. Escolha o item, escreva o motivo e diga por quantos dias.
4. Escolha **Pedir compartilhamento**.
5. Quem responde pelo setor de origem decide. Quem pediu nunca aprova.

Respondem pelo setor: o responsável, o substituto e quem responde pelos lugares acima, desde que o [perfil](perfis.md) permita **Gerenciar modelo** em Agentes. É a mesma permissão pedida para mudar um valor ou o setor de um item. Se a única pessoa é você, cadastre um substituto antes.

**Encerrar compartilhamento** vale na leitura seguinte. Passado o prazo, ele termina sozinho. **Soltar para a fábrica inteira** abre o item a todos e encerra os compartilhamentos dele. Solta quem responde pelo setor de origem ou um administrador.

Compartilhar não liga a base ao agente. Para consultar uma base de outro setor, o agente precisa do compartilhamento e da [ligação](../conhecimento/bases.md) aprovada. Se uma base obrigatória deixa de estar ao alcance do agente, o trabalho para e pede esclarecimento.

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
| “O nível acima permite até…” | O valor amplia um limite. | Use um valor mais restrito ou mude o nível de cima. |
| “Este valor está fixado em…” | Alguém travou o valor acima. | Fale com quem o fixou. |
| “Ninguém além de você pode decidir por…” | Falta uma segunda pessoa no setor. | Escolha um substituto para o setor. |
| “Cadastre quem responde por…” | Falta pessoa com a função do modelo. | Cadastre a pessoa antes. |

## Limites

- Um compartilhamento dura no máximo 365 dias.
- As vagas de trabalho são da instância inteira. A vez vai para a fábrica com menos trabalhos em curso. O [dono](../papeis/dono.md) define quantas são.
- Um afastamento dura no máximo um ano.
- Se quem substitui perder o acesso, a [Prontidão](../inicio/roteiro.md) avisa. Uma pessoa precisa resolver.
- Lugares e fábricas são inativados, nunca apagados.

## Veja também

- [Guia do responsável](../papeis/responsavel.md)
- [Permissões](../../tecnica/permissoes.md)
