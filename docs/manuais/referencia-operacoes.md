# Referência de operações

Módulos com formulários descritos pelo servidor. As outras telas têm os campos no próprio guia.

Gerada a partir do que o servidor mostra a cada função na simulação. Refaça com `. ./engine.sh; python3 -B tests/referencia118.py`; não edite à mão.

Abra pelo menu lateral ou digite o nome do módulo na busca do topo. Na simulação, a fábrica Aurora tem Lia (Autoria), Ana (Produto), Rui (Engenharia), Carla (QA) e Davi (Operações).

Campo com asterisco é obrigatório. "Consulta" não grava. A lista de quem vê a operação é a da tela; o servidor confere a permissão de novo ao executar. Algumas só aparecem quando existe um item na situação certa. Entre parênteses estão as opções ou o valor que já vem preenchido.

## Transferência de conhecimento

Pacote assinado com definições. Sem segredos, resultados, aliases de banco ou liberações. No destino, tudo exige nova revisão.

Seções: Exportar, Importar, Histórico.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Gerar pacote | todos | Documentos (lista)<br>Consultas (lista)<br>Perfis (lista)<br>Bases (lista) | consulta |
| Prévia do pacote | todos | Arquivo do pacote* (arquivo) | consulta |
| Importar tipo selecionado | todos | Arquivo do pacote* (arquivo)<br>Tipo* (documentos / consultas / perfis / bases)<br>Agente de destino (bases) (lista) | grava, pede confirmação |

## Biblioteca de personas

Personas editáveis com regras, exercício e escalonamento. As respostas vêm de regras locais, sem modelo de IA.

Seções: Instalar pacotes, Qualidade · 20 personas, Atendimento · 14 personas, Segurança e operação · 18 personas, Engenharia · 31 personas, Produto e planejamento · 11 personas, Dados e relatórios · 6 personas, Revisão por impacto, Gabaritos protegidos, Atribuição e acesso.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Instalar pacote | todos | Pacote* (lista) | grava |
| Executar exercício | todos | — | grava |
| Registrar mudança | todos | Título*<br>Descrição*<br>Impacto* (api / banco / tela / mobile / integração / desempenho / acesso / ia / serviço) | grava |
| Propor gabarito | todos | Persona* (lista)<br>Cenário*<br>Achados esperados (vírgula)* | grava |
| Atribuir personas | todos | Personas* (lista)<br>Destino* (Setor / Líder / Processo / Atividade / Agente)<br>Identificador (agente, setor, processo ou atividade)* | grava |
| Conceder ferramenta | todos | Agente* (lista)<br>Ferramenta* (lista)<br>Ambiente* (simulation / staging / production)<br>Ativa* (marcar) | grava |
| Verificar acesso | todos | Agente* (lista)<br>Ferramenta* (lista)<br>Ambiente* (simulation / staging / production) | consulta |
| Enviar nova revisão | Autoria | Descrição* | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `approve`, `consult`, `evidence`, `gold_approve`.

## Central de atendimento

N1 atende e classifica, N2 diagnostica, N3 propõe correção. Nenhum agente aplica mudança.

Seções: Novo chamado, Chamados, Filas e turnos, Chamados, Chamados.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Abrir chamado | todos | Assunto*<br>O que aconteceu*<br>Impacto* (Baixa / Média / Alta)<br>Urgência* (Baixa / Média / Alta) | grava |
| Autorizar correção | Produto, Operações | — | grava, pede confirmação |
| Configurar fila | Produto, Operações | Nível* (N1 / N2 / N3)<br>Titular* (Ana / Lia / Rui / Carla / Davi)<br>Substituto* (Ana / Lia / Rui / Carla / Davi)<br>Início* (padrão 8)<br>Fim* (padrão 18)<br>Ausente hoje (Ana / Lia / Rui / Carla / Davi) | grava |
| Reabrir | Autoria, Engenharia, Operações | Motivo* | grava |
| Confirmar encerramento | Autoria, Operações | — | grava |
| Levar a um setor | Engenharia, Operações | — | grava |
| Registrar diagnóstico | Engenharia, Operações | O que foi conferido* | grava |
| Transferir | Engenharia, Operações | Nível* (N1 / N3)<br>Motivo* | grava |
| Adicionar nota | Engenharia, Operações | Visibilidade* (Interna / Pública)<br>Texto* | grava |
| Resolver | Engenharia, Operações | Solução para o solicitante* | grava |
| Ação de agente | Engenharia, Operações | Agente* (lista)<br>Ferramenta* (lista) | grava |
| Propor correção | Engenharia, Operações | Correção*<br>Risco* (Baixa / Média / Alta)<br>Como voltar* | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `setup`.

## Segurança e operação

Propor, revisar e autorizar exigem três pessoas. A execução é manual e registrada depois.

Seções: Registrar evento, Eventos, Quem pode o quê.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Registrar evento | todos | Evento* (Certificado vencendo ou vencido / Serviço degradado / Dependência vulnerável / Capacidade no limite / Falha de backup / Regressão em recurso de IA)<br>O que foi observado* | grava |
| Propor plano | todos | Passos*<br>Retorno*<br>Ambiente* (simulation / staging / production)<br>O plano cobre* (impacto medido / contenção reversível / critério de retorno) | grava |
| Verificar capacidade | todos | Capacidade* (ler:metadados de trace / investigar:fonte restrita / ler:configuração / propor:configuração / aprovar:fornecedor / alterar:orçamento / acessar:host / implantar:produção)<br>Agente (vazio para mim) (lista)<br>Ambiente* (simulation / staging / production) | consulta |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `authorize`, `result`, `review`.

## Engenharia e tecnologias

O encaminhamento mostra o arquivo que motivou cada escolha. Sem compilador, a situação fica pendente.

Seções: Encaminhar projeto, Projetos, Decisões arquiteturais (ADR), React e React Native, Tecnologias deste projeto, Tecnologias e compatibilidade.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Encaminhar projeto | todos | Nome*<br>Lista de arquivos, um caminho por linha*<br>Código da demanda<br>Tratar como legado* (marcar) | grava |
| Conferir compilação | todos | — | consulta |
| Verificar compilação | todos | Tecnologia* (Node.js / JavaScript)<br>Código para sintaxe Python (opcional) | grava |
| Registrar compilação externa | todos | Tecnologia* (Node.js / JavaScript)<br>Resultado* (passou / falhou)<br>Compilador e versão*<br>Evidência* | grava |
| Propor decisão | todos | Identificador*<br>Versão atual (0 para nova)* (padrão 0)<br>Título*<br>Contexto*<br>Decisão*<br>Alternativas*<br>Consequências*<br>Como voltar* | grava |
| Começar projeto pelo modelo | todos | Tecnologia* (React / React Native)<br>Nome do projeto*<br>Código da demanda* | grava |
| Preparar habilidades, ferramenta e fontes | todos | Tecnologia* (React / React Native) | grava, pede confirmação |
| Baixar modelo | todos | Tecnologia* (React / React Native) | consulta |
| Configurar tecnologia | todos | Tecnologia* (lista)<br>Versão, conforme a tabela de compatibilidade*<br>Compilador ou executável*<br>Ferramentas, separadas por vírgula*<br>Padrões adotados*<br>Base de conhecimento (lista) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `adr_decide`.

## Produto e planejamento

Backlog, sprint, quadro e cronograma mostram o mesmo registro.

Seções: Planos, Quadro Kanban, Cronograma, Backlog e roadmap, Sprints, Linha de base e Microsoft Project, Novo plano, Fluxogramas.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Abrir plano | todos | Plano* (lista) | grava |
| Salvar item | todos | Número do item (0 para novo)* (padrão 0)<br>Tipo* (Épico / História / Requisito / Tarefa / Marco)<br>Título*<br>Critérios de aceite<br>Prioridade* (Alta / Média / Baixa)<br>Pontos* (padrão 0)<br>Duração em dias úteis* (padrão 1)<br>Item superior (0 para nenhum)* (padrão 0)<br>Depende de, como 3, 5+2<br>Não iniciar antes de (data)<br>Responsável<br>Raia* (Produto / Desenvolvimento / Qualidade / Operação) | grava |
| Dividir requisito em tarefas | todos | Número do requisito*<br>Uma tarefa por linha: título \| dias \| responsável \| linhas anteriores* | grava |
| Planejar sprint | todos | Nome*<br>Meta*<br>Início* (data)<br>Fim* (data)<br>Capacidade em pontos* | grava |
| Gravar linha de base | todos | Motivo* | grava |
| Comparar planejado e real | todos | — | consulta |
| Exportar plano | todos | Formato* (XML / CSV) | consulta |
| Comparar com outro plano | todos | Outro plano* (lista) | consulta |
| Criar plano | todos | Nome*<br>Início* (data)<br>Dias úteis* (lista)<br>Feriados, datas separadas por vírgula<br>Limite em andamento* (padrão 3)<br>Limite em revisão* (padrão 2) | grava |
| Importar XML do Project | todos | Arquivo XML* (arquivo) | grava |
| Comparar versões | todos | De* (padrão 1)<br>Até* (padrão 1) | consulta |
| Novo fluxo | todos | — | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `actual`, `archive`, `move`, `sprint_add`, `sprint_state`.

