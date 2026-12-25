# 36 · Atendimento, GLPI e prazos

- **Para quem:** quem pede ajuda, a equipe de suporte e quem gerencia serviços.
- **Menus:** **Portal do solicitante**, **Central de atendimento**, **Incidentes e problemas**, **Prazos, serviços e mudanças**.
- **Situação:** real na simulação. O GLPI é um servidor local que imita a API do GLPI 10. Nenhum GLPI real foi acessado.
- **Comece por:** [tutorial 9 · Primeiro atendimento GLPI](../tutoriais/09-primeiro-atendimento-glpi.md).

## Pedir e acompanhar

1. Abra **Portal do solicitante** e tente **Procurar solução pronta**.
2. Se não resolver, use **Nova solicitação**. Informe assunto, detalhes, impacto e urgência.
3. Em **Minhas solicitações**, use **Anexar evidência** e **Responder dúvida**.
4. Quando a solução chegar, use **Confirmar atendimento** e depois **Avaliar**, ou **Reabrir**.

Você vê só o que pediu. Notas internas não aparecem. Anexos: txt, csv, log, md, png e pdf, até 400 KB. Eles não passam por antivírus.

## Atender por níveis

| Nível | Faz | Passa adiante quando |
|---|---|---|
| N1 | Classifica, orienta e resolve o que tem artigo | O diagnóstico está registrado e falta conhecimento técnico |
| N2 | Investiga configuração e dados | A causa está no código ou na infraestrutura |
| N3 | Propõe a correção | Outra pessoa precisa autorizar |

Na **Central de atendimento**:

1. **Registrar diagnóstico**. Sem ele, não dá para transferir.
2. **Transferir** para o nível seguinte. Não é possível pular um nível.
3. O N3 usa **Propor correção**. Outra pessoa usa **Autorizar correção**. O ForgeIA não executa a correção.
4. **Resolver** escreve a resposta ao solicitante.

**Configurar fila** define titular, substituto, horário e ausência. A **Ação de agente** só funciona com persona atribuída e concessão.

## Ligar ao GLPI

1. Em **Incidentes e problemas**, Davi usa **Nova conexão** com o endereço `contrato local` e marca as ferramentas permitidas.
2. **Testar sem escrita** lê versão, perfil e cadastros.
3. **Mapear entidade**, **usuário**, **categoria** e **fila**.
4. **Ativar** e depois **Sincronizar**.

Cada ferramenta é separada: consultar, acompanhar, abrir, atualizar, atribuir, anexar, comentar, resolver, reabrir e vincular. O que não foi marcado na conexão é recusado.

As ações feitas em **Ferramentas do chamado** são enviadas na hora. Se o GLPI estiver fora, o envio fica guardado e **Enviar pendentes** tenta de novo sem repetir a nota.

Para um GLPI real faltam: fornecedor aprovado, credencial no cofre, endereço HTTPS e teste em instância de homologação do cliente. A API v2 do GLPI 11 não foi implementada.

## Do incidente ao problema

Incidente restabelece o serviço. Problema elimina a causa.

1. **Procurar recorrências** sugere chamados parecidos. **Marcar duplicado** une os iguais.
2. **Abrir problema** e **Registrar causa raiz**, com cinco porquês e contorno.
3. **Abrir demanda de correção** cria a demanda. Depois, **Vincular versão corrigida**.
4. **Escrever post-mortem** e **Ação preventiva**, com responsável e prazo.
5. **Sugerir artigo**. Outra pessoa revisa antes de ele aparecer na busca.
6. **Encerrar problema** só funciona com versão, post-mortem e prevenção prontos.

## Prazos: SLA e OLA

SLA é o prazo prometido a quem pede. OLA é o prazo entre equipes.

1. Em **Prazos, serviços e mudanças**, use **Definir calendário** com fuso e feriados.
2. **Propor acordo** para SLA e outro para OLA. Outra pessoa aprova.
3. **Pausar prazo** exige motivo e justificativa.
4. **Conferir prazos agora** avisa e escalona. Não há conferência automática.

De sexta às 17h a terça às 9h, com feriado na segunda, contam duas horas em um expediente das 8h às 18h.

## Serviços, itens e mudanças (CMDB)

1. **Registrar item**: serviço, sistema, banco, servidor, integração ou equipamento, com responsável e versão.
2. **Relacionar itens** e use **Ver serviços afetados** antes de mexer.
3. **Propor mudança**: normal, padrão ou emergencial, com janela, teste e retorno.
4. Davi usa **Decidir**. Depois da execução manual, **Registrar execução manual** e **Revisar resultado**.

Duas mudanças no mesmo serviço e horário são bloqueadas. Mudança emergencial exige um chamado.

## Satisfação

O convite sai uma vez por solicitação. A resposta só é usada com a autorização marcada. A média aparece a partir de três respostas.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| "Ferramenta não concedida a esta conexão" | Crie outra conexão com a ferramenta marcada |
| "Mapeie a entidade" | Complete os mapeamentos no cartão da conexão |
| Chamado não chega | Confira **Testar sem escrita** e o estado "Ativa" |
| Nota marcada como interna sem querer | Vale a proteção: na dúvida, a nota vinda do GLPI fica interna |

## Desativar

Clique em **Desativar** na conexão. Chamados, notas e vínculos permanecem.
