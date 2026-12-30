# Dono da instância

Você responde pela instância inteira. É a primeira conta, criada com o convite único. Existe um dono por instância.

O dono soma o perfil Administrador. Tudo o que está no [guia do administrador](administrador.md) também vale para você. Este guia trata só do que é exclusivo do dono.

## O que só você faz

- Definir as regras de entrada de todas as pessoas.
- Definir quantos trabalhos de agente correm ao mesmo tempo.
- Passar a propriedade a outra pessoa.
- Recuperar a instância quando ninguém mais consegue entrar.

## O que você vê

Você abre os cadastros da instância, inclusive **Cadastros da fábrica → Usuários** e **Cadastros da fábrica → Perfis e permissões**. Dentro de uma fábrica, vê os dados dela se participar dela.

Algumas telas pedem também uma função no processo. [Execuções](../processos/execucoes.md) e [Cópia e recuperação](../sistema/copia.md) pedem Operações.

## O que você não pode

- Ser suspenso ou rebaixado. Passe a propriedade antes.
- Ter a senha redefinida por outra pessoa. Só você troca a sua.
- Mudar o próprio acesso.
- Aprovar o que você mesmo escreveu. Ser dono não dispensa a segunda pessoa.
- Decidir fora da sua função no processo. Quem tem a função Produto não aprova o que cabe a QA.

## Rotina

| Quando | O que fazer | Onde |
|---|---|---|
| Todo dia | Ver o que espera por você | [Painel](../inicio/painel.md) |
| Durante a implantação | Seguir o próximo passo | [Roteiro de implantação](../inicio/roteiro.md) |
| Toda semana | Conferir quem tem acesso | [Usuários](../cadastros/usuarios.md) |
| Toda semana | Confirmar com quem tem a função Operações se há cópia recente | [Cópia e recuperação](../sistema/copia.md) |
| Quando alguém sai | Suspender e passar as responsabilidades | [Usuários](../cadastros/usuarios.md) |

## Tarefas

### Criar a primeira fábrica

Siga o tutorial [do convite à primeira entrega](../../tutoriais/do-convite-a-primeira-entrega.md). Ele parte da instância vazia.

### Mudar as regras de entrada

1. Abra o menu da sua conta e clique em **Minha conta**.
2. Vá até **Regras de entrada da instância**.
3. Informe os minutos sem uso e as horas no total.
4. Clique em **Salvar regras**.

A regra vale para todas as pessoas.

### Definir as vagas dos agentes

Em homologação e produção:

1. Em **Minha conta**, vá até **Vagas dos agentes**.
2. Informe quantos trabalhos correm ao mesmo tempo na instalação, por fábrica, por setor, por conexão de modelo e por ferramenta.
3. Clique em **Salvar vagas**.

O valor de partida é 6 na instalação, 4 por fábrica, 3 por setor, 4 por conexão e 4 por ferramenta. A vaga de emergência é sempre uma a mais. Se o provedor responde “limite atingido” com frequência, reduza as vagas por conexão.

Quem espera uma pessoa, um vídeo, um lote ou o limite do provedor não ocupa vaga. A vez vai para a fábrica com menos trabalhos em curso. Dentro dela contam a prioridade, o setor com menos em curso, o prazo e a chegada.

### Usar mais de um executor

O executor é o serviço que faz os trabalhos dos agentes. Dois dividem a carga, e um continua o que o outro deixou se cair. As vagas acima valem para a soma deles.

Quem cuida do servidor define a quantidade, de 1 a 4. Em instância de teste, o comando é `sh instancia workers NOME 2`. A mudança vale na próxima vez que o ambiente subir. Cada executor usa cerca de 120 MB de memória.

### Passar a propriedade

1. Confira se a outra pessoa está ativa e é administradora da instância.
2. Em **Minha conta**, vá até **Propriedade da instância**.
3. Escolha a pessoa e clique em **Passar a propriedade**.

Depois disso, você deixa de ser o dono. A outra pessoa passa a controlar estas mesmas regras.

### Recuperar a sua senha

1. No terminal do computador que hospeda a instância, rode `sh lab32 recuperar`, no ambiente certo.
2. Abra a tela de recuperação e informe o código. Ele vale uma hora e serve uma vez.
3. Defina a senha. As sessões abertas são encerradas.

O comando completo está em [homologação](../../../SUBIR-HOMOLOGACAO.md) e em [produção](../../../SUBIR-PRODUCAO.md).

## Cuidados

- Mantenha pelo menos mais uma pessoa administradora ativa. Só ela pode receber a propriedade.
- Não empreste a sua conta. A [trilha de registros](../governanca/trilha.md) grava as ações no nome de quem entrou.
- Na simulação não há senha nem dono de verdade. A pessoa é escolhida em uma lista.

Regras completas de acesso: [permissões](../../tecnica/permissoes.md).
