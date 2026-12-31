# Decisões do laboratório

Este arquivo registra o que foi decidido, por quem e o que continua valendo. É o único da documentação que cita etapas e datas. As decisões de arquitetura, com contexto e caminho de volta, estão em [adrs.md](tecnica/adrs.md).

## Decisões vigentes

### Setores, responsáveis e aprovação

Todos os nomes são fictícios. As pessoas representam papéis simulados, sem contas externas. Líderes virtuais organizam o trabalho. Humanos registram cada aprovação ou devolução com projeto, módulo, versão, motivo e data.

| Setor | Líder virtual | Responsável humano | Atribuição |
|---|---|---|---|
| Produto | Íris | Ana Luz | Autorizar requisitos e escopo |
| Engenharia | Atlas | Bruno Vale | Avaliar viabilidade, aprovar plano e coordenar revisão por pessoa diferente do autor |
| Qualidade | Lume | Carla Sol | Executar QA independente da autoria e da revisão |
| Operações | Nexo | Davi Mar | Implantar manualmente na janela semanal local |
| Suporte | Eco | Eva Rio | Registrar, reproduzir e encaminhar incidentes sem corrigir automaticamente |

Uma devolução invalida as aprovações posteriores ao ponto de retorno. Mudança de escopo volta a Produto. Só a versão aprovada por QA pode entrar na janela semanal. Se a janela passar, aguarde a próxima.

```mermaid
stateDiagram-v2
    [*] --> Requisitos
    Requisitos --> Autorizacao
    Autorizacao --> Requisitos : ajustes
    Autorizacao --> Viabilidade : Produto autoriza
    Viabilidade --> Requisitos : inviavel
    Viabilidade --> Plano : viavel
    Plano --> AprovacaoPlano
    AprovacaoPlano --> Plano : revisar
    AprovacaoPlano --> Codigo : Engenharia aprova
    Codigo --> RevisaoEngenharia
    RevisaoEngenharia --> Codigo : corrigir
    RevisaoEngenharia --> QAIndependente : aprovado
    QAIndependente --> Codigo : defeito
    QAIndependente --> Requisitos : escopo incorreto
    QAIndependente --> FilaSemanal : aprovado
    FilaSemanal --> ImplantacaoLocal : humano na janela semanal
    ImplantacaoLocal --> RevisaoEngenharia : falha
    ImplantacaoLocal --> Suporte : validada
    Suporte --> Requisitos : incidente encaminhado
    Suporte --> [*] : encerramento humano
```

### Modelos de verdade, saída de rede e integração

Tomadas pelo usuário em 29/12/2026, para as etapas 143 a 171 (Ciclo 8).

| Nº | Decisão | Substitui |
|---|---|---|
| 1 | Conexão real com provedor liberada em homologação e produção, com teto de gasto obrigatório. A chave é do usuário, e só ele a digita, na tela. A simulação nunca chama provedor | A proibição de serviço pago e de credencial do AGENTS.md, neste ciclo |
| 2 | A saída de rede é de um serviço próprio, com lista de destinos permitidos. API, worker, banco e portal continuam sem internet | A ausência de qualquer saída de rede nos três ambientes (etapa 32) |
| 3 | Chave de API é o caminho padrão. A assinatura do Claude ou do ChatGPT só entra por uma ponte pessoal opcional: o programa oficial, sem modificação, já aberto pelo usuário no próprio Mac, para as tarefas dele. A plataforma nunca lê, pede, guarda nem repassa o token. Se os termos não permitirem, a ponte fica desligada | O cadastro de Codex, Claude Code e Antigravity como produto interativo, sem chamada (etapa 18) |
| 4 | O layout usa só componentes livres do repositório `tailgrids/tailgrids`, com licença MIT, e telas próprias. O template File Manager é pago: serve de referência de organização, e nada do código, das imagens, dos ícones ou dos textos dele entra no projeto | Complementa a decisão 4 do Ciclo 7, que continua valendo para o editor |
| 5 | Motor próprio com os conceitos do CrewAI, que estende o que existe, com equipe em YAML. Não instalar CrewAI, LangChain nem LangGraph. Permissão, aprovação, custo e auditoria ficam na plataforma | Nada. Confirma a decisão da etapa 05 sobre LangGraph |
| 6 | Nenhum recurso some. O que for unificado tem destino e prova | Nada |
| 7 | Integração na `main` só na etapa 171, depois do ensaio e da auditoria aprovados, por avanço direto e sem força, no repositório `jsrgyn/forgeia-lab` | A exceção de envio de 27/12/2026, que valeu só para o Ciclo 7 |

