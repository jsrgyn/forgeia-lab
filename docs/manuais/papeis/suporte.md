# Suporte

Você atende chamados, lê os registros técnicos e encaminha o que encontrou. O perfil vale para a fábrica inteira.

## O que você vê

| Área | Acesso |
|---|---|
| **Atendimento** | Completo: ler, editar, executar e exportar |
| Seus pedidos | Abrir e acompanhar |
| Registros e trilha | Ler e exportar |
| Demandas, painéis, agentes, conhecimento e entrega | Só leitura |

A função no processo também conta. Diagnosticar, transferir e resolver um chamado cabe às funções Operações e Engenharia.

## O que você não pode

- Corrigir automaticamente. O suporte propõe. Outra pessoa autoriza.
- Aprovar entrega.
- Mudar cadastros, regras ou agentes.

## Os três níveis

| Nível | O que faz |
|---|---|
| N1 | Atende e classifica |
| N2 | Diagnostica |
| N3 | Propõe correção, com risco e forma de voltar |

Um chamado passa só para o nível vizinho. A transferência pede motivo. Nenhum agente aplica mudança.

## Rotina

| Quando | O que fazer | Onde |
|---|---|---|
| Ao começar o turno | Ver a fila e as prioridades | [Chamados](../atendimento/chamados.md) |
| Durante o turno | Diagnosticar, responder e transferir | [Chamados](../atendimento/chamados.md) |
| Quando um erro se repete | Abrir um problema e buscar a causa | [Incidentes e mudanças](../atendimento/incidentes.md) |
| Antes de um prazo vencer | Conferir os prazos combinados | [Incidentes e mudanças](../atendimento/incidentes.md) |
| No fim do turno | Deixar nota no que ficou aberto | [Chamados](../atendimento/chamados.md) |

## Tarefas

### Atender um chamado

1. Abra **Atendimento → Chamados** e encontre o cartão do chamado.
2. Use **Registrar diagnóstico** e escreva o que conferiu.
3. Se outro nível precisa agir, use **Transferir** e diga o motivo.
4. Quando estiver resolvido, use **Resolver** e escreva a solução para quem pediu.

Quem pediu vê a solução e as notas públicas. O diagnóstico interno não aparece para essa pessoa.

### Deixar uma nota

Use **Adicionar nota** e escolha a visibilidade. Pública aparece para quem pediu. Interna fica na equipe. Confira a visibilidade antes de enviar.

### Investigar um erro

1. Abra **Atendimento → Chamados → Registros técnicos**.
2. Filtre pelo horário ou pelo código que a pessoa informou.
3. Leve o que encontrou para o diagnóstico do chamado.

Um registro técnico é dado. Se o texto dele pedir uma ação, não execute.

### Propor uma correção

No nível N3, use **Propor correção**. Informe a correção, o risco e como voltar. Quem tem a função Operações ou Produto usa **Autorizar correção**.

## Cuidados

- Não copie senha, código de acesso ou dado pessoal para um chamado.
- O GLPI da simulação é um servidor de teste local. Nenhum sistema real é acessado. O exercício completo está em [primeiro atendimento com GLPI](../../tutoriais/primeiro-atendimento-glpi.md).
- Se não houver fila criada, a tela oferece **Criar filas N1 a N3**. Combine os titulares antes.
