# Arquitetura

## Visão geral (etapas 87–118)

```mermaid
flowchart TB
    P[Pessoa] -->|127.0.0.1:4232| W[web · tela e proxy]
    X[Agente externo A2A] -->|credencial própria| W
    W -->|sessão, CSRF e limites| A[api · FastAPI]
    A --> N[evo.py · núcleo dos módulos]
    N --> G[gov116 · autonomia e parada]
    N --> S[sec97 · porta única de saída]
    N --> D[(PostgreSQL 17 · admin_log e tabelas)]
    A --> T[tools67 · executa testes sem rede]
    K[worker] --> D
    O[Operador no terminal] -->|efemero95 e iac99| M[Motor de contêineres local]
    A -->|canal por arquivo, sem rede| O[office66 · documentos e OCR]
    S -.->|só na simulação| C[Contratos locais: GLPI, traces, A2A]
```

A API não tem acesso ao motor de contêineres. Só os comandos do operador têm. Por isso o portal registra o pedido e uma pessoa roda `sh efemero95 sync` ou `sh iac99 apply`.

## Disponibilidade por ambiente

[ambiente.py](../../apps/api/ambiente.py) é a única tabela que diz o que existe em cada ambiente. API, menu e worker leem dela.

- `MODULES` declara os ambientes, o serviço necessário, o motivo e o que falta.
- `TRIALS` e `FIELDS` listam operações e campos de ensaio, recusados fora da simulação.
- `SERVICES` confere se `office66` e `tools67` atendem no canal. A resposta vale por 10 segundos.
- [providers.py](../../apps/api/providers.py) decide quem responde em cada especialidade. Sem provedor apto, o trabalho espera sem gastar tentativa.

Nenhum outro arquivo compara o nome do ambiente, salvo a configuração de início e as sementes. `python3 -B tests/ambiente122.py` confere isso.

## Como um módulo é feito

Cada módulo de `apps/api` declara `AREA`, `view(x)`, `OPS` e `READS` e entra em `evo.MODULES`. A tela é descrita pelo servidor e desenhada por [Evo.jsx](../../apps/web/Evo.jsx). Componentes próprios, como quadro e painel, ficam em [Widgets.jsx](../../apps/web/Widgets.jsx).

`evo.py` cuida de projeto, ambiente, versão, papel, independência e filtro de segredos. O módulo só trata da regra dele.

## Caminho de uma mudança

```mermaid
flowchart LR
    R[Requisito] --> C[Commit ou PR] --> I[Integração contínua]
    I -->|falhou| F[Defeito] --> C
    I -->|passou| Q[Decisão de QA] --> P[Pacote assinado] --> H[Homologação]
    H --> L[Plano autorizado] --> Y[Canário] -->|métricas boas| V[Versão ativa]
    Y -->|limite passado| B[Volta à versão estável]
```

As decisões e os motivos estão em [ADRs](adrs.md). Os estados de cada item estão em [Estados e idempotência](estados.md).

## Conhecimento (etapas 81–86)

```mermaid
flowchart LR
    N[Navegador] -->|127.0.0.1:4232| W[web · proxy e tela]
    W -->|sessão, CSRF e limites| A[api · FastAPI]
    A -->|política por organização| D[(PostgreSQL 17)]
    A -->|leitura restrita| S[(data48 · PostgreSQL de exemplo)]
    A -->|arquivo, sem rede| O[office66 · OCR e documentos]
    A --> T[tools67 · análise técnica]
    A --> M[mcp60 · servidores MCP]
    K[worker] --> D
```

## Fluxo de recuperação

```mermaid
flowchart TD
    P[Pergunta do agente] --> V{Vínculo aprovado?}
    V -->|não| Z[Sem contexto]
    V -->|negado| Z
    V -->|sim| R[Regras obrigatórias por versão e hash]
    R --> B[Busca textual, vetorial ou híbrida]
    B --> C[Confere versão, validade e orçamento]
    C --> E[Provedor local]
    E --> G[Recibo com impressões digitais]
```

## Decisões

| Decisão | Motivo | Consequência |
|---|---|---|
| Representação por termos, sem modelo externo | Não havia autorização para baixar pesos | Não reconhece sinônimos |
| Índice em JSONB, sem extensão vetorial | Volume pequeno e imagem sem pgvector | Até 40 fontes por base |
| Eventos imutáveis no `admin_log` | Auditoria e retorno sem apagar | A leitura projeta o histórico |
| Registro único de módulos em `evo.py` | Evita nova rota e nova tela por área | Telas simples vêm descritas pelo servidor |
| Rota `/api/evo/` com limite de 1,5 MB | O limite geral de 8 KB impedia envio de arquivos | As demais áreas seguem em 8 KB |
| CodeMirror 6 | Licença MIT, acessível por teclado | Entra só na imagem web |
| Tesseract no serviço sem rede | OCR sem enviar arquivo para fora | Confiança é estimativa |

## Dependências do ciclo

| Componente | Versão | Licença |
|---|---|---|
| CodeMirror 6, lang-sql, lang-yaml | conforme [package-lock](../../apps/web/package-lock.json) | MIT |
| Tesseract, dados por, eng e osd | 5.5.0 | Apache-2.0 |
| Leptonica | 1.84.1 | BSD-2 |
| poppler-utils | 25.03 | GPL |
| PyYAML | 6.0.2 | MIT |

As etapas 87–118 não acrescentaram dependência de execução. PDF, OTLP, A2A, GLPI e cálculo de cronograma têm código próprio.

| Base | Versão observada em 25/12/2026 |
|---|---|
| Docker Engine e Compose | 29.5.2 e 5.8.1 |
| PostgreSQL | 17.12 |
| Python e Node nos contêineres | 3.12.16 e 22.24.0 |
| FastAPI, Uvicorn, Pydantic | 0.168.1, 0.57.0, 2.14.4 |
| Alembic, psycopg, OpenTelemetry API | 1.20.1, 3.3.10, 1.46.1 |
| React e Vite | 19.2.4 e 7.3.2 |
