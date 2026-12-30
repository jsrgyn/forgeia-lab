# Kits

Um kit traz uma equipe pronta para uma área: agentes, habilidades, tarefas, conferências e um caso de avaliação. Você instala, avalia com os seus modelos e ajusta.

Menu: **Produção por área → Kits**.

| Aba | Para que serve | Onde funciona |
|---|---|---|
| **Para instalar** | instalar uma equipe de verdade na sua fábrica | em todos os ambientes |
| **Direção** a **Programação** | exercício guiado, com dados inventados | só na simulação |

Em homologação e produção, as abas de exercício mostram **Indisponível neste ambiente.** e o motivo.

## Aba Para instalar

Há dez kits: Direção, Jurídico, Operações, Finanças, Dados, Vendas, Social & Conteúdo, Marketing, Design e Programação.

Nenhum kit envia, publica, paga ou executa em ambiente. A última tarefa de cada um espera a decisão de uma pessoa. Jurídico não é parecer, e Finanças não substitui o contador.

### Quem pode

| Tarefa | Quem |
|---|---|
| Ver e baixar em YAML | quem consulta Conhecimento |
| Instalar, preparar, avaliar, ativar, trocar modelo, atualizar e remover | Administrador |
| Aprovar as habilidades | outra pessoa, da Engenharia e com perfil de Curador |
| Decidir a tarefa final | quem pode aprovar entregas e não pediu a avaliação |

### Antes de instalar

A tabela do kit mostra um agente por linha.

| Situação | O que quer dizer |
|---|---|
| Atende | há um modelo liberado para o que o agente precisa |
| Atende com limite | funciona, e a coluna **O que muda** diz o que piora |
| Falta | não há modelo ou conexão para ele |

A conta é refeita sempre que você abre a tela. O custo é uma estimativa pela tarifa cadastrada em [Conexões e modelos de IA](../inteligencia/modelos.md).

Um agente opcional pode ficar de fora. Sem modelo de imagem, por exemplo, o kit Social & Conteúdo trabalha só com texto e diz isso no cartão.

### Instalar e pôr em uso

1. Em **Instalar**, escolha o setor. Deixe o modelo vazio para a plataforma escolher a cada trabalho.
2. Peça a outra pessoa que leia as habilidades e use **Aprovar habilidades**.
3. Leia no cartão **Ferramentas que os agentes recebem** e use **Preparar agentes**. As que a fábrica já liberou são entregues. Para as outras, marque a liberação.
4. Use **Avaliar**. O caso do kit roda com os seus modelos. Cada caso para em 1 na moeda da conexão ou em 30 minutos.
5. Outra pessoa decide a tarefa final em **Minhas atividades**.
6. Leia a nota, o custo e o tempo no cartão e use **Ativar**.

Fábrica sem orquestrador ganha um, chamado Coordenação, que já nasce ativo. A confirmação avisa antes.

O cartão sempre mostra o **Próximo passo**. A fábrica precisa ter as regras aprovadas antes da primeira avaliação.

Depois de ativo, comece uma partida em [Equipes de IA](../cadastros/equipes.md). Em cada tarefa, o agente recebe só a habilidade daquela tarefa.

### Ler a nota

O trecho “3 de 4 tarefa(s) sem correção” diz quantas entregas foram aceitas de primeira. As conferências do caso são os itens da entrega final. A nota mede a forma da entrega. A qualidade do texto é você quem julga.

### Quando o modelo muda

Trocar conexão, modelo ou provedor refaz a conta. O selo passa para **Avaliar de novo**, com o nome de quem mudou. Partidas em curso não param.

**Avaliar de novo o que mudou** aproveita as entregas anteriores ao primeiro agente afetado. Para fixar um modelo por agente, use **Trocar modelos**. O modelo novo já vale para a próxima partida, mesmo antes da nova avaliação.

### Ajustar e atualizar

Mude agente, tarefa ou habilidade nas telas deles. Quando sair uma versão do kit, ou quando chegar a conexão que faltava:

