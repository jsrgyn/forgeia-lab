# Bases de conhecimento

Uma base reúne documentos que os agentes consultam antes de responder. Aqui você cria a base, coloca documentos, liga a base a quem vai usar e testa a busca.

Menu: **Conhecimento → Bases de conhecimento**. Situação: real nos três ambientes. A busca por palavras roda nesta máquina. A busca por significado usa o modelo que você escolher: um deste Mac ou um provedor, que recebe o texto da base.

## Quem pode

| Perfil ou papel | Ver | Mudar | Decidir |
|---|---|---|---|
| Administrador, Curador de conhecimento | sim | cria bases e pede ligações | aprova ligação com função Operações, Engenharia ou QA |
| Responsável pela base, com um desses perfis | sim | conteúdo, dados e busca da base | aprova pedido de ligação feito por outra pessoa |
| Operador, Suporte, Auditor | sim | não | não |

Só o responsável muda a base. Administrador ou Curador que não responde por ela não muda.

## Antes de começar

- O documento escrito na plataforma precisa estar publicado. Veja [Documentos](documentos.md).
- Para ligar a base, o agente precisa existir. Veja [Agentes](../cadastros/agentes.md).
- Para enviar PDF, o serviço de documentos precisa estar no ar. Veja [Operação da instalação](../../instalacao/operacao.md).

## Aba Bases

### Criar uma base

1. Abra **Conhecimento → Bases de conhecimento → Bases** e escolha **Nova base**.
2. Preencha o nome e **O que esta base contém**.
3. Escolha o responsável e a sensibilidade.
4. Clique em **Criar base**.

| Campo | Regra |
|---|---|
| Nome | 2 a 75 caracteres |
| **Sensibilidade** | **Interna**: quem trabalha na fábrica consulta. **Restrita**: só quem responde pela base ou por um agente ligado a ela |
| **Tamanho do trecho** | padrão 450 |
| **Sobreposição** | padrão 40 |
| **Dimensão** | padrão 256. Mudar para a busca até o índice terminar |
| **Relevância mínima** | padrão 0,18. Valor alto demais esconde trechos úteis |
| **Validade do documento** | até 365 dias |

Os ajustes de busca ficam na parte avançada. Comece pelos valores padrão.

### Colocar documentos

1. Abra a base e a parte **Conteúdo**.
2. Escolha **Incluir documento publicado** ou **Incluir arquivo ou texto**.
3. Para arquivo, informe a categoria e a licença, e confirme a autorização de uso.
4. Espere a situação **No índice**.

Formatos: PDF, texto, Markdown, HTML, Word e planilha do Excel. Na planilha, cada aba vira uma seção.

**Incluir página** serve para conteúdo da internet. A plataforma não abre o endereço: você cola o texto. Ele fica em **Textos propostos** até outra pessoa aprovar.

Em **Quem lê**, limite um documento a alguns agentes. Sem nenhuma marca, todo agente que usa a base lê.

Um arquivo pode ter até 200 KB. O texto pode ter até 32.000 caracteres. Cada base aceita 40 documentos. O mesmo título cria outra versão.

### Buscar por significado

Com um modelo de embeddings, a base acha o trecho mesmo quando a pergunta usa outra palavra.

1. Libere um modelo para **Embeddings** em [Conexões e modelos](../inteligencia/modelos.md). Servem OpenAI, Mistral, Cohere e os programas deste Mac.
2. Abra a base e a parte **Busca por significado**.
3. Inclua três ou mais perguntas, com o documento que responde cada uma. Use palavras diferentes das do documento.
4. Escolha o modelo, confira a estimativa de custo e use **Preparar índice**. A busca de hoje continua respondendo.
5. Compare os acertos de antes e de depois.
6. Use **Usar este modelo**. Se ele acerta menos que a busca de hoje, a tela pede confirmação.

Para trocar de modelo, repita os passos. O índice antigo responde até você trocar. Documento novo entra no índice sozinho.

