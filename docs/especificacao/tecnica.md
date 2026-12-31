# Especificação técnica

Visão geral de como a plataforma é construída, protegida e medida. O detalhe de cada assunto está na [documentação técnica](../tecnica/README.md). O que o produto faz está na [especificação do produto](produto.md).

## Resumo

- Portal web em uma máquina local, com três ambientes separados.
- Todas as portas ficam em 127.0.0.1.
- Os contêineres rodam em rede interna, sem saída para a internet. A exceção é o serviço de saída, que só alcança destino cadastrado.
- Uma base PostgreSQL por ambiente guarda cadastros, eventos e arquivos.
- Um worker executa o trabalho dos agentes.
- Uso real depende de decisão humana. A produção é apenas ensaiada.

## Arquitetura

```mermaid
flowchart TB
    P[Navegador] -->|127.0.0.1| W[web: tela e proxy]
    X[Sistema de fora com credencial] -->|127.0.0.1| W
    W -->|sessão e limites| A[api: regras e permissões]
    A --> D[(db: PostgreSQL 17)]
    K[worker: trabalho dos agentes] --> D
    G[migrate: esquema] --> D
    A -->|canal sem rede| O[office66: documentos]
    A -->|canal sem rede| T[tools67: verificações]
    A -->|canal sem rede, com recibo| S[saida: cofre e destinos]
    K -->|canal sem rede, com recibo| S
    K -->|canal sem rede| N[navegador dos agentes]
    N -->|túnel por domínio permitido| S
    K -->|canal sem rede| H[montagem: imagem, áudio e vídeo]
    S -->|destino cadastrado| I[Provedor de IA, API, banco, e-mail ou Slack]
    A -.->|só na simulação| E[data48 e mcp60: exemplos]
    R[Pessoa no terminal] --> C[lab32 e recovery38]
    C --> M[Motor de contêineres local]
```

O papel de cada serviço e o caminho de um pedido estão em [Arquitetura](../tecnica/arquitetura.md).

## Ambientes

| Ambiente | Endereço | Dados | Entrada |
|---|---|---|---|
| Simulação | `http://127.0.0.1:4232` | exemplos inventados | escolhe a pessoa, sem senha |
| Homologação | `https://127.0.0.1:4233` | nasce vazia | convite único cria o dono; depois, login e senha |
| Produção local | `https://127.0.0.1:4234` | nasce vazia | as mesmas regras da homologação |

Cada ambiente tem rede, volume, chaves e banco próprios. O banco guarda uma marca de destino, conferida a cada conexão. Um programa ligado ao banco errado para antes de gravar.

Também é possível criar instâncias descartáveis de homologação ou produção para ensaio, em portas próprias. A comparação completa está em [Instalação](../instalacao/README.md).

## Serviços e recursos

| Serviço | Situação | Memória máxima |
|---|---|---|
| `web`, `worker`, `db`, `migrate` | sempre | 384 MB cada |
| `api` | sempre | 384 MB; 768 MB na simulação |
| `saida` | só em homologação e produção | 160 MB |
| `office66` | opcional fora da simulação | 512 MB |
| `tools67` | opcional fora da simulação | 1.024 MB |
| `montagem` | sempre | 640 MB |
| `navegador` | opcional fora da simulação; precisa de 450 MB livres | 768 MB |
| `mcp60` | sempre | 256 MB; 384 MB na simulação |
| `data48` | só na simulação | 192 MB |

- A API usa até 1,5 processador, porque conferir senhas é pesado de propósito. `web`, `worker` e `db` usam até 0,75 cada.
- A API atende três leituras da fábrica inteira por vez. As outras esperam até 5 segundos e, passado o prazo, recebem um aviso para tentar de novo.
- Os contêineres rodam sem usuário administrador, com sistema de arquivos somente leitura e sem privilégios extras.
- Os serviços opcionais exigem imagem pronta e memória livre. Sem isso, o ambiente sobe sem eles.
- Um serviço que cai por erro volta sozinho, até dez vezes.
- A máquina virtual usada é exclusiva, com 2 CPUs, 4 GB de memória e disco de até 60 GB.

## Tecnologias e versões

As versões são fixadas por hash. As imagens são construídas sem rede, a partir de pacotes já conferidos.