## Integração e entrega contínuas

Integração testa cada mudança. Entrega deixa o pacote pronto para aprovação. A implantação automática está desligada.

Seções: Execuções, Projetos, Regressão de IA, Conectores por operação.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Ver detalhes e logs | todos | — | consulta |
| Baixar pacote | todos | — | consulta |
| Cancelar | todos | — | grava, pede confirmação |
| Simular commit ou PR | todos | Projeto* (lista)<br>Evento* (commit / pr)<br>Ramificação* (padrão main)<br>Arquivos em JSON (opcional: usa a base) | grava |
| Cadastrar projeto | todos | Nome*<br>Arquivos em JSON*<br>Módulo de teste* (padrão test_frete)<br>Ramificações aceitas* (padrão *)<br>Cobertura mínima do projeto (%)* (padrão 80)<br>Cobertura mínima do código alterado (%)* (padrão 80) | grava |
| Prévia isolada | todos | — | consulta |
| Ativar | todos | — | grava, pede confirmação |
| Propor versão | todos | Escopo*<br>Projeto (lista)<br>Componentes alterados* | grava |
| Ver pedido | todos | Conector* (GitHub Actions / GitLab CI/CD / Jenkins / Forgejo Actions / Azure DevOps / Tekton / Argo CD / Flux CD)<br>Operação* (disparar / ler situação / cancelar / ler logs) | consulta |
| Decidir promoção | QA, Operações | Decisão* (aprovar / recusar)<br>Motivo* | grava |
| Registrar resultado sintético | QA | Escopo*<br>Acerto de 0 a 1* (padrão 0.95)<br>Situação* (concluído / indisponível) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `arquivos`, `event`, `mudar`, `receive`, `sign`.

## Pipelines

YAML e diagrama editam o mesmo pipeline. A publicação exige outra pessoa.

Seções: Pipelines, Novo pipeline, Tipos de etapa.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Simular commit | todos | — | consulta |
| Baixar YAML | todos | — | consulta |
| Editar YAML | todos | YAML*<br>Projeto* (lista) | grava |
| Comparar versões | todos | De* (padrão 1)<br>Até* (padrão 2) | consulta |
| Restaurar versão | todos | Versão* (padrão 1) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `normalize`, `publish`, `visual`.

## Ambientes temporários

Cada ambiente usa uma revisão fixa, dados sintéticos e rede própria. Rode sh efemero95 sync no terminal do laboratório para aplicar os pedidos.

Seções: Solicitar, Ambientes.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Solicitar ambiente | todos | Revisão* (lista)<br>Prazo em minutos* (padrão 60) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `end`, `expire`, `renew`.

## Central de qualidade

A aprovação vale para uma revisão e um pacote. Pacote novo exige evidência nova.

Seções: Resumo, Requisitos, Defeitos, Execuções, Ferramentas e formatos.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Registrar requisito | todos | Código da demanda ou requisito*<br>Título*<br>Critérios, um por linha*<br>Plano* (padrão Regressão) | grava |
| Classificar | Produto, QA | Severidade* (Crítica / Alta / Média / Baixa)<br>Prioridade* (Imediata / Alta / Normal / Baixa)<br>Responsável* (padrão Engenharia) | grava |
| Usar execução da integração contínua | Engenharia, QA | Execução* (lista) | grava |
| Carga limitada | Engenharia, QA | Revisão* (lista)<br>Chamada* (padrão frete.frete(2, 10))<br>Pedidos (até 200)* (padrão 100)<br>Simultâneos (até 4)* (padrão 2)<br>Limite p95 (ms)* (padrão 200) | grava |
| Importar relatório | Engenharia, QA | Formato* (lista)<br>SHA*<br>Digest*<br>Ambiente*<br>Relatório* (arquivo) | grava |
| Incluir caso | QA | Critério* (CA1 / CA2 / CA3)<br>Nome igual ao do relatório*<br>Cenário* (positivo / negativo / exceção)<br>Passos*<br>Resultado esperado*<br>Obrigatório* (marcar) | grava |
| Decidir qualidade | QA | Decisão* (aprovar / recusar)<br>Motivo* | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `check`, `fix`, `retest`, `web`.

## Segurança e privacidade

Toda saída de dados passa por uma única decisão. Sem fornecedor aprovado, o envio é bloqueado.

Seções: Alertas, Fornecedores e saída de dados, Código, dependências e pacotes, Acessos, referências e certificados, Privacidade e LGPD, Quem acessou.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Decidir | Produto | Decisão* (revogar)<br>Motivo* | grava |
| Revisar termos por finalidade | Produto | Finalidade* (integração)<br>Decisão* (aceitar / recusar)<br>Validade* (padrão 2027-12-31)<br>O que foi lido e concluído* | grava |
| Testar uma saída | todos | Destino*<br>Finalidade* (modelo / avaliação / observabilidade / integração / armazenamento)<br>Classe declarada* (Pública / Interna / Pessoal / Sensível)<br>Conteúdo de teste fictício* | grava |
| Propor fornecedor | todos | Nome do destino*<br>Finalidades* (modelo / avaliação / observabilidade / integração / armazenamento)<br>Classe máxima* (Pública / Interna / Pessoal / Sensível)<br>Termos e versão*<br>Uso para treinamento* (não usa / usa)<br>Retenção*<br>Suboperadores*<br>Região*<br>Salvaguardas*<br>Validade* (data)<br>Responsável*<br>Evidência da revisão* | grava |
| Gerar SBOM | todos | Origem* (API deste ambiente / package-lock)<br>package-lock.json (arquivo) | grava |
| Importar relatório defensivo | todos | Tipo* (código / dependências / imagem)<br>Formato (sarif / npm / osv / trivy)<br>Digest do pacote*<br>Ferramenta indisponível* (marcar)<br>Relatório (arquivo) | grava |
| Conferir pacote | todos | Digest* | consulta |
| Pedir exceção | todos | Achado*<br>Componente*<br>Motivo*<br>Mitigação*<br>Validade* (data) | grava |
| Conceder acesso de serviço | todos | Conta*<br>Ambiente* (simulation / staging / production)<br>Ação* (ler / executar / publicar / exportar)<br>Recurso*<br>Validade* (data) | grava |
| Verificar acesso | todos | Conta*<br>Ambiente* (simulation / staging / production)<br>Ação* (ler / executar / publicar / exportar)<br>Recurso* | grava |
| Revisar acessos | Produto | Manter*<br>Observação* | grava, pede confirmação |
| Registrar referência de segredo | todos | Referência* (padrão cofre:)<br>Uso*<br>Ambiente* (simulation / staging / production)<br>Responsável*<br>Rotação em dias* (padrão 90) | grava |
| Cadastrar certificado | todos | Certificado público (PEM)*<br>Ambiente* (simulation / staging / production)<br>Responsável* | grava |
| Registrar tratamento | todos | Finalidade*<br>Categorias, separadas por vírgula*<br>Classe* (Pública / Interna / Pessoal / Sensível)<br>Base legal informada pelo responsável*<br>Responsável*<br>Retenção em dias*<br>Local de tratamento*<br>Operadores*<br>Destinatários*<br>Transferência internacional*<br>Próxima revisão* (data) | grava |
| Abrir solicitação de titular | todos | Identificador do titular (guardado como pseudônimo)*<br>Direito* (acesso / correção / eliminação / restrição)<br>Descrição* | grava |
| Assinar pacote | Operações | Digest* | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `exception_decide`, `marker`, `rotate`, `subject_decide`.

## Proteções dos agentes

Conteúdo externo nunca manda no agente: ele entra marcado como dado, e ação para fora com ele no contexto sempre pede uma pessoa.

Seções: Conexões em pausa, O que foi achado, Regras da plataforma, Regras da casa, Experimentar um texto, Catálogo de falhas.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Propor regra | Produto | Nome*<br>Tipo* (Termos / Formato / Agente conferente)<br>Onde confere* (Saída / Entrada)<br>Termos, um por linha<br>Formato em JSON Schema<br>O que o agente confere<br>Ação* (bloquear / pedir pessoa / corrigir uma vez / avisar) | grava |
| Conferir texto | todos | Texto* | consulta |
| Decidir | Operações | Decisão* (aprovar / recusar)<br>Motivo* | grava |

## Artefatos e versões

Uma versão publicada não muda. A promoção leva o mesmo arquivo, sem recompilar.