1. Use **Ver o que muda**. Cada linha diz se entra ou se fica o seu ajuste.
2. Use **Atualizar o kit**.
3. Aprove as habilidades novas, prepare, avalie e ative.

A equipe em uso continua com os agentes e as habilidades que foram avaliados, até você ativar a versão nova. Mudar um agente ou uma habilidade também pede nova avaliação.

Ferramenta que você tirou de um agente do kit não volta sozinha. Agente que sai do kit fica guardado: se voltar, é o mesmo, com o seu ajuste.

### Remover

Informe o motivo em **Remover**. Se houver partida em curso, termine ou cancele antes. Partidas, entregas, arquivos e memórias continuam guardados.

Um agente ou uma habilidade pode continuar em uso. Acontece quando outra equipe depende dele, ou quando ele é o último da função na fábrica. A resposta diz quais são e por quê.

### Criar, levar e trazer um kit

1. Em **Criar kit**, escolha uma equipe com a versão mais nova em uso e escreva um caso inventado, com uma linha por entrada.
2. Use **Exportar assinado** para baixar o pacote. A produção não assina: exporte pela simulação ou pela homologação.
3. Na outra fábrica, use **Importar kit** e depois instale.

Ficam de fora: conexão, chave, modelo escolhido, base, documento, memória e os exemplos das entradas. As tarefas e habilidades vão como estão, então leia antes se citam alguém. Texto com cara de senha, conta ou dado pessoal é recusado, e pacote alterado não abre. Também não entra kit com texto que tenta contornar as regras. Leia as tarefas antes de instalar um kit de fora: só as habilidades passam por outra pessoa.

**Tirar da lista** remove um kit próprio ou importado. O que já foi instalado continua.

## Abas de exercício

São exercícios guiados, com agente, persona e habilidades próprias. Mostram o caminho completo de um trabalho antes de você usar um kit de verdade.

Todos os dados são inventados. Nada é enviado, publicado ou cobrado.

### Quem pode nos exercícios

| Tarefa | Quem |
|---|---|
| Ver | Administrador, Operador, Suporte, Auditor |
| Preparar o kit | Administrador ou Operador |
| Criar o agente do kit | Administrador |
| Trabalhar no kit | Administrador ou Operador, com a função pedida |

Cada decisão pede uma função. Quem fez não aprova. Na simulação, troque de pessoa para seguir o caminho.

### Preparar um exercício

1. Abra **Produção por área → Kits** e escolha a aba da área.
2. Na **Preparação do kit**, escolha **Preparar rascunhos**.
3. Escolha **Criar agente**.
4. Avalie cada habilidade da lista.
5. Em [Personas e especialidades](../cadastros/personas.md), revise, aprove e ative os itens, e atribua o kit ao agente. Outra pessoa aprova.

O exercício pronto aparece como **Ativo**.

## Aba Direção

Metas do trimestre, cenários de orçamento e registro da decisão.

1. Uma pessoa de Autoria usa **Planejar trimestre** e informa o orçamento em reais.
2. Abra o plano e compare os cenários.
3. Uma pessoa de Produto escolhe um cenário, escreve o motivo (10 a 300 caracteres) e usa **Registrar decisão**.
4. Baixe com **Baixar relatório de diretoria**.

## Aba Jurídico

Revisão de um contrato fictício. O resultado não vale como parecer.

1. Uma pessoa de Autoria usa **Revisar contrato** e informa o prazo de alerta, de 1 a 60 meses.
2. Leia os riscos: probabilidade vezes impacto.
3. Uma pessoa de QA marca os controles e usa **Registrar conferência**.
4. A pessoa indicada na revisão usa **Aprovar em simulação**.

## Aba Operações

Um incidente de treino, do aviso ao relatório final.

1. Uma pessoa de Autoria usa **Simular incidente na fila** e depois **Revisar comunicado**.
2. Uma pessoa de QA simula o procedimento e o retorno.
3. Autoria usa **Produzir pós-mortem**.
4. Produto usa **Aprovar pós-mortem**.

