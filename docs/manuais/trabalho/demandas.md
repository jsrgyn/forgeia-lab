# Demandas

Uma demanda é um pedido de trabalho com problema, objetivo e regras. A tela acompanha cada uma da análise até a publicação.

Menu: **Meu trabalho → Demandas**. Situação: o fluxo e as decisões são reais. A publicação é só um registro no laboratório. Nenhum programa é instalado em sistema de fora.

## Quem pode

| Função ou perfil | O que faz |
|---|---|
| Quem lê Demandas e execuções | Vê, no seu alcance |
| Função Autoria, com a ação Editar | Cria, escreve, planeja, programa e documenta |
| Função Produto | Aprova a especificação e cancela |
| Função Engenharia | Aprova o plano e o código |
| Função QA | Aprova a qualidade e a validação final |
| Função Operações | Congela a versão e autoriza a implantação |

Quem escreveu não aprova. O perfil abre a tela. A função decide a etapa.

## Antes de começar

- Um [processo ativo](../processos/modelos.md).
- [Regras da fábrica](../conhecimento/regras.md) escritas.
- Pessoas diferentes para escrever e aprovar.

## Campos

| Campo | O que escrever | Regra |
|---|---|---|
| **Código** | Aceite o sugerido | D seguido de 2 a 6 números. |
| **Problema** | O que acontece hoje | Um fato, sem solução. |
| **Objetivo** | O que muda quando estiver pronto | Algo que se possa conferir. |
| **Quem usa** | Quem é afetado | |
| **Passo a passo** | O caminho da pessoa que usa | |
| **Regras** | O que precisa valer | Vazio, a demanda nasce bloqueada. |
| **Depende de** | Códigos de outras demandas | Até 20. Precisam estar publicadas. |

## Todas

### Criar uma demanda

1. Escolha **Nova demanda**.
2. Preencha os campos.
3. Escolha **Criar demanda**.

### Fazer a demanda andar

1. Abra a demanda e vá à aba **Andamento**.
2. Veja quem é a próxima pessoa.
3. Escolha a ação e escreva motivo e evidência, se pedidos.
4. Confirme.

| Situação | Ação seguinte | Função |
|---|---|---|
| Análise | Especificar | Autoria |
| Especificação em revisão | Aprovar | Produto |
| Viabilidade | Planejar | Autoria |
| Plano em revisão | Aprovar | Engenharia |
| Desenvolvimento | Programar | Autoria |
| Revisão de código | Aprovar | Engenharia |
| Integração | Integrar | Autoria |
| QA | Aprovar | QA |
| Documentação | Documentar | Autoria |
| Elegível | Congelar | Operações |
| Versão congelada | Validar | QA |
| Validação final | Aprovar | QA |
| Autorização de implantação | Aprovar | Operações |

A aprovação de QA exige uma decisão registrada em [Qualidade e evidências](../qualidade/evidencias.md). Quem revisa também pode devolver.

Editar a ficha zera as aprovações. O caminho recomeça.

### Pedir trabalho a um agente

1. Abra a aba **Trabalhos dos agentes**.
2. Escolha o botão “Solicitar” com a especialidade desejada.
3. Acompanhe a situação e use **Atualizar trabalhos**.
4. Leia a resposta, **Fontes usadas** e **O que ficou em dúvida**.
5. Se o agente perguntou algo, a função Autoria responde nas regras da demanda.

A tela diz quantas vagas existem. Uma a mais é só da emergência. Cada trabalho tem até 3 tentativas. Só Operações reprocessa e usa a vaga de emergência. A resposta do agente é sugestão: ela não aprova a etapa.

Com um modelo conectado, o agente trabalha em voltas: lê o pedido, pode usar ferramentas e só então entrega. **Quem trabalhou nesta versão** mostra o modelo, a conexão, os tokens e o custo de cada um. **Passos do agente** mostra cada volta.