Seções: Publicar, Catálogo, Repositórios externos.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Publicar pacote aprovado | todos | Execução* (lista)<br>Nome*<br>Versão semântica* (padrão 1.0.0)<br>Dependências | grava |
| Enviar arquivo | todos | Nome*<br>Versão semântica*<br>Tipo* (lista)<br>Plataforma*<br>Dependências<br>Arquivo (até 400 KB)* (arquivo) | grava |
| Conferir e baixar | todos | — | consulta |
| Comparar | todos | Com* (lista) | consulta |
| Ver pedido | todos | Repositório* (Harbor / Nexus Repository / GitHub Packages / Repositório interno)<br>Tipo* (lista) | consulta |
| Promover para homologação | QA, Operações | Demandas, separadas por vírgula* | grava |
| Arquivar | Operações | — | grava, pede confirmação |
| Proteção para retorno | Operações | Manter protegido* (marcar) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `readers`.

## Infraestrutura

Planejar não altera nada. Aplicar exige autorização do plano exato e o operador local.

Seções: Planos, Estado das pilhas, Inventário, Escolha de hospedagem, Ferramentas.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Alterar plano | todos | Compose* | grava |
| Planejar Compose | todos | Pilha* (padrão ensaio)<br>Compose*<br>Destino* (padrão colima-forgeia-lab) | grava |
| Ler plano do OpenTofu | todos | Saída de tofu show -json* (arquivo) | consulta |
| Conferir manifesto Kubernetes | todos | Manifesto* | consulta |
| Registrar recurso | todos | Tipo* (servidor / serviço / rede / volume / certificado / configuração / dependência)<br>Nome*<br>Ambiente*<br>CPU* (padrão 0)<br>Memória (MB)* (padrão 0)<br>Disco (GB)* (padrão 0)<br>Dependências<br>Responsável* | grava |
| Recomendar | todos | Pessoas simultâneas* (padrão 20)<br>Exige alta disponibilidade* (marcar)<br>Há equipe para operar cluster* (marcar)<br>Há filas ou tarefas longas* (marcar)<br>Classe dos dados* (Pública / Interna / Pessoal / Sensível) | consulta |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `authorize`.

## Publicações

A autorização vale para um plano. Alterar o plano exige nova autorização.

Seções: Preparar, Publicações, Mudanças de IA, Feature flags, Políticas por ambiente.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Preparar publicação | todos | Artefato* (lista)<br>Ambiente* (laboratório / homologação / produção)<br>Estratégia* (canário / blue-green)<br>Demandas, separadas por vírgula*<br>Migração em JSON<br>Cópia recuperável<br>Plano de recuperação de dados | grava |
| Comparar versões | todos | — | consulta |
| Definir flag | todos | Chave*<br>Percentual* (padrão 0)<br>Validade* (data)<br>Responsável*<br>Finalidade* | grava |
| Testar flag | todos | Chave*<br>Unidades, separadas por vírgula* | consulta |
| Voltar à versão anterior | Operações | Motivo* | grava, pede confirmação |
| Avançar | Operações | — | grava, pede confirmação |
| Pausar | Operações | — | grava |
| Tráfego sintético | Operações | Pedidos* (padrão 400)<br>Falha controlada* (nenhuma / erros / lentidão / qualidade / vazamento) | grava |
| Reverter | Operações | — | grava, pede confirmação |
| Preparar mudança de IA | Operações | Escopo* (lista) | grava |
| Definir política | Operações | Ambiente* (laboratório / homologação / produção)<br>Modo* (manual / aprovada / automática de baixo risco)<br>Amostra mínima* (padrão 50)<br>Janela em segundos* (padrão 0)<br>Dia da janela (0 é segunda)* (padrão 3) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `ai_next`, `authorize`, `edit`.

## Incidentes e problemas

Um incidente restabelece o serviço. Um problema elimina a causa.

Seções: Problemas, Conexões GLPI, Ferramentas do chamado, Vínculos, Revisões, Soluções anteriores, Ensaio do GLPI.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Encerrar problema | Produto | — | grava, pede confirmação |
| Pesquisar | todos | O que aconteceu* | consulta |
| Levar a um setor | Engenharia, Operações | — | grava |
| Registrar causa raiz | Engenharia, Operações | 1º porquê*<br>2º porquê*<br>3º porquê*<br>4º porquê*<br>5º porquê*<br>Causa raiz*<br>Tipo* (Código / Configuração / Dados / Infraestrutura / Processo / Terceiro)<br>Evidência*<br>Contorno | grava |
| Ação preventiva | Engenharia, Operações | Ação*<br>Responsável* (Ana / Lia / Rui / Carla / Davi)<br>Prazo* (data) | grava |
| Abrir problema | Engenharia, Operações | Título*<br>Chamados* (lista) | grava |
| Procurar recorrências | Engenharia, Operações | — | consulta |
| Marcar duplicado | Engenharia, Operações | Chamado* (lista)<br>Original* (lista) | grava |
| Correlacionar logs | Engenharia, Operações | Chamado* (lista)<br>Trace* | grava |
| Testar sem escrita | Engenharia, Operações | — | grava |
| Sincronizar | Engenharia, Operações | — | grava |
| Enviar pendentes | Engenharia, Operações | — | grava |
| Mapear entidade | Engenharia, Operações | No GLPI* (lista)<br>No ForgeIA* (Aurora) | grava |
| Nova conexão | Engenharia, Operações | Nome*<br>Endereço* (padrão contrato local)<br>Ambiente* (simulation / staging / production)<br>Ferramentas* (consultar / acompanhar / abrir / atualizar / atribuir / anexar / comentar / resolver / reabrir / vincular) | grava |
| Abrir no GLPI | Engenharia, Operações | Conexão* (lista)<br>Chamado* (lista) | grava |
| Comentar | Engenharia, Operações | Conexão* (lista)<br>Chamado* (lista)<br>Visibilidade* (Interna / Pública)<br>Texto* | grava |
| Atualizar impacto e urgência | Engenharia, Operações | Conexão* (lista)<br>Chamado* (lista)<br>Impacto* (Baixa / Média / Alta)<br>Urgência* (Baixa / Média / Alta) | grava |
| Atribuir à fila atual | Engenharia, Operações | Conexão* (lista)<br>Chamado* (lista) | grava |
| Anexar texto | Engenharia, Operações | Conexão* (lista)<br>Chamado* (lista)<br>Nome do arquivo* (padrão diagnostico.txt)<br>Arquivo* (arquivo)<br>O solicitante pode ver este anexo* (marcar) | grava |
| Resolver | Engenharia, Operações | Conexão* (lista)<br>Chamado* (lista)<br>Solução* | grava |
| Reabrir | Engenharia, Operações | Conexão* (lista)<br>Chamado* (lista)<br>Motivo* | grava |
| Vincular artigo | Engenharia, Operações | Conexão* (lista)<br>Chamado* (lista)<br>Artigo* (lista) | grava |
| Consultar no GLPI | Engenharia, Operações | Conexão* (lista)<br>Chamado* (lista) | consulta |
| Ativar / Desativar | Operações | — | grava |
| Executar no servidor de contrato | Operações | Ação* (novo chamado / nota pública / nota privada / reabrir / propor solução / perder resposta / indisponível / disponível)<br>Número no GLPI* (padrão 0)<br>Texto | consulta |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `demand`, `event`, `fix`, `postmortem`, `prevention_done`, `review`, `sign_event`, `suggest`.

## Prazos, serviços e mudanças

Prazos contam só o expediente. Pausa exige motivo.

