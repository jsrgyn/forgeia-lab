# 49 — Design, UX, UI e usabilidade

Base da8290eb135bf42004a638ad7b02b70a739ab51d. Hash do roteiro no índice. design49.py integra admin.py, roster.py e backlog.py. Design.jsx entra em Administração. agents.py ganhou as funções Designer, Pesquisa UX, UI e Acessibilidade, vinculadas a Produto e Qualidade, sem novas especialidades de fila. Histórico no diário administrativo com RLS. Sem migração ou serviço externo.

## Requisitos e situação

| Requisito | Situação | Evidência |
|---|---|---|
| Perfis de designer, pesquisa UX, UI e acessibilidade | Implementado. Cadastro em Pessoas e agentes, listagem e limites em Design e UX | design49.py, tela |
| Fluxo briefing → jornada → wireframe → mockup → protótipo → revisão de usabilidade → aprovação → entrega | Implementado com ordem verificada no servidor | design49.py, tela49.mjs |
| Estados de vazio e erro | Obrigatórios no wireframe, exibidos no protótipo | tela49.mjs, captura .local/tmp/tela49-erro.png |
| Tokens de design | Formato W3C Design Tokens (cor, dimensão, fonte, número) | design49.py |
| Imagens autorizadas e SVG sanitizado | PNG com assinatura e dimensões verificadas, licença obrigatória. SVG sem DTD, scripts, eventos, links externos e estilos | design49.py |
| Especificação responsiva | Pontos 320, 390, 768, 1024 e 1280 | design49.py |
| Autoria, versão, origem e acessibilidade | Cada ativo guarda versão, hash SHA-256, ferramenta, origem, licença, autor e texto alternativo. Revisão cita critérios WCAG 2.2 | design49.py |
| Revisão automática separada de teste com pessoas | Revisão automática heurística por Autoria. Teste com pessoas registrado pela Qualidade, com participantes e consentimento | tela e API |
| Aprovação e entrega | Produto aprova, diferente da autoria. Engenharia recebe pacote com hash. Nova versão invalida aprovação | design49.py |
| Sem publicação externa automática | Nenhuma operação envia dados. Pacote registra “Nenhuma publicação externa” | design49.py |

## Adaptadores

| Ferramenta | Nível | Fonte oficial | Condição para ativação |
|---|---|---|---|
| Figma | Contrato local, integração externa não verificada. Projeção de GET /v1/files e montagem de GET /v1/images | https://developers.figma.com/docs/rest-api/ | OAuth ou token de leitura, aprovação do responsável. Variáveis locais dependem do plano Enterprise |
| Canva | Contrato local, integração externa não verificada. Projeção de GET /rest/v1/designs e montagem de POST /rest/v1/exports | https://www.canva.dev/docs/connect/ | Integração registrada, OAuth com PKCE, revisão da Canva para uso público |
| Sketch | Intercâmbio por arquivo (SVG, PNG, tokens JSON). Arquivo .sketch não processado | https://www.sketch.com/docs/ | Nenhuma conta. Exportar no aplicativo |
| Lunacy | Intercâmbio por arquivo. Sem API pública identificada | https://icons8.com/lunacy | Nenhuma conta |
| Framer | Link ou plugin oficial. API de servidor não verificada nesta etapa | https://www.framer.com/developers/ | Verificar API oficial antes de qualquer adaptador |
| Ferramentas de mockup | Intercâmbio por arquivo com licença declarada | https://www.w3.org/TR/SVG2/ | Licença Própria, Licenciada ou Domínio público |

Os limites aparecem na tela em Ferramentas e limites.

## Uso

1. Preparar conforme 43. Executar `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up` e `FORGEIA_ENV=simulation sh lab32 portal`. Em 127.0.0.1 porta 4232 selecionar Ana → Administração → Pessoas e agentes para cadastrar agentes com as funções de design, se desejado.
2. Selecionar Lia → Administração → Design e UX. Preencher Novo briefing (título, objetivo, público, restrições e demanda opcional) e Criar briefing.
3. Em Editar etapas, salvar jornada com ao menos três passos, wireframe com estados principal, vazio e erro, importar tokens JSON W3C, importar SVG ou PNG com ferramenta de origem, origem, licença e texto alternativo, salvar pontos de quebra e Gerar protótipo local. As abas principal, vazio e erro exibem o protótipo.
4. Executar revisão automática. Reprovações mostram o critério WCAG. Corrigir tokens e repetir.
5. Como Carla registrar teste com pessoas (participantes, tarefas, achados e consentimento). Como Ana aprovar com motivo. Como Rui Receber entrega para desenvolvimento. Em Boreal usar Eva, Ivo, Bia e Bruno.
6. Para desfazer, importar nova versão do ativo ou dos tokens. A aprovação, a revisão e o teste com pessoas são invalidados e o fluxo volta a Protótipo. Para voltar o software restaurar código e imagens da 48 e preservar o diário.

## Testes

Com `. ./engine.sh`, `docker exec -i forgeia33-simulation-api-1 python - < tests/design49.py` passou em simulação e homologação: SVG com 4 remoções, DTD recusado, PNG, tokens, contraste, projeções Figma e Canva, reprovação automática por contraste 4.48:1, teste com pessoas, separação de papéis, aprovação invalidada por nova versão do ativo e isolamento Boreal, em transação revertida.

`node tests/tela49.mjs` em 390 px percorreu briefing a entrega com Lia, Carla, Ana e Rui. A primeira conferência visual mostrou a mensagem de erro do protótipo com a cor global de alerta sobre fundo branco, baixo contraste. Corrigido aplicando a cor do token e acrescentada asserção da cor computada. Os registros de UI permanecem no diário da simulação.

Regressão aprovada com rls.py, connectors39.py, databases48.py, editor47.py, tela48.mjs, tela34.mjs, tela32.mjs, metrics.mjs e profiles32.py nos três perfis.

## Restrições

Revisão automática verifica somente a especificação declarada. Não mede o protótipo renderizado nem substitui pessoas. O teste com pessoas é declarado pela Qualidade e não foi realizado com participantes reais neste laboratório. Nenhuma conta Figma ou Canva usada.