| O que aparece | O que significa | O que fazer |
|---|---|---|
| **O que já foi produzido** | o trabalho parou em um limite antes de terminar. Isso não é uma entrega | leia o motivo. Mude o limite na [configuração efetiva](../cadastros/estrutura.md) ou o pedido, e peça para reprocessar |
| **Aguardando provedor** | falta modelo, saldo ou conexão | use **Conectar um modelo**. Se a falha for passageira, o trabalho volta sozinho |
| **Modelo trocado** | o modelo reserva assumiu | nada, se a troca serve para você |
| **Esta entrega espera conferência** | uma regra segurou a entrega, por exemplo por um endereço que não está nas fontes | leia os motivos. Quem pode aprovar entrega e não pediu o trabalho escreve o que conferiu e usa **Liberar entrega**. Se não serve, cancele |
| **Proteções que agiram** | o que foi achado e a origem | leia antes de decidir. Veja [Proteções dos agentes](../governanca/seguranca.md#proteções-dos-agentes) |
| Marcador, como `[email 1]` | o modelo não recebeu o dado pessoal | nada. Quem pode ver dado pessoal lê o valor na tela |
| **Notas** no resultado | o agente deixou um aviso para quem revisa | leia antes de decidir |
| **Ficou fora do pedido** | memória, mensagens ou fontes não couberam no modelo | reduza as fontes ou use um modelo com contexto maior |

Se a plataforma reiniciar no meio, o trabalho continua do último passo gravado. As voltas já pagas não se repetem.

### Duplicar ou registrar um defeito

- **Duplicar** cria outra demanda com o mesmo texto.
- **Registrar defeito** liga um problema à demanda. Veja [Chamados](../atendimento/chamados.md).

## Trabalho dos setores

A aba **Trabalho dos setores** mostra o caminho de um pedido: o setor recebe, uma equipe ou um fluxo faz, outro agente confere e uma pessoa decide. Uma demanda pode ser levada a um setor sem perder as aprovações dela. Nada na demanda anda sozinho por causa disso.

### Preparar um setor

1. Em **Setores**, abra o setor e use **Mudar o padrão**.
2. Escreva o que a entrega precisa ter, um item por linha. `contém:`, `não contém:`, `mínimo de letras:` e `cita a fonte` são conferidos pela plataforma. `pessoa:` fica para uma pessoa. O resto vai para o agente que confere.
3. Em **Agentes que podem conferir**, marque ao menos um agente que não faz o trabalho.
4. Diga quantas vezes a entrega volta a quem fez e o prazo do setor.
5. Escreva os **Assuntos do setor, separados por vírgula**. Eles ajudam a sugerir o caminho.
6. Em [Equipes de IA](../cadastros/equipes.md), escolha o setor da equipe. Sem equipe nem fluxo do setor, o trabalho espera e o cartão diz por quê. A equipe precisa começar só com o texto do pedido: deixe as outras informações dela como opcionais.

### Levar um pedido a um setor

1. Use **Levar a um setor** e escreva o que precisa ser feito, ou informe o código da demanda.
2. Escolha o **Primeiro setor** e, se houver, por onde passa depois. Em branco, a plataforma sugere.
3. Se o pedido ficar em Triagem, uma pessoa usa **Confirmar o caminho**.

| De onde vem | Como chega |
|---|---|
| Pessoa ou demanda | **Levar a um setor**, nesta aba |
| Chamado, incidente, conversa ou relatório | O botão de levar ao setor, na própria tela |
| Portal, e-mail, Slack ou API | Só quando uma regra de **Regras de entrada** diz. A regra pode começar sem ninguém confirmar |
| Dia e hora marcados | **Marcar trabalho**, em **Agenda** |

O que vem de fora é tratado como dado. Uma ordem escrita no pedido não muda as regras do agente. A marca segue com o trabalho para os outros setores.

O nome do trabalho aparece em todos os setores por onde ele passa. Por isso, o assunto escrito por quem é de fora, ou tirado da demanda, fica só com o primeiro setor e com quem pediu.

### Acompanhar e decidir

1. O cartão mostra setor, situação, quem faz, quem confere, voltas e prazo.
2. Quem confere aponta cada item com o trecho que prova. Item que falha volta a quem fez, com o motivo.
3. A decisão aparece em [Minhas atividades](atividades.md) para quem tem a permissão de aprovar entrega e não fez o pedido.
4. Aceita a entrega, a pessoa responsável pelo setor seguinte recebe ou recusa com motivo. O setor seguinte vê só a entrega aceita, nunca o pedido original, e só enxerga o trabalho depois que ele chega.
5. Use **Ver história** para ler tudo o que aconteceu.

Se quem conduz o trabalho perde o acesso, outra pessoa do setor assume e é avisada. Se a equipe entra em pausa, o cartão diz.

Quem faz nunca confere, em nenhum setor do caminho. Se todos os que poderiam conferir participaram, a entrega vai direto a uma pessoa, com os itens por conferir. Quando existe escolha, a plataforma prefere quem usa outro modelo.

### Conferir quem confere

1. Em **Guardar um caso**, escreva uma entrega de exemplo e diga se ela deve passar ou ser barrada.
2. Use **Provar o revisor** e leia o resultado de cada caso.
3. A tabela **O revisor concorda com as pessoas?** compara o parecer com a decisão. Ela aponta quem deixa passar demais e quem reprova demais.

### Dispensar a pessoa em trabalho simples

A pessoa decide sempre, salvo quando todas as condições valem: o setor marcou risco baixo, um agente conferiu, todos os itens atendem, os trechos citados existem na entrega, nada veio de fora, nada foi mudado com ferramenta e existe uma exceção no prazo em [Autonomia e emergência](../governanca/autonomia.md#dispensar-a-conferência-de-uma-pessoa). Mesmo assim, uma parte das entregas continua indo a uma pessoa.

## Versões

A aba **Versões** mostra as versões congeladas. A função Operações usa **Ativar seleção** ou **Desativar seleção** e escreve o motivo. Isso muda o registro da versão em uso no laboratório.

Dentro da demanda, **Comparar versões** mostra o que mudou na ficha.

## Resultado

A demanda chega a “Publicada em laboratório”. O histórico guarda autores, decisões, motivos e evidências.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Esta etapa é decidida pela função…” | Sua função é outra. | Avise a pessoa certa. |
| “A decisão exige outra pessoa com a função…” | Você escreveu a demanda. | Peça a outra pessoa. |
| “Regra ausente ou dependência ainda não publicada” | Falta regra ou outra demanda. | Complete a ficha ou espere. |
| “Dependência inexistente ou circular” | Código errado ou volta para ela mesma. | Corrija **Depende de**. |
| “Só quem pediu tem a função Operações, e quem pede não aprova” | Não há outra pessoa para decidir a entrega do setor. | Ponha outra pessoa na função Operações. |
| “Nenhuma equipe ou fluxo deste setor pode começar” | O setor não tem quem faça. | Ative uma equipe e escolha o setor dela. |
| “Não chegou na hora marcada” | A agenda usa um setor que saiu de uso. | Pare a agenda e marque outra. |
| “Sem alteração material” | Nada mudou no texto. | Mude o conteúdo antes de reenviar. |
| “Versão desatualizada. Atualize a fila.” | Outra pessoa agiu antes. | Atualize e confira. |
| “Este código já está em uso em outra parte da fábrica” | Existe demanda fora do seu alcance. | Use outro código. |

## Limites

- Uma demanda por código em cada fábrica.
- Motivo e evidência têm tamanho limitado: 350 e 500 caracteres.
- Um trabalho passa por até três setores pela tela.
- Cada trabalho volta no máximo 20 vezes.
- O trabalho dos agentes depende do motor de IA do ambiente. Veja [Conexões e modelos](../inteligencia/modelos.md).

## Veja também

- [Minhas atividades](atividades.md)
- [Situações e transições](../../tecnica/estados.md)
- [Referência de operações](../referencia-operacoes.md)