Seções: Prazos dos chamados, Mudanças, Modelos de mudança padrão, Serviços e itens de configuração, Acordos e calendários, Plantões, Satisfação, Avisos interceptados.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Ver serviços afetados | Produto, Engenharia, QA, Operações | Itens* (lista) | consulta |
| Definir calendário | Produto, Operações | Nome*<br>Fuso* (lista)<br>Início* (padrão 8)<br>Fim* (padrão 18)<br>Dias* (lista)<br>Feriados, separados por vírgula | grava |
| Propor acordo | Produto, Operações | Tipo* (SLA / OLA)<br>Calendário* (lista)<br>Serviço, se específico (lista)<br>Crítica: resposta (min)* (padrão 30)<br>Crítica: solução (min)* (padrão 240)<br>Alta: resposta (min)* (padrão 60)<br>Alta: solução (min)* (padrão 480)<br>Média: resposta (min)* (padrão 240)<br>Média: solução (min)* (padrão 1440)<br>Baixa: resposta (min)* (padrão 480)<br>Baixa: solução (min)* (padrão 2880)<br>Avisar em %* (padrão 80)<br>Escalonar para* (Ana / Lia / Rui / Carla / Davi) | grava |
| Avaliar atendimento | Autoria | Nota de 1 a 5* (padrão 5)<br>Comentário<br>Autorizo o uso desta resposta para melhorar o atendimento* (marcar) | grava |
| Pausar prazo | Engenharia, Operações | Motivo* (Aguardando solicitante / Aguardando fornecedor / Janela de manutenção combinada)<br>Justificativa* | grava |
| Trocar equipe | Engenharia, Operações | Nível* (N2 / N3)<br>Motivo* | grava |
| Resolver | Engenharia, Operações | Solução* | grava |
| Conferir prazos agora | Engenharia, Operações | — | grava |
| Reprogramar | Engenharia, Operações | Início*<br>Fim* | grava |
| Propor mudança | Engenharia, Operações | Título*<br>Tipo* (normal / padrão / emergencial)<br>Itens alterados* (lista)<br>Início*<br>Fim*<br>Risco* (Baixa / Média / Alta)<br>Impacto*<br>Plano<br>Plano de teste<br>Plano de retorno<br>Chamado, se emergencial (lista)<br>Modelo, se padrão (lista) | grava |
| Propor modelo de mudança padrão | Engenharia, Operações | Título*<br>Plano*<br>Plano de teste*<br>Plano de retorno* | grava |
| Registrar item | Engenharia, Operações | Tipo* (serviço / sistema / banco / servidor / integração / equipamento)<br>Nome*<br>Responsável* (Ana / Lia / Rui / Carla / Davi)<br>Substituto* (Ana / Lia / Rui / Carla / Davi)<br>Versão*<br>Criticidade* (Baixa / Média / Alta)<br>Ambiente* | grava |
| Relacionar itens | Engenharia, Operações | Item* (lista)<br>Relação* (depende de / executa em / usa dados de)<br>Outro item* (lista) | grava |
| Vincular chamado a serviço | Engenharia, Operações | Chamado* (lista)<br>Serviço* (lista) | grava |
| Registrar execução manual | Operações | Resultado* (concluída / revertida)<br>Evidência* | grava |
| Decidir | Operações | Decisão* (aprovar / recusar)<br>Motivo* | grava |
| Importar inventário observado | Operações | — | grava |
| Titular voltou | Operações | — | grava |
| Definir plantão | Operações | Nível* (N1 / N2 / N3)<br>Titular* (Ana / Lia / Rui / Carla / Davi)<br>Substituto* (Ana / Lia / Rui / Carla / Davi)<br>Início*<br>Fim* | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `after`, `agreement_decide`, `model_decide`, `respond`, `resume`, `status`.

## Observabilidade de IA

Do pedido à resposta, com fontes, tentativas e custo.

Seções: Traces, Seguir uma história, Objetivos e alertas, Por agente, Engenharia, Fontes de conhecimento, Conectores e política.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Ver detalhes | todos | — | consulta |
| Avaliar | Produto, Engenharia, QA | Resultado* (correta / incorreta / parcial)<br>Motivo* | grava |
| Filtrar | todos | Situação (ok / abstenção / recusada / falhou)<br>Uso (ensaio / chat / avaliação / impacto / pipeline / agente)<br>Modelo (local-extrativo-p / local-extrativo-g / simulado-rapido / simulado-completo) | grava |
| Fazer pergunta de ensaio | todos | Pergunta*<br>Modelo* (local-extrativo-p / local-extrativo-g / simulado-rapido / simulado-completo)<br>Demanda<br>Agente<br>Falha simulada (timeout / fora do ar / resposta errada) | grava |
| Comparar revisões | todos | — | consulta |
| Seguir | Produto, Engenharia, QA, Operações | Identificador* | consulta |
| Registrar fonte | Produto, Engenharia, QA, Operações | Título*<br>Conteúdo*<br>Classe* (Pública / Interna / Pessoal / Sensível)<br>Válida até (data) | grava |
| Conferir alertas | Engenharia, Operações | — | grava |
| Definir objetivo | Engenharia, Operações | Nome*<br>Uso* (ensaio / chat / avaliação / impacto / pipeline / agente)<br>Indicador* (disponibilidade / latência / correção)<br>Limite em ms* (padrão 1000)<br>Meta (%)* (padrão 99)<br>Período (h)* (padrão 24)<br>Ritmo que gera alerta* (padrão 2)<br>Responsável* (Ana / Lia / Rui / Carla / Davi)<br>Procedimento* | grava |
| Testar com dado sintético | Operações | — | grava |
| Ativar / Desativar | Operações | — | grava, pede confirmação |
| Cadastrar destino | Operações | Nome*<br>Tipo* (OTLP / Langfuse / Arize Phoenix / LangSmith)<br>Endereço* (padrão coletor local)<br>Região* (padrão local)<br>Usos enviados* (ensaio / chat / avaliação / impacto / pipeline / agente)<br>Referência da credencial* (padrão cofre:traces) | grava |
| Cadastrar tarifa | Operações | Modelo* (local-extrativo-p / local-extrativo-g / simulado-rapido / simulado-completo)<br>Entrada por milhão*<br>Saída por milhão*<br>Cache por milhão* (padrão 0)<br>Moeda* (BRL / USD)<br>Origem do preço* | grava |
| Amostragem e retenção | Operações | Detalhes de (%)* (padrão 100)<br>Consultar por (dias)* (padrão 30) | grava |
| Coletor de ensaio | Operações | Modo* (disponível / indisponível / parcial / recusa) | consulta |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `resend`.

## Avaliações de IA

Uma aprovação vale só para o prompt, o modelo, a recuperação e a suíte avaliados.

Seções: Execuções, Casos de ouro, Conferência humana, Integrações.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Exportar para Ragas | todos | — | consulta |
| Conferir uma resposta | Produto, Engenharia, QA | Caso* (lista)<br>Sua avaliação* (correta / incorreta)<br>Motivo* | grava |
| Comparar duas execuções | todos | Antes* (lista)<br>Depois* (lista) | consulta |
| Exportar para Promptfoo | todos | — | consulta |
| Revisar | Produto, Engenharia | Decisão* (aprovar / devolver) | grava |
| Executar suíte | Autoria, Engenharia, QA | Suíte* (lista)<br>Modelo* (local-extrativo-p / local-extrativo-g / simulado-rapido / simulado-completo)<br>Prompt*<br>Trechos enviados* (padrão 4)<br>Repetições* (padrão 1)<br>Comparar com (lista) | grava |
| Registrar suíte | QA | Nome*<br>Casos em JSON (vazio usa o conjunto inicial)<br>Queda máxima por métrica* (padrão 0.05)<br>Casos mínimos* (padrão 12) | grava |
| Importar resultado do Promptfoo | QA | Arquivo JSON* (arquivo) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `candidate`.

## Engenharia de prompts

Promover exige aprovação de outra pessoa e avaliação aprovada da mesma configuração.

Seções: Prompts, Testes cegos.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Nova versão | todos | Texto*<br>Variáveis em JSON* (padrão [])<br>Modelo* (local-extrativo-p / local-extrativo-g / simulado-rapido / simulado-completo)<br>Saída* (texto com fonte / JSON com fontes)<br>Trechos enviados* (padrão 4)<br>Exemplos | grava |
| Ver por que está bloqueada | todos | Versão* (lista) | consulta |
| Promover | Produto, Engenharia, Operações | Versão* (lista)<br>Ambiente* (laboratório / homologação / produção) | grava, pede confirmação |
| Revogar versão | Produto, Operações | Versão* (lista)<br>Motivo* | grava, pede confirmação |
| Experimentar | todos | Pergunta*<br>Valores das variáveis em JSON* (padrão {})<br>Sessão* (padrão ensaio) | grava |
| Comparar textos | todos | Antes* (lista)<br>Depois* (lista) | consulta |
| Criar teste cego | todos | Versão A* (lista)<br>Versão B* (lista)<br>Pares* (padrão 8) | grava |
| Revisar versão | Produto, Engenharia, QA | Versão* (lista)<br>Decisão* (aprovar / devolver)<br>Comentário* | grava |
| Criar prompt | todos | Nome*<br>Finalidade*<br>Escopo* (Global / Projeto / Setor / Agente / Skill)<br>Suíte de avaliação* (lista)<br>Agente<br>Skill<br>Etapa | grava |
| Revelar versões | Produto, Engenharia, QA | — | grava |
| Avaliar com a suíte | Autoria, Engenharia, QA | Versão* (lista) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `assignment`, `rollback`, `vote`.

## Comparação e roteamento

Usa o menor modelo que passou na avaliação da tarefa. Conteúdo interno não sai para fornecedor externo.

