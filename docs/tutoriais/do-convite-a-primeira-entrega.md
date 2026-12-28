# Do convite à primeira entrega

Você vai partir de uma homologação vazia e chegar a uma entrega aprovada: fábrica, pessoas, agentes, processo, demanda, decisões, arquivo e publicação.

Todos os nomes são inventados para o exercício. Nada disso vem pronto na homologação.

## Quantas pessoas são necessárias

Quem escreve não aprova. O sistema confere isso em cada decisão. Por isso, uma pessoa sozinha não termina este tutorial.

São cinco funções no processo, uma pessoa em cada uma. O exercício usa sete pessoas, para mostrar também dois perfis de alcance menor.

| Pessoa | Função no processo | Perfil | O que faz aqui |
|---|---|---|---|
| Marta Reis | Produto | Dono, com Administrador | Cria a fábrica, as pessoas, os agentes e o processo |
| Íris Paz | Autoria | Operador e Curador de conhecimento | Escreve regras, documento e demanda |
| Noé Lima | Engenharia | Operador e Curador de conhecimento | Cuida da base e aprova plano e código |
| Nair Luz | QA | Operador e Curador de conhecimento | Aprova regras e qualidade |
| Gil Costa | Operações | Operador | Congela e publica |
| Ada Reis | Produto | Responsável por setor | Decide a especificação do seu setor |
| Mila Sol | Nenhuma | Monitor da fábrica | Só acompanha |

Se você está só estudando, faça todos os papéis. Use uma janela privada ou um navegador para cada pessoa, porque cada um guarda uma sessão.

## Antes de começar

- Homologação instalada e no ar, sem dono. Siga [homologação](../../SUBIR-HOMOLOGACAO.md) até gerar o convite.
- O convite que apareceu no terminal. Ele vale 24 horas e serve uma vez.
- O endereço https://127.0.0.1:4233 aberto no navegador.

Se já existe um dono, o convite não funciona. Veja [manter ou zerar](../instalacao/manter-ou-zerar.md).

## Parte A · A fábrica e as pessoas

### Criar o dono

1. Na tela **Primeiro acesso**, preencha **Convite**, **Nome completo**, **E-mail** e **Login**. Use `Marta Reis`, `marta@example.invalid` e `marta`.
2. Escolha uma senha de 12 a 128 caracteres. Escreva em **Senha** e em **Repita a senha**.
3. Clique em **Criar conta e entrar**.

### Criar a fábrica

1. Em **Nome da fábrica**, escreva `Fábrica Horta Clara`.
2. Em **Primeiro módulo**, deixe Geral.
3. Em **Sua função no processo**, escolha Produto.
4. Clique em **Criar a primeira fábrica**. O portal abre em **Início**.

O **Roteiro de implantação** mostra, a qualquer momento, o próximo passo e o que falta antes dele.

### Criar escritórios e setores

1. Abra **Cadastros da fábrica → Fábrica, escritórios e setores**.
2. Clique em **Novo lugar** e escolha o tipo escritório.
3. Informe o nome `Centro`, escolha Marta em **Responsável** e clique em **Criar**.
4. Repita para o escritório `Remoto`.
5. Crie três setores. Em **Fica em**, escolha o escritório.

| Setor | Fica em |
|---|---|
| `Mudas` | Centro |
| `Compras` | Centro |
| `Entregas` | Remoto |

### Cadastrar as pessoas

Repita para as outras seis pessoas da tabela.

1. Abra **Cadastros da fábrica → Usuários** e clique em **Novo usuário**.
2. Preencha **Nome completo**, **E-mail** e **Login**. Use e-mails terminados em `@example.invalid`.
3. Escolha **Função no processo** e marque os perfis.
4. Para Ada, marque também o setor `Mudas` como alcance.
5. Clique em **Criar usuário**.
6. Clique em **Copiar senha**, guarde a senha provisória e clique em **Já entreguei**. Ela aparece uma vez e vale 72 horas.

Cada pessoa entra na sua janela, preenche **Nova senha** e **Repita a nova senha** e clica em **Salvar senha e continuar**.

## Parte B · O conhecimento

