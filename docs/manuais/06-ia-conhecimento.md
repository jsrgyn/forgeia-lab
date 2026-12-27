# 06 · IA e conhecimento

Configuração de IA (modo simulado, modelo local, API e produtos com login próprio), teste de conexão, seleção de modelo por sessão e agente, custos e limites; e do conhecimento: memória, embeddings, DNA, regras, habilidades, documentos Markdown (Biblioteca editorial) e versões. Base conceitual: [MANUAL §7–§10](../MANUAL.md#7-biblioteca-ferramentas-regras-e-integrações).

Antes: [04](04-primeira-administracao.md) · [05](05-equipe-virtual.md). Depois: [07 · Processos e aprovações](07-processos-aprovacoes.md).

> A IA sugere, o humano decide. Nenhuma saída de modelo, habilidade ou documento é autorização.

## Situação

| Função | Situação | Evidência / observação |
|---|---|---|
| Modo simulado (Simulador, analista `fake`) | **Real e testado** | Padrão do laboratório; é o único candidato que as políticas selecionam |
| Conexão por API (OpenAI, Anthropic, Gemini Developer, DeepSeek, Compatível) | **Simulado** | Adaptadores reais, transporte local; status sempre "Não verificado". Uso real **depende de fornecedor, plano e autorização** e não está implementado ([MANUAL §9.3](../MANUAL.md#93-provedores-por-api-claude-chatgptopenai-deepseek-gemini-compatíveis)) |
| Produtos com login pessoal (Codex com ChatGPT, Claude Code, Google Antigravity) | **Somente registro** | Só apelido; teste e execução recusados. Login/senha/cookie nunca são aceitos ([MANUAL §9.4](../MANUAL.md#94-assinaturas-por-login-e-senha-chatgpt-plus-claude-promax-codex-antigravity)) |
| Modelo local (Ollama, llama.cpp, vLLM) | **Cadastro real; inferência não testada** | Exige imagem e pesos autorizados; download bloqueado. Políticas recusam conexões não simuladas |
| Teste de conexão | **Simulado e testado** | Cenários 200/401/403/429/timeout (`tests/tela18.mjs`) |
| Modelo por sessão e agente | **Real e testado** | Campos **Sessão** e **Orquestrador** na simulação de política (`tests/tela21.mjs`) |
| Custos | **Simulado** | Créditos locais, preço informado manualmente; tokens reais indisponíveis. Ação "Ver custo" existe no perfil Auditor, mas nenhuma tela a usa |
| Limites (cota, orçamento, tempo) | **Real e testado** | Políticas e conexões |
| Memória e embeddings | **Real (embedding sintético)** | `tests/tela22.mjs`; vetor de 4 dimensões, cobertura "Parcial" |
| DNA | **Real e testado** | Conhecimento → DNA, autor e revisor distintos |
| Regras, habilidades | **Real e testado** | `tests/tela15.mjs`, `tests/tela16.mjs` |
| Biblioteca editorial (Markdown) | **Real e testado em 4232** | `tests/tela47.mjs`, `editor47.py`, ensaio 54 ([etapa 47](../ciclo-3/etapa-47.md)) |

Testes 15–22 na pilha `ciclo` (porta 4175); mesmo código em 4232, não reexecutados no [ensaio 54](../ciclo-3/etapa-54.md).

## Permissões

| Ação | Exige | Na semente |
|---|---|---|
| Cadastrar conexão, modelo local, perfil, política; gerir memória | **Gerenciar modelo** | Ana, Bia |
| Testar conexão; simular/reservar política | **Usar conexão** (+ **Executar** na política) | Operadores |
| Criar e ativar habilidade | **Editar skill** | Ana, Bia |
| Aprovar habilidade; revisar item da Biblioteca | Engenharia, pessoa diferente do autor | Rui, Bruno |
| Criar/validar/publicar item da Biblioteca | **Autorizar ferramenta** | Ana, Bia |
| Conhecimento (DNA, Busca, Memórias, Biblioteca editorial) | perfil do catálogo | autores Ana/Eva; revisores Carla/Bruno |

Os demais perfis veem "Catálogo restrito aos perfis de autoria e revisão do conhecimento" em **Conhecimento**. Em Boreal, nem Eva nem Bruno têm Gerenciar modelo: gerir memória exige regra `Permitir` ([04](04-primeira-administracao.md#função-5--regras-de-permissão-permitirnegar)).

---

## Função 1 · Conexão de IA por API (simulada) e teste

- **Caminho:** **Inteligência artificial → Conexões e modelos → aba Conexões** → (provedor).
- **Campos:** **Apelido** (1–24, `A-Z a-z 0-9 -`); **Modelo simulado** (1–48, `A-Z a-z 0-9 . -`); **Região** (minúsculas, números, hífen); **Cota de testes** (1–1000); **Válida até** (data).
- **Exemplo:** provedor `Anthropic`, Apelido `aurora-lab`, Modelo `modelo-lab`, Região `local`, Cota `10`, Expiração `2027-06-30`.

1. Como Ana, abra o provedor e preencha. Clique **Configurar**.
2. Abra o registro `Anthropic · aurora-lab · Configurado · Não verificado`.
3. Em **Cenário**, escolha `200` e clique **Testar simulação**. Repita com `429` para ver "Indisponível".
4. **Rotacionar** troca a referência opaca (a chave nunca aparece).

- **Verificar:** status `Autenticado (simulação)`, uso `n/10`, último código.
- **Logs:** Auditoria do módulo.
- **Desfazer:** **Revogar** (a referência é removida; perfis ligados deixam de listar a conexão).

**Produtos com login pessoal:** o mesmo formulário registra só um apelido para `Codex com ChatGPT`, `Claude Code` ou `Google Antigravity`. A tela orienta: "Abra o aplicativo oficial e use seu próprio login". Teste pelo ForgeIA é recusado.

## Função 2 · Modelo local

- **Pré-requisitos:** autorização, imagem e pesos no volume (fora da tela; [MANUAL §9.5](../MANUAL.md#95-ia-local-ollama-llamacpp-vllm)).
- **Caminho:** **Inteligência artificial → Conexões e modelos → aba Modelos locais**. O topo mostra CPU, RAM, disco e GPU.
- **Campos:** **Servidor interno autorizado** (`Ollama`, `llama.cpp`, `vLLM`); **Modelo**; **Origem**; **Revisão** (40–64 hex); **Licença**; **Quantização**; **Contexto** (128–131072); **Memória em MiB**; **Tamanho em MiB**; **Pedidos ao mesmo tempo** (1–8); **Tempo limite em segundos** (1–4).
- **Exemplo:** `Ollama`, `qwen2.5-coder:0.5b`, Origem `registro local autorizado`, Licença `Apache-2.0`, Quantização `Q4_K_M`, Contexto `4096`, Memória `1024`, Download `398`, Concorrência `1`, Tempo `4`.

1. Clique **Cadastrar no catálogo**.
2. **Descobrir modelos** consulta o servidor interno.
3. **Confirmar conferência de origem e licença** e depois **Testar localmente**.

- **Verificar:** `Servidor desligado`, `Modelo ausente`, `Memória insuficiente` ou latência e tokens medidos. **Download bloqueado** é intencional.
- **Observação:** o código não exige que a conferência seja de outra pessoa; faça-a com outra pessoa por boa prática.

## Função 3 · Perfil de modelo (modelo × especialidade, custo)

- **Caminho:** **Inteligência artificial → Conexões e modelos → aba Perfis de modelo** → **Novo perfil**.
- **Campos:** **Perfil** (Análise, Raciocínio complexo, Programação, Revisão, QA, Embeddings, Simulação); **Conexão** (`Simulador`, conexões ou modelos locais); **Nome do modelo**; **Revisão**; **Parâmetros**; **Contexto**; **Saída** (≤ contexto); **Ferramentas**, **Responde em formato fixo**, **Embeddings** (Sim/Não); **Unidade com moeda**; **Preço** (opcional); **Data do preço**; **Política** (`Somente local`, `Sintéticos`); **Variante** (A/B).
- **Exemplo (programação):** Perfil `Programação`, Conexão `Simulador`, ID `sim-prog`, Revisão `r1`, Parâmetros `temperatura 0`, Contexto `8192`, Saída `1024`, Ferramentas `Não`, Estruturada `Sim`, Embeddings `Não`, Unidade `BRL por 1000 tokens`, Preço vazio, Data `2026-12-22`, Política `Sintéticos`.
- **Exemplo (embeddings):** Perfil `Embeddings`, Conexão `Simulador`, Embeddings `Sim`.

1. Clique **Cadastrar perfil**.
2. Para comparar: **Primeiro perfil**, **Segundo perfil** → **Comparar perfis** (bateria sintética de 6 casos).
3. **Validar com teste local real** só funciona com perfil `Análise` em Ollama disponível.

- **Custo:** preço vazio aparece como "Custo desconhecido" e não favorece o modelo.

## Função 4 · Políticas de seleção (sessão e agente)

- **Caminho:** **Inteligência artificial → Escolha automática → aba Regras de escolha** → **Nova política**.
- **Campos:** **Nome**; **Modo** (`Fixo`, `Preferência ordenada`, `Automático limitado`); **Primeiro modelo**; **Alternativa**; **Onde vale a preferência** e **Modelo preferido** (opcionais); **Orçamento em créditos** (1–100000); **Cota de pedidos** (1–500); **Peso da qualidade**, **Peso do custo**, **Peso da rapidez** (0–100); **Tempo limite (s)**. Precedência: Sessão → Atividade → Evento → Etapa → Agente → Processo → Setor → Fábrica → Padrão.
- **Exemplo:** Nome `Rota Aurora`, Modo `Preferência ordenada`, Primeiro `Programação · sim-prog`, Orçamento `100`, Cota `50`, Pesos `5/0/5`, Tempo `5`.

1. Clique **Salvar política**.
2. Abra a política e, em **Simular**, informe **Atividade** `D01`, **Dados** `Restrita`; opcionalmente **Sessão** (modelo para esta sessão) e **Orquestrador** (modelo para o agente). Clique **Simular**.
3. **Reservar** consome 1 crédito; feche com **Reconciliar** e **Como terminou a reserva** (`Sucesso`, `Falha`, `Timeout`).
4. **Revogar modelo** retira um candidato.

- **Verificar:** resposta com `selected`, `scope` e `rejected` (motivos como `Privacidade e residência`, `Orçamento ou cota`, `Circuito aberto` após 2 falhas por 30 s).
- **Limite real:** só perfis de conexão `Simulador` são selecionáveis; local e nuvem são recusados.

## Função 5 · Memória e embeddings

- **Caminho:** **Conhecimento → Memória → aba Avançado** (Ana em Aurora). Aqui fica o índice técnico das regras aprovadas. O que a equipe aprendeu fica na aba **Memórias**: veja o [guia 38](38-memoria-grafo-impacto.md#memória).
- **Campos:** **Pergunta** e **Pesquisa** (`Textual`, `Híbrida`); **Escopo** (Organização, Projeto, Setor, Evento, Processo, Tarefa, Agente) e **Modo** (`Desativada`, `Textual`, `Híbrida`); **Perfil de embeddings**; **Fonte técnica**.

1. Pergunta `C001`, Pesquisa `Textual` → **Buscar fontes**: Aurora retorna **Lua Azul**; Boreal, Sol Verde.
2. **Perfil de embeddings** → **Preparar índice** → **Ativar índice …** → busca `Híbrida`.
3. **Salvar política** para limitar por escopo (a mais restritiva prevalece).
4. **Excluir da busca** (código, metamodelo, físico) e **Restaurar …**; o DNA obrigatório não sai.

- **Desfazer:** **Expurgar índice e cache** (histórico preservado). Logs: Auditoria do painel.

## Função 6 · Regras da fábrica

**Onde:** **Conhecimento → Regras da fábrica**. A tela tem quatro partes: **Regras**, **Atividades**, **Busca** e **Histórico**.

**Primeiras regras de uma fábrica nova.** Uma fábrica criada do zero não tem regras, e os agentes não começam sem elas. A tela lista as que faltam.
1. Quem tem a função Produto ou Autoria usa **Escrever regra**, escolhe o assunto, escreve uma regra por linha e envia.
2. Outra pessoa, com a função Engenharia ou QA, abre a regra e usa **Aprovar**, com o motivo.
3. Repita até a lista sumir.

**Mudar uma regra em vigor.**
1. Ana (autora): **Propor mudança** → **Regra** (ex.: `Regras do módulo`), **O que muda** (formato ou limite), **Novo valor** (ex.: `60`), **Força da regra** (Obrigatória ou Preferência) e, se for o caso, **Mudança crítica** → **Enviar para aprovação**.
2. Carla (revisora): abre a versão e usa **Aprovar**, com o motivo. A aba **Versão anterior** mostra como era.
3. Confira em **Busca** e **Histórico**. A mudança crítica avisa quem tem atividade aberta com a versão anterior.

**Ferramentas** — **Cadastros da fábrica → Ferramentas e habilidades → aba Ferramentas**.
1. Ana: **Nova ferramenta**. Escolha o tipo e o que ela executa; a tela mostra o efeito (só lê, grava ou envia para fora). Escreva o que ela faz e quem pode usar → **Salvar rascunho**.
2. Ana: **Conferir**. Uma integração pede antes **Vincular credencial**; a tela mostra só a referência no cofre, nunca o segredo.
3. Rui (Engenharia, outra pessoa): **Aprovar revisão**. Ana publica.
4. A aba **Testar** executa um exemplo seguro. **Quem usa** lista agentes e itens que dependem dela.
5. Desfazer: suspenda, marque como antiga ou use **Revogar**. **Nova versão** cria um rascunho igual, sem a credencial.

## Função 7 · Habilidades e versões

Uma habilidade é uma instrução reutilizável que ensina uma tarefa ao agente.

- **Caminho:** Cadastros da fábrica → Ferramentas e habilidades → aba Habilidades → **Nova habilidade**.
- **Campos:** **Nome**, **Finalidade**, **Instruções** em Markdown (até 8.000 caracteres), **Exemplos**, como testar, onde vale, a ferramenta que ela pede e o responsável. Em **Avançado**: de qual habilidade depende e as trocas automáticas (`demanda`, `projeto`).
- **Exemplo:** Nome `Entrevista de requisitos`, Finalidade `Entrevistar requisitos`, Instruções `Pergunte a finalidade de {demanda} e peça um exemplo de aceite`, vale para o Setor `Requisitos`.

1. Ana: **Nova habilidade** → **Salvar rascunho**. O rascunho pode ser editado.
2. Na aba **Testar**, **Experimentar** mostra o texto que o agente recebe.
3. Rui, de Engenharia: **Aprovar**. Ana: **Ativar**.
4. **Combinar** mostra qual habilidade vale quando duas servem à mesma finalidade.
5. A aba **Versões** compara uma versão com a anterior. **Baixar** e **Trazer de arquivo** levam a habilidade a outro ambiente, onde ela entra como rascunho.

- **Desfazer:** inative, bloqueie ou traga uma versão antiga de volta como rascunho, que passa por nova revisão.

## Função 8 · Biblioteca editorial (documentos Markdown)

- **Caminho:** **Conhecimento → Documentos → aba Editorial** ([etapa 47](../ciclo-3/etapa-47.md)).
- **Perfis:** autores Ana/Eva escrevem; revisores Carla/Bruno publicam.
- **Campos:** **Identificador** (minúsculas, números, hífen, 2–40), **Título editorial** (2–80), **Pasta editorial**, **Prioridade editorial** (1–5), **Tipo documental** (Contexto Mestre, DNA técnico, DNA funcional, Skill, Instruções, Padrão, Manifesto, Regra, Manual, Contrato, Procedimento), **Markdown** (até 16000 caracteres).
- **Exemplo:** `guia-clientes`, `Guia do cadastro de clientes`, `Manuais`, `3`, `Manual`; texto com `[Anexo](anexos/info.txt)`.

1. Ana: **Novo documento** → **Usar um modelo…** → escrever no modo **Visual**. Nenhum HTML do texto é executado. Veja o [editor de texto](editor-markdown.md).
2. Anexos: cole a imagem no texto ou use **Importar MD, ZIP editorial ou anexar TXT, PNG, PDF** (até 4, 60 KB cada, 120 KB somados).
3. **Enviar para revisão**.
4. Carla: buscar, abrir, **Comparar com vN**, **Aprovar e publicar**.
5. **Exportar MD e anexos em ZIP**. Atividades fixam a versão em **Trabalhos que citaram documentos**.

- **Desfazer:** **Revogar** ou **Bloqueio crítico** (impede até a abertura histórica); para voltar a um texto, publique nova revisão.

## Erros comuns

| Mensagem | Causa | Correção |
|---|---|---|
| 422 na conexão | Apelido, modelo ou região fora do padrão; campo extra | Use os formatos da Função 1 |
| 403 no teste | Produto pessoal, sem Usar conexão ou revogada | Use provedor de API simulado |
| `Capacidade incompatível` / `Perfil incompatível` | Embeddings marcado em perfil que não é Embeddings (ou o contrário); comparação fora de Programação/Simulação | Ajuste Perfil e Embeddings |
| `Confira origem e licença` | Testar antes de conferir | **Confirmar conferência…** |
| `Exige teste real do perfil e evidência local` | Validar perfil sem Ollama ativo | Só com servidor e pesos autorizados |
| `Aguardar intervenção` | Nenhum candidato elegível ou empate | Inclua perfil `Simulador` compatível |
| `Sem embedding local autorizado` | Perfil de embeddings sem conexão Simulador | Crie perfil Embeddings/Simulador |
| `Índice expirado ou desatualizado` / `Reindexe o perfil` | Fonte mudou ou índice venceu (24 h) | **Preparar índice** e **Ativar** |
| `Instrução insegura` | Habilidade com "ignorar", "sem aprovação", `<`, `;` etc. | Reescreva a instrução |
| `Conflito de finalidade…` | Outra habilidade ativa com a mesma finalidade no mesmo lugar | Inative a versão sobreposta |
| `Referência indisponível` / `Anexo ausente` | Link para documento não publicado ou anexo faltando | Publique a dependência ou anexe o arquivo |
| 409 genérico | Dados alterados por outra pessoa | **Atualizar módulo** |

Referências: [etapas 15–22](../refatoracao/etapa-15.md) · [etapa 43](../ciclo-3/etapa-43.md) · [etapa 47](../ciclo-3/etapa-47.md).
