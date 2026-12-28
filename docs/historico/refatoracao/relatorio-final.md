# ForgeIA · ensaio local de 17/12/2026

O desligamento deixou evidências até a etapa 22. A retomada cobriu 23–30. O [índice](progresso.md) preserva as datas, as correções e a dispensa autorizada dos TXT 11 e 12. O laboratório demonstra dois processos com dados inventados. A decisão recomendada é manter o uso restrito ao ensaio.

## Operação e arquitetura

Siga o [manual](manual.md) para iniciar, repetir testes e recuperar a pilha. No terminal da raiz, confira sh lab-ciclo status e abra [o portal](http://127.0.0.1:4175/). Teste primeiro a prévia com Ana e Bia. Para repetir a criação do zero, use sh tests/unidades30.sh.

```text
Chromium → portal React em loopback → API Python
                                      ├ sessão, CSRF, organização, papel e versão
                                      ├ demandas e decisões → eventos no PostgreSQL com RLS
                                      ├ administração → estrutura, modelos e diário por organização
                                      ├ filas → worker → efeitos persistentes e respostas simuladas
                                      └ eventos SSE → atualização das projeções do portal

Git local da fixture → QA em contêiner → evidências de software → leitura pelo portal
Janela sintética → pacote por digest → ponteiro de ensaio → retorno local
```

O assistente cadastra modelos no mesmo núcleo de Processos. O ensaio de software e a janela de pacotes têm evidências próprias. Concluir os nós do modelo não executa uma implantação. Os testes assumem perfis fictícios para exercitar as decisões humanas. A autorização de um operador real permanece pendente.

## Matriz de rastreabilidade

Os testes ficam em tests/. Cada número abre a evidência detalhada com comandos e limitações. A etapa 11 é um diagnóstico histórico. A regressão atual cobre os contratos ainda aplicáveis.

|Etapa|Requisito|Tela ou ponto de consulta|Prova|
|---|---|---|---|
|[11](etapa-11.md)|Linha de base|Demandas e histórico|[Consultas e navegador](base.md), metrics.mjs|
|[12](etapa-12.md)|Migração, seleção e retorno|Versões|check12.py, legacy30.sh, cópia isolada|
|[13](etapa-13.md)|Hierarquia sem ciclos|Estrutura|ciclo13.py, tela-ciclo.mjs|
|[14](etapa-14.md)|Sessão, convite e escopo|Pessoas e acesso|ciclo14.py, tela14.mjs|
|[15](etapa-15.md)|Catálogo e proteção de valores|Biblioteca|vault15.py, tela15.mjs|
|[16](etapa-16.md)|Versões e revisão de skills|Biblioteca|ciclo16.py, tela16.mjs|
|[17](etapa-17.md)|Perfis e identidade Git|Pessoas e agentes|roster17.py, tela17.mjs|
|[18](etapa-18.md)|Conexões simuladas|IA · Conexões|ciclo18.py, tela18.mjs|
|[19](etapa-19.md)|Disponibilidade local|IA · Local|local19.py, tela19.mjs|
|[20](etapa-20.md)|Especialização|IA · Modelos e perfis|ciclo20.py, tela20.mjs|
|[21](etapa-21.md)|Limites e roteamento|IA · Políticas de seleção|ciclo21.py, tela21.mjs|
|[22](etapa-22.md)|DNA e fontes separadas|Conhecimento → Memórias|critical22.py, tela22.mjs|
|[23](etapa-23.md)|Decisão por versão|Processos|ciclo23.py, tela23.mjs|
|[24](etapa-24.md)|Eventos e reconexão|Operação|live24.py, tela24.mjs|
|[25](etapa-25.md)|Retomada sem efeito duplicado|Execução durável|worker25.sh, wait25.py, tela25.mjs|
|[26](etapa-26.md)|Concorrência e delegação|Coordenação|ciclo26.py, tela26.mjs|
|[27](etapa-27.md)|Diff e QA isolado|Programação|sh fixtures/lab27 ensaio, tela27.mjs|
|[28](etapa-28.md)|Seleção, suporte e retorno|Fábrica de Software|sh fixtures/lab28 ensaio, ciclo28.py, tela28.mjs|
|[29](etapa-29.md)|Dois navegadores e transferência|Operação → Fábrica ao vivo|office29.sh, tela29.mjs|
|[30](etapa-30.md)|Portabilidade e isolamento|Nova unidade|unidades30.sh, ciclo30.py, tela30.mjs, off30.py|

## Alcance das integrações

- **Testadas localmente** — Compose, PostgreSQL, políticas de linha, API, fila e worker, eventos SSE, Chromium, Git sem remoto, contêiner de QA, hash e restauração. Uma interrupção após gravar o efeito do job 62 exigiu duas tentativas e deixou um efeito. O ensaio de versão aceitou D01 e barrou D02, D03 e a cópia adulterada.
- **Simuladas** — perfis e assinaturas dos decisores, agentes, respostas dos provedores, perfis de código, vetores sintéticos, metamodelo MySQL, PR, publicação por ponteiro e incidente de suporte. A busca textual e os controles de acesso rodam localmente.
- **Bloqueadas por escopo ou autorização** — inferência real, modelos externos, contas comerciais, repositório remoto, publicação externa e sistemas empresariais. Nenhuma chamada paga.
- **Ausentes do ensaio ativo** — servidor de modelos com pesos, MySQL conectado, pgvector ativo, Temporal, LangGraph, OpenHands, Grafana, Prometheus e identidade corporativa. Validar um arquivo Compose não comprova um serviço ativo. Decisões sobre alternativas e fontes constam nos registros 18–27.

## Recursos, custos e comparação

[Inventário de 89 entradas](inventario.md) obtido com sh tests/inventory30.sh. Inclui variantes opcionais do lock. Conferir licenças transitivas e imagens antes de distribuir. Bases fixadas por digest em compose.yaml e nos Dockerfiles de apps/api e apps/web. Ambiente observado com Docker 29.5.2, Compose 5.4.0, PostgreSQL 17.12, Python 3.12.16 e Node 22.24.0. VM arm64 com 2 CPUs e 4.095.635.456 bytes de memória.

|Amostra pontual durante ensaios|CPU|Memória em MiB|
|---|---:|---:|
|Web|7,72%|50,25|
|API|20,05%|51,93|
|Worker|1,63%|38,88|
|Banco|8,38%|22,37|

Antes das últimas cópias havia 14 volumes e 762,6 MB. Cada repetição isolada ocupa espaço adicional. Não houve medição de energia, tarifa ou custo de pessoal. Créditos internos são sintéticos.

Para D01, compare30.py comparou a referência escrita manualmente e a saída determinística no mesmo escopo. Arquivos idênticos e oito testes independentes aprovados em cada execução. QA em 403 ms e 388 ms respectivamente, uma amostra por caminho. A diferença não demonstra ganho de produtividade. Estudo manual cronometrado, espera humana, retrabalho comparativo, defeitos de campo e IA real ficaram sem medição. As duas organizações exercitam processos diferentes e seus tempos não são comparáveis.

## Decisões antes de um piloto

- Produto e Marketing devem validar os responsáveis, critérios de aceitação, conteúdo permitido e quem pode liberar cada etapa. Selecionar demandas pareadas por complexidade e rotular os casos ambíguos com revisores independentes.
- Engenharia e Segurança devem estabelecer uma revisão versionada recuperável, identidade individual, rotação e recuperação de chaves, retenção do diário, revisão das licenças e autorização de leitura mínima por projeto. O Git principal continua sem revisão inicial.
- QA deve repetir a comparação com tempo humano total, espera, devoluções distintas e defeitos por janela. Validar teclado, contraste, leitor de tela e dispositivos reais. Os ensaios de foco, Enter, movimento reduzido e largura móvel não certificam acessibilidade integral.
- Operações e Suporte devem medir capacidade, energia e tempos de recuperação, definir limites de volumes, custodiar cópias independentes e ensaiar perda total do host. A restauração local não cobre esse desastre.
- Direção deve decidir orçamento e critérios de parada. Só após autorização específica avançar de leitura restrita para sugestões revisadas, PR privado e homologação isolada. Suspender a expansão diante de vazamento ou ação indevida. Nenhuma integração empresarial foi ativada.
