# Memória

Guarda o que a fábrica aprendeu, por quanto tempo vale e o que deve ser esquecido. Guarda também respostas com a prova da fonte.

Menu: **Conhecimento → Memória**. Situação: abas Memórias e Respostas com prova reais. Na aba Avançado, o índice vetorial é um ensaio.

## Quem pode

| Perfil ou função | Ver | Criar | Decidir |
|---|---|---|---|
| Administrador, Curador de conhecimento | sim | propõe memória e pergunta | confere memória quando é a pessoa indicada |
| Função Produto ou Operações, com um desses perfis | sim | define regime e leitores | trata revisão humana |
| Função Operações, com um desses perfis | sim | não se aplica | esquece memória de outra pessoa e expurga revisão |
| Operador, Suporte, Auditor | sim | não | não |

## Aba Memórias

### Propor

1. Abra **Conhecimento → Memória → Memórias** e escolha **Propor memória**.
2. Escreva o **Assunto** e **O que se aprendeu**.
3. Diga de onde veio. Em **Quem escreveu o texto**, marque se foi uma pessoa, um documento, página ou e-mail, ou um agente. Texto que não é de pessoa chega aos agentes marcado como conteúdo externo.
4. Escolha o tipo e para quem vale: pessoal, equipe ou fábrica.
5. Em **Quem confere**, escolha outra pessoa. Ela precisa ter perfil Administrador ou Curador de conhecimento.
6. Se a memória é de um setor, escolha **Setor de origem**. Agentes de outros setores não a consultam sem um [compartilhamento](../cadastros/estrutura.md#compartilhamento) aprovado.
7. Envie.

| Campo | Regra |
|---|---|
| Assunto | 3 a 120 caracteres |
| O que se aprendeu | 10 a 2.000 caracteres |
| Tipo curto | vale até 60 minutos |
| Tipo sessão | vale até 1.440 minutos |
| Demais tipos | padrão 90 dias, máximo 365 |
| Classe pessoal | exige base legal ou consentimento. Dado sensível não entra |

### Conferir

1. Entre com a pessoa indicada.
2. Abra a proposta e compare com memórias do mesmo assunto.
3. Aceite ou recuse. Se ela troca outra memória, marque a substituição.

### Contestar ou esquecer

- **Contestar** registra que a memória pode estar errada.
- **Esquecer** apaga o texto, o índice e as provas. Não há retorno. Podem usar o titular da memória ou uma pessoa com função Operações.

Para ver o que um trabalho receberia, use **O que seria lembrado**. A busca é por palavras.

## Aba Respostas com prova

Para assunto regulado, em que é preciso mostrar a fonte exata usada.

1. Abra **Conhecimento → Memória → Respostas com prova**.
2. Uma pessoa de Produto ou Operações define o regime e por quantos dias a prova fica guardada. O padrão é 180 dias.
3. Uma pessoa de Produto, Engenharia ou QA escreve uma revisão do manual. Linhas com `#` viram seções.
4. Outra pessoa, de uma dessas funções, revisa.
5. Quem tem acesso pergunta.
6. Para conferir uma resposta antiga, escolha **Reabrir prova**. O resultado é confere ou divergente.

Sem fonte, a resposta é bloqueada e vai para revisão humana.

## Aba Avançado

Trata a busca sobre as [regras aprovadas](regras.md), não sobre as bases.

1. Abra **Conhecimento → Memória → Avançado**.
2. Defina a política: desativada, textual ou híbrida.
3. Para o modo híbrido, prepare o índice e depois ative.

Preparar o índice exige um perfil de embeddings ligado ao simulador. Por isso só funciona na simulação. O índice vale 24 horas. Nos outros ambientes, use o modo textual.

## Resultado

A memória aceita aparece como **Vigente**. A resposta com prova mostra a seção usada e pode ser reaberta.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| A proposta não sai de **Proposta** | a pessoa indicada não pode gravar | proponha de novo e indique alguém com o perfil certo |
| Memória desativada | algum escopo está desativado | mude a política desse escopo |
| Resposta **Bloqueada** | não há fonte vigente | revise o manual ou trate a revisão humana |
| Seu perfil só consulta este módulo. | perfil sem permissão de gravar | peça a [quem administra](../papeis/administrador.md) |

## Limites

- A impressão digital mostra que o texto não mudou. Ela não torna o dado anônimo.
- A prova não certifica conformidade com norma ou lei.
- Memória vencida deixa de ser usada pelos agentes.

## Veja também

- [Bases de conhecimento](bases.md)
- [Regras da fábrica](regras.md)
- [Referência de operações](../referencia-operacoes.md)
