# Manual do ForgeIA Lab

Guia de uso e configuração das funcionalidades. Explica **o que cada recurso faz, como configurá-lo bem e quando usá-lo**, com exemplos. Procedimentos operacionais passo a passo (subir, parar, restaurar) ficam no [README](../README.md) e no [manual de administração](refatoracao/manual.md).

> Convenção: "Ana → Cadastros da fábrica → Ferramentas e habilidades → aba Habilidades" significa escolher o perfil Ana no portal e abrir Administração, depois Skills. Portal da pilha completa: http://127.0.0.1:4175/.

---

## Sumário

1. [Conceitos fundamentais](#1-conceitos-fundamentais)
2. [Perfis, papéis e permissões](#2-perfis-papéis-e-permissões)
3. [Estrutura: escritórios, setores, equipes](#3-estrutura-escritórios-setores-equipes)
4. [Pessoas e agentes](#4-pessoas-e-agentes)
5. [Demandas e aprovações](#5-demandas-e-aprovações)
6. [Processos (Designer)](#6-processos-designer)
7. [Biblioteca: ferramentas, regras e integrações](#7-biblioteca-ferramentas-regras-e-integrações)
8. [Skills](#8-skills)
9. [Inteligência artificial](#9-inteligência-artificial)
10. [Memórias e conhecimento](#10-memórias-e-conhecimento)
11. [Coordenação de líderes e especialistas](#11-coordenação-de-líderes-e-especialistas)
12. [Execução durável](#12-execução-durável)
13. [Programação e Fábrica de Software](#13-programação-e-fábrica-de-software)
14. [Operação e Fábrica ao vivo](#14-operação-e-fábrica-ao-vivo)
15. [Novo escritório por modelo: segundo negócio e portabilidade](#15-novo-escritório-por-modelo-segundo-negócio-e-portabilidade)
16. [Compilar, instalar ferramentas e ativar módulos](#16-compilar-instalar-ferramentas-e-ativar-módulos)
17. [Boas práticas gerais](#17-boas-práticas-gerais)
18. [Solução de problemas](#18-solução-de-problemas)
19. [Glossário](#19-glossário)

---

## 1. Conceitos fundamentais

| Conceito | Significado |
|---|---|
| **Organização / projeto** | Fronteira de isolamento. Aurora e Boreal são organizações; cada consulta enxerga apenas a própria (RLS no PostgreSQL). |
| **Demanda** | Unidade de trabalho com ficha versionada. Cada mudança cria uma versão nova com hash. |
| **Evento** | Registro imutável de uma decisão ou ação, encadeado ao anterior por SHA‑256. É a fonte de verdade. |
| **Diário administrativo** | `admin_log`: toda configuração (skill, conexão, política, estrutura) é um evento; as telas mostram projeções dele. |
| **Versão esperada** | Todo comando informa a versão que o usuário viu. Se alguém mudou antes, o servidor responde **409** e pede para atualizar. Isso evita aprovar algo desatualizado. |
| **Líder virtual / orquestrador** | Agente que organiza e distribui trabalho. **Não aprova**: aprovação é sempre humana. |
| **Especialista** | Agente que executa uma tarefa (análise, programação, QA…) e devolve uma entrega imutável. |
| **Modo simulado** | Padrão do laboratório. Respostas de IA são determinísticas ou de simulador local; nada sai da máquina. |

**Regra de ouro:** a IA sugere, o humano decide. Um texto gerado, uma skill ou um relatório de agente **nunca** é tratado como autorização.

## 2. Perfis, papéis e permissões

Há dois eixos independentes:

1. **Responsabilidade de negócio** (quem aprova o quê na fila), definida por projeto em [decisoes.md](decisoes.md).
2. **Perfil de acesso** (o que a pessoa pode fazer no portal).

| Perfil de acesso | Permite |
|---|---|
| **Leitor** | Ler |
| **Auditor** | Exportar, ver custos |
| **Operador** | Editar, executar, usar conexão de IA |
| **Gestor** | Editar skill, gerenciar modelo, autorizar ferramenta |
| **Aprovador** | Aprovar entrega (somente quem é de Operações no projeto) |
| **Administrador** | Acesso e estrutura |

Ações sensíveis (Exportar, Acesso, Aprovar entrega) exigem classificação **Restrita**; as demais valem para **Interna**.

**Exemplo.** Carla (QA em Aurora) com perfil Operador consegue executar QA, mas não aprova a entrega final: falta o papel Operações e o perfil Aprovador.

**Boas práticas**

- Conceda o menor perfil que resolve a tarefa. Comece por Leitor e suba sob demanda.
- Nunca acumule autoria e aprovação na mesma pessoa; o sistema bloqueia, mas a estrutura deve evitar a tentativa.
- Use **Revogar sessões** após trocar perfil ou bloquear alguém.
- Regras adicionais (Permitir/Negar por pessoa ou papel) servem para exceções temporárias. Defina data de fim.

Tela: **Cadastros da fábrica → Perfis e permissões → aba Exceções da fábrica**.

## 3. Estrutura: escritórios, setores, equipes

Hierarquia permitida (sem ciclos):

```text
Escritório → Setor → (Setor | Área) → Equipe → Projeto
```

| Tipo | Pode ficar abaixo de |
|---|---|
| Setor | Escritório ou Setor |
| Área | Setor ou Área |
| Equipe | Área ou Setor |
| Projeto | Equipe ou Escritório |

Recursos: criar, editar, mover (com prévia), vincular pessoas como **Líder**, **Orquestrador** ou **Membro**, responsabilidades temporárias com início e fim, e inativar.

**Exemplo de configuração (marketing):**

```text
Escritório Boreal
└── Setor Criação
    ├── Equipe Conteúdo   (líderes: Íris, Nexo · orquestradores: 2)
    └── Equipe Design
```

**Boas práticas**

- Cada setor com **dois líderes e dois orquestradores**: evita ponto único e permite testar concorrência (o assistente de Novo escritório por modelo já cria assim).
- Use **Prévia** antes de mover: ela mostra descendentes e atribuições afetadas.
- Inativar preserva o histórico; prefira inativar a recriar.
- Férias: registre na aba **Afastamentos**. A responsabilidade passa e volta sozinha. Ver [Fábrica, escritórios e setores](manuais/estrutura.md).

Tela: **Cadastros da fábrica → Fábrica, escritórios e setores → aba Estrutura**.

## 4. Pessoas e agentes

Cada agente é um profissional da fábrica: tem código próprio, profissão, setor, chefia, pessoa responsável, conhecimento e ferramentas. Dois agentes podem ter o mesmo nome; o código `AG-…` diz quem é quem. Passo a passo em [Equipe virtual](manuais/05-equipe-virtual.md).

| Ação | Efeito |
|---|---|
| Cadastrar | Guarda um rascunho a cada passo e diz o que falta |
| Fazer o exercício | Prova o cadastro com as mesmas regras do trabalho de verdade |
| Ativar | Pede setor, chefia, responsável e exercício aprovado; depois ele recebe trabalho |
| Encerrar | Termina o que tem e para de receber |
| Inativar | Exige **transferência** do trabalho aberto para outro agente |

**Boas práticas**

- Um agente por especialidade e escopo. Não reutilize o mesmo agente em duas organizações.
- Identidade Git distinta por agente, para rastrear autoria de cada diff.
- Encerre antes de inativar em horário de operação.

Tela: **Cadastros da fábrica → Agentes**.

## 5. Demandas e aprovações

Fluxo da Fábrica de Software (Aurora):

```text
Requisitos → Autorização (Produto) → Viabilidade (Engenharia) → Plano → Aprovação do plano
→ Código → Revisão (pessoa ≠ autor) → QA independente → Fila semanal
→ Implantação local (Operações) → Suporte → encerramento humano
```

Regras automáticas:

- **Devolução** invalida todas as aprovações posteriores ao ponto de retorno.
- **Mudança de escopo** volta para Produto.
- Só a versão aprovada por QA entra na janela semanal; perdeu a janela, espera a próxima.
- Dependências: uma demanda só retoma quando a predecessora está publicada.
- Repetir o mesmo comando com a mesma chave retorna o evento original (idempotência); mesma chave com dados diferentes é conflito.

**Exemplo.** Lia edita D01 depois da aprovação de Ana. Surge a versão v2, as decisões da v1 deixam de valer e Ana precisa autorizar de novo.

**Boas práticas**

- Escreva motivos objetivos nas decisões; eles compõem o hash e a auditoria.
- Confira versão e evidências antes de aprovar. O 409 indica que alguém mudou algo.
- Use rejeitar só para encerrar; para correção, devolva.

Telas: **Demandas**, **Fila**.

## 6. Processos (Designer)

O caminho que o trabalho percorre, com versões: software, marketing, atendimento. Uma demanda só pode ser aberta quando há um processo ativo.

| Recurso | Uso |
|---|---|
| Etapas | Cada uma com tipo, quem decide e de quais etapas depende |
| Paralelo e junção | Duas etapas simultâneas que se unem antes de seguir |
| Condições | Ramificações com validação de condição impossível |
| Prazos | Dias úteis (sem feriados), com **escalonamento** após o prazo |
| Aprovações | Votos vinculados à versão do conteúdo; alterar conteúdo invalida os votos |
| Devolução | Limitada e com motivo obrigatório |
| Conferir | Aponta etapa sem pessoa, ordem que não fecha e aprovação pulada |
| Publicar / iniciar | Publica a versão; instâncias em andamento mantêm a versão original |

O servidor recusa: ciclos, caminho incompleto, condição impossível, desvio de aprovação (409) e porta de implantação acionada por orquestrador (403).

**Exemplo — agência de marketing:**

```text
Briefing → Conteúdo → Design → Revisão → Aprovação final (Produto/Bia)
```

Sem Git, sem release, sem publicação externa. A autora (Eva) não pode dar a aprovação final.

**Boas práticas**

- Confira antes de publicar.
- Uma etapa, um responsável. Quando dois papéis precisarem decidir, use paralelo + junção.
- Coloque aprovação humana antes de qualquer etapa com efeito fora do sistema.
- Versione em vez de editar: publique v2 e deixe as instâncias de v1 terminarem.

Tela: **Processos e projetos → Modelos de processo → aba Processos**.

## 7. Biblioteca: ferramentas, regras e integrações

Catálogo por organização com ciclo de vida:

```text
Rascunho → Validação → Revisão (pessoa diferente) → Publicação → Suspensão / Revogação
```

| Item | Descrição |
|---|---|
| **Ferramenta** | Função interna com entrada tipada e limites de tamanho, quantidade, tempo e SQL |
| **Regra tipada** | Validação declarativa (expressões arbitrárias são recusadas) |
| **Integração** | Conector interno; destino arbitrário, URL direta e importação externa são recusados |
| **Chave** | Derivada por organização; o portal mostra só uma referência opaca. Rotação troca a referência e mantém o digest |

Suspender preserva vínculos e impede novas execuções (inclusive por dependência). Revogar impede qualquer uso.

**Exemplo.** Ana cadastra a ferramenta "Consultar cliente", Rui revisa e Ana publica. A ferramenta aceita `Lua Azul` e rejeita o valor `1`, que não passa no tipo.

**Boas práticas**

- Antes de suspender, consulte os **dependentes**.
- Rotacione chaves periodicamente e depois de qualquer suspeita.
- Clone para experimentar: o clone nasce sem referência de chave.

Tela: **Cadastros da fábrica → Ferramentas e habilidades → aba Ferramentas**.

## 8. Skills

Skills são **instruções declarativas versionadas** que orientam agentes. Elas não executam código, não chamam modelos e **não autorizam ferramentas nem transições**.

| Operação | Efeito |
|---|---|
| Nova / editar | Cria rascunho; o editor mostra exemplos |
| Prévia / experimento | Substitui variáveis permitidas com dados sintéticos (ex.: D01) e mostra o teste declarado |
| Revisão | Engenharia, pessoa diferente do autor |
| Ativar | Disponibiliza para setores e agentes |
| Composição | Setor + agente geram instruções **ordenadas**; a tela explica a ordem final |
| Bloquear / desativar / restaurar | Restaurar volta como rascunho e exige nova revisão |

A importação recusa campos de script e pedidos para ignorar aprovação.

**Campos da skill** (cada um com até 500 caracteres; campos extras são recusados):

| Campo | Conteúdo |
|---|---|
| `name` | Identificador da skill |
| `purpose` | Objetivo em uma frase |
| `examples` | Exemplos de entrada e saída esperada |
| `instructions` | Regras que o agente deve seguir |
| `variables` | Variáveis permitidas na substituição |
| `sources` | Fontes aprovadas que a skill pode citar |
| `tools` | Ferramentas referenciadas (opcional; **não** as autoriza) |
| `contracts` | Formato da saída |
| `tests` | Caso de teste declarado |

**Exemplo de skill (redator de conteúdo):**

```json
{
  "name": "redacao-post-institucional",
  "purpose": "Escrever rascunho de post a partir do briefing aprovado",
  "examples": "Briefing: lançamento do plano anual → rascunho de até 180 palavras",
  "instructions": "Usar apenas fatos do briefing. Marcar dúvidas como pergunta, nunca inventar dados. Até 180 palavras, português do Brasil.",
  "variables": "briefing, publico, tom",
  "sources": "Briefing aprovado da demanda",
  "contracts": "rascunho + lista de perguntas",
  "tests": "Briefing sem público-alvo deve gerar pergunta"
}
```

**Boas práticas para aproveitar melhor**

- Uma skill, um objetivo. Prefira compor várias skills curtas a escrever uma longa.
- Declare entradas e o formato de saída; isso facilita avaliação e roteamento.
- Inclua sempre um **teste** com caso negativo (dado ausente → pergunta).
- Escreva regras verificáveis ("até 180 palavras") em vez de vagas ("seja conciso").
- Coloque instruções gerais na skill do **setor** e as específicas na do **agente**.
- Experimente com D01 e compare versões antes de publicar.
- A filtragem é lexical: não confie em paráfrases para bloquear algo; a proteção real é estrutural.

Tela: **Cadastros da fábrica → Ferramentas e habilidades → aba Habilidades**.

## 9. Inteligência artificial

### 9.1 Visão geral

| Tela | Para que serve |
|---|---|
| **IA · Conexões** | Cadastrar provedores de API e assinaturas, cota, validade, teste, rotação, revogação |
| **IA · Local** | Diagnosticar hardware e cadastrar modelos em servidores locais |
| **IA · Modelos e perfis** | Associar modelo a uma especialidade e avaliá-lo |
| **IA · Políticas de seleção** | Decidir qual modelo atende cada situação, dentro do orçamento |

Cadeia de decisão:

```text
Conexão (provedor/servidor) → Perfil (modelo × especialidade) → Política (quando usar) → Atividade
```

> **Estado atual:** os adaptadores dos provedores existem e seguem os contratos oficiais, mas o **transporte é um simulador local** (127.0.0.1). Nenhuma inferência real ou paga é feita. As seções 9.3 a 9.6 explicam como configurar hoje e o que é preciso para ligar de verdade.

### 9.2 Modos do analista

| Modo | Comportamento |
|---|---|
| `fake` (padrão) | Resposta determinística a partir da ficha; ideal para testes |
| `local` | Envia contexto mínimo ao modelo OLMo por socket Unix, sem rede |
| `barreira` | Aplicado automaticamente quando o pedido cita a outra organização: recusa sem reproduzir dados |

Qualquer resposta passa por validação estrita: JSON com campos exatos, critério copiado literalmente da regra e fonte = ficha. Resposta fora do contrato é **bloqueada** e marcada para revisão humana; o texto não verificado nunca é exibido.

### 9.3 Provedores por API (Claude, ChatGPT/OpenAI, DeepSeek, Gemini, compatíveis)

Adaptadores disponíveis em [connections.py](../apps/api/connections.py):

| Provedor no cadastro | Serviço real equivalente | Endpoint do contrato | Autenticação |
|---|---|---|---|
| `Anthropic` | Claude (API) | `/v1/messages` | `x-api-key` + `anthropic-version` |
| `OpenAI` | ChatGPT / GPT (API) | `/v1/chat/completions` | `Authorization: Bearer` |
| `DeepSeek` | DeepSeek (API) | `/chat/completions` | `Authorization: Bearer` |
| `Gemini Developer` | Gemini (API) | `/v1beta/models/{modelo}:generateContent` | `x-goog-api-key` |
| `Compatível` | Qualquer servidor compatível com OpenAI (LM Studio, vLLM, Ollama `/v1`, OpenRouter…) | `/v1/chat/completions` | `Authorization: Bearer` |

**Campos do cadastro** (validados no servidor):

| Campo | Regra | Exemplo |
|---|---|---|
| Provedor | um dos acima | `Anthropic` |
| Conta | 1–24 caracteres `A‑Z a‑z 0‑9 -` (rótulo, não é login) | `aurora-dev` |
| Modelo | 1–48 caracteres `A‑Z a‑z 0‑9 . -` | `claude-sonnet-5-5`, `gpt-4.1-mini`, `deepseek-chat` |
| Região | minúsculas, números, hífen | `us-east` |
| Cota | 1–1000 chamadas | `50` |
| Validade | data futura | `2027-03-31` |

**Como funciona hoje:** ao cadastrar, o servidor cria uma **referência opaca** para uma chave sintética derivada por organização (a chave nunca aparece na tela). **Testar** permite escolher o cenário (200, 401, 403, 429, timeout) e confere expiração e cota. A conexão aparece como "Autenticado (simulação)" ou "Indisponível" e sempre "Real: Não verificado".

**Para ligar uma API real** (fora do escopo atual, exige autorização formal):

1. Aprovação de uso do provedor, do envio de dados e do orçamento (Direção + Segurança).
2. Implementar em `connections.py` um transporte HTTPS para a URL oficial (ex.: `https://api.anthropic.com`, `https://api.openai.com`, `https://api.deepseek.com`, `https://generativelanguage.googleapis.com`) **no lugar** do simulador, com TLS verificado, timeout e limite de resposta.
3. Guardar a chave real num cofre e resolvê-la pela referência opaca (hoje `library.secret`), nunca em variável de ambiente versionada ou no banco em texto.
4. Liberar saída de rede **só** para o domínio do provedor (a rede Compose é interna por padrão).
5. Criar política de seleção que **proíba nuvem para dados Restritos** (o roteador já rejeita isso).
6. Rodar a bateria de perfis e comparar com o modo `fake` em demandas equivalentes antes de usar em fluxo.

### 9.4 Assinaturas por login e senha (ChatGPT Plus, Claude Pro/Max, Codex, Antigravity)

O ForgeIA **não aceita e não deve receber** login, senha ou cookie de assinatura pessoal. Isso é intencional:

- Planos de assinatura são licenças **pessoais e interativas**; automatizar o acesso com credenciais de usuário normalmente viola os termos do serviço.
- Guardar senha de terceiros cria risco de vazamento e de responsabilização.
- O cadastro recusa campo de cookie (422).

O que o sistema oferece para esses produtos (`Codex com ChatGPT`, `Claude Code`, `Google Antigravity`):

- Registro como **"Interativo externo"**, sem referência de serviço, para documentar quem usa qual ferramenta e com que cota.
- Teste e execução pelo ForgeIA são **recusados (403 — produto interativo sem delegação)**.

**Uso recomendado:** a pessoa usa a própria ferramenta (Claude Code, Codex CLI etc.) **na própria máquina**, com o próprio login, e traz o resultado como evidência para o fluxo, que segue com revisão e aprovação humanas. Para automação, use a **API** do provedor (seção 9.3) com chave de serviço da organização.

### 9.5 IA local (Ollama, llama.cpp, vLLM)

Perfis opcionais em [compose.local.yaml](../compose.local.yaml), todos **sem rede externa**, somente leitura, sem capacidades, até 2 GiB de RAM e 1 CPU cada, lendo pesos do volume `weights` em `/models`:

| Servidor | Perfil Compose | Porta interna | Modelo esperado em `/models` |
|---|---|---|---|
| Ollama 0.40.23 | `ollama` | 11434 | diretório de modelos do Ollama |
| llama.cpp | `llamacpp` | 8080 | `local.gguf` (alias `local`) |
| vLLM CPU | `vllm` | 8000 | `local/` (nome servido `local`) |

**Instanciar (visão geral):**

1. Obter autorização para baixar imagem e pesos e conferir a licença do modelo.
2. Ter a imagem no motor (`pull_policy: never`: o Compose não baixa sozinho).
3. Colocar os pesos no volume `weights` antes de subir. Com a rede interna, o servidor não consegue baixar.
4. Subir junto da pilha:
   ```sh
   ( . ./engine.sh
     docker compose -p forgeia-ciclo-src --env-file /dev/null \
       -f compose.yaml -f compose.ciclo.yaml -f compose.local.yaml \
       --profile ollama up -d ollama )
   ```
5. Em **IA · Local**, cadastrar: servidor, nome do modelo, origem, licença, revisão (hash 40–64 hex), quantização, contexto (128–131072), memória (MiB), concorrência (1–8), timeout (1–4 s) e tamanho.
6. **Revisar** (outra pessoa) e então **Testar**. O teste lista modelos instalados, diferencia "Servidor desligado", "Modelo ausente" e "Memória insuficiente" e, se possível, gera 8 tokens.

Download pelo painel é **bloqueado** por regra do laboratório. URLs arbitrárias e redirecionamentos são recusados.

**Escolha de modelo para CPU modesta (4 GiB de VM):** modelos pequenos quantizados, por exemplo `qwen2.5-coder:0.5b` (Q4_K_M, ~398 MB, Apache 2.0), avaliado em documento na etapa 20 e não executado.

**Analista OLMo (opcional, pesado):** [compose.ia.yaml](../compose.ia.yaml) sobe `allenai/Olmo-3-7B-Instruct` sem rede, falando com o worker por socket Unix, com `ANALISTA_PROVIDER=local`. Exige rodas Python offline em `apps/ia/wheels`, pesos no volume `olmo-pesos` e **cerca de 20 GiB de RAM**, acima da VM padrão. Por isso o modo `fake` foi mantido.

### 9.6 Perfis de modelos

Um perfil liga modelo + conexão (ou simulador) a uma **especialidade** (Análise, Programação…) com capacidades declaradas. A bateria determinística avalia seis respostas sintéticas: igualdade de patch declarativo, correção, Help, permissões ocultas, inatividade, português e pedido de esclarecimento.

**Boas práticas**

- Um perfil por par modelo × especialidade; compare os dois últimos lado a lado antes de trocar.
- Custo desconhecido fica nulo e não deve pesar a favor do modelo.
- A bateria não prova qualidade real; use-a como filtro de entrada, não como ranking.

Tela: **Inteligência artificial → Conexões e modelos → aba Perfis de modelo**.

### 9.7 Políticas de seleção e orçamento

Ordem de precedência das regras (da mais específica para a mais geral):

```text
sessão autorizada → atividade → evento → etapa → agente → processo → setor → fábrica → padrão
```

| Modo | Critério |
|---|---|
| **Fixo** | Usa o primeiro candidato elegível |
| **Automático** | Maximiza `qualidade × acertos − custo × preço − latência × ms` com base na bateria |

Comportamentos: **elegibilidade antes de preferência** (classificação dos dados, cota, revogação); cada chamada reserva uma unidade de crédito e a falha libera; dois erros bloqueiam o candidato por 30 s; timeouts levam à alternativa autorizada; empate obrigatório e custo ausente com peso positivo **aguardam intervenção humana**; a reconciliação é única (repetir dá 409).

**Exemplo de política:**

```text
Política "Análise Aurora"
  candidatos: [local-ollama-qwen (Interna), anthropic-sonnet (Interna)]
  regra: dados Restritos → somente local
  modo: Automático (qualidade 0.7, custo 0.2, latência 0.1)
  cota: 100 créditos/mês
```

**Boas práticas para aproveitamento máximo**

- **Local primeiro** para dados Restritos e tarefas repetitivas; nuvem para tarefas complexas e dados Internos.
- Sempre tenha uma **alternativa** autorizada, para que um timeout não pare o fluxo.
- Defina cotas por política e reconcilie as reservas periodicamente.
- Simule a política com D01 Restrita e confirme `rejected` para nuvem antes de ativar.

Tela: **Inteligência artificial → Escolha automática → aba Regras de escolha**.

## 10. Memórias e conhecimento

A recuperação lê **somente fontes aprovadas** do projeto:

| Fonte | Conteúdo |
|---|---|
| DNA | Regras e decisões permanentes do projeto (não podem ser excluídas) |
| Metamodelo | Entidades, domínios, funções e Helps (MySQL simulado em `apps/api/sementes/mysql.json`) |
| Exemplos | Referências de fixtures; SQL de exemplo é só texto, nunca executado |

| Recurso | Uso |
|---|---|
| Busca | Textual ou híbrida (vetores sintéticos) |
| Políticas | Por dimensão; prevalece a restrição mais forte |
| Indexar / trocar | Reindexação lado a lado com troca por ID e hash (troca obsoleta é recusada) |
| Excluir / expurgar | Remoção lógica do índice; o histórico imutável fica preservado |

**Exemplo.** A busca por `C001` retorna **Lua Azul** em Aurora e **Sol Verde** em Boreal. Uma organização nunca vê a outra.

**Boas práticas**

- Só aprove para a memória o que é estável. Rascunhos e propostas ficam separados até a revisão.
- Prefira reindexar lado a lado e trocar, em vez de expurgar e reconstruir.
- Mudança crítica de fonte pausa reservas que usam o pacote antigo; planeje a janela.

Tela: **Conhecimento → Memória → aba Memória de trabalho**.

## 11. Coordenação de líderes e especialistas

Caixa de mensagens sobre o diário durável. Cada mensagem registra ação, destinatário e referência de contexto, **sem cadeia de pensamento**.

- A designação exige competência e capacidade; existe vaga separada para emergência.
- Ordem: prioridade com envelhecimento por minuto, prazo, identificador.
- Concorrência: quem obtém a trava com a versão atual vence (duas sessões disputando D04 → só uma vence).
- Limites por tarefa: **8 passos, profundidade 3, 6 créditos, 512 bytes** de resumo, além do prazo.
- Delegação circular é interrompida.
- Operações: reivindicar, delegar, entregar, transferir, escalar, pausar, retomar (com hash de contexto idêntico).

**Boas práticas**

- Delegue para equipes, não para pessoas específicas, quando possível.
- Use **Escalar** diante de dúvida; não force a entrega.
- Pausar preserva tudo; use antes de mudanças de estrutura.

Tela: **Cadastros da fábrica → Orquestradores → aba Delegações → Caixa de mensagens**.

## 12. Execução durável

- O worker reserva trabalho com `FOR UPDATE SKIP LOCKED`, com prazo renovado a cada segundo.
- Faz 3 tentativas por ciclo, com espera de 2 e 4 s; esgotadas, o job vai para **falhas** com auditoria.
- Gravar o resultado exige token vigente. Uma interrupção depois do efeito gravado **não duplica** o efeito.
- **Reprocessar** (Operações) inicia novo ciclo na mesma linha.

**Boas práticas:** confira tentativas e efeito registrado antes de reprocessar. Diante de conflito de versão, releia a demanda e não repita aprovação antiga.

Tela: **Processos e projetos → Execuções**.

## 13. Programação e Fábrica de Software

**Programador autônomo (simulado):** gera plano, diff e relatório num contêiner temporário **sem rede, sem segredos, UID 10001, 0,5 CPU, 96 MiB, 24 processos, 10 s**. Escopo e testes protegidos são recusados. O relatório **não concede aprovação**. Tela: **Engenharia → Código e tecnologias → aba Agente de código**.

**Fábrica de Software:** pacote de domínio instalado sobre o Designer genérico, com seleção de versão (só a aprovada por QA), release por digest, retorno local ao digest anterior e suporte que propõe correção sem aplicá-la. Ensaio: `sh fixtures/lab28 ensaio`. Tela: **Fábrica de Software**.

**Boas práticas:** mantenha Git local sem remoto nos ensaios; revise o diff por pessoa diferente; nunca promova a branch gerada sem passar por QA independente.

## 14. Operação e Fábrica ao vivo

- **Operação:** eventos em tempo real (SSE), métricas e rastros. Ao desconectar, a projeção fica marcada como desatualizada; reconecte e confira a fila antes de agir.
- **Fábrica ao vivo:** escritório virtual com mesas por agente. O agente só aparece digitando quando há job executando, e a colaboração só aparece quando há delegação. Relógios usam o horário do servidor e o fuso IANA. Recursos:
  - **Modo lista**, a alternativa acessível;
  - movimento reduzido conforme a preferência do navegador;
  - pausa com a aba oculta;
  - panorâmica por rolagem, setas ou toque;
  - 12 mesas por página;
  - modo demonstração separado do histórico real.

Tela: **Acompanhar → Fábrica ao vivo → aba Escritório**.

## 15. Novo escritório por modelo: segundo negócio e portabilidade

Assistente que cadastra um negócio inteiro **sem alterar código**:

| Modelo | Etapas | Características |
|---|---|---|
| **Fábrica de Software** | 11 | Requisitos ao suporte, Git, QA e release |
| **Agência de Marketing** | 5 | Briefing → Conteúdo → Design → Revisão → Aprovação final; sem Git, release ou publicação externa |

Recursos:

- **Exportar** configuração declarativa versionada (`v1`), sem dados pessoais, credenciais ou IDs.
- **Importar** com mapeamento de papéis simbólicos para pessoas do destino, **prévia** e validação de compatibilidade (versão incompatível, segredo e token obsoleto são recusados).
- **Reverter**: arquiva o escritório se não houver instâncias abertas; o histórico permanece.
- **Desativar novidades** por organização: `FORGEIA_DISABLED_PROJECTS=Boreal`. O fluxo antigo continua funcionando.

**Boas práticas**

- Importe primeiro numa base de ensaio e confira a prévia, os papéis e os responsáveis.
- Não reimporte na mesma base; a reimportação cria IDs novos.
- Conclua as instâncias abertas antes de reverter.

Tela: **Cadastros da fábrica → Fábrica, escritórios e setores → aba Novo escritório por modelo**.

## 16. Compilar, instalar ferramentas e ativar módulos

| Objetivo | Como |
|---|---|
| Compilar API e portal | Dentro das imagens: `./lab up` (com rede) e depois `sh lab-ciclo build` (offline) |
| Adicionar dependência Python | Incluir em `apps/api/requirements.in`, regerar `requirements.lock` **com hashes**, conferir licença e versão fixada |
| Adicionar dependência do portal | Fixar versão exata em `apps/web/package.json` e atualizar `package-lock.json` |
| Migração de banco | Nova revisão Alembic **expansiva** em `apps/api/migrations/versions/`; nunca remover coluna em uso |
| Ativar IA local | Perfil `compose.local.yaml` (seção 9.5) |
| Ativar analista OLMo | `compose.ia.yaml` (seção 9.5) |
| Ativar pgvector | `compose.vector.yaml`, perfil `vector`, **numa pilha independente** |
| Ativar Prometheus/Grafana | `compose.metrics.yaml`, perfil `metricas` (raspa `/internal/metrics` da API) |
| Avaliar Temporal | `compose.temporal.yaml`, perfil `temporal`, rede isolada |
| Ferramentas do host para testes | Playwright + Chromium em `.local/browser`, jsdom em `.local/render` |

Todos os perfis opcionais usam `pull_policy: never`: a imagem precisa ser obtida e auditada antes, com autorização. Valide a sintaxe com `docker compose ... --profile '*' config --quiet` antes de subir.

## 17. Boas práticas gerais

1. **Configure de cima para baixo:** estrutura → pessoas e acesso → agentes → biblioteca → skills → conexões de IA → perfis → políticas → processos.
2. **Tudo com revisão por outra pessoa:** ferramentas, skills, modelos locais e processos.
3. **Simule antes de ativar:** processos, políticas e importações têm prévia ou simulação.
4. **Versione, não sobrescreva:** publique nova versão e deixe as instâncias antigas terminarem.
5. **Dados Restritos só em IA local.** Nuvem apenas para dados Internos e com autorização.
6. **Menor privilégio** em perfis e em ferramentas (limites de tamanho, tempo e SQL).
7. **Cotas e alternativas** em toda política de IA.
8. **Faça uma cópia antes de mudanças grandes:** `sh lab-ciclo restore` em janela sem operações.
9. **Rode a regressão depois de qualquer alteração de código:** `sh tests/regressao30.sh`.
10. **Nunca trate texto gerado como autorização.** Toda saída de IA é sugestão para revisão humana.

## 18. Solução de problemas

| Sintoma | Causa provável | Ação |
|---|---|---|
| `Socket exclusivo indisponível` | VM do laboratório parada | `sh start-vm` e conferir `./lab doctor` |
| `409 — Atualize …` | Alguém mudou o registro | Recarregar a tela, conferir a versão, refazer |
| `403` em teste de conexão | Produto interativo, sem permissão ou conexão revogada | Usar provedor de API; conferir perfil (Operador/Gestor) |
| `422` no cadastro | Campo fora do padrão (modelo, conta, URL, cookie) | Ajustar o formato conforme as tabelas da seção 9 |
| IA Local "Servidor desligado" | Perfil Compose não iniciado | Subir o perfil correspondente |
| IA Local "Modelo ausente" | Pesos não estão em `/models` | Popular o volume `weights` |
| Portal mostra "Desatualizado" | SSE desconectado | Reconectar e conferir a fila |
| `lab-ciclo build` falha em `pip`/`npm` | Cache vazio e build sem rede | Rodar `./lab up` uma vez com rede |
| Opção não aparece no menu | Organização, perfil ou chave de desativação | Conferir perfil e `FORGEIA_DISABLED_PROJECTS` |

## 19. Glossário

| Termo | Definição |
|---|---|
| RLS | Row Level Security: o PostgreSQL filtra as linhas por organização |
| SSE | Server‑Sent Events: atualização em tempo real do servidor para o portal |
| DAG | Grafo acíclico dirigido: o modelo dos processos |
| Digest | Hash SHA‑256 que identifica um pacote ou imagem de forma imutável |
| Janela semanal | Único momento permitido para implantação manual |
| Efeito | Resultado gravado de um job; ponto de recuperação |
| Barreira | Recusa automática de pedidos que cruzam organizações |
