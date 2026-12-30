# Incidentes e mudanças

Investiga a causa de incidentes repetidos, controla prazos e autoriza mudanças.

Menu: **Atendimento → Incidentes e mudanças**. Situação: real para problemas, prazos e mudanças. O GLPI é simulado: a plataforma tem o conector, mas nenhum GLPI real está conectado. Os avisos são interceptados e não saem.

## Quem pode

| Ação | Quem |
|---|---|
| Ver | Perfis Administrador, Operador, Suporte e Auditor |
| Investigar problema e registrar mudança | Função Operações ou Engenharia, com perfil que edita Atendimento |
| Encerrar problema | Função Operações ou Produto, por quem não abriu |
| Propor calendário, acordo ou plantão | Função Operações ou Produto |
| Decidir mudança normal ou emergencial | Função Operações e permissão de aprovar entrega em Atendimento |

Entre os perfis prontos, só o Administrador tem essa permissão em Atendimento. Um perfil próprio também serve. Veja [Perfis e permissões](../cadastros/perfis.md).

## Antes de começar

Crie as filas e os [chamados](chamados.md). Problemas e prazos partem deles.

## Incidentes e problemas

### Investigar um problema

1. Use **Procurar recorrências** para achar chamados parecidos.
2. Use **Abrir problema** e marque os chamados.
3. Em **Registrar causa raiz**, responda aos cinco porquês. Cada resposta aprofunda a anterior.
4. Inclua cada **Ação preventiva**, com responsável e prazo. O responsável conclui.
5. Use **Abrir demanda de correção** e, depois, **Vincular versão corrigida**.
6. Use **Escrever post-mortem**. Outra pessoa aprova em **Revisões**.
7. Outra pessoa usa **Encerrar problema**.

**Sugerir artigo** transforma a solução em texto para revisão. **Soluções anteriores** pesquisa o que já funcionou.

### Usar agentes em um incidente

- **Levar a um setor** entrega o problema a uma equipe de agentes. A solução continua sendo de pessoas.
- Abrir um problema também avisa os fluxos que esperam pelo acontecimento `incidente`. O fluxo só lê o aviso e segue as aprovações dele.

### Conectar o GLPI

1. Em **Conexões GLPI**, use **Nova conexão**. Na simulação, o endereço é `contrato local`.
2. Use **Testar sem escrita**.
3. Faça o mapeamento de entidade, usuário, categoria e fila.
4. A função Operações ativa a conexão.
5. Em **Ferramentas do chamado**, use **Abrir no GLPI**, **Comentar** ou **Consultar no GLPI**.
6. Use **Sincronizar** para trazer mudanças e **Enviar pendentes** para repetir envios.

Um GLPI real exige credencial no cofre, fornecedor aprovado em [Segurança e privacidade](../governanca/seguranca.md) e saída de rede. A saída de rede de hoje atende só as conexões de modelo de IA. O ensaio completo está em [Primeiro atendimento com GLPI](../../tutoriais/primeiro-atendimento-glpi.md).

## Prazos e mudanças

### Controlar prazos

1. Use **Definir calendário** com dias, horário e feriados.
2. Use **Propor acordo**. Outra pessoa decide.
3. No chamado, use **Responder** e **Resolver** dentro do prazo.
4. Use **Pausar prazo** só com motivo e justificativa. **Retomar prazo** volta a contar.
5. Use **Conferir prazos agora** para gerar os avisos. A conferência não é automática.

SLA é o prazo com quem pediu. OLA é o prazo entre equipes. Só contam minutos de trabalho.

| Prioridade | Resposta | Solução |
|---|---|---|
| Crítica | 30 min | 4 h |
| Alta | 1 h | 8 h |
| Média | 4 h | 24 h |
| Baixa | 8 h | 48 h |

São os valores sugeridos. O acordo aprovado define os da sua fábrica.

### Fazer uma mudança

1. Use **Propor mudança**. Informe **Plano**, **Plano de teste**, **Plano de retorno** e a janela.
2. Uma pessoa com a função Operações decide.
3. Execute fora da plataforma, dentro da janela.
4. Use **Registrar execução manual** com a evidência.
5. Outra pessoa usa **Revisar resultado**.

A mudança emergencial exige um chamado. A mudança padrão exige um modelo aprovado e risco baixo.

### Mapear serviços e plantões

- **Registrar item** e **Relacionar itens** montam o mapa. **Ver serviços afetados** lê esse mapa.
- **Definir plantão** cobre até 31 dias, com titular e substituto.
- **Avaliar atendimento** recebe a nota de quem abriu o chamado.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Responda aos cinco porquês` | Falta resposta | Preencha as cinco |
| `Falta: …` | O problema não pode encerrar | Complete o que a mensagem lista |
| `Teste a conexão e mapeie a entidade antes de ativar` | A conexão está incompleta | Teste e mapeie |
| `Saída bloqueada: …` | Fornecedor ou rede não autorizados | Leia o motivo e aprove o fornecedor |
| `Conflito de janela com …` | Outra mudança usa o mesmo item no horário | Escolha outra janela |
| `Fora da janela aprovada` | Execução antes ou depois da janela | Use **Reprogramar** |
| `Nenhum SLA vigente` | Não há acordo aprovado | Proponha e aprove um |

## Limites

- O conector usa a API antiga do GLPI 10. O GLPI 11 não é atendido.
- A plataforma não executa a mudança.
- A satisfação só aparece com três respostas ou mais.

## Veja também

- [Autonomia e emergência](../governanca/autonomia.md)
- [Todas as operações e campos](../referencia-operacoes.md)