### Escrever e aprovar as regras

São seis regras. Íris escreve e Nair aprova.

1. Como Íris, abra **Início → Roteiro de implantação**.
2. No passo que pede as regras da fábrica, clique em **Escrever regras**.
3. Escolha a regra, escreva o conteúdo e clique em **Enviar para aprovação**.
4. Repita até as seis estarem enviadas.

| Regra | Conteúdo para o exercício |
|---|---|
| Regras globais | `Responder em português` |
| Regras do sistema | `Responder em português` |
| Regras do módulo | `Responder em português` |
| Modelo de dados | `pedido` |
| Relações do banco | `item.id → pedido.id` |
| Regras de código | `Responder em português` |

5. Como Nair, abra **Conhecimento → Regras da fábrica** e filtre pela situação "Espera aprovação".
6. Abra cada regra e clique em **Aprovar**.
7. Preencha **Motivo da aprovação** e confirme.

Resultado: cada regra aparece como aprovada e em vigor.

### Criar a base

1. Como Noé, abra **Conhecimento → Bases de conhecimento** e clique em **Nova base**.
2. Informe o nome `manual-das-mudas` e escreva `Prazos das mudas.` em **O que esta base contém**.
3. Clique em **Criar base**.
4. Na aba **Conteúdo**, clique em **Incluir arquivo ou texto**.
5. Use o título `Prazo das mudas`. Em **Ou cole o texto**, escreva `O prazo de revisão das mudas é de quarenta dias.`
6. Marque **Tenho autorização para usar este material** e clique em **Incluir e indexar**.

Espere a situação da base mudar para Ativa.

### Publicar uma ferramenta

1. Como Íris, abra **Cadastros da fábrica → Ferramentas e habilidades** e clique em **Nova ferramenta**.
2. Em **O que ela executa**, escolha Consultar catálogo.
3. Use o nome `Consultar catálogo da horta` e descreva em **O que faz, em suas palavras**.
4. Clique em **Salvar rascunho** e depois em **Conferir**.
5. Como Noé, abra a ferramenta e clique em **Aprovar revisão**. Só a função Engenharia revisa.
6. Como Íris, clique em **Publicar**.

### Publicar um documento

1. Como Íris, abra **Conhecimento → Documentos**.
2. Preencha **Identificador** com `guia-da-horta` e **Título editorial** com `Guia da horta`.
3. No texto, escreva o título `Guia da horta` e a frase `A rega é feita pela manhã.`
4. Clique em **Enviar para revisão**.
5. Como Nair, abra o documento e clique em **Aprovar e publicar**.

## Parte C · Os agentes e o processo

### Criar o orquestrador

Todo agente responde a um orquestrador ou líder. O primeiro precisa existir antes.

1. Como Marta, abra **Cadastros da fábrica → Agentes** e clique em **Novo agente**.
2. A tela avisa que falta um orquestrador. Clique em **Criar orquestrador**.
3. Use o nome `Orquestrador da horta`. Siga com **Salvar e continuar** em cada passo.
4. Em **Onde trabalha**, escolha o setor Mudas. Em **A quem responde**, escolha Noé como responsável.
5. Em **Como age**, preencha **O que não pode fazer** com `Não envia nada para fora`.
6. Clique em **Fazer o exercício**. Quando aparecer "Pronto para ativar.", clique em **Ativar**.

A tela volta ao cadastro do agente, com o orquestrador já escolhido.

### Criar o agente

1. Use o nome `Analista da horta` e a profissão Analista de requisitos.
2. Escolha o setor Mudas, o orquestrador criado e Íris como responsável.
3. Em **O que sabe**, marque a base e o documento.
4. Em **O que usa**, marque a ferramenta.
5. Em **Como age**, preencha o que ele não pode fazer.
6. Clique em **Fazer o exercício** e em **Ativar**.

Se quiser ver mais de um setor em movimento, crie também `Redatora da horta`, em Compras, e `Testador da horta`, em Entregas.

### Ligar a base ao agente

Marcar a base no cadastro não basta. A ligação precisa de aprovação.