Seções: Escolher e responder, Resultados por tarefa, Perfis, Fornecedores sem habilitação.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Perguntar com roteamento | todos | Pergunta*<br>Classe dos dados* (Pública / Interna / Pessoal / Sensível)<br>Qualidade mínima* (padrão 0.9)<br>p95 máximo (ms)<br>Teto em BRL | grava |
| Ver escolha sem executar | todos | Pergunta*<br>Classe dos dados* (Pública / Interna / Pessoal / Sensível)<br>Qualidade mínima* (padrão 0.9)<br>p95 máximo (ms)<br>Teto em BRL | consulta |
| Comparar modelos | Produto, Engenharia, QA | Suíte* (lista)<br>Modelos* (local-extrativo-p / local-extrativo-g / simulado-rapido / simulado-completo)<br>Repetições* (padrão 1) | grava |
| Pedir habilitação | Produto, Engenharia, Operações | Classe máxima* (Pública / Interna / Pessoal / Sensível)<br>Tarefas* (simples / complexa) | grava |
| Decidir | Produto, Operações | Decisão* (habilitar / desabilitar) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `outage`.

## Memória e provas

Para assunto regulado: a resposta só sai com fonte em vigor, e o trecho fica guardado como prova.

Seções: Resposta com prova, Manuais e revisões, Revisão humana.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Reabrir prova | todos | — | grava |
| Perguntar | todos | Assunto regulado* (lista)<br>Pergunta* | grava |
| Definir regime | Produto, Operações | Assunto regulado*<br>Guardar prova por (dias)* (padrão 180)<br>Guardar o trecho citado* (marcar)<br>Ativo* (marcar) | grava |
| Nova revisão | Produto, Engenharia, QA | Código*<br>Título*<br>Texto do manual*<br>Classe dos dados* (Pública / Interna / Pessoal / Sensível)<br>Equipes que leem* (Produto / Autoria / Engenharia / QA / Operações) | grava |
| Alterar leitores | Produto, Operações | Manual* (lista)<br>Equipes que leem* (Produto / Autoria / Engenharia / QA / Operações) | grava |
| Registrar tratamento | Produto, Engenharia, QA | O que foi feito* | grava |
| Expurgar revisão | Operações | Motivo* | grava, pede confirmação |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `assume`, `conflict`, `contest`, `corrigir`, `do_alcance`, `forget`, `lista`, `manual_review`, `opcoes`, `propose`, `recall`, `review`, `subir`, `vence`, `ver`.

## Grafo de conhecimento

Mostra somente o que você pode ler.

Seções: Mapa, Consultas, Atualizar.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Ver vizinhança | todos | Nó* (lista)<br>Sentido* (lista)<br>Distância* (padrão 2)<br>Tipos* (lista)<br>Só relações observadas* (marcar) | consulta |
| Achar rota | todos | De* (lista)<br>Até* (lista)<br>Só relações observadas* (marcar) | consulta |
| Procurar ciclos | todos | — | consulta |
| Ler registros do projeto | Produto, Engenharia, QA | — | grava |
| Carregar arquivo | Produto, Engenharia, QA | Origem*<br>Revisão*<br>Nós e relações* | grava |
| Ligar nós | Produto, Engenharia, QA | De* (lista)<br>Relação* (lista)<br>Até* (lista)<br>Tipo* (observada / inferida)<br>Confiança* (padrão 0.5)<br>Evidência* | grava |
| Retirar relação | Produto, Engenharia, QA | Relação* (lista)<br>Motivo* | grava |

## Impacto no ERP

A análise lê textos registrados. Não executa consultas e não se conecta ao ERP.

Seções: Planos, Artefatos.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Conferir com gabarito | Produto, Engenharia, QA | Consumidores esperados, separados por vírgula* | grava |
| Analisar mudança de campo | todos | Sistema* (lista)<br>Tabela*<br>Campo*<br>Mudança* (tamanho / tipo / renomear / remover)<br>Valor novo<br>Motivo* | grava |
| Registrar artefato | Produto, Engenharia, QA | Sistema*<br>Tipo* (lista)<br>Nome*<br>Camada* (configuração / extensão / código específico)<br>Depende de, separado por vírgula<br>Conteúdo* | grava |
| Registrar investigação | Engenharia, QA | Ponto* (lista)<br>O que foi conferido* | grava |
| Decidir plano | Engenharia | Decisão* (liberar / devolver)<br>Motivo* | grava |

## Conversas

O que se escreve aqui não aprova nada. Aprovações usam decisão formal ou a fila de demandas.

Seções: Chamaram você, Salas, Histórico de decisões, Salas, Salas, Salas, Salas.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Marcar como lidas | Produto | — | grava |
| Enviar mensagem | todos | Mensagem. Use @nome para chamar*<br>Anexo de texto (arquivo) | grava |
| Pedir ajuda | todos | Especialidade*<br>O que é preciso* | grava |
| Discutir alternativas | todos | Pergunta*<br>Uma por linha* | grava |
| Levar mensagem a um setor | Produto, Engenharia, Operações | Mensagem* (lista)<br>Nome do trabalho* | grava |
| Gerar ata | Produto, Engenharia, QA | Anotações de quem registra* | grava |
| Convocar especialista | Autoria, Produto, Engenharia | Nome no chat*<br>Persona (lista)<br>Agente do quadro (lista)<br>Pode* (analisar / propor / validar)<br>Responsável humano* (Ana / Rui)<br>Repassa para, separado por vírgula | grava |
| Convidar pessoas | Autoria, Produto, Engenharia | Pessoas* (Lia / Carla / Davi) | grava |
| Transferir responsabilidade | Autoria, Produto, Engenharia | Para* (Rui)<br>Motivo* | grava |
| Encerrar sala | Autoria, Produto, Engenharia | — | grava, pede confirmação |
| Abrir sala | todos | Nome*<br>Tipo* (Setor / Demanda / Reunião / Direta)<br>Setor (Autoria / Engenharia / Operações / Produto / QA)<br>Demanda<br>Pessoas* (Lia / Rui / Carla / Davi)<br>Pauta, um item por linha*<br>Limite de mensagens* (padrão 200)<br>Limite de chamadas a modelos* (padrão 40)<br>Teto em BRL<br>Guardar por (dias)* (padrão 90) | grava |
| Decidir formalmente | Engenharia, QA, Operações | Assunto*<br>Decisão* (aprovar / recusar)<br>Motivo* | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `attachment`, `choose`, `leave`, `minutes_ok`, `remove`, `take`, `validate`, `vote`.

## Agentes externos (A2A)

Protocolo A2A 1.0 por JSON-RPC. Nenhum agente externo é habilitado sozinho.

Seções: Delegar, Agentes externos, Pedidos recebidos, A2A ou MCP.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Delegar tarefa | todos | Agente* (lista)<br>Competência* (resumir)<br>Classe dos dados* (Pública / Interna)<br>Pedido*<br>Prazo (min) | grava |
| Revisar | Produto, Operações | Decisão* (habilitar / suspender)<br>Competências* (resumir)<br>Classe máxima* (Pública / Interna)<br>Prazo máximo (min)* (padrão 30)<br>Tarefas por dia* (padrão 20)<br>Preço por tarefa em BRL<br>Teto diário em BRL | grava |
| Tentar de novo | Autoria, Engenharia, Operações | — | grava |
| Cancelar | Autoria, Engenharia, Operações | — | grava, pede confirmação |
| Ler cartão | Engenharia, Operações | — | grava |
| Cadastrar agente | Engenharia, Operações | Nome, igual ao do fornecedor aprovado*<br>Endereço https ou contrato local:tradutor* | grava |
| Liberar entrada | Operações | Agente*<br>Responsável* (Ana / Lia / Rui / Carla / Davi)<br>Pessoa aceita cada pedido* (marcar)<br>Validade (dias)* (padrão 30) | grava |
| Revogar entrada | Operações | Agente* (lista) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `answer`, `refresh`, `release`.

## Custos e orçamento

Gasto do mês por origem. Custo sem tarifa aparece como desconhecido, nunca como zero.

