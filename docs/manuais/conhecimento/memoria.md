# Memória

Guarda o que a fábrica aprendeu, por quanto tempo vale e o que deve ser esquecido. Guarda também respostas com a prova da fonte.

Menu: **Conhecimento → Memória**. Situação: abas Memórias, Por agente e Respostas com prova reais. Na aba Documentos da fábrica, o índice é um ensaio.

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
4. Escolha o tipo e para quem vale: só você, sua função ou os agentes.
5. Para agentes, escolha o **Alcance**: fábrica, setor, equipe, orquestrador ou agente. Os de fora não leem a memória. A de um setor pode ser aberta a outro com um [compartilhamento](../cadastros/estrutura.md#compartilhamento) aprovado.
6. Se o texto saiu de um documento, escolha em **Documento de onde saiu**. Se ele sair da base, a memória é apagada junto, inclusive a que corrigiu ou ampliou a primeira. Se ela também tiver outra origem, fica só com essa. Se ele mudar de versão, ela volta para revisão.
7. Em **Quem confere**, escolha outra pessoa. A lista só mostra quem pode decidir.
8. Envie.

| Tipo | Guarda |
|---|---|
| Decisão | o que foi decidido e por quê |
| Preferência confirmada | como alguém confirmou que prefere |
| Erro e solução | o que falhou e como se resolveu |
| Fato do cliente | um fato que vale para um cliente |
| Limite descoberto | algo que não funciona ou não pode |
| Curta e Sessão | anotação sua, que some sozinha |

Conversa inteira não vira memória. Escreva só o que muda uma decisão futura.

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

### Contestar, corrigir, vencer ou esquecer

- **Contestar** tira a memória de uso e a devolve para revisão.
- **Corrigir** envia outro texto. O de hoje vale até a correção ser aprovada.
- **Valer para mais gente** pede um alcance maior. Sempre passa por outra pessoa.
- **Vencer agora** encerra o prazo e apaga o texto.
- **Esquecer** apaga o texto, o índice e as provas. Não há retorno. Podem usar o titular da memória ou uma pessoa com função Operações.

Para ver o que um trabalho receberia, use **O que seria lembrado**. A busca é por palavras.

### Quando o agente guarda

O agente também propõe memórias durante o trabalho, até cinco por vez.

- Entra direto só erro com solução ou limite descoberto, para ele mesmo, sem conteúdo de fora e sem contrariar outra memória. Vale por 30 dias.
- O resto espera uma pessoa. Tudo o que ele escreve depois de ler um documento ou uma página também espera.
- Memória igual a outra não se repete: a que já existe ganha mais uma origem.
- Memória contrária abre um conflito, e quem confere escolhe qual vale.

Para que nada entre sem conferência, desligue **Memória sem conferência** na [configuração efetiva](../cadastros/estrutura.md#configuração-efetiva).

A entrega mostra as memórias que o agente recebeu e quais ele citou.

## Aba Por agente

1. Abra **Conhecimento → Memória → Por agente** e escolha o agente.
2. Em **O que ele lembra**, veja cada memória, de onde veio, quem confirmou e quando vence.
3. Em **O que ele consulta**, veja as bases ao alcance dele.
4. Use **Corrigir**, **Vencer agora** ou **Esquecer** ali mesmo.

A lista é lida com o alcance do agente e só mostra o que você também pode ver.

## Aba Respostas com prova

Para assunto regulado, em que é preciso mostrar a fonte exata usada.

1. Abra **Conhecimento → Memória → Respostas com prova**.
2. Uma pessoa de Produto ou Operações define o regime e por quantos dias a prova fica guardada. O padrão é 180 dias.
3. Uma pessoa de Produto, Engenharia ou QA escreve uma revisão do manual. Linhas com `#` viram seções.
4. Outra pessoa, de uma dessas funções, revisa.
5. Quem tem acesso pergunta.
6. Para conferir uma resposta antiga, escolha **Reabrir prova**. O resultado é confere ou divergente.

Sem fonte, a resposta é bloqueada e vai para revisão humana.

## Aba Documentos da fábrica

Trata a busca sobre as [regras aprovadas](regras.md), não sobre as bases.

1. Abra **Conhecimento → Memória → Documentos da fábrica**.
2. Defina a política: desativada, textual ou híbrida.
3. Para o modo híbrido, prepare o índice e depois ative.

Preparar o índice exige um perfil de embeddings ligado ao simulador. Por isso só funciona na simulação. O índice vale 24 horas. Nos outros ambientes, use o modo textual.

## Resultado

A memória aceita aparece como **Vigente**. A resposta com prova mostra a seção usada e pode ser reaberta.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| A proposta não sai de **Proposta** | a pessoa indicada ainda não decidiu ou perdeu a permissão | proponha de novo e indique alguém com o perfil certo |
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
