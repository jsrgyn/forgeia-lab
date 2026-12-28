# 15 · Catálogo de ferramentas, regras e integrações

Prompt SHA-256 e2ccbe67b383861183365f8897ba07e925a39abbc5650916813d0975034e5028

## 2026-12-16T23:45:33-03:00 · EM EXECUÇÃO

Conferir contratos, permissões, interface e regressão na pilha isolada.

## 2026-12-16T23:47:28-03:00 · EM CORREÇÃO

Bind de .local/ciclo fora da montagem da VM. API anterior devolveu 404 e Chromium não encontrou Biblioteca. Usar apenas a pasta exclusiva já compartilhada.

## 2026-12-16T23:47:51-03:00 · EM CORREÇÃO

URL bloqueada com 405 sem corpo. Cliente tentou decodificar JSON vazio. Manter asserção do status e tratar corpo ausente.

### Evidência e limites

- apps/api/{library,admin}.py reutilizam admin_log imutável e RLS da 0008. apps/web/{Library,Admin}.jsx, compose.ciclo.yaml, lab-ciclo, tests/{ciclo,ciclo15,vault15}.py e tests/tela15.mjs. Sem alteração de esquema. Chaves sintéticas de 32 bytes em .local/share fora do Git, derivação local por organização e referência opaca. As primeiras cópias não utilizadas em .local/ciclo ficaram preservadas. Não copiar os arquivos para relatórios. Conector interno sem tráfego externo. Limites por tamanho, quantidade, tempo e SQL. Nenhum serviço comercial.
- sh lab-ciclo build, python3 -B tests/ciclo15.py e sh lab-ciclo test vault15. Revisão por Engenharia diferente do autor. Ferramentas reais consultaram o catálogo publicado da Biblioteca e aceitaram Lua Azul, rejeitando 1. Regra tipada recusou expressão. Suspensão preservou vínculo anterior e impediu nova execução direta e via dependência com 409. Revogação impede também uso anterior. Importação e destino arbitrário recusados com 422, URL direta com 405. Rotação mudou referência mantendo digest, clone sem referência. Conferidas 74 entradas de Aurora e zero de Boreal na projeção e auditoria. Busca em memória nas 358 linhas de logs Compose da API e web sem chaves sintéticas brutas, hex ou base64. Não é uma prova sobre formatos desconhecidos.
- node tests/tela15.mjs percorreu cinco abas e abriu o rascunho criado em Chromium. Em 127.0.0.1:4175 escolha Ana → Administração → Biblioteca → Ferramentas. Cadastre e valide, revise como Rui e publique como Ana. Consulte dependentes antes de suspender. Captura .local/ciclo/tela-15.png. Regressão ciclo14.py, access14 e tela14.mjs passou. Reversão por suspensão ou sh lab-ciclo stop sem remover volumes ou chaves.

## 2026-12-16T23:48:49-03:00 · VALIDADA

Biblioteca validada em HTTP, Chromium, execução direta e auditoria. Prosseguir para 16.
