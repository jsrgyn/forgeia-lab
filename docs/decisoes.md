# Decisões do laboratório

## Decisões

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

## Isolamento decidido

Aurora começa pelo módulo Clientes. Boreal é o segundo projeto de controle. Usar projetos Compose forgeia-aurora e forgeia-boreal com redes, volumes e armazenamento separados, sem recursos externos compartilhados. Em teste futuro, cadastrar C001 como Lua Azul em Aurora e C001 como Sol Verde em Boreal. Cada consulta deve retornar apenas o registro do próprio projeto. Alterar um e verificar que o outro permanece intacto. Nenhum cadastro foi criado nesta etapa.

## Hipóteses a validar

- Uma VM Colima arm64 com 2 CPUs, 4 GiB de RAM e disco virtual de 30 GiB deve bastar para ensaios leves dos dois projetos. Estimar 8 a 15 GiB ocupados inicialmente e medir após provisionamento. Sem dependência de GPU.
- Reservar provisoriamente 127.0.0.1 nas portas TCP 18080, 15432 e 16379 para possíveis testes de aplicação, banco e cache. Revalidar antes de usar. Preferir rede interna para banco e cache. A pilha ainda não foi definida.
- Confirmar se a exigência de Compose v2 admite o plugin 5.x com interface docker compose. Até lá, manter a versão principal 2 como requisito pendente.

## Etapa 02 | Decisões confirmadas

O usuário autorizou Compose 5.4.0, VM Colima exclusiva forgeia-lab e downloads públicos da pilha. A versão 2 deixou de ser pré-requisito. A pilha desta etapa usa o projeto Compose forgeia-lab e publica somente 127.0.0.1:4173. As portas hipotéticas da etapa 01 não foram adotadas. Os projetos fictícios continuam reservados para testes futuros.

## Etapa 03 | Catálogo local

Aurora e Boreal são registros de demonstração no catálogo compartilhado da pilha forgeia-lab. A separação por Compose prevista para sistemas implantados não foi criada nesta etapa. O catálogo precisa testar RLS no mesmo banco e na mesma conexão. Cada projeto possui uma cópia da referência global, inicialmente idêntica. Publicações não se propagam entre projetos. O sistema corresponde ao projeto e o módulo demonstrativo é Clientes.

O seletor simula identidades, sem autenticação real. Ana e Eva representam autoria, Carla e Bruno representam revisão em Aurora e Boreal respectivamente. Sessões em memória duram uma hora e são invalidadas na troca de perfil ou reinício da API. O proxy e o servidor exigem origem local para operações no catálogo, cabeçalho específico e token de sessão após seleção. O papel app existente não tem BYPASSRLS e é proprietário das tabelas, com FORCE RLS. Não protege contra administração do esquema pelo próprio proprietário.

O histórico de eventos modela documentos, aprovações, atividades com pacotes de contexto, alertas, conflitos e buscas. O hash SHA-256 cobre o conteúdo JSON canônico do documento, incluindo chave, versão e criticidade. Documentos aprovados nunca são substituídos em atividades anteriores. Entre preferências vale o escopo mais específico. Conflitos obrigatórios exigem nova decisão documentada e aprovação de versão compatível antes da abertura. Alertas aparecem ao consultar o catálogo com o perfil responsável.

O metamodelo é JSON fictício. As relações físicas e regras do código são fontes distintas. A busca é por trecho sem diferenciar caixa, somente em fontes aprovadas atuais, ordenada por ocorrências. Fontes e buscas sem resultado ficam no histórico. Nenhuma consulta do catálogo é executada.

## Etapa 04 | Backlog e aprovações

As responsabilidades da fila são específicas do projeto e independentes do papel no catálogo. Aurora usa Lia na autoria, Ana em Produto, Rui em Engenharia, Carla em QA e Davi em Operações. Boreal usa Eva, Bia, Bruno, Ivo e Teo respectivamente. Todos são perfis humanos simulados. O perfil técnico Agente serve apenas ao teste negativo e não tem vínculo na fila. O responsável informado na ficha é descritivo e não confere permissão.

A fila usa a matriz em transicoes.md. Cada comando escreve um evento em transação com trava por projeto, versão esperada e chave única por projeto e ator. Repetir a mesma chave e conteúdo retorna o evento original. A mesma chave com dados diferentes gera conflito. A ficha inteira, os metadados e a evidência compõem o hash SHA-256 de cada evento. Cada decisão aponta para a versão e o hash anteriores. Uma edição reinicia o fluxo e invalida as decisões vigentes. A devolução permite correção e a rejeição encerra a demanda. Só uma dependência publicada e terminal libera a retomada da sucessora.

RLS forçada permite apenas leitura e acréscimo de eventos no projeto do membro. Gatilhos também impedem alteração, exclusão e truncamento. O papel app permanece proprietário do esquema como na Etapa 03. A proteção de DML não impede uma alteração administrativa de esquema pelo proprietário. As evidências são declarações fictícias. A publicação registra uma decisão humana simulada, sem executar implantação nem verificar calendário externo.