1. Como Noé, abra a base e a aba **Quem usa**. Clique em **Ligar a quem vai usar**.
2. Em **Qual**, escolha `Analista da horta`. Preencha **Motivo** e clique em **Pedir ligação**.
3. Como Nair, abra **Conhecimento → Bases de conhecimento → Quem usa**.
4. Abra o pedido e clique em **Aprovar ligação**.

### Criar o processo

1. Como Marta, abra **Processos e projetos → Modelos de processo** e clique em **Novo processo**.
2. Em **Nome do processo**, escreva `Atender pedido`.
3. Em **Nome da etapa**, escreva `Triagem do pedido` e escolha **Quem decide**.
4. Clique em **Incluir etapa**. Escolha o tipo e quem decide na segunda.
5. Clique em **Salvar rascunho**. Depois, nesta ordem: **Conferir**, **Publicar** e **Ativar**.

Prefere partir de um modelo? Em **Roteiro de implantação → Modelos prontos**, clique em **Ver o que será criado** e em **Criar rascunhos**. O modelo cria setores, agentes inativos e um processo em rascunho. Você ainda revisa e ativa cada um. Ele não cria pessoas.

## Parte D · A demanda

### Abrir a demanda

1. Como Íris, abra **Meu trabalho → Demandas** e clique em **Nova demanda**.
2. Preencha os campos com os valores da tabela.
3. Deixe **Regras** vazio, de propósito.
4. Confira o código sugerido, `D01`, e clique em **Criar demanda**.

| Campo | Valor |
|---|---|
| **Problema** | `Prazo de revisão das mudas é desconhecido` |
| **Objetivo** | `Informar o prazo de revisão das mudas` |
| **Quem usa** | `Atendimento` |
| **Passo a passo** | `Abrir a lista de mudas` |
| **Referências** | `M-01` |
| **Motivo** | `Primeiro pedido` |
| **Evidência** | `Conversa com o atendimento` |
| **Responsável** | Íris Paz |

A demanda nasce como Bloqueada, porque falta regra.

### Pedir o trabalho ao agente

1. Na demanda, abra a aba **Trabalhos dos agentes** e peça o trabalho do Analista no botão que começa com `Solicitar`.
2. O agente não inventa a regra. Ele pergunta.
3. Abra **Meu trabalho → Minhas atividades** e escolha a execução.
4. Clique em **Responder dúvida** e escreva `Informar quarenta dias corridos. Exemplo de aceite: a lista mostra 40 dias.`
5. Confirme e volte à demanda. Clique em **Atualizar trabalhos** até aparecer o resultado.

Resultado: a entrega cita o texto `Prazo das mudas` em **Fontes usadas**.

### Alocar ao setor

Ada ainda não vê a demanda. Ela responde só pelo setor Mudas.

1. Como Marta, abra **Cadastros da fábrica → Fábrica, escritórios e setores**.
2. Clique em **Alocar demanda**.
3. Em **Código da demanda**, escreva `D01`. Em **Lugar**, escolha o setor Mudas.
4. Clique em **Alocar**.

## Parte E · As decisões

Cada pessoa abre **Meu trabalho → Minhas atividades**, escolhe `D01`, clica na decisão, escreve o motivo e confirma. Siga a ordem.

| Ordem | Pessoa | Decisão | Motivo de exemplo | Situação depois |
|---|---|---|---|---|
| 1 | Íris | Especificar | Prazo de quarenta dias corridos na lista | Especificação em revisão |
| 2 | Ada | Devolver para revisão | Falta dizer o que mostrar na lista | Devolvida |
| 3 | Íris | Retomar | Ajusto agora | Análise |
| 4 | Íris | Especificar | A lista mostra 40 dias | Especificação em revisão |
| 5 | Ada | Aprovar | Confere com a regra | Viabilidade |
| 6 | Íris | Planejar | Trocar o texto da lista | Plano em revisão |
| 7 | Noé | Aprovar | Plano aceito | Desenvolvimento |
| 8 | Íris | Programar | Texto trocado na lista | Revisão de código |
| 9 | Noé | Aprovar | Revisado | Integração |
| 10 | Íris | Integrar | Junto ao lançamento | QA |

