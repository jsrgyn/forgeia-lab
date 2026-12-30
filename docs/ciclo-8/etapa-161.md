# 161 · Memória e conhecimento

- Estado: VALIDADA em 30/12/2026 (UTC−3).
- Base: commit `47e4865`, da [etapa 160](etapa-160.md), branch `forgeia/ciclo-8-143-171`.
- Migração: `0033`. Só acrescenta: extensão `vector`, vetores dos trechos e alcance da memória. O volume do banco é o mesmo.
- Pacote: `pgvector` 0.8.7 (licença PostgreSQL), aprovado na lista única, compilado do código-fonte sobre a imagem atual do banco nos três ambientes.
- **Não testado com o serviço real.** A prova usou o servidor de contrato e o Simulador. As rotas de embeddings de OpenAI, Mistral e Cohere foram lidas na documentação pública.
- **Qualidade da busca com modelo real: não medida.** Os números abaixo medem o caminho, com vetores de ensaio.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Banco | Imagem própria com `pgvector`, extensão e tabelas com RLS forçada | [Dockerfile](../../apps/db/Dockerfile), [conhecimento161.py](../../apps/api/migrations/versions/conhecimento161.py) |
| Memória | Alcance por agente, equipe, setor ou fábrica; confiança, origem, vencimento, correção e esquecimento | [mem107.py](../../apps/api/mem107.py) |
| Agente | Recebe só a memória do próprio alcance, cita a que usou e guarda pela ferramenta `guardar_memoria` | [motor.py](../../apps/api/motor.py), [ferramentas.py](../../apps/api/ferramentas.py) |
| Bases | Busca por palavras e por significado, planilha do Excel, página colada e leitura por documento | [significado.py](../../apps/api/significado.py), [rag81.py](../../apps/api/rag81.py) |
| Conexões | Liberar embeddings exige rota conhecida e pede um vetor de prova | [connections.py](../../apps/api/connections.py) |
| Telas | Memória com ficha e origens, página Por agente e aba Busca por significado | [Memoria.jsx](../../apps/web/Memoria.jsx), [Bases.jsx](../../apps/web/Bases.jsx) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Fato da execução 1 muda a 2, com citação; esquecido, deixa de influenciar | OK em `memoria161`, contra o contrato |
| Matriz de alcance no banco, na API e no contexto enviado ao modelo | OK em `memoria161`. O resultado foi igual nos três, e memória de um setor não apareceu em outro |
| Perguntas com sinônimo, antes e depois | OK no caminho: de 0 para 4 em 4 na simulação e de 0 para 3 em 3 no contrato. **Qualidade com modelo real não medida** |
| Documento removido some da busca, do índice e da memória derivada | OK em `memoria161_sim` |
| Subida, cópia e restauração a partir da versão anterior | OK. `0032` para `0033` com diário preservado, na simulação e na instância. Restauração com 57 e 59 comparações iguais na instância e 59 na simulação |
| `mem107`, `rag81`, `saberes134` e telas de conhecimento | OK, com `rag82`, `tela81`, `tela82`, `tela107` e `tela134` |
| Telas | OK em `tela161`, nas sete larguras, com acessibilidade |

## Decisões

- **Memória é buscada por termos.** Vetores valem para as bases.
- **Curto prazo não é memória guardada.** É o contexto da execução, com resumo, e acaba com ela.
- **Busca exata, sem índice aproximado.** O teto atual é de 40 documentos por 128 trechos, e a busca exata não perde resultado.
- **Prazo.** Memória gravada direto vale 30 dias; a proposta aprovada, 90.
- **Página da internet não é aberta pela plataforma.** A pessoa cola o conteúdo e informa o endereço.
- **Tipos antigos e memória pessoal** seguem aceitos na API, para o que já existia.
- **Documentos da fábrica** continuam em [memories.py](../../apps/api/memories.py), sem perder registro.
- `compose.vector.yaml` cita uma imagem que nunca foi usada e ficou como estava.

## Defeitos achados e corrigidos

- Ao listar quem aprova, a transação ficava com a identidade da última pessoa lida, e a gravação seguinte era recusada pelo banco. Vinha da etapa 159.
- O revisor sugerido podia não ter permissão para decidir.
- Base desativada ainda contava como origem de memória.
- O construtor de imagens ignorava a conferência do pacote baixado. A conferência passou a ser feita por comando próprio.
- `tarefas159_sim` media duas tarefas ao mesmo tempo com outras equipes ocupando as duas vagas da simulação. A prova passou a esperar as vagas. O produto não mudou.
- `motor154` tinha teto de custo justo demais para o contexto novo: passou de 0,0051 para 0,0055.

## Comandos

```sh
. ./engine.sh
sh tests/suite.sh memoria161_sim mem107 rag81 tarefas159_sim equipes160_sim ferramentas158_sim revisao156_sim rls midia155_sim
sh tests/suite.sh host:texto151_sim host:protecao156_sim tela161.mjs tela81.mjs tela82.mjs tela107.mjs tela134.mjs telas129.mjs
python3 -B tests/memoria161.py INSTANCIA
python3 -B tests/docs118.py
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 restore REF
```

Também passaram na instância: `saberes134`, `agentes157`, `ferramentas158`, `protecao156`, `motor154`, `escopos144` e `equipes160`.