## Etapa 05 | Orquestrador

PostgreSQL mantém os estados da execução em jobs. Apenas demand_events representa a situação da demanda. Uma solicitação humana dispara uma simulação compatível com essa situação. Os agentes não fazem transições do negócio. O worker usa um escopo técnico de agendamento que enxerga as reservas dos dois projetos, sem vínculo humano. As rotas usam a sessão, o projeto e os papéis da fila com RLS. Os líderes e responsáveis virtuais e humanos seguem a tabela dos cinco setores. Os responsáveis são referências fictícias do contrato, sem permissão automática para aprovar.

A chave única é projeto, demanda, versão e especialidade. O pacote fixa a ficha, o hash da versão e as fontes aprovadas com seus IDs, versões e hashes. Uma nova versão encerra reservas obsoletas. Uma entrega fica imutável na própria linha. Repetir a execução após interrupção é permitido, a gravação do resultado exige token vigente. O prazo de oito segundos é renovado aproximadamente a cada segundo. Uma trava de transação coordena a reserva com FOR UPDATE SKIP LOCKED. O índice exclusivo por vaga limita a duas comuns e uma separada para emergência de Operações. Uma especialidade ocupa no máximo uma vaga por classe. Demandas com dependências não publicadas são barradas. As que liberam outras têm preferência, depois prioridade da ficha e ordem de chegada.

Três tentativas por ciclo com espera de dois e quatro segundos. Falhas esgotadas ficam na fila lógica falhas com auditoria. Reprocessamento manual por Operações inicia outro ciclo na mesma linha. A resposta do analista sem regras libera a posse e aguarda edição humana na ficha. Após a edição, solicitar análise da nova versão. Conhecimento exige revisão de código vigente e só produz proposta. Ana ou Eva envia ao catálogo e outra pessoa aprova. Os exemplos de QA são sintéticos para D01 e D02. Outros cenários sem oráculo são registrados como incerteza. A latência de seis segundos é artificial para observar a reserva. Não há modelo ou LangGraph. Uma segunda máquina de estados não traz benefício demonstrado neste fluxo.

## Ciclo 4 · ferramentas de mídia e documentos

Em 22/12/2026 o usuário autorizou baixar pacotes livres públicos verificados, incluindo FFmpeg, LibreOffice e bibliotecas de documentos e imagem, e instalá-los exclusivamente nas imagens do laboratório. Conferir fonte, versão, licença e integridade. Sem modelos ou pesos, serviços pagos ou instalações no host. O processamento de dados permanece local e isolado.

## Ciclos 81–118 · publicação, destino e dependências

Em 24/12/2026 o usuário decidiu: commits locais por etapa, sem push nem acesso de escrita ao remoto, conforme AGENTS.md. Recibos ficam como ENVIO PENDENTE. O destino de integração do roteiro 87–118 é main, porque refs/heads/master não existe no servidor. Não criar master. Autorizados downloads públicos verificados de Tesseract OCR (português e inglês, pacotes Debian conferidos por hash) e CodeMirror 6 (npm, MIT), somente nas imagens do laboratório.

## Ciclos 81–118 · envio ao servidor

Em 25/12/2026 o usuário autorizou expressamente enviar a branch forgeia/87-118-engenharia ao repositório jsrgyn/forgeia-lab a cada etapa validada e, depois da 118 testada, integrá-la na main por avanço direto. A autorização substitui, somente para esse repositório e esse roteiro, a proibição de push do AGENTS.md e a decisão de 24/12. Continuam proibidos push forçado, criação de master, implantação e outros remotos. No mesmo dia foi autorizado encerrar o agente travado da VM exclusiva e religá-la, sem recriar disco ou volumes.

## Emergência e autonomia (etapa 116)

- Operações e Produto podem parar. Quem parou não autoriza a retomada.
- Sem política aplicável, o agente só observa. A política mais restritiva prevalece.
- Risco alto e dado sensível exigem pessoa. Política e exceção não mudam isso.
- Fornecedor precisa de termos revisados por finalidade, com validade.

## Ciclo 7 · acesso, navegação, cadastros e operação

Tomadas pelo usuário em 25/12/2026. Valem para as etapas 119 a 142.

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

- Commits só locais. Push, integração na `main` e implantação exigem nova autorização. A autorização de envio de 25/12 valeu para o roteiro 87 a 118 e não se estende a este ciclo.
- Subir uma versão mantém os cadastros. Só `sh lab32 up --zerar`, digitado pelo usuário, apaga a base da homologação. Agente usa `--zerar` apenas na instância descartável.
- Pacote fora da decisão 4 exige autorização com nome, versão, licença e motivo.
- Produção é ensaiada só em instância local e descartável. Liberar uso real continua decisão humana.
