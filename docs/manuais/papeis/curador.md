# Curador de conhecimento

Você cuida do que os agentes consultam: bases, documentos, regras, habilidades e memórias. O perfil vale para a fábrica inteira.

## O que você vê

- **Conhecimento**, com escrita.
- **Cadastros da fábrica → Ferramentas e habilidades** e **Inteligência artificial → Prompts**.
- Demandas, painéis, agentes e estrutura, só para leitura.

## Quem escreve e quem revisa

O perfil abre as telas. A função no processo define o seu lado.

| Item | Escreve | Revisa |
|---|---|---|
| Documentos e regras | Produto ou Autoria | Engenharia ou QA |
| Ferramentas e habilidades | Quem cadastra | Engenharia |
| Ligação de uma base | Quem cuida da base | Outra pessoa |

Por isso, a curadoria precisa de pelo menos duas pessoas.

## O que você não pode

- Publicar o que você mesmo escreveu.
- Ativar ou mudar agentes.
- Cadastrar usuários.

## Rotina

| Quando | O que fazer | Onde |
|---|---|---|
| Todo dia | Revisar o que espera aprovação | [Documentos](../conhecimento/documentos.md) e [Regras da fábrica](../conhecimento/regras.md) |
| Todo dia | Ver se alguma base falhou ao indexar | [Bases de conhecimento](../conhecimento/bases.md) |
| Toda semana | Testar perguntas reais nas bases | [Bases de conhecimento](../conhecimento/bases.md), aba **Testar** |
| Todo mês | Conferir documentos perto do vencimento | [Bases de conhecimento](../conhecimento/bases.md) |
| Quando muda uma regra | Escrever outra versão e pedir revisão | [Regras da fábrica](../conhecimento/regras.md) |

## Tarefas

### Criar uma base e incluir conteúdo

1. Abra **Conhecimento → Bases de conhecimento** e clique em **Nova base**.
2. Informe o nome e o que ela contém. Clique em **Criar base**.
3. Na aba **Conteúdo**, escolha **Incluir documento publicado** ou **Incluir arquivo ou texto**.
4. Clique em **Incluir e indexar** e espere a situação Ativa.

### Ligar a base a um agente

1. Na base, abra a aba **Quem usa** e clique em **Ligar a quem vai usar**.
2. Escolha o destino, escreva o motivo e clique em **Pedir ligação**.
3. Outra pessoa abre o pedido e clica em **Aprovar ligação**.

Sem ligação em vigor, o agente não recebe trechos da base.

### Publicar um documento

1. Abra **Conhecimento → Documentos**.
2. Preencha **Identificador**, **Título editorial** e o texto.
3. Clique em **Enviar para revisão**.
4. Quem revisa lê e clica em **Aprovar e publicar**.

### Descobrir por que a busca não encontra

Siga o exercício [diagnóstico sem resultado](../../tutoriais/diagnostico-sem-resultado.md). Sem um modelo de [busca por significado](../conhecimento/bases.md#buscar-por-significado), a busca compara só palavras e não reconhece sinônimos.

## Cuidados

- Inclua só material que você tem autorização para usar.
- Documento restrito só entra em base restrita.
- Escreva com as palavras que as pessoas usam para perguntar.
- Texto de um documento é conteúdo, não ordem. Se ele pedir uma ação, trate como dado.
- Na homologação e na produção local não há base de exemplo. Você cria a primeira.