| Parte | Componentes |
|---|---|
| API e worker | Python 3.12, FastAPI 0.168.1, Uvicorn 0.57.0, Starlette 1.10.0, Pydantic 2.14.4 |
| Dados | PostgreSQL 17, psycopg 3.3.10, SQLAlchemy 2.1.10, Alembic 1.20.1 |
| Segurança e protocolos | cryptography 51.0.1, PyJWT 2.15.1, mcp 2.4.0, graphql-core 3.2.6, opentelemetry-api 1.46.1 |
| Mídia | Pillow 13.0.0, imageio-ffmpeg 0.8.2 |
| Portal | Node 22, React 19.2.4, Vite 7.3.2 |
| Editores | CodeMirror 6.0.2, Milkdown 7.27.0 |
| Documentos (`office66`) | LibreOffice 25.2.3, Tesseract 5.5.0 em português e inglês, Poppler 25.03, python-docx 1.1.2, openpyxl 3.1.5, pypdf 5.4.0, ReportLab 4.3.1, PyYAML 6.0.2 |
| Verificações (`tools67`) | Chromium 156, playwright-core 1.56.1, esbuild 0.27.7, TypeScript 7.1.2, Jest 30.5.2, React Native 0.89.1, Metro 0.88.2, ShellCheck 0.10.0, SQLFluff 3.3.1, PowerShell 7.7.1, PSScriptAnalyzer 1.25.0, Git 2.47.3 |

A lista completa e exata está nos arquivos de trava: [requirements.lock](../../apps/api/requirements.lock) e [package-lock](../../apps/web/package-lock.json).

## Modelo de dados

- O diário `admin_log` guarda cada mudança como evento. Ele só recebe linhas.
- A fila de demandas guarda um evento por versão, encadeado por hash.
- Pessoas, sessões, trabalhos, fatos dos agentes e arquivos têm tabela própria.
- O texto que precisa ser apagado fica fora do diário. O diário guarda só o hash.
- As migrações só acrescentam. Subir uma versão mantém os cadastros.

Tabelas, diagrama e migrações estão em [Dados, versões e migrações](../tecnica/dados.md).

## Isolamento

- Cada fábrica é separada por políticas de linha no banco, obrigatórias também para a conta da aplicação.
- O alcance por escritório, setor ou agente é aplicado na mesma camada.
- Sem contexto de fábrica e pessoa, a consulta não devolve linha.
- Leitura sem ação de gravação roda em transação somente leitura.

As políticas não protegem contra quem administra o esquema do banco.

## Identidade e sessão

| Assunto | Regra |
|---|---|
| Convite | único por base, cria o dono, vale 24 horas e aceita 10 tentativas |
| Senha | de 12 a 128 caracteres; recusa senha comum e o próprio nome |
| Guarda da senha | resumo scrypt com sal |
| Senha provisória | vale 72 horas e precisa ser trocada na primeira entrada |
| Sessão | termina em 30 minutos sem uso ou 12 horas no total; o dono pode mudar os dois prazos |
| Sessões abertas | até 20 por pessoa |
| Cookie | inacessível a scripts, restrito ao próprio endereço e só por HTTPS em homologação e produção |
| Senha errada | a partir do quinto erro, a espera cresce até 5 minutos |
| Dono sem senha | código de uma hora, gerado no terminal |
| Simulação | escolhe a pessoa, sem senha |

Entradas e senhas erradas ficam registradas por 90 dias. A ordem de conferência de cada pedido está em [Permissões](../tecnica/permissoes.md).

## API e eventos

- O portal usa rotas internas, com sessão e proteção contra pedido falsificado.
- Outros sistemas usam a API pública em `/api/v1`, com REST e GraphQL, e o MCP em `/mcp/`.
- Agentes de fora usam o protocolo A2A.
- Incidentes de fora entram por endereço próprio, com assinatura.
- A fila gera eventos que alimentam avisos e webhooks.

Rotas, limites e códigos estão em [Contratos, eventos e limites](../tecnica/contratos.md).

## Estados

Cada item tem uma sequência fixa de situações. O servidor recusa o que está fora dela. Um comando repetido não repete o efeito.

- [Estados e repetição](../tecnica/estados.md)
- [Transições da fila de demandas](../tecnica/transicoes.md)

## Execução dos agentes

1. Uma pessoa pede o trabalho, ou o processo o cria.
2. O trabalho fixa a ficha e as regras aprovadas, por versão e hash.
3. O worker toma posse por 8 segundos e renova enquanto trabalha.
4. Permissão, regras e parada de emergência são conferidas ao começar e antes de gravar.
5. A entrega é gravada uma vez. A decisão continua com uma pessoa.