Seções: Consumo do mês, Limites, Reservas, Custo por resultado, Provedores, Preços, Cache de respostas.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Ver por outra dimensão | todos | Dimensão* (organização / setor / agente / demanda / fornecedor / modelo ou item / tipo / local ou externo / retrabalho) | consulta |
| Encerrar limite | Produto, Operações | — | grava, pede confirmação |
| Definir limite | Produto, Operações | Alcance* (Organização / Setor / Funcionalidade / Fornecedor / Agente / Tarefa / Sessão)<br>Nome, ou * para cada um*<br>Período* (mês / total)<br>Valor<br>Moeda* (BRL / USD)<br>Tokens<br>Chamadas<br>Segundos<br>Avisar em (%)* (padrão 80)<br>Sem tarifa, não chamar* (marcar) | grava |
| Reservar saldo | todos | Tipo* (inferência / embeddings / reranking / ferramenta / sombra / avaliação / agente externo / infraestrutura / mídia)<br>Fornecedor*<br>Modelo ou item*<br>Tokens de entrada* (padrão 0)<br>Tokens de saída* (padrão 0)<br>Segundos* (padrão 0)<br>Demanda | grava |
| Comparar manual e assistida | todos | Itens* (padrão 10)<br>Custo da hora em BRL* (padrão 60)<br>Minutos no manual* (padrão 30)<br>Minutos com assistência* (padrão 10)<br>Retrabalho (%)* (padrão 10)<br>IA por item em BRL* (padrão 0) | consulta |
| Cadastrar preço | Produto, Operações | Fornecedor*<br>Item*<br>Unidade* (chamada / hora)<br>Valor*<br>Moeda* (BRL / USD)<br>Vigente desde (data)<br>Fonte* | grava |
| Marcar sem resposta | Autoria, Engenharia, Operações | — | grava, pede confirmação |
| Conciliar | Autoria, Engenharia, Operações | Tokens de entrada* (padrão 0)<br>Tokens de saída* (padrão 0)<br>Segundos* (padrão 0)<br>Valor da fatura | grava |
| Definir cache | Operações | Ligado* (marcar)<br>Validade (min)* (padrão 60)<br>Classes* (Pública / Interna)<br>Uso* (ensaio / chat / agente) | grava |
| Expurgar cache | Operações | — | grava, pede confirmação |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `release`.

## Métricas e capacidade

Observado e simulado ficam separados. Sem amostra, a métrica mostra "sem dado".

Seções: Observado, Definições, Simular cenários, Qualidade da IA.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Mudar janela | todos | Dias* (padrão 30) | grava |
| Comparar equipes | todos | Demandas por dia* (padrão 4)<br>Pessoas no desenvolvimento* (padrão 3)<br>Horas por demanda no desenvolvimento* (padrão 5)<br>Pessoas na revisão* (padrão 1)<br>Horas por demanda na revisão* (padrão 2)<br>Horas de turno* (padrão 8)<br>Limite por etapa, 0 sem limite* (padrão 0)<br>Dias* (padrão 30) | consulta |
| Cenários detalhados | todos | Cenários em JSON* | consulta |
| Abrir rastro | todos | — | consulta |
| Ver por outra visão | todos | Agrupar por* (modelo / prompt / tarefa / ambiente)<br>Dias* (padrão 30) | consulta |

## Relatórios e painéis

Relatórios e painéis com as fontes autorizadas do projeto. Pessoas aparecem só para quem pode vê-las.

Seções: Painel, Novo painel, Relatórios, Construtor, Distribuição.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Incluir quadro | Produto | Bloco* (lista)<br>Largura de 1 a 3* (padrão 1) | grava |
| Ver | todos | — | consulta |
| Copiar | todos | — | grava |
| Levar a um setor | todos | — | grava |
| Exportar | todos | Formato* (PDF / XLSX / CSV) | consulta |
| Distribuir | Produto, Operações | Pessoas* (Ana / Lia / Rui / Carla / Davi)<br>Frequência* (diária / semanal / mensal)<br>Formato* (PDF / XLSX / CSV) | grava |
| Enviar para revisão | Produto, Engenharia, QA | — | grava |
| Criar os três modelos | todos | — | grava |
| Entregar o que venceu | Produto, Operações | — | grava |
| Baixar | Engenharia, QA | — | consulta |
| Revisar | QA | Decisão* (aprovar / devolver)<br>Motivo* | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `drill`, `panel_move`, `panel_save`, `preview`, `publish`, `rollback`, `save_report`, `unschedule`.

## Portal do solicitante

Peça, acompanhe e avalie. Você vê só as suas solicitações.

Seções: Pedir, Minhas solicitações, Novidades, Minhas solicitações, Minhas solicitações, Para a equipe, Minhas solicitações.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Procurar solução pronta | todos | O que você precisa* | consulta |
| Nova solicitação | todos | Tipo* (Serviço / Problema / Demanda)<br>Serviço* (lista)<br>Assunto*<br>Detalhes*<br>Resultado esperado, para demanda<br>Impacto* (Baixa / Média / Alta)<br>Urgência* (Baixa / Média / Alta) | grava |
| Enviar mensagem | Autoria, Produto, QA | Mensagem* | grava |
| Anexar evidência | todos | Arquivo* (arquivo) | grava |
| Marcar como lido | Autoria | — | grava |
| Baixar tela.txt | Autoria, Engenharia, Operações | — | consulta |
| Reabrir | Autoria | O que ainda falta* | grava |
| Avaliar | Autoria | Nota de 1 a 5* (padrão 5)<br>Comentário<br>Autorizo o uso desta resposta para melhorar o atendimento* (marcar) | grava |
| Confirmar atendimento | Autoria | — | grava |
| Perguntar | Engenharia, Operações | Pergunta ao solicitante* | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `remove`.

## Catálogo de recursos

Recursos revisados para reutilizar neste projeto ou levar a outra organização em pacote assinado. Pessoas, permissões e segredos não viajam.

Seções: Procurar, Recursos, Ativações, Publicar, Pacote.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Buscar recurso | todos | Texto<br>Tipo (Processo / Modelo de fábrica / Agente / Persona / Skill / Ferramenta / Prompt / Relatório) | consulta |
| Ativar versão 1 | Produto | Escopo* (Projeto / Produto / Autoria / Engenharia / QA / Operações)<br>Pessoa para QA* (Carla)<br>Suíte de avaliação* (lista)<br>Pessoa para Produto* (Ana)<br>Ferramenta para Solta …* (lista)<br>Pessoa para Operações* (Davi)<br>Ferramenta para Solta 782545* (lista) | grava, pede confirmação |
| Revogar versão 1 | Produto | Motivo* | grava, pede confirmação |
| Comparar versões | todos | De* (lista)<br>Para* (lista) | consulta |
| Publicar no catálogo | todos | Recurso aprovado* (lista)<br>Para que serve*<br>Licença* (Uso interno (não exportar) / Uso interno entre organizações / MIT / Apache-2.0 / BSD-3-Clause / CC-BY-4.0)<br>O que mudou* | grava |
| Exportar pacote | Produto | Recursos* (lista) | consulta |
| Prévia do pacote | todos | Arquivo ZIP* (arquivo) | consulta |
| Importar para revisão | Produto | Arquivo ZIP* (arquivo) | grava, pede confirmação |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `retire`, `review`, `rollback`, `running`.

## Governança e emergência

Nenhuma parada ativa.

Seções: Emergência, Alvos disponíveis, Pedidos de ação, Políticas de autonomia, Exceções temporárias.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Parar tudo neste projeto | Produto, Operações | Modo* (interromper / drenar)<br>Motivo*<br>Escopo* (Global / Setor / Agente / Fornecedor / Ferramenta)<br>Alvo (vazio no global) | grava, pede confirmação |
| Ver alcance | Produto, Operações | Escopo* (Global / Setor / Agente / Fornecedor / Ferramenta)<br>Alvo (vazio no global) | consulta |
| Pedir ação | todos | Ação* (abrir chamado / comentar chamado externo / delegar a agente externo / gerar arquivo de relatório / publicar relatório / promover prompt / ativar recurso do catálogo)<br>Classe dos dados* (Pública / Interna / Pessoal / Sensível)<br>Agente<br>Detalhes em JSON* (padrão {})<br>Chave para não repetir* | grava |
| Propor política | todos | Nome*<br>Ação* (lista)<br>Risco* (* / Baixo / Médio / Alto)<br>Ambiente* (* / simulation / staging / production)<br>Classe* (* / Pública / Interna / Pessoal / Sensível)<br>Agente (* para todos)* (padrão *)<br>Setor* (* / Produto / Autoria / Engenharia / QA / Operações)<br>Nível* (observar / sugerir / executar após aprovação / executar automaticamente)<br>Limite diário automático | grava |
| Simular política | todos | Ação* (lista)<br>Risco* (* / Baixo / Médio / Alto)<br>Ambiente* (* / simulation / staging / production)<br>Classe* (* / Pública / Interna / Pessoal / Sensível)<br>Agente (* para todos)* (padrão *)<br>Setor* (* / Produto / Autoria / Engenharia / QA / Operações)<br>Nível* (observar / sugerir / executar após aprovação / executar automaticamente) | consulta |
| Pedir exceção | todos | Ação* (lista)<br>Risco* (* / Baixo / Médio / Alto)<br>Ambiente* (* / simulation / staging / production)<br>Classe* (* / Pública / Interna / Pessoal / Sensível)<br>Agente (* para todos)* (padrão *)<br>Setor* (* / Produto / Autoria / Engenharia / QA / Operações)<br>Nível* (sugerir / executar após aprovação / executar automaticamente)<br>Setor da fábrica (lista)<br>De cada cem entregas, quantas uma pessoa confere<br>Duração em horas* (padrão 24)<br>Motivo* | grava |
| Decidir | QA, Operações | Decisão* (aprovar / recusar)<br>Motivo* | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `except_decide`, `policy_decide`, `reconcile`, `resume`.

