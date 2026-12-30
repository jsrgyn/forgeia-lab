# Agentes

Um agente é um profissional virtual: tem profissão, setor, chefia, responsável e limites. Esta tela cadastra, testa, ativa e tira agentes do trabalho.

Menu: **Cadastros da fábrica → Agentes**. Situação: o cadastro, o exercício e os controles são reais. A qualidade do trabalho depende do [motor de IA](../inteligencia/modelos.md) do ambiente.

## Quem pode

| Perfil ou permissão | O que faz |
|---|---|
| Quem lê Agentes | Vê fichas e organograma |
| Quem tem Gerenciar modelo em Agentes | Cadastra, testa, ativa e inativa no seu alcance |
| Responsável por agentes escolhidos | Cuida dos seus, mas não cria outros |
| Administrador | Também cria profissões |

## Antes de começar

- Um [setor](estrutura.md) ativo.
- Uma [pessoa](usuarios.md) ativa, com função no processo, para responder pelo agente.
- O orquestrador do setor. Cadastre-o primeiro. Ele responde só à pessoa responsável.
- Se for usar: [ferramentas e habilidades](ferramentas.md), [bases](../conhecimento/bases.md) e [personas](personas.md).

## Agentes

### Cadastrar

1. Escolha **Novo agente**.
2. Preencha os passos na ordem. Cada um grava um rascunho.
3. No último passo, **Conferência**, resolva o que estiver em falta.
4. Escolha **Fazer o exercício**.
5. Leia os casos. Corrija o que não passou.
6. Escolha **Ativar**.

| Passo | O que decide |
|---|---|
| **Quem é** | Nome, profissão e nível: Executor, Líder ou Orquestrador. |
| **Onde trabalha** | Setor, turno e capacidade. |
| **A quem responde** | Chefia e pessoa responsável. |
| **O que sabe** | Persona, habilidades, bases e documentos. |
| **O que usa** | Ferramentas e motor de IA. |
| **Como age** | Papel, objetivo, história, instruções, limites, autonomia, delegação e ajustes do modelo. |
| **Conferência** | Resumo, acesso efetivo e exercício. |

A profissão pode sugerir itens. Nada é marcado até você usar **Marcar as sugestões**.

### Descrever papel, objetivo e história

| Campo | O que escrever |
|---|---|
| **Papel** | Quem ele é no trabalho. Exemplo: Analista de cadastro. |
| **Objetivo** | O que ele busca em toda entrega. |
| **História** | Experiência e jeito de trabalhar. |

Vazios, valem os da [persona](personas.md). Preenchidos, tomam o lugar dela, sem repetir no pedido. **Pode delegar** começa desligado: o agente não passa trabalho, nem que peça.

### Ajustar o modelo