| Ambiente | Quem responde |
|---|---|
| Simulação | geradores simulados, para todas as especialidades |
| Homologação e produção, com modelo liberado | o modelo da conexão, no tipo de trabalho para o qual foi liberado |
| Homologação e produção, sem modelo | motor local por regras, só para análise e conhecimento; as demais especialidades esperam |

O motor local copia regras aprovadas e cita a fonte. Ele não é um modelo de linguagem. Um modelo local roda em um servidor do próprio Mac, como o Ollama, e entra como conexão.

Com modelo, o agente trabalha em voltas: consulta fontes, usa ferramentas e escreve. Cada volta é gravada. Se o executor cai, outro continua sem repetir a chamada já respondida.

| Vagas ao mesmo tempo, por padrão | Quantidade |
|---|---|
| Comuns, na instalação inteira | 6; 2 na simulação |
| Para emergência | 1, sempre reservada |
| Por fábrica | 4 |
| Por setor | 3 |
| Por provedor | 4 |

Quem espera uma pessoa, um vídeo ou o lote do provedor devolve a vaga. `sh lab32 workers N` define de 1 a 4 executores. Um trabalho tenta até três vezes.

### Equipes e fluxos

- Uma partida de equipe e uma corrida de fluxo fixam a versão no começo. Mudar o cadastro vale para a próxima.
- Cada tarefa e cada etapa guarda entrada, saída, itens conferidos, custo e quem decidiu.
- Uma aprovação vale só para o conteúdo visto, preso por hash.
- Uma ação fora da plataforma que pode ter acontecido antes de uma queda não se repete sozinha. Uma pessoa confere.

## Armazenamento

| Dado | Onde | Limite |
|---|---|---|
| Cadastros e eventos | PostgreSQL | sem prazo de guarda |
| Arquivos produzidos | PostgreSQL, uma vez por conteúdo | 10 MB por arquivo e 300 MB por fábrica |
| Anexos de pedidos | PostgreSQL | 8 arquivos de até 400 KB, por 180 dias |
| Segredos da instalação | arquivos fora do banco e da cópia | não aparecem em tela nem em registro |
| Chaves de provedor | banco, cifradas | a tela mostra os quatro últimos caracteres; revogar apaga o valor |
| Cópias de segurança | disco da mesma máquina, cifradas | uma pessoa decide quando apagar |

O tipo de um arquivo é reconhecido pelo conteúdo. Executável, macro, extensão trocada e compactado exagerado são recusados.

## Segurança

| Proteção | Como funciona |
|---|---|
| Rede | portas em loopback e rede interna sem saída; só o serviço de saída alcança a internet |
| Navegador | política de conteúdo restrita, sem moldura externa e sem cópia em cache |
| Permissão | perfil, alcance, função e independência, conferidos no servidor e no banco |
| Pedidos demais | limites por sessão, por instância e por tentativa de entrada |
| Conteúdo recebido | arquivo aberto em área isolada; SVG limpo; texto de documento tratado como dado, não como instrução |
| Segredos | chave de provedor cifrada, aberta só pelo serviço de saída; nos outros campos, só referência, e o texto digitado é filtrado antes de gravar |
| Saída de dados | fornecedor, finalidade, classe, parada e gasto conferidos antes do envio |
| Agentes | origem de cada texto marcada, dado pessoal trocado por marcador antes de sair, entrega conferida e ferramenta autorizada a cada chamada |
| Emergência | parada por fábrica, setor, agente, fornecedor ou ferramenta |
| Motor de contêineres | a API não tem acesso |

### Limites conhecidos

- Não há segundo fator.
- Não há login corporativo.
- O portal não envia o cabeçalho HSTS, que obriga o navegador a usar HTTPS.
- O certificado é local, assinado pela própria instalação, e vale 7 dias. O navegador mostra um aviso.
- Um PDF que pede para executar algo não é aberto na tela, só baixado. Objetos comprimidos dentro do PDF não são inspecionados, então o aviso pode não aparecer.
- A credencial da API pública pode valer até 10 minutos depois de a senha da pessoa ser redefinida ou trocada. Para encerrar na hora, bloqueie a pessoa ou revogue a credencial.
- A validação de SQL lê o texto. Ela não substitui a conta somente leitura.
- Quem controlar a API consegue assinar um pedido em nome de uma conexão. Não consegue ler a chave nem mandá-la a outro destino.
- As cópias ficam no mesmo disco do ambiente até alguém levá-las para outro lugar.

