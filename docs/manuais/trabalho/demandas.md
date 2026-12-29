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
| “Sem alteração material” | Nada mudou no texto. | Mude o conteúdo antes de reenviar. |
| “Versão desatualizada. Atualize a fila.” | Outra pessoa agiu antes. | Atualize e confira. |
| “Este código já está em uso em outra parte da fábrica” | Existe demanda fora do seu alcance. | Use outro código. |

## Limites

- Uma demanda por código em cada fábrica.
- Motivo e evidência têm tamanho limitado: 350 e 500 caracteres.
- O trabalho dos agentes depende do motor de IA do ambiente. Veja [Conexões e modelos](../inteligencia/modelos.md).

## Veja também

- [Minhas atividades](atividades.md)
- [Situações e transições](../../tecnica/estados.md)
- [Referência de operações](../referencia-operacoes.md)