No passo **Como age** ficam temperatura, teto de saída, voltas, minutos, pedidos por minuto, gasto, idioma, formato de data, memória e modo verboso. Vazio usa a [configuração](estrutura.md#configuração-efetiva) da fábrica ou do setor. Um limite do agente só aperta o de cima.

### Ver o que o modelo recebe

A aba **O que o modelo recebe** mostra o texto, por parte e origem, e a diferença para a persona. Com mudança em preparo, compare **Em uso** e **Próxima versão**.

### Comparar versões

1. Abra a aba **Comparar versões**.
2. Escolha as duas versões e o número de perguntas.
3. Escolha **Comparar agora**.

O resultado traz acertos, custo e tempo lado a lado. A comparação chama o modelo e gasta dentro do teto da conexão.

### Levar o agente em arquivo

Use **Baixar arquivo** na ficha. Para trazer de volta, use [Equipes de IA](equipes.md#trazer-de-um-arquivo).

### Escolher a autonomia

| Opção | Efeito |
|---|---|
| Observar | Não sugere nem executa. |
| Sugerir | Prepara uma sugestão. Uma pessoa faz. |
| Executar após aprovação | Faz depois que uma pessoa aprova. |
| Executar automaticamente | Faz o que a política da fábrica permitir. |

A autonomia só restringe. A [política da fábrica](../governanca/autonomia.md) continua valendo. Comece por Sugerir.

### Mudar um agente em trabalho

1. Abra o agente e escolha **Mudar dados**.
2. Altere o passo desejado.
3. Escolha **Conferir mudança**, refaça o exercício e ponha a versão em uso.

O que muda o trabalho espera na versão seguinte. O agente continua com a atual até lá. Nome, cor e apresentação valem na hora. **Descartar mudança** desiste.

### Tirar do trabalho

| Ação | Efeito |
|---|---|
| **Pausar** | Para agora e pode voltar. |
| **Encerrar** | Termina o que faz e não recebe mais. |
| **Passar trabalhos** | Os trabalhos vão a outro agente. Ele continua ativo. |
| **Inativar** | Sai do trabalho. Para voltar, precisa de outro exercício. |

É preciso haver outro agente ativo com o mesmo tipo de execução e nível. **Voltar ao trabalho** reativa um agente pausado.

### Ver a configuração e o alcance

- **Configuração efetiva** mostra o valor que vale para o agente e quem o definiu: a fábrica, o setor, a equipe, o orquestrador ou o próprio cadastro. Em um orquestrador, **Todos os que ele orquestra** muda o valor da equipe dele. As regras estão em [Fábrica, escritórios e setores](estrutura.md#configuração-efetiva).
- **O que alcança** lista memórias, bases, conexões e entregas que o agente pode ler agora. O que é de outro setor aparece só em número.

### Mudar os limites dos alertas

Use **Limites dos alertas**. A função Operações e os administradores ajustam os valores usados no [Monitor de agentes](../acompanhar/agentes.md).

## Organograma

A aba mostra quem responde a quem. Abra um ramo pelo sinal de mais. Clique no nome para ver a ficha. Agentes inativos não aparecem.

## Profissões

A profissão diz quem o agente é. O tipo de execução diz que trabalho a fila entrega a ele. A demanda alocada a um setor vai só para agente desse setor. Se nele não houver agente do tipo pedido, vale a fábrica inteira. As profissões da plataforma não mudam.

Para mídia há Ilustrador, Diretor de vídeo, Locutor, Editor de vídeo e Revisor de marca. Ilustrador, Diretor de vídeo e Locutor só ativam com um modelo liberado para o trabalho deles. A ficha diz o que falta.

### Criar uma profissão da casa

1. Escolha **Nova profissão**.
2. Preencha nome, **Tipo de execução**, **Nível mais comum** e **O que faz**.
3. Se quiser, indique persona, habilidades e ferramentas a sugerir.
4. Escolha **Criar**.

**Tirar de uso** remove a profissão das escolhas. Uma sugestão nunca concede acesso.

## Resultado

O agente em trabalho aparece como Ativo e recebe um código AG. A aba **Acesso** mostra o que ele alcança de fato. Bases escolhidas esperam a aprovação de outra pessoa.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Falta escolher o chefe: um orquestrador ou líder ativo.” | Não há chefia. | Cadastre o orquestrador antes. |
| “A chefia precisa ser de um nível acima” | O chefe tem nível igual ou menor. | Escolha outro. |
| “Falta escolher a pessoa responsável.” | Ninguém responde por ele. | Escolha uma pessoa ativa. |
| “Faça o exercício deste cadastro antes de ativar” | O cadastro mudou depois do exercício. | Refaça. |
| “Ferramenta não permitida para este agente pela configuração” | A fábrica, o setor ou a equipe não permite. | Tire a ferramenta ou mude a [configuração](estrutura.md#configuração-efetiva). |
| “Último responsável. Cadastre substituto.” | Não há quem assuma. | Ative outro agente igual. |
| “Quem assume não tem capacidade para tantos trabalhos” | O destino está cheio. | Escolha outro ou aumente a capacidade. |

## Limites

- Capacidade de 1 a 100 trabalhos ao mesmo tempo. As vagas de execução valem para a instalação inteira. O [dono](../papeis/dono.md#definir-as-vagas-dos-agentes) define quantas são.
- Ferramenta não marcada é recusada.
- O exercício confere regras e acessos. Ele não garante boas respostas. Para isso, use a [Avaliação de IA](../qualidade/avaliacao-ia.md).

## Veja também

- [Orquestradores](orquestradores.md)
- [Tutorial: agente DBA de MySQL](../../tutoriais/dba-mysql57.md)