## Trilha de registros

Quem fez o quê, em que módulo e quando. O conteúdo de cada registro fica no próprio módulo.

Seções: Consultar, Registros, Exportar.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Filtrar | todos | De* (padrão 2026-11-30)<br>Até* (padrão 2026-12-30)<br>Pessoa (lista)<br>Módulo (lista) | grava |
| Exportar CSV | todos | De* (padrão 2026-11-30)<br>Até* (padrão 2026-12-30)<br>Pessoa (lista)<br>Módulo (lista) | consulta |

## Produção de mídia

Toda peça sai com origem registrada e espera a decisão de uma pessoa em Arquivos produzidos. Aqui as peças são simuladas.

Seções: Precisam de você, Pedir uma peça, Vídeo completo, Em andamento, Produções, Peças encerradas, O que cada modelo faz.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Pedir de novo | todos | Pedido (padrão Barraca de frutas) | grava, pede confirmação |
| Confirmar custo | todos | — | grava |
| Cancelar | todos | — | grava, pede confirmação |
| Gerar imagem | todos | Título*<br>O que gerar*<br>Proporção* (16:9 / 9:16 / 1:1)<br>Quantidade* (padrão 1)<br>Pessoa real na imagem* (lista)<br>Autorização da pessoa<br>Demanda<br>Imagem* (lista)<br>Tenho direito de usar este arquivo* (marcar)<br>Segundos* (padrão 3)<br>Voz* (Voz de ensaio)<br>A voz não é clonada nem imita alguém* (marcar) | grava |
| Produzir vídeo completo | todos | Título*<br>Objetivo*<br>Proporção* (16:9 / 9:16 / 1:1)<br>Número de cenas* (padrão 3)<br>Roteiro pronto<br>Regras da marca<br>Voz* (Voz de ensaio)<br>A voz não é clonada nem imita alguém* (marcar)<br>Cenas em movimento* (lista)<br>Segundos de cada cena em movimento* (padrão 5)<br>Pessoa real na imagem* (lista)<br>Autorização da pessoa<br>Demanda | grava |

## Equipes de agentes

Uma equipe reúne agentes e tarefas para entregar um resultado. Se um agente dá conta sozinho, prefira um agente: custa menos.

Seções: Equipes, Preciso de uma equipe?, Montagem rápida, Jeitos de trabalhar junto, Montar uma equipe, Trazer de um arquivo, Trazer de um projeto CrewAI, Partidas.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Baixar arquivo | todos | — | consulta |
| Pausar equipe | Produto | — | grava, pede confirmação |
| Começar | todos | Sobre o que escrever*<br>Quem vai ler<br>Precisa até (data)<br>Prioridade (Alta / Média / Baixa)<br>Pode demorar até um dia, para custar menos* (marcar)<br>A questão*<br>Pedido* | grava |
| Começar de uma demanda | todos | Código da demanda* | grava |
| Começar em lote | todos | Um caso por linha* | grava, pede confirmação |
| Testar | Produto | Sobre o que escrever<br>Quem vai ler<br>A questão<br>O material, com uma linha por item<br>O pedido<br>O que você quer saber (padrão Qual mês vendeu mais?)<br>Os dados, com uma linha por registro<br>Quantos clientes | grava |
| Nova tarefa | Produto | Nome da tarefa*<br>O que fazer*<br>O que a entrega precisa ter*<br>Quem faz* (lista)<br>Tipo da entrega (Texto / Markdown / JSON com campos / Tabela / Arquivo)<br>Campos do JSON ou da tabela<br>Nome do arquivo<br>Recebe a entrega de (lista)<br>Só começa depois de (lista)<br>Pode correr junto com outras* (marcar)<br>Persona nesta tarefa (lista)<br>Quem debate ou vota (lista)<br>Posições possíveis<br>Rodadas de debate (padrão 3)<br>O debate termina quando (A maioria concorda / Todos concordam)<br>Dividir esta entrada em partes (lista)<br>Quantas partes (padrão 3)<br>Correções antes de parar (padrão 3)<br>Minutos de trabalho<br>Teto de gasto<br>Se a tarefa falhar (Parar a equipe / Esperar uma pessoa / Continuar sem ela)<br>Uma pessoa entra (Não precisa / Antes de começar / No meio do trabalho / Depois da entrega)<br>O que a pessoa faz (Aprovar / Corrigir / Escolher uma opção / Responder uma pergunta)<br>Pergunta para a pessoa<br>Opções<br>Função de quem responde (Produto / Autoria / Engenharia / QA / Operações)<br>Prazo da pessoa, em horas (padrão 48)<br>Se ninguém responder no prazo (Continua esperando / Avisa de novo / Abre para quem substitui)<br>Avisar quem pediu ao concluir* (marcar)<br>Propor como memória ao concluir* (marcar)<br>Só estas ferramentas (Calcular / Converter dados)<br>Ferramenta ao concluir (Calcular / Converter dados) | grava |
| Tirar tarefa | Produto | Tarefa* (lista) | grava, pede confirmação |
| Ajustar equipe | Produto | Nome da equipe* (padrão Documentos k1zz7)<br>Objetivo<br>Setor (lista)<br>Pessoa responsável (lista)<br>O que muda a cada caso<br>Teto de gasto por partida<br>Minutos de trabalho por partida<br>Os agentes podem trocar recados* (marcar)<br>Gerente (lista)<br>Teto de gasto do gerente | grava |
| Ativar | Produto | — | grava, pede confirmação |
| Comparar versões | todos | De* (padrão 1)<br>Até* (padrão 2) | consulta |
| Preparar agentes | Produto | — | grava, pede confirmação |
| Ver recomendação | Produto | O trabalho pede especialidades diferentes?* (Sim / Não)<br>Há partes que podem correr ao mesmo tempo?* (Sim / Não)<br>O material é grande demais para um agente ler de uma vez?* (Sim / Não)<br>Quem confere precisa ser diferente de quem faz?* (Sim / Não) | consulta |
| Usar modelo pronto | Produto | Modelo* (Levantar e conferir um pedido / Escrever e revisar um documento / Responder com números / Preparar resposta a um chamado)<br>Nome da equipe | grava |
| Descrever o trabalho | Produto | O que a equipe precisa fazer*<br>Nome da equipe | grava |
| Criar equipe | Produto | Nome da equipe*<br>Objetivo<br>Agentes* (lista)<br>Gerente (lista)<br>Setor (lista)<br>Pessoa responsável (lista) | grava |
| Ver histórico | todos | — | consulta |
| Repetir a partir de uma tarefa | Produto, Operações | Tarefa* (lista) | grava |
| Ver entregas | todos | — | consulta |
| Ver o que cada agente acrescentou | todos | — | consulta |
| Pausar | Produto, Operações | — | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `agente`, `conferir`, `conferir_tarefa`, `crewai`, `estimar`, `importar`, `provar`, `versoes`.

## Fluxos

Um fluxo é um caminho com ordem certa: agentes, equipes, contas, decisões e aprovações, com registro de cada passo.

Seções: Equipe, fluxo ou conversa?, Fluxos, Novo fluxo, Trazer de um arquivo, Corridas.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Baixar arquivo | todos | — | consulta |
| Pausar fluxo | Produto | — | grava, pede confirmação |
| Começar | todos | O que entra no fluxo*<br>Valor da compra* (padrão 100)<br>Texto*<br>Assunto*<br>Quantidade* (padrão 10)<br>Preço de cada um* (padrão 80)<br>O que será entregue* (padrão Entrega de exemplo)<br>X*<br>N* | grava |
| Testar | Produto | O que entra no fluxo<br>Valor da compra (padrão 100)<br>Texto<br>Assunto<br>Quantidade (padrão 10)<br>Preço de cada um (padrão 80)<br>O que será entregue (padrão Entrega de exemplo)<br>X<br>N | grava |
| Setor e responsável | Produto | Setor (lista)<br>Pessoa responsável (lista) | grava |
| Comparar versões | Produto | De* (padrão 1)<br>Até* (padrão 2) | consulta |
| Começar de uma demanda | todos | Código da demanda* | grava |
| Publicar | Produto | — | grava, pede confirmação |
| Usar o exemplo pronto | Produto | — | grava |
| Criar em branco | Produto | Nome do fluxo*<br>Objetivo | grava |
| Levar uma equipe para um fluxo | Produto | Equipe* (lista) | grava |
| Abrir um processo de aprovações como fluxo | Produto | Processo* (lista) | grava |
| Baixar a história | todos | — | consulta |
| Repetir a partir de uma etapa | Produto, Operações | Etapa* (lista) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `conferir`, `controla`, `desenhar`, `escolher`, `evento`, `historia`, `salvar`.