A devolução do segundo passo é intencional. Ela mostra que nada se perde: o motivo volta a quem escreveu.

### Registrar a prova de qualidade

Se Nair tentar aprovar agora, a tela recusa e diz onde registrar a prova.

1. Como Nair, abra **Qualidade → Qualidade e evidências → Central de qualidade**.
2. Em **Registrar requisito**, use o código `D01`, o título `Prazo na lista de mudas` e o critério `A lista mostra 40 dias`.
3. No cartão `D01`, use **Incluir caso** duas vezes. Nos dois, escolha o critério CA1.

| Nome igual ao do relatório | Cenário |
|---|---|
| `Lista mostra 40 dias` | positivo |
| `Prazo vazio é recusado` | negativo |

4. Crie no seu computador um arquivo `horta.xml` com este conteúdo:

   ```xml
   <testsuite name="horta" tests="2">
     <testcase name="Lista mostra 40 dias"/>
     <testcase name="Prazo vazio é recusado"/>
   </testsuite>
   ```

5. Em Execuções, abra **Importar relatório** e escolha o formato junit.
6. Em **SHA**, informe os 40 caracteres hexadecimais da revisão do código. Em **Digest**, informe `sha256:` seguido de 64 caracteres hexadecimais do pacote. No exercício, repita uma letra de `a` a `f` até completar.
7. Em **Ambiente**, escreva `Ensaio da horta`. Escolha o arquivo e envie.
8. No cartão `D01`, use **Decidir qualidade**, escolha aprovar e escreva o motivo.

O relatório deste exercício é inventado. Em um trabalho real, ele sai da ferramenta de teste.

### Concluir e publicar

| Ordem | Pessoa | Decisão | Situação depois |
|---|---|---|---|
| 11 | Nair | Aprovar | Documentação |
| 12 | Íris | Documentar | Elegível |
| 13 | Gil | Congelar | Versão congelada |
| 14 | Nair | Validar | Validação final |
| 15 | Nair | Aprovar | Autorização de implantação |
| 16 | Gil | Aprovar | Publicada em laboratório |

"Publicada em laboratório" é o registro da decisão. Nada é implantado em outro lugar.

## Parte F · O arquivo da entrega

1. Como Íris, abra a atividade `D01` e a aba **Resultado**.
2. Clique no botão que começa com `Guardar entrega`.
3. Abra o arquivo `entrega-D01-analista.md`. A situação é "Aguardando decisão".
4. Clique em **Aprovar**, escreva um comentário se quiser e confirme.
5. Clique em **Baixar** e leia o arquivo.

A aprovação vale só para esta versão do arquivo.

## Conferir o resultado

- Em **Início → Roteiro de implantação**, os passos obrigatórios aparecem feitos.
- Em **Acompanhar → Monitor de agentes**, a ficha de `Analista da horta` mostra a atividade.
- Em **Acompanhar → Fábrica ao vivo → Escritório**, cada agente aparece no seu setor.
- Como Mila, abra a demanda. Ela lê tudo e não tem botão de decisão.

## Se não der certo

| O que aparece | Causa | O que fazer |
|---|---|---|
| Convite recusado | Venceu, foi usado ou já há dono | Gere outro no terminal, se não houver dono |
| Um passo do roteiro diz "Falta algo antes" | A ordem mudou | Faça primeiro o que o passo indica |
| Não há botão de decisão | A função da pessoa é outra | Confira a tabela de pessoas |
| "Atividade não encontrada" para Ada | A demanda não foi alocada | Aloque ao setor Mudas |
| O agente não cita a fonte | A base não está ativa ou a ligação não foi aprovada | Confira a base e a aba **Quem usa** |
| A aprovação de QA é recusada | Falta prova | Confira os nomes dos casos e do relatório |

## Limpeza

Não é preciso apagar. A homologação guarda o que você fez. Para começar outra vez do zero, siga [manter ou zerar](../instalacao/manter-ou-zerar.md).

## Próximo passo

Leia o [guia do seu papel](../manuais/README.md) ou veja os [outros tutoriais](README.md).
