# Especificação do produto

O que a plataforma faz, para quem e com que regras. Como ela é construída está na [especificação técnica](tecnica.md). Como usar cada tela está nos [manuais](../manuais/README.md).

## Visão

A plataforma organiza uma fábrica em que agentes virtuais fazem trabalho e pessoas decidem. Ela serve para:

- cadastrar a fábrica, com escritórios, setores, pessoas e agentes;
- dar aos agentes regras, conhecimento e ferramentas aprovados;
- receber demandas e levá-las do pedido à entrega, com revisão;
- acompanhar o que cada agente fez, com qual fonte e quem aprovou;
- parar tudo, ou uma parte, em uma emergência.

O princípio é simples: o agente propõe, uma pessoa decide, e quem fez não aprova o próprio trabalho.

A plataforma é um laboratório local. Ela usa dados inventados e não se liga a sistemas de empresa. Uso real depende de decisão humana e do que está em [Limites](#limites).

## Ambientes

| Ambiente | Para que serve | O que tem |
|---|---|---|
| Simulação | aprender e experimentar | duas fábricas de exemplo e respostas simuladas; entra sem senha |
| Homologação | montar a própria fábrica e testar com a equipe | nasce vazia; um convite único cria o dono |
| Produção local | ensaiar as regras de uso real | nasce vazia; mesmas regras da homologação |

A comparação completa, com o que funciona em cada um, está em [Instalação](../instalacao/README.md).

## Vocabulário

| Termo | Significado |
|---|---|
| Instância | uma instalação da plataforma, com banco e pessoas próprios |
| Fábrica | o espaço de trabalho; tudo pertence a uma fábrica, e uma não vê a outra |
| Escritório, setor, equipe | as partes da fábrica |
| Agente | trabalhador virtual, com profissão, lugar, ferramentas e conhecimento |
| Orquestrador | agente que divide um trabalho entre outros |
| Persona | instruções de comportamento, aplicadas a um agente |
| Habilidade | instrução versionada que um agente pode usar |
| Ferramenta | ação que um agente pode executar |
| Base de conhecimento | conjunto de fontes que um agente pode consultar |
| Regra da fábrica | documento obrigatório que o agente recebe antes de trabalhar |
| Processo | caminho de um tipo de trabalho, com etapas, decisões e setores |
| Demanda | um pedido de trabalho, com ficha, versão e histórico |
| Execução | o trabalho de um agente em uma demanda |
| Atividade | qualquer item que espera ação de alguém |
| Entrega | o arquivo ou texto que saiu de uma execução |
| Perfil | o que a pessoa abre e faz nas telas |
| Função | a etapa que a pessoa decide: Produto, Autoria, Engenharia, QA ou Operações |
| Responsável | quem responde por um item, como um setor ou um agente |
| Dono | a pessoa que recebeu o convite e criou a instância |

## Perfis e permissões

| Perfil | Faz | Alcance |
|---|---|---|
| **Administrador** | cuida de usuários, perfis, fábricas, parâmetros e cadastros | a instância |
| **Operador** | trabalha nas demandas, execuções e filas | a fábrica |
| **Suporte** | atende chamados, lê registros e encaminha | a fábrica |
| **Responsável por escritório** | cuida dos setores, das pessoas e das decisões dos escritórios escolhidos | escritórios |
| **Responsável por setor** | cuida dos agentes, das atividades e das decisões dos setores escolhidos | setores |
| **Responsável por agentes** | cadastra, ativa, pausa e avalia os agentes escolhidos | agentes |
| **Curador de conhecimento** | cuida de documentos, bases, memória e habilidades | a fábrica |
| **Usuário** | abre pedidos e acompanha os seus | a fábrica |
| **Monitor da fábrica** | vê painéis, agentes e filas, sem gravar | a fábrica |
| **Monitor do escritório** | o mesmo, nos escritórios escolhidos | escritórios |
| **Auditor** | lê registros e exporta trilhas, sem gravar | a fábrica |

O dono não é um perfil. É a pessoa que criou a instância. Ele tem o acesso de administrador e não pode ser suspenso nem rebaixado.

Regras:

- Uma pessoa pode ter mais de um perfil. Eles somam.
- Uma exceção que nega vence qualquer perfil.
- Os perfis prontos não mudam. Para adaptar, copie.
- Ninguém muda o próprio acesso.
- O perfil não basta para decidir uma etapa. É preciso ter a função.

Quem propõe e quem decide cada assunto está em [Permissões](../tecnica/permissoes.md). O dia a dia de cada papel está nos [manuais](../manuais/README.md).

## Estrutura da fábrica

- A ordem é fábrica, escritório, setor e, dentro dele, área, equipe ou projeto.
- Cada parte pode ter responsável, substituto e horário.
- Um afastamento passa as responsabilidades para o substituto e as devolve no fim do período.
- Uma fábrica inativa não recebe trabalho.
- A plataforma confere a ordem dos cadastros. Um processo precisa de agente, um agente precisa de setor e uma demanda precisa de processo ativo.
- **Início → Roteiro de implantação** mostra os passos que faltam, calculados a partir dos cadastros reais.

Telas: [Fábrica, escritórios e setores](../manuais/cadastros/estrutura.md) e [Roteiro de implantação](../manuais/inicio/roteiro.md).

## Agentes

| Assunto | Regra |
|---|---|
| Situações | Rascunho, Em avaliação, Ativo, Pausado, Encerrando, Inativo |
| Níveis | Executor, Líder, Orquestrador |
| Código | cada agente recebe um código próprio, que não muda |
| Para ativar | setor, superior, responsável com acesso e exercício aprovado |
| Mudança importante | cria outra versão |
| Autonomia | observar, sugerir, executar após aprovação ou executar automaticamente |

- Sem política de autonomia para uma ação, o agente só observa. A resposta com fonte aprovada tem uma política pronta.
- Entre políticas que se aplicam, vale a mais restritiva.
- Risco alto e dado sensível sempre passam por uma pessoa.
- Um orquestrador trabalha com um plano aprovado e com limites de passos, tempo e gasto.

Quem responde de fato depende do ambiente. Na simulação, as respostas são simuladas. Em homologação e produção, um motor local por regras atende só análise e conhecimento. Ele não é um modelo de linguagem. As demais especialidades esperam um modelo autorizado, que não vem ligado.

Telas: [Agentes](../manuais/cadastros/agentes.md), [Orquestradores](../manuais/cadastros/orquestradores.md) e [Ferramentas e habilidades](../manuais/cadastros/ferramentas.md).

## Conhecimento

- As regras da fábrica têm versão e aprovação. O trabalho começa só com as regras exigidas aprovadas: globais, do sistema, do módulo, do modelo de dados, das relações do banco e do código.
- As bases reúnem documentos e devolvem trechos com a fonte.
- Um agente, setor ou processo só consulta uma base depois que outra pessoa aprova o vínculo.
- Uma fonte pode ser interna ou restrita. A restrita só aparece para quem tem acesso.
- A busca encontra termos, não sinônimos. Sem trecho relevante, não há resposta com fonte.
- A memória só entra em uso depois de aprovada, e pode vencer, ser contestada ou esquecida.
- O texto de um documento é dado. Uma instrução escrita dentro dele não é obedecida.

Formatos aceitos nas bases incluem texto, Markdown, PDF, Word, planilha em CSV, JSON, XML, YAML, SQL e HTML.

Telas: [Bases de conhecimento](../manuais/conhecimento/bases.md), [Regras da fábrica](../manuais/conhecimento/regras.md) e [Memória](../manuais/conhecimento/memoria.md).

## Processos

Um processo descreve por onde o trabalho passa. Ele combina triagem, distribuição entre setores, espera por evento, junção, decisão e pontos de aprovação.

- Um processo publicado não muda. A alteração cria outra versão.
- Um processo só pode ser usado depois de ativo.
- Um projeto reúne objetivo, plano, prazos e demandas.

Telas: [Modelos de processo](../manuais/processos/modelos.md), [Projetos e planejamento](../manuais/processos/projetos.md) e [Execuções](../manuais/processos/execucoes.md).

## Demandas, atividades e decisões

O caminho de uma demanda:

1. A pessoa autora cadastra e especifica.
2. Produto aprova o que será feito.
3. A pessoa autora planeja, e Engenharia aprova o plano.
4. O trabalho é feito, e Engenharia revisa.
5. QA decide com base em evidência registrada para aquela versão.
6. A documentação é escrita, e Operações congela a versão.
7. QA valida e aceita a versão congelada.
8. Operações dá a autorização final.

- Quem revisa pode aprovar, devolver ou rejeitar.
- Uma edição volta a demanda para o começo e invalida as decisões.
- Todo comando pede motivo e evidência.
- A última autorização registra a demanda como Publicada em laboratório. Nenhum programa é implantado.

A lista completa está em [Transições da fila](../tecnica/transicoes.md).

**Meu trabalho → Minhas atividades** reúne tudo o que espera ação: demandas, execuções, planos, tarefas, delegações e revisões de arquivo. Ela mostra o que a pessoa pode decidir, o que é dos seus setores e agentes, ou tudo. É possível decidir até 20 itens de uma vez. A decisão fica registrada no item de origem.

Telas: [Demandas](../manuais/trabalho/demandas.md) e [Minhas atividades](../manuais/trabalho/atividades.md).

## Arquivos produzidos

- Cada arquivo pertence a uma fábrica, com agente, demanda, versão e trilha.
- A decisão pode ser aprovar, reprovar, pedir ajustes ou pedir outra revisão.
- A decisão vale para uma versão. Outra versão pede outra decisão.
- Quem produziu não decide.
- Um arquivo restrito só é baixado por quem pode exportar.
- O limite é 10 MB por arquivo e 300 MB por fábrica.

Tela: [Arquivos produzidos](../manuais/trabalho/arquivos.md).

## Monitoramento

| Tela | Mostra |
|---|---|
| [Fábrica ao vivo](../manuais/acompanhar/fabrica.md) | cada agente na sua mesa e o que faz neste momento |
| [Monitor de agentes](../manuais/acompanhar/agentes.md) | situação, carga, erro e qualidade, por período de até 90 dias |
| [Métricas](../manuais/acompanhar/metricas.md) | volume e capacidade |
| [Relatórios](../manuais/acompanhar/relatorios.md) | relatórios com revisão e publicação |
| [Rastros de IA](../manuais/acompanhar/rastros.md) | como uma resposta foi formada, sem o texto dela |
| [Trilha de registros](../manuais/governanca/trilha.md) | quem fez o quê |

Quando não há medida, a tela diz que não há dado. Ela não mostra zero.

## Atendimento

- Quem precisa de algo abre um pedido e acompanha a resposta.
- O chamado passa por três níveis, do N1 ao N3.
- O suporte registra, investiga e encaminha. Ele não aplica correção automática.
- Um defeito é registrado sobre uma versão publicada. A correção segue como demanda, com revisão.

Telas: [Meus pedidos](../manuais/trabalho/pedidos.md), [Chamados](../manuais/atendimento/chamados.md) e [Incidentes e mudanças](../manuais/atendimento/incidentes.md).

## Integrações

| Integração | Situação |
|---|---|
| API pública, em REST e GraphQL | real, só no próprio computador |
| Agentes de fora, por A2A | cadastro e regras reais; a rede não alcança um parceiro externo |
| Incidentes de fora, com assinatura | real, só no próprio computador |
| APIs de terceiros e Google Workspace | cadastro e revisão reais; a chamada externa é barrada pela rede |
| GLPI | regras reais, com servidor de contrato local na simulação |
| E-mail e webhooks | interceptados na simulação e na homologação; indisponíveis em produção |
| Central MCP, conectores, serviços e Git | só na simulação |
| Bancos de dados | leitura de um banco de exemplo, só na simulação |
| Modelos de IA externos | em homologação e produção, a chave é guardada cifrada e o destino é conferido de verdade; o modelo ainda não responde às tarefas |

Rotas e limites: [Contratos](../tecnica/contratos.md). Telas: [Sistemas e APIs](../manuais/integracoes/sistemas.md) e [Acesso externo à plataforma](../manuais/integracoes/externo.md).

## O que só existe na simulação

- todos os kits de área;
- revisão de texto, estúdio de imagem, vídeo e áudio, com geradores simulados;
- gateway de IA;
- central MCP, conectores, serviços e Git;
- bancos de dados, análise de base e agente de código;
- a tela de peças da interface.

Fora dela, o módulo aparece como indisponível, com o motivo e o que falta. A tela de peças da interface não aparece.

Documentos locais e verificações técnicas são opcionais em homologação e produção.

## Regras de negócio

1. Quem faz não aprova o próprio trabalho, mesmo que mude de função.
2. Toda decisão guarda pessoa, momento, versão e motivo.
3. Uma decisão vale só para o conteúdo decidido. Se ele muda, a decisão cai.
4. Uma fábrica não vê dados de outra. Levar conhecimento exige pacote assinado.
5. Um agente só começa com regras aprovadas e permissão em vigor.
6. Um agente sem quem responda por ele espera. Ele não inventa resposta.
7. Uma demanda com dependência não publicada fica bloqueada.
8. A parada de emergência vale na hora. Quem parou não autoriza a retomada.
9. Um fornecedor só recebe dado depois de aprovado, para uma finalidade e até uma validade.
10. O histórico não é apagado. O texto pessoal pode ser, e o registro guarda só a marca dele.
11. Subir uma versão mantém os cadastros. Só a homologação pode ser zerada, com cópia testada e confirmação digitada.

## Requisitos não funcionais

| Requisito | Como é atendido |
|---|---|
| Privacidade | nada sai da máquina; registros sem texto de pergunta e resposta |
| Segurança | senha guardada como resumo, sessão com prazo, permissão no servidor e no banco |
| Rastreabilidade | todo item tem trilha, com versão e autoria |
| Continuidade | trabalho interrompido é retomado; cópia cifrada e restauração conferida |
| Desempenho | valores na [tabela de medidas](tecnica.md#desempenho-medido) |
| Acessibilidade | uso por teclado, contraste e foco visível |
| Idioma | português do Brasil |
| Custo | componentes livres; nenhum serviço pago |
| Volume | toda lista é paginada; nenhuma leitura é sem limite |

## Limites

- Tudo funciona em um só computador. Não há acesso pela rede.
- Não há segundo fator nem login corporativo.
- Não há modelo de linguagem ligado por padrão.
- A plataforma não implanta programas em servidor real.
- Nenhuma mensagem sai do computador. Fora da simulação e da homologação, o aviso fica só no portal.
- As cópias ficam na mesma máquina até alguém levá-las para outro lugar.
- A produção local é ensaio. O que falta para uso real está em [Produção](../../SUBIR-PRODUCAO.md).

Os limites de segurança estão na [especificação técnica](tecnica.md#limites-conhecidos).