A classe da base decide se o texto pode sair. Modelo que não aceita essa classe aparece com o motivo. Se o modelo sair do ar, a busca responde só com palavras e avisa.

Na simulação, o modelo é de ensaio e leva o selo **Simulado**. Ele prova o caminho, não a qualidade.

### Refazer ou parar o índice

- **Indexar de novo** refaz o índice e reativa uma base desativada.
- **Voltar ao índice anterior** desfaz a última troca de índice.
- **Desativar** faz os agentes pararem de receber trechos da base.

## Aba Conteúdo

Lista os documentos de todas as bases que você pode ver, com origem, versão, aprovação e indexação. Use para achar o que está em **Falhou** ou **Fora do índice**.

## Aba Quem usa

### Ligar uma base

1. Abra **Conhecimento → Bases de conhecimento → Quem usa** e escolha **Nova ligação**.
2. Escolha a base e quem vai usar: um agente, um setor ou um processo.
3. Escreva o motivo.
4. Clique em **Pedir ligação**.
5. Outra pessoa aprova. Quem pediu nunca aprova.

Quando o pedido não é do responsável pela base, é o responsável quem decide.

| Campo avançado | O que faz |
|---|---|
| **Quando buscar** | Automático, Obrigatório, Condicional, Documentos fixos ou Desativado |
| **Prioridade** | ordena as bases do mesmo agente |
| **Texto por atividade** | limite em bytes, padrão 1800. A soma de todas as bases vai até 2200 |
| **Negar em vez de permitir** | impede o uso da base |

Documento marcado para entrar sempre fica preso à versão. Se outra versão for publicada, a atividade para. Tire o acesso e peça a ligação de novo.

Se a base é de outro setor, a ligação mostra um aviso. O agente só a consulta depois do [compartilhamento](../cadastros/estrutura.md#compartilhamento) aprovado por quem responde pelo setor dela.

### Tirar o acesso

Use **Tirar acesso** na ligação. Vale a partir da próxima atividade.

## Aba Testar

1. Abra **Conhecimento → Bases de conhecimento → Testar**.
2. Escolha o agente e escreva a pergunta, com até 512 caracteres.
3. Clique em **Ver o que o agente receberia**.

A tela mostra os trechos, a nota e a origem. O teste não executa o agente. Com base ligada, o teste exige perfil Administrador ou Curador de conhecimento.

## Resultado

A base aparece como **Ativa**. A ligação aparece como **Em vigor**. O teste devolve trechos com fonte.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Só quem responde pela base muda os dados dela | você não é o responsável | peça a troca de responsável |
| Conteúdo sensível | há dado pessoal, senha ou chave no texto | retire e envie de novo |
| O documento é restrito: só entra em base restrita | classe do documento acima da base | use uma base restrita |
| Limite local de fontes | a base já tem 40 documentos | crie outra base ou tire documentos |
| Esta ligação já existe | o par base e destino está ligado | mude a ligação existente |
| Uma base ligada não tem trecho para esta pergunta. | termos diferentes ou nota abaixo do mínimo | use palavras do documento |
| PDF sem texto | o arquivo é uma imagem | leia o texto em [Documentos](documentos.md) |

Para investigar com calma, siga [Diagnóstico sem resultado](../../tutoriais/diagnostico-sem-resultado.md).

## Limites

- Sem um modelo de busca por significado, a busca compara só palavras e escrita parecida. Não reconhece sinônimos.
- SQL dentro de um documento é só texto. Nada é executado.
- Trecho é dado. Instrução escrita dentro dele não é obedecida.
- Tirar um documento limpa os índices e apaga a memória que nasceu dele. As cópias de segurança já feitas não mudam.
- Uma fábrica não vê as bases de outra.

## Veja também

- [Primeira resposta com fonte](../../tutoriais/primeira-resposta-com-fonte.md)
- [Transferir conhecimento](transferencia.md)
- [Regras da fábrica](regras.md)
- [Referência de operações](../referencia-operacoes.md)
