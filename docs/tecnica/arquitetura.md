# Arquitetura do conhecimento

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