## Aba Finanças

Fechamento mensal inventado. Não substitui contador.

1. Uma pessoa de Autoria ou Produto usa **Calcular fechamento**. A receita mínima é R$ 2.000.
2. Abra o fechamento e veja as diferenças entre livro e banco.
3. Use **Baixar planilha**.

## Aba Dados

Gera dois grupos de dados inventados, procura valores fora do comum e compara as médias.

1. Cadastre antes um banco de leitura em [Dados e SQL](../engenharia/dados.md).
2. Use **Gerar e analisar dados** e informe o banco, a semente e de 100 a 500 linhas.
3. Leia a conclusão. Ela vale só para esses dados.

A mesma semente repete os mesmos dados.

## Aba Vendas

Um funil com contas fictícias.

| Ação | Função |
|---|---|
| **Criar oportunidade**, **Qualificar**, **Gerar proposta** | Autoria |
| **Confirmar revisão** | QA |
| **Aprovar proposta** | Produto |
| **Agendar retorno** | Operações |
| **Registrar venda**, **Registrar perda** | Autoria |

Sem consentimento do contato, a oportunidade não avança. O perfil ideal tem de 10 a 200 pessoas, em Serviços ou Educação.

## Abas Social & Conteúdo, Marketing e Design

As três seguem o mesmo caminho.

1. Autoria cria a pauta ou o briefing e gera o rascunho.
2. Em Social & Conteúdo, Autoria decide as sugestões de texto e usa **Produzir peças**. As imagens vêm aprovadas da aba Imagem de [Texto, imagem, áudio, vídeo e documentos](midia.md).
3. QA revisa com a persona revisora do kit, que precisa estar ativa.
4. Produto aprova.
5. Em Social & Conteúdo, Operações usa **Agendar em simulação** e inscreve os contatos fictícios.

Em Marketing, **Verificar um texto** compara a frase com a lista de práticas proibidas. Em Design, Produto pode aplicar ao portal um tema aprovado no contraste.

## Aba Programação

As respostas do agente são simuladas. Os testes rodam de verdade, em um serviço isolado.

1. Crie a demanda de exemplo.
2. Uma pessoa de Engenharia usa **Aprovar plano**. Quem pediu não aprova.
3. Use **Rodar teste vermelho**. Ele precisa falhar.
4. Implemente a correção.
5. Outra pessoa de Engenharia usa **Aprovar revisão**.
6. Uma pessoa de QA usa **Executar QA**.

A aba também consulta documentação por versão e guarda memórias com validade.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Este kit já está instalado | há uma instalação ativa | use **Atualizar o kit** ou **Remover** |
| Falta outra pessoa aprovar as habilidades | quem instalou não aprova | peça a alguém da Engenharia com perfil de Curador |
| Esta fábrica ainda não tem regras suficientes | faltam regras aprovadas | cadastre e aprove em [Regras](../conhecimento/regras.md) |
| Avalie o kit antes de ativar | caso não avaliado, ou mudou equipe, agente, habilidade ou modelo | use **Avaliar** |
| Este ambiente não assina pacotes | produção não exporta | exporte pela simulação ou homologação |
| O pacote não foi aceito | arquivo alterado ou de instalação desconhecida | peça o arquivo de novo |
| Perfil sem autorização | sua função não participa do kit | troque de pessoa |
| Ação reservada ao perfil de | a ação é de outra função | troque para a função citada |
| Etapa incompatível | falta uma decisão anterior | siga a ordem da aba |
| Persona revisora inativa | o kit revisor não foi ativado | conclua a preparação |
| Revisão por pessoa diferente da autoria e de quem gerou | você produziu a entrega | peça a outra pessoa |
| Serviço técnico indisponível | o serviço isolado está parado | veja [Operação da instalação](../../instalacao/operacao.md) |

## Veja também

- [Simulação](../../../SUBIR-SIMULADO.md)
- [Referência de operações](../referencia-operacoes.md)