Limites que permanecem:

- Commits só locais até a etapa 171. Implantação exige outra autorização.
- Exceção pedida pelo usuário em 29/12/2026: enviar uma vez a branch `forgeia/ciclo-8-143-171` ao repositório `jsrgyn/forgeia-lab`, para continuar em outro dispositivo. Não inclui a `main` nem envios seguintes.
- Exceção pedida pelo usuário em 30/12/2026: antecipar, uma vez, a integração da decisão 7. Depois da etapa 167 validada, a `main` local e a do repositório `jsrgyn/forgeia-lab` avançam sem força até a documentação que a acompanha. O ensaio completo e a auditoria do ciclo ainda não foram feitos. A decisão 7 continua valendo para as etapas 168 a 171. Não inclui implantação.
- Segunda exceção pedida pelo usuário em 30/12/2026: avançar mais uma vez, sem força, a `main` local e a do repositório `jsrgyn/forgeia-lab`, com as pendências da fase 5 resolvidas. O ensaio completo e a auditoria do ciclo continuam por fazer. Não inclui implantação nem envios seguintes.
- Terceira exceção, pedida pelo usuário em 31/12/2026: avançar mais uma vez, sem força, as mesmas duas `main`, com as correções de espera e de cópia de eventos. As demais condições da segunda exceção continuam valendo.
- Quarta exceção, pedida pelo usuário em 31/12/2026: avançar mais uma vez, sem força, as mesmas duas `main`, com a raiz descoberta em cada computador e os guias de subida. As demais condições da segunda exceção continuam valendo.
- Quinta exceção, pedida pelo usuário em 31/12/2026: avançar mais uma vez, sem força, as mesmas duas `main`, com o AGENTS.md sem caminho fixo. As demais condições da segunda exceção continuam valendo.
- Sexta exceção, pedida pelo usuário em 31/12/2026: avançar mais uma vez, sem força, as mesmas duas `main`, com o disco da máquina virtual ampliável e os guias corrigidos. As demais condições da segunda exceção continuam valendo.
- Fila por setor, pedida pelo usuário em 30/12/2026: a demanda alocada a um setor vai só para agente desse setor ou de lugar abaixo dele. Sem agente da função ali, vale a fábrica inteira, para o trabalho não ficar preso.
- Os dados existentes são preservados. Só `sh lab32 up --zerar`, digitado pelo usuário, apaga a base da homologação. Agente usa `--zerar` apenas na instância descartável.
- Pacote novo, só os da [lista única](ciclo-8/etapa-143.md#lista-única-de-pacotes) que o usuário aprovar. Em 29/12/2026 ele aprovou os dez, sem recusa. Fora dela, é preciso pedir, com nome, versão, licença e motivo.
- Agente não instala programa no Mac, não baixa modelo, não cria conta e não gera gasto. Quando for preciso, escreve o passo para o usuário.
- Agente nunca pede, digita nem lê uma chave. Se o usuário colar uma na conversa, o agente não a usa nem a repete, e orienta a revogar e a cadastrar outra pela tela.
- Dados inventados continuam sendo a regra. Uso com dado real é decisão humana, fora deste ciclo.

### Acesso, navegação, cadastros e operação

Tomadas pelo usuário em 25/12/2026, para as etapas 119 a 142 (Ciclo 7).

| Nº | Decisão | Substitui |
|---|---|---|
| 1 | Homologação e produção usam login local com senha. Segundo fator e login corporativo seguem como pendência registrada | A recusa de todo login em produção até existir provedor oficial (etapas 32 e 33) |
| 2 | Cada instância tem um único convite, que cria o dono. Depois do cadastro não há outro convite, salvo se a base for zerada, o que cria outra instância. Novos acessos nascem do cadastro de usuários | O convite por pessoa fictícia, com dez minutos de validade (etapas 14 e 33) |
| 3 | Homologação e produção começam sem dados de exemplo. A simulação mantém os exemplos | A carga de exemplos em homologação (etapa 32) e as inserções das migrações |
| 4 | O editor Markdown pode usar um componente livre de mercado, baixado do npm e conferido por hash, só na imagem do laboratório | Complementa a autorização de 24/12 para CodeMirror 6 |
| 5 | Os agentes ganham habilidades de React e React Native, com verificação de código em ambiente isolado | A situação "Compilação pendente" de projetos React (etapa 91) |
| 6 | O usuário pode zerar a homologação com `--zerar`, com cópia testada e confirmação digitada | Exceção expressa à regra de não apagar dados, só para esse comando |
| 7 | README, manuais e especificação descrevem o produto como um todo, sem etapas, ciclos ou commits | A organização dos manuais por etapa |

Limites que permanecem:

- Subir uma versão mantém os cadastros. Só `sh lab32 up --zerar`, digitado pelo usuário, apaga a base da homologação. Agente usa `--zerar` apenas na instância descartável.
- Produção é ensaiada só em instância local e descartável. Liberar uso real continua decisão humana.

### Emergência e autonomia

Etapa 116.

- Operações e Produto podem parar. Quem parou não autoriza a retomada.
- Sem política aplicável, o agente só observa. A política mais restritiva prevalece.
- Risco alto e dado sensível exigem pessoa. Política e exceção não mudam isso.
- Fornecedor precisa de termos revisados por finalidade, com validade.

### Máquina virtual e ferramentas de base

Etapa 02. O usuário autorizou Compose 5.4.0, VM Colima exclusiva `forgeia-lab` e downloads públicos da pilha.

### Downloads autorizados

| Data | Autorização | Condições |
|---|---|---|
| 22/12/2026, Ciclo 4 | Pacotes livres públicos verificados, incluindo FFmpeg, LibreOffice e bibliotecas de documentos e imagem | Só nas imagens do laboratório. Conferir fonte, versão, licença e integridade. Sem modelos ou pesos, serviços pagos ou instalações no host. O processamento de dados permanece local e isolado |
| 24/12/2026, Ciclos 81 a 118 | Tesseract OCR em português e inglês, por pacotes Debian conferidos por hash, e CodeMirror 6, do npm, com licença MIT | Somente nas imagens do laboratório |
| 25/12/2026, Ciclo 7 | Componente livre para o editor Markdown (decisão 4) | Conferido por hash, só na imagem do laboratório |

### Repositório

- A regra geral é commit local por etapa, sem push, conforme AGENTS.md. Decisão do usuário em 24/12/2026.
- O destino de integração é `main`, porque `refs/heads/master` não existe no servidor. Não criar `master`.
- A única integração autorizada no Ciclo 8 é a da etapa 171, nas condições da [decisão 7](#modelos-de-verdade-saída-de-rede-e-integração), mais as três exceções de 30 e 31/12/2026, descritas ali.
- Continuam proibidos push forçado, implantação e outros remotos.

### Isolamento e catálogo

Etapa 03, no que continua valendo.

- Aurora e Boreal são registros de demonstração no catálogo compartilhado, só na simulação. Cada consulta devolve apenas registros do próprio projeto. Mudar um não altera o outro.
- O isolamento é testado com RLS no mesmo banco e na mesma conexão.
- Cada projeto possui uma cópia da referência global, inicialmente idêntica. Publicações não se propagam entre projetos. O sistema corresponde ao projeto e o módulo demonstrativo é Clientes.
- O proxy e o servidor exigem origem local, cabeçalho específico e sessão para operações no catálogo.
- O papel `app` não tem BYPASSRLS e é proprietário das tabelas, com FORCE RLS. Não protege contra administração do esquema pelo próprio proprietário.
- O histórico de eventos modela documentos, aprovações, atividades com pacotes de contexto, alertas, conflitos e buscas.
- O hash SHA-256 cobre o conteúdo JSON canônico do documento, incluindo chave, versão e criticidade.
- Documentos aprovados nunca são substituídos em atividades anteriores.
- Entre preferências vale o escopo mais específico. Conflitos obrigatórios exigem nova decisão documentada e aprovação de versão compatível antes da abertura.
- Alertas aparecem ao consultar o catálogo com o perfil responsável.
- O metamodelo é JSON fictício. As relações físicas e regras do código são fontes distintas.
- A busca é por trecho sem diferenciar caixa, somente em fontes aprovadas atuais, ordenada por ocorrências. Fontes e buscas sem resultado ficam no histórico. Nenhuma consulta do catálogo é executada.

### Fila de demandas

Etapa 04.

- As responsabilidades da fila são específicas do projeto e independentes do papel no catálogo.
- Na simulação, Aurora usa Lia na autoria, Ana em Produto, Rui em Engenharia, Carla em QA e Davi em Operações. Boreal usa Eva, Bia, Bruno, Ivo e Teo respectivamente. Todos são perfis humanos simulados.
- O perfil técnico Agente serve apenas ao teste negativo e não tem vínculo na fila.
- O responsável informado na ficha é descritivo e não confere permissão.
- A fila usa a matriz em [transicoes.md](tecnica/transicoes.md).
- Cada comando escreve um evento em transação com trava por projeto, versão esperada e chave única por projeto e ator. Repetir a mesma chave e conteúdo retorna o evento original. A mesma chave com dados diferentes gera conflito.
- A ficha inteira, os metadados e a evidência compõem o hash SHA-256 de cada evento. Cada decisão aponta para a versão e o hash anteriores.
- Uma edição reinicia o fluxo e invalida as decisões vigentes. A devolução permite correção e a rejeição encerra a demanda.
- Só uma dependência publicada e terminal libera a retomada da sucessora.
- RLS forçada permite apenas leitura e acréscimo de eventos no projeto do membro. Gatilhos também impedem alteração, exclusão e truncamento. A proteção não impede uma alteração administrativa de esquema pelo proprietário.
- As evidências são declarações fictícias. A publicação registra uma decisão humana simulada, sem executar implantação nem verificar calendário externo.

### Execução dos agentes

Etapa 05.

- PostgreSQL mantém os estados da execução em `jobs`. Apenas `demand_events` representa a situação da demanda.
- Uma solicitação humana dispara uma execução compatível com essa situação. Os agentes não fazem transições do negócio.
- O worker usa um escopo técnico de agendamento que enxerga as reservas de todos os projetos, sem vínculo humano. As rotas usam a sessão, o projeto e os papéis da fila com RLS.
- Os líderes e responsáveis virtuais e humanos seguem a tabela dos cinco setores. Os responsáveis são referências fictícias do contrato, sem permissão automática para aprovar.
- A chave única é projeto, demanda, versão e especialidade. O pacote fixa a ficha, o hash da versão e as fontes aprovadas com seus IDs, versões e hashes. Uma nova versão encerra reservas obsoletas.
- Uma entrega fica imutável na própria linha. Repetir a execução após interrupção é permitido, e a gravação do resultado exige token vigente.
- O prazo de oito segundos é renovado aproximadamente a cada segundo. Uma trava de transação coordena a reserva com FOR UPDATE SKIP LOCKED.
- O índice exclusivo por vaga limita a duas comuns e uma separada para emergência de Operações. Uma especialidade ocupa no máximo uma vaga por classe.
- Demandas com dependências não publicadas são barradas. As que liberam outras têm preferência, depois prioridade da ficha e ordem de chegada.
- São três tentativas por ciclo, com espera de dois e quatro segundos. Falhas esgotadas ficam na fila lógica `falhas`, com auditoria. O reprocessamento manual por Operações inicia outro ciclo na mesma linha.
- A resposta do analista sem regras libera a posse e aguarda edição humana na ficha. Após a edição, solicitar análise da nova versão.
- Conhecimento exige revisão de código vigente e só produz proposta. Quem tem a autoria envia ao catálogo e outra pessoa aprova. Na simulação, Ana ou Eva envia.
- Na simulação, os exemplos de QA são sintéticos para D01 e D02. Outros cenários sem oráculo são registrados como incerteza. A latência de seis segundos é artificial, para observar a reserva.
- Não há LangGraph. Uma segunda máquina de estados não traz benefício demonstrado neste fluxo.

### Computador e raiz do laboratório

Decisão do usuário em 29/12/2026.

- Decisão do usuário em 31/12/2026: o laboratório roda em qualquer computador e pasta, sem unidade nem diretório de nome fixo. A raiz é a pasta do projeto, reconhecida pelos arquivos dele.
- A máquina virtual exclusiva é procurada nesta ordem: a registrada em `.local/vm-local`; uma `.forgeia` em pasta acima que monte esta raiz; `.l/.colima` no projeto; `~/.forgeia`, quando o caminho é longo. O endereço do socket precisa ter menos de 104 caracteres.
- `sh dispositivo` confere o computador e não altera nada.
- O disco da máquina virtual passa de 30 para até 60 GB, em 31/12/2026, porque o de 30 GB encheu e o banco da homologação não subiu. `sh start-vm GB` aumenta mais. Nada é apagado para liberar espaço.
- `temp.zip` não é versionado. O histórico não é reescrito.

## Decisões substituídas

| Decisão | Origem | O que vale hoje |
|---|---|---|
| Raiz única em `/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab` e máquina virtual em `/Volumes/Dados/johnathansilvaresende/.forgeia` | Decisão de 29/12/2026 | Raiz e máquina virtual descobertas em cada computador, por decisão de 31/12/2026 |
| Usar projetos Compose `forgeia-aurora` e `forgeia-boreal`, com redes, volumes e armazenamento separados, sem recursos externos compartilhados. Aurora começaria pelo módulo Clientes, e Boreal seria o segundo projeto, de controle | Etapa 01 | Não foi criada na etapa 03. Os dois são registros no mesmo banco, separados por RLS. A separação por Compose existe entre os ambientes |
| Em teste futuro, cadastrar C001 como Lua Azul em Aurora e C001 como Sol Verde em Boreal, alterar um e verificar o outro. Nenhum cadastro foi criado naquela etapa | Etapa 01 | O princípio está em Isolamento e catálogo |
| Hipótese: uma VM Colima arm64 com 2 CPUs, 4 GiB de RAM e disco virtual de 30 GiB basta para ensaios leves dos dois projetos, com 8 a 15 GiB ocupados no início e sem GPU | Etapa 01 | A VM exclusiva autorizada na etapa 02, com esse tamanho |
| Hipótese: reservar 127.0.0.1 nas portas TCP 18080, 15432 e 16379 para aplicação, banco e cache, revalidando antes de usar e preferindo rede interna para banco e cache | Etapa 01 | As portas não foram adotadas. Só o portal publica porta, em loopback. O banco fica em rede interna |
| Hipótese: confirmar se a exigência de Compose v2 admite o plugin 5.x com interface `docker compose`, mantendo a versão principal 2 como requisito pendente | Etapa 01 | Compose 5.4.0 autorizado. A versão 2 deixou de ser pré-requisito |
| Um só projeto Compose `forgeia-lab`, com a porta 127.0.0.1:4173. Projetos fictícios reservados para testes futuros | Etapa 02 | Um projeto Compose por ambiente, nas portas 4232, 4233 e 4234, sempre em loopback |
| O seletor simula identidades, sem autenticação real | Etapa 03 | Vale só na simulação. Homologação e produção usam login com senha (decisão 1 do Ciclo 7) |
| Ana e Eva representam autoria, Carla e Bruno representam revisão, em Aurora e Boreal respectivamente | Etapa 03 | Vale só para os exemplos da simulação. Fora dela, as pessoas vêm do cadastro |
| Sessões em memória, com uma hora de duração, invalidadas na troca de perfil ou no reinício da API | Etapa 03 | Sessões no banco, com prazo por inatividade e prazo total |
| Recusa de todo login em produção até existir provedor oficial | Etapas 32 e 33 | Decisão 1 do Ciclo 7 |
| Convite por pessoa fictícia, com dez minutos de validade | Etapas 14 e 33 | Decisão 2 do Ciclo 7 |
| Carga de exemplos em homologação e inserções das migrações | Etapa 32 | Decisão 3 do Ciclo 7 |
| Situação "Compilação pendente" de projetos React | Etapa 91 | Decisão 5 do Ciclo 7 |
| Manuais organizados por etapa | Até o Ciclo 6 | Decisão 7 do Ciclo 7 |
| Autorização de 25/12/2026 para enviar a branch `forgeia/87-118-engenharia` ao repositório `jsrgyn/forgeia-lab` a cada etapa validada e, depois da 118 testada, integrá-la na `main` por avanço direto. Substituía, só para esse repositório e esse roteiro, a proibição de push do AGENTS.md e a decisão de 24/12. Push forçado, criação de `master`, implantação e outros remotos seguiam proibidos | Ciclos 81 a 118 | Encerrada com o roteiro 87 a 118. Commits só locais |
| Autorização, no mesmo dia, para encerrar o agente travado da VM exclusiva e religá-la, sem recriar disco ou volumes | Ciclos 81 a 118 | Pontual. Outra ação desse tipo pede outra autorização |
| Proibição de serviço pago e de credencial, sem exceção | AGENTS.md, desde a etapa 01 | Decisão 1 do Ciclo 8: só a chave que o usuário digita na tela, em homologação ou produção, com teto |
| Nenhuma saída de rede nos três ambientes | Etapa 32 | Decisão 2 do Ciclo 8: só o serviço de saída alcança a internet |
| Codex, Claude Code e Antigravity cadastrados como produto interativo, sem chamada | Etapa 18 | Decisão 3 do Ciclo 8: ponte pessoal opcional, se os termos permitirem |
| Pacote fora da decisão 4 do Ciclo 7 exige autorização com nome, versão, licença e motivo | Ciclo 7 | Lista única do Ciclo 8. Fora dela, a mesma exigência |
| Autorização de 27/12/2026, registrada pelo relato da sessão “Forgeia ciclo 7 fase 7 final”, para enviar a branch `forgeia/ciclo-7-119-142` ao repositório `jsrgyn/forgeia-lab` e avançar a `main` antes do fim do ensaio, repetindo o envio a cada correção | Ciclo 7 | Encerrada com o Ciclo 7. Commits só locais até a etapa 171 |