## Trabalho dos setores

O pedido chega, o setor distribui, a equipe faz, outro agente confere e uma pessoa decide.

Seções: Novo trabalho, Triagem, Trabalhos, Setores, O revisor concorda com as pessoas?, Regras de entrada, Agenda, Orquestrador da fábrica.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Levar a um setor | todos | Nome do trabalho<br>O que precisa ser feito<br>Código da demanda<br>Primeiro setor (lista)<br>Depois passa por (lista)<br>E termina em (lista) | grava |
| Ver história | todos | — | consulta |
| Confirmar o caminho | todos | Primeiro setor* (lista)<br>Depois passa por (lista)<br>E termina em (lista) | grava |
| Cancelar trabalho | Produto, Operações | Motivo* | grava, pede confirmação |
| Mudar o padrão | Produto | O que a entrega precisa ter, um item por linha* (padrão Traz o texto)<br>O que é bom ter, um item por linha<br>Quantos itens desejáveis podem faltar* (padrão 0)<br>Quantas vezes volta a quem fez* (padrão 1)<br>Agentes que podem conferir (lista)<br>Orquestrador do setor (lista)<br>Assuntos do setor, separados por vírgula<br>Prazo do setor em horas* (padrão 24)<br>Teto de gasto por trabalho<br>Quando chega de outro setor* (lista)<br>Risco do trabalho deste setor* (Baixo / Médio / Alto) | grava |
| Guardar um caso | Produto | Nome do caso*<br>Entrega de exemplo*<br>O revisor deve* (lista) | grava |
| Provar o revisor | Produto | — | grava, pede confirmação |
| Retirar caso: Bom | Produto | — | grava, pede confirmação |
| Parar regra | todos | — | grava, pede confirmação |
| Nova regra | Produto | Nome da regra*<br>De onde vem* (lista)<br>Palavras do pedido, separadas por vírgula<br>Primeiro setor* (lista)<br>Depois passa por (lista)<br>E termina em (lista)<br>Começar sem ninguém confirmar* (marcar) | grava |
| Marcar trabalho | todos | Nome do trabalho*<br>O que precisa ser feito*<br>Primeiro setor* (lista)<br>Depois passa por (lista)<br>E termina em (lista)<br>Dias* (lista)<br>Hora* (padrão 08:00) | grava |
| Escolher orquestrador | Produto | Orquestrador | grava |

## Sistemas externos

O que os agentes alcançam fora da fábrica. Cada operação nasce desligada: libere leitura e escrita em separado, entregue ao agente e desligue quando quiser.

Seções: Sistemas, Registro dos canais, Chamadas recentes, Revogados.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Ligar para os agentes | Produto | — | grava |
| Conferir canal | todos | — | grava |
| Liberar leitura | Produto | Operação* (lista)<br>Campos da resposta que o agente recebe*<br>O que a ferramenta faz, com as suas palavras*<br>Consulta escrita pelo agente: dispensar a aprovação de uma pessoa* (marcar) | grava |
| Liberar escrita | Produto | Operação* (lista)<br>Entendi que isto envia para fora da fábrica. Cada envio vai pedir uma pessoa.* (marcar)<br>Campos da resposta que o agente recebe*<br>O que a ferramenta faz, com as suas palavras* | grava |
| Retirar operação | Produto | Operação* (lista) | grava |
| Mudar regras do canal | Produto | Quem pode receber* (padrão @cliente.test)<br>Envios por hora* (padrão 20)<br>Dias que o conteúdo fica guardado* (padrão 30)<br>Receber mensagens* (marcar)<br>Avisar pedidos de aprovação para | grava |
| Revogar sistema | Produto | Motivo* | grava, pede confirmação |
| Provocar falha de ensaio | Produto | Falha (lista) | grava |
| Experimentar leitura | todos | Operação* (lista)<br>Dados em JSON (padrão {}) | grava |
| Desligar para os agentes | Produto | Motivo* | grava, pede confirmação |
| Escolher tabelas e colunas | Produto | Tabelas e colunas que podem ser lidas* (padrão public.sample: id, label) | grava |
| Criar visão | Produto | Nome*<br>O que ela mostra*<br>Tabela* (lista)<br>Colunas<br>Filtros que o agente pode usar<br>Ordenar por<br>Máximo de linhas* (padrão 50) | grava |
| Escrever consulta com parâmetros | Produto | Nome*<br>O que ela mostra*<br>Consulta*<br>Parâmetros<br>Máximo de linhas* (padrão 50) | grava |
| Permitir consulta escrita pelo agente | Produto | Máximo de linhas* (padrão 50) | grava |
| Guardar credencial | Produto | Credencial* | grava |
| Escrever operação à mão | Produto | Nome*<br>O que ela faz*<br>Método* (GET / POST / PUT / PATCH / DELETE)<br>Caminho*<br>Parâmetros<br>Consulta GraphQL | grava |
| Trocar contrato | Produto | Contrato* | grava |
| Cadastrar sistema de exemplo | Produto | Nome do sistema*<br>Para que serve<br>Tipo* (REST / GraphQL / PostgreSQL / MCP por HTTPS)<br>Quem pode receber*<br>Envios por hora* (padrão 20)<br>Dias que o conteúdo fica guardado* (padrão 30)<br>Receber mensagens* (marcar)<br>Avisar pedidos de aprovação para<br>Servidor* (ferramenta_langchain / medidas) | grava |
| Ver conteúdo | todos | Mensagem* (lista) | grava |
| Simular mensagem recebida | todos | Canal* (lista)<br>De* (padrão cliente@exemplo.test)<br>Assunto<br>Mensagem* | grava |
| Decidir sobre consulta | Engenharia | Consulta* (lista)<br>Decisão* (aprovar / recusar)<br>O que você conferiu* | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `arquivo`, `termos`, `token_app`.

## Kits de trabalho

Um kit traz equipe, agentes e habilidades prontos. A tela mostra o que os seus modelos atendem antes de instalar.

Seções: Prontos para instalar, Criar um kit, Trazer um kit.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Baixar em YAML | todos | — | consulta |
| Exportar assinado | todos | — | grava |
| Instalar | Produto | Setor* (lista)<br>Modelo de Vera (lista)<br>Modelo de Caio Revisor (lista)<br>Modelo de Lia (lista)<br>Modelo de Mila (lista)<br>Modelo de Davi Ilustrador (lista)<br>Modelo de Helena (lista)<br>Modelo de Marcos (lista)<br>Modelo de Otávio (lista)<br>Modelo de Rita (lista)<br>Modelo de Dora (lista)<br>Modelo de Ivan (lista)<br>Modelo de Rui (lista)<br>Modelo de Nara (lista)<br>Modelo de Nina (lista)<br>Modelo de Ivo (lista)<br>Modelo de Téo (lista)<br>Modelo de Inês (lista)<br>Modelo de Bia (lista)<br>Modelo de Tereza (lista)<br>Modelo de Lucas (lista)<br>Modelo de Sofia (lista) | grava, pede confirmação |
| Criar kit | Produto | Equipe* (lista)<br>Nome do kit*<br>Para que serve*<br>Caso de avaliação*<br>Aviso para quem usa | grava |
| Importar kit | Produto | Pacote do kit* (arquivo) | grava |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `ajustar`, `aprovar`, `ativar`, `atualizar`, `avaliar`, `conferir`, `mudancas`, `preparar`, `remover`, `retirar`.

## Ferramentas dos agentes

A mesma regra vale para toda ferramenta: a fábrica libera, o setor pode bloquear, o agente recebe, a tarefa permite e a política decide se faz, pede uma pessoa ou só simula. O que o modelo escreve não muda nada disso.

Seções: Esperam uma pessoa, Prontas, Próprias, De outras telas, Conferir permissão.

| Operação | Quem vê | Campos | Efeito |
|---|---|---|---|
| Mudar liberação | Produto | Só nestas pastas · Pasta da área da tarefa. Vazio mostra tudo<br>Sempre pedir uma pessoa antes de usar* (marcar)<br>Só nestas pastas · Caminho na área da tarefa ou fabrica:identificador<br>Só nestas pastas · Caminho na área da tarefa, como relatorio/resumo.md (padrão relatorios, notas)<br>Ferramenta* (lista) | grava |
| Suspender | Produto | Motivo*<br>Ferramenta* (lista) | grava, pede confirmação |
| Testar | todos | — | grava |
| Conferir | todos | Agente* (lista)<br>Ferramenta* (lista)<br>Argumentos em JSON (padrão {}) | consulta |

Não listadas acima, porque dependem de um item na situação certa, ficam em um componente próprio da tela ou servem à API: `decidir`, `enviar`, `reativar`.