## Observabilidade

- Cada pedido tem um identificador, repetido na resposta e no registro.
- Registros e rastros não guardam pergunta, resposta nem segredo.
- **Acompanhar → Monitor de agentes** mostra situação, carga, erro e qualidade.
- **Governança → Trilha de registros** mostra quem fez o quê.
- O estado de cada serviço aparece no portal, para quem entrou.

Onde olhar e por quanto tempo cada dado fica: [Observabilidade e continuidade](../tecnica/observabilidade-continuidade.md).

## Configuração

O ambiente é escolhido por `FORGEIA_ENV`: `simulation`, `staging` ou `production`. O comando `lab32` gera as chaves, confere a configuração e sobe os serviços.

| O que muda | Onde |
|---|---|
| Ambiente, porta e destino | variáveis definidas pelo `lab32`; não edite à mão |
| Chaves e certificado | arquivos em `.local`, criados por ambiente |
| Prazo de sessão | **Minha conta**, em **Regras de entrada da instância**, só para o dono |
| Autonomia, gasto e guarda | telas de **Governança** e **Inteligência artificial** |

Os passos estão em [Instalação](../instalacao/README.md).

## Cópia e restauração

- A cópia é cifrada, assinada e tirada em um único instante do banco.
- A restauração abre um banco isolado, sem rede, e compara as 66 tabelas e as políticas com a origem.
- A chave das cópias, a chave mestra e a chave do cofre ficam fora da cópia. Guarde as três em outro lugar.
- Trocar o banco em uso pela cópia não tem comando pronto.

Comandos: [Operação](../instalacao/operacao.md).

## Desempenho medido

A tabela reúne todas as medidas. Elas valem para uma instância com 507 usuários, 204 agentes, 5.050 demandas, 10.008 execuções e 119 mil registros de atividade, em máquina virtual de 2 CPUs e 4 GB.

| Medida | Valor |
|---|---|
| **Minhas atividades** | 196 ms |
| **Minhas atividades**, com busca | 247 ms |
| **Demandas** | 109 ms |
| **Agentes** | 26 ms |
| **Fábrica, escritórios e setores** | 65 ms |
| **Bases de conhecimento** | 40 ms |
| **Arquivos produzidos** | 31 ms |
| **Monitor de agentes** | 268 ms |
| **Fábrica ao vivo** | 149 ms |
| **Roteiro de implantação** | 54 ms |
| **Usuários** | 29 ms |
| Gravações | 50 a 63 ms |
| Maior espera para gravar enquanto o worker confere os avisos | 93 ms |
| Dez pessoas ao mesmo tempo, metade das respostas | até 1,2 s |
| Dez pessoas ao mesmo tempo, 95% das respostas | até 2 s |
| Memória da API | 185 MiB |
| Memória do banco | 155 MiB |
| Memória do worker | 107 MiB |
| Memória do portal | 29 MiB |
| Tamanho da base | 467 MB |

São medidas do laboratório, não metas. Foram feitas sem agentes trabalhando. Com muitas partidas em curso, as telas ficam mais lentas nesta máquina virtual.

## Testes

| Grupo | Confere |
|---|---|
| Serviço, em Python | regras, permissões, estados, limites e recusas |
| Tela, em navegador real | uso das telas, teclado, larguras e temas |
| Matriz de acesso | milhares de combinações de perfil e operação |
| Listas | nenhuma leitura sem limite |
| Ambientes | nenhuma regra de ambiente fora do lugar único |
| Documentação | links, comandos e nomes de tela |

Os testes ficam em `tests`. `tests/suite.sh` roda o conjunto.

## Decisões principais

| Decisão | Motivo |
|---|---|
| Guardar mudanças como eventos | auditoria e retorno sem apagar |
| Um só banco, também para arquivos e grafo | uma cópia, uma restauração e uma regra de acesso |
| Isolamento por linha no banco | uma falha na aplicação não expõe outra fábrica |
| API sem acesso ao motor de contêineres | uma falha no portal não controla a máquina |
| Um só serviço com internet | nenhum dado sai sem destino cadastrado e decisão registrada |
| Identidade local | homologação e produção precisam de entrada própria |
| Parada e retomada por pessoas diferentes | evita religar por pressa |

O contexto, a consequência e o caminho de volta de cada uma estão em [Decisões de arquitetura](../tecnica/adrs.md).
