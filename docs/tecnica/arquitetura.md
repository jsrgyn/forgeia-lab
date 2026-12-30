# Arquitetura

O desenho dos serviços está na [especificação técnica](../especificacao/tecnica.md#arquitetura). Este documento explica o que cada parte faz e como o código se organiza.

## Serviços

| Serviço | Faz | Rede |
|---|---|---|
| `web` | Entrega a tela e repassa os pedidos à API. É a única porta publicada, sempre em 127.0.0.1 | interna, com porta em loopback |
| `api` | Regras, permissões e gravação. FastAPI | interna |
| `worker` | Executa os trabalhos dos agentes, os afastamentos e os avisos | interna |
| `db` | PostgreSQL 17 | interna |
| `migrate` | Aplica as migrações e termina. Na simulação, também carrega os exemplos | interna |
| `saida` | Cifra as chaves de provedor e leva pedidos aos destinos cadastrados. Só em homologação e produção | própria, com internet; a API o alcança por arquivo de canal |
| `office66` | Converte documentos e lê texto de imagem | nenhuma; atende por arquivo de canal |
| `tools67` | Roda as verificações técnicas e o navegador de teste | nenhuma; atende por arquivo de canal |
| `navegador` | Chromium dos agentes, um pedido por vez, com perfil descartado. Mesma imagem do `tools67` | nenhuma; sai só pela passagem de `saida` |
| `mcp60` | Servidores MCP locais, sem rede, sem banco e sem segredo. Os de exemplo só na simulação | interna |
| `data48` | Banco de exemplo para leitura, só na simulação | interna |

`office66`, `tools67` e `navegador` são opcionais fora da simulação. Sem a imagem ou sem memória livre, o ambiente sobe sem eles e a tela diz o que falta.

A rede interna não tem saída para a internet. `saida` fica em outra rede e não alcança o banco nem a API.

### Como um pedido sai

1. O módulo chama `sec97.egress`, que confere fornecedor, finalidade, classe, termos, parada e gasto.
2. Se tudo permite, a API assina um recibo. Ele vale uma vez, por até 60 segundos, e fixa fábrica, conexão, versão da chave, destino, caminho e o hash do conteúdo.
3. Depois de confirmar a transação, [cofre.py](../../apps/api/cofre.py) manda o recibo, o conteúdo e o valor ainda cifrado pelo canal.
4. [saida.py](../../apps/api/saida.py) confere o recibo e o destino, resolve o nome, recusa endereço interno, confere o certificado, abre a chave e envia.
5. A resposta volta em partes, na hora. Se trouxer a própria chave, ela é apagada do texto.

| Limite | Valor |
|---|---|
| Pedido | 8 MB |
| Resposta | 32 MB |
| Conexão, silêncio e total | 10 s, 120 s e 300 s |
| Pedidos ao mesmo tempo | 4 por destino, 12 no total |

E-mail (SMTP e IMAP), PostgreSQL e a escuta do Slack usam o mesmo recibo, com protocolo próprio em [correio.py](../../apps/api/correio.py), [banco.py](../../apps/api/banco.py) e [passagem.py](../../apps/api/passagem.py). O navegador recebe um túnel cifrado por domínio, só na porta 443, que fecha com a sessão, o desligamento ou a parada.

Redirecionamento e resposta comprimida são recusados. O registro do serviço traz destino, tamanho, tempo, situação e hash, nunca o conteúdo.

A API não tem acesso ao motor de contêineres. Quando um pedido depende dele, o portal registra e uma pessoa roda o comando no terminal, como `sh efemero95 sync` ou `sh iac99 apply ID`.

## Caminho de um pedido

1. O navegador envia o pedido ao `web`, com o cookie da sessão e o cabeçalho `X-CSRF`.
2. O `web` confere a origem, o caminho e o tamanho. Caminho fora da lista não passa.
3. A API confere sessão, fábrica, perfil e alcance.
4. A transação recebe a fábrica, a pessoa e o alcance. O banco aplica as políticas de linha.
5. O módulo aplica a própria regra, com versão esperada.
6. O evento entra no diário, na mesma transação da mudança.

A ordem completa das conferências está em [Permissões](permissoes.md#ordem-de-decisão).

## Disponibilidade por ambiente

[ambiente.py](../../apps/api/ambiente.py) é a única tabela que diz o que existe em cada ambiente. API, menu e worker leem dela.

- `MODULES` declara os ambientes, o serviço necessário, o motivo e o que falta.
- `TRIALS` e `FIELDS` listam operações e campos de ensaio, recusados fora da simulação.
- `SERVICES` confere se `office66`, `tools67`, `navegador` e `saida` respondem. A resposta vale por 10 segundos.
- [providers.py](../../apps/api/providers.py) decide quem responde em cada especialidade. Sem provedor apto, o trabalho espera sem gastar tentativa.

Nenhum outro arquivo compara o nome do ambiente, salvo a configuração de início e as sementes. `tests/ambiente122.py` confere isso.

## Como um módulo é feito

Cada módulo declara `AREA`, `view(x)`, `OPS` e `READS` e entra em `evo.MODULES`. O servidor descreve a tela e [Evo.jsx](../../apps/web/Evo.jsx) a desenha. Partes especiais, como quadro e painel, ficam em [Widgets.jsx](../../apps/web/Widgets.jsx).

`evo.py` cuida de fábrica, ambiente, versão, papel, independência e filtro de segredos. O módulo trata só da regra dele.

As telas de cadastro têm código próprio no navegador e seguem um padrão único: lista paginada, detalhe, formulário e situação.

O menu vem de [telas.json](../../apps/web/telas.json). Cada parte de uma tela aponta para um módulo.

## Execução dos agentes

O worker pega o trabalho por posse com prazo. Se ele cai, a posse vence e outro assume. A gravação do resultado exige a posse vigente. As regras de fila estão em [Estados e repetição](estados.md#trabalhos-dos-agentes).

## Resposta com fonte

```mermaid
flowchart TD
    P[Pergunta do agente] --> V{Vínculo em vigor?}
    V -->|não| Z[Sem contexto]
    V -->|sim| R[Regras obrigatórias por versão e hash]
    R --> B[Busca textual, vetorial ou híbrida]
    B --> C[Confere versão, validade e tamanho]
    C --> E[Provedor]
    E --> G[Recibo com as fontes usadas]
```

Sem um modelo do tipo Embeddings, a busca vetorial usa uma representação local por termos, que não reconhece sinônimos. Com ele, a busca por significado guarda os vetores no próprio PostgreSQL, com `pgvector`.

## Caminho de uma mudança de software

```mermaid
flowchart LR
    R[Requisito] --> C[Mudança de código] --> I[Integração contínua]
    I -->|falhou| F[Defeito] --> C
    I -->|passou| Q[Decisão de outra pessoa] --> P[Pacote assinado] --> H[Homologação]
    H --> L[Plano autorizado] --> Y[Canário] -->|métricas boas| V[Versão ativa]
    Y -->|limite passado| B[Volta à versão estável]
```

O portal registra e controla esse caminho. Ele não implanta em servidor real.

## Saída de dados

Agentes de fora, GLPI, Google Workspace, conversas com modelo e envio de rastros passam por `sec97.egress`. A função confere fornecedor aprovado, finalidade, classe do dado, parada de emergência e limite de gasto. Também retira segredo e dado pessoal do conteúdo.

As chamadas a provedores de IA e a **Sistemas externos** saem só pelo serviço `saida`, com um bilhete de uso único gravado pela API. O serviço lê a credencial no cofre, confere nome, endereço, certificado, método e caminho, e apaga da resposta toda forma da credencial. A chamada para quando o sistema é desligado. PostgreSQL usa o mesmo caminho, com `verify-full`.

A Central de APIs, que é um ensaio, e os webhooks têm conferência própria: lista de destinos permitidos e parada de emergência.

O que não passa pelo serviço `saida`, como Google Workspace, agentes de fora e envio de rastros, falha no laboratório mesmo depois de autorizado: a rede interna não tem saída.

As versões dos componentes estão na [especificação técnica](../especificacao/tecnica.md#tecnologias-e-versões).
