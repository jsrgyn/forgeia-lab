# Inventário das telas

Gerado por `python3 -B tests/inventario119.py telas --volume`. Operações e perfis são lidos do código do servidor. **Cria**, **altera** e **inativa** vêm do verbo da operação; confira o módulo antes de decidir o destino. "Volume" conta eventos da área na simulação. "Quem pode" lista permissões e funções exigidas em algum ponto do módulo.

| Módulo | Arquivo | Lista | Cria | Altera | Inativa | Outras | Quem pode | Perfis | Volume | Telas de teste |
|---|---|---|---|---|---|---|---|---|---|---|
| Biblioteca de personas | `personas88.py` | sim | grant, install | approve, assign, change | — | check, consult, evidence, exercise, gold, gold_approve, revise | Autoria, Autorizar ferramenta, Editar, Engenharia, Executar, Gerenciar modelo, Operações, Produto, QA | todos | 1119 | tela88.mjs |
| Central de atendimento | `support89.py` | sim | open, propose, setup | transfer | close | agent, authorize, diagnose, note, queue, reopen, resolve | Editar, Engenharia, Executar, Ler, Operações, Produto | todos, ensaio só na simulação | 573 | tela114.mjs, tela89.mjs, tutoriais118.mjs |
| Segurança e operação | `ops90.py` | sim | plan, report | review | — | authorize, capability, result | Editar, Engenharia, Operações, QA, approver | todos | 18 | — |
| Engenharia e tecnologias | `eng91.py` | sim | project, stack | adr_decide | — | adr, build, external, ready | Editar, Engenharia, Executar, QA | todos | 65 | — |
| Produto e planejamento | `plan92.py` | sim | new_plan, save_item | move | archive | actual, baseline, breakdown, compare, deviation, export, flow, flow_diff, load +3 | Editar, Produto | todos | 387 | tela92.mjs, tutoriais118.mjs |
| Integração e entrega contínuas | `ci93.py` | sim | project | activate, decide, sign | cancel | candidate, contract, detail, download, event, fixture, preview, push, receive | Editar, Executar, Operações, Produto, QA | todos, ensaio só na simulação | 1692 | tela94.mjs, tutoriais118.mjs |
| Pipelines | `pipe94.py` | sim | — | publish, restore | — | compare, export, normalize, simulate, visual, yaml | Editar, Engenharia, QA | todos | 82 | tela94.mjs, tutoriais118.mjs |
| Ambientes temporários | `env95.py` | sim | request | — | end, expire | renew | Executar, Operações, QA | todos, ensaio só na simulação | 166 | tela94.mjs, tutoriais118.mjs |
| Central de qualidade | `qual96.py` | sim | case, report, requirement | decide | — | check, fix, from_ci, load, retest, triage, web | Autoria, Editar, Engenharia, Produto, QA | todos | 394 | — |
| Segurança e privacidade | `sec97.py` | sim | grant, term, vendor, vendor_decide | exception_decide, review, rotate, sign, subject_decide | — | certificate, check, exception, marker, processing, sbom, scan, secret, subject +2 | Autorizar ferramenta, Editar, Engenharia, Executar, Operações, Produto, QA | todos | 905 | tutoriais118.mjs |
| Artefatos e versões | `art98.py` | sim | upload | promote | archive | compare, contract, download, from_ci, protect, readers | Editar, Executar, Operações, Produto, QA | todos | 110 | — |
| Infraestrutura | `iac99.py` | sim | plan, resource | change | — | advise, authorize, external, manifest | Aprovar entrega, Editar, Operações | todos | 140 | tela99.mjs, tutoriais118.mjs |
| Publicações | `dep100.py` | sim | prepare | edit, set_policy | pause | advance, ai_next, ai_release, ai_revert, authorize, compare, flag, flag_test, revert +1 | Aprovar entrega, Editar, Executar, Operações, QA | todos, ensaio só na simulação | 4227 | tutoriais118.mjs |
| Incidentes e problemas | `glpi101.py` | sim | connection, postmortem | mapping, review, sign_event | — | analyse, deliver, demand, duplicate, event, finish, fix, history, logs +18 | Autoria, Editar, Engenharia, Operações, Produto, QA, Usar conexão | todos, ensaio só na simulação | 919 | tela101.mjs, tutoriais118.mjs |
| Prazos, serviços e mudanças | `sla102.py` | sim | agreement, agreement_decide, calendar | bind, change, change_decide, model_decide, resume | pause | absent, adopt, after, check, execute, handover, impact, item, model +7 | Aprovar entrega, Engenharia, Operações, Produto, QA | todos | 409 | tela101.mjs |
| Observabilidade de IA | `obs103.py` | sim | collector, objective, policy, source, tariff | — | — | compare, destination, detail, evaluate, follow, probe, resend, switch, trial +1 | Editar, Engenharia, Operações, Produto, QA, Usar conexão | todos, ensaio só na simulação | 19080 | tela103.mjs, tutoriais118.mjs |
| Avaliações de IA | `aval105.py` | sim | promptfoo, promptfoo_config, suite, suite_review | — | — | candidate, difference, evaluate, human, ragas | Autoria, Engenharia, Produto, QA | todos, ensaio só na simulação | 408 | tela104.mjs, tutoriais118.mjs |
| Engenharia de prompts | `prompt104.py` | sim | prompt | approve, assignment, promote, rollback, version | revoke | ab, check, diff, evaluate, reveal, use, vote | Aprovar entrega, Autoria, Editar, Engenharia, Operações, Produto, QA, Usar conexão | todos | 354 | tela104.mjs, tutoriais118.mjs |
| Comparação e roteamento | `comp106.py` | sim | ask, profile, profile_decide | — | — | choose, compare, outage | Engenharia, Operações, Produto, QA, Usar conexão | todos, ensaio só na simulação | 472 | tela104.mjs |
| Memória e provas | `mem107.py` | sim | ask, propose | manual_review, review | forget | conflict, contest, manual, manual_erase, readers, recall, regime, reopen, settle | Editar, Engenharia, Ler, Operações, Produto, QA, Usar conexão | todos, ensaio só na simulação | 188 | tela107.mjs, tutoriais118.mjs |
| Grafo de conhecimento | `graph108.py` | sim | collect, link, load_file | — | unlink | cycles, neighbors, route | Engenharia, Produto, QA | todos | 779 | tela108.mjs |
| Impacto no ERP | `impact109.py` | sim | propose, register | accept, decide | — | compare | Editar, Engenharia, Produto, QA | todos | 97 | tela109.mjs |
| Conversas | `chat110.py` | sim | ask_help, create, invite, post | decide, transfer, validate | close, leave, remove | agent, attachment, choose, minutes, minutes_ok, options, seen, take, vote | Editar, Engenharia, Operações, Produto, QA | todos | 532 | tela110.mjs, tela116.mjs |
| Agentes externos (A2A) | `a2a111.py` | sim | register | answer, approve | cancel, revoke_in | delegate, discover, partner_in, refresh, release, resend | Engenharia, Executar, Operações, Produto | todos, ensaio só na simulação | 360 | tela111.mjs |
| Custos e orçamento | `fin112.py` | sim | limit, report, tariff | — | purge, unlimit | cache_policy, compare, lose, release, reserve, settle | Operações, Produto, Usar conexão | todos | 275 | tela112.mjs, tutoriais118.mjs |
| Métricas e capacidade | `metr113.py` | sim | — | — | — | compare, quality, quick, trace | Autoria, Engenharia, Ler, Operações, Produto | todos | 0 | tela113.mjs |
| Relatórios e painéis | `bi113.py` | sim | save_report, submit | publish, qa, rollback | unschedule | copy_report, deliver, drill, export, models, panel_add, panel_move, panel_save, preview +3 | Editar, Exportar, Ler, Operações, Produto, QA | todos, ensaio só na simulação | 338 | tela113.mjs, tutoriais118.mjs |
| Portal do solicitante | `portal114.py` | sim | ask | answer | remove | attach, confirm, download, question, rate, read, reopen, search | Engenharia, Ler, Operações | todos | 14 | tela114.mjs, tutoriais118.mjs |
| Catálogo de recursos | `cat115.py` | sim | — | activate, publish, review, rollback | retire, revoke | compare, export, preview, running, search | Editar, Engenharia, Estrutura, Exportar, Gerenciar modelo, QA | todos | 325 | tela115.mjs |
| Governança e emergência | `gov116.py` | sim | policy, policy_decide, request | approve, except_decide, resume | suspend | except_, impact, reconcile, simulate | Engenharia, Executar, Operações, Produto, QA | todos | 164 | tela116.mjs |
| Transferência de conhecimento | `transfer86.py` | sim | import | — | — | export, preview | Exportar | todos | 63 | tela86.mjs |
| Biblioteca SQL | `sql85.py` | sim | grant, open, plan, save | approve, validate | cancel | document, export, format, index, markdown, metadata, result, run, sample +2 | Autorizar ferramenta, Editar, Engenharia, Executar, Exportar, Operações, QA, Usar conexão | todos | 300 | tela85.mjs |
| Integrações · Google Workspace | `google83.py` | sim | grant, register | activate, assign | revoke | authorize, callback, disconnect, effective, index, invoke, sync, test, unassign | Aprovar entrega, Autorizar ferramenta, Gerenciar modelo, Ler | todos, ensaio só na simulação | 323 | tela83c.mjs |
| Biblioteca de arquivos | `library83.py` | sim | openapi, tools | approve-ocr | — | export-landing, inspect, landing, legacy, ocr, xml | Aprovar entrega, Ler, Usar conexão | simulação, homologação | 285 | tela83b.mjs |
| Personalidades e especializações | `profiles83.py` | sim | create, import, level | activate, assign, clone, edit | archive | card, evaluate, export, inactivate, route, seed | Gerenciar modelo, Ler | simulação, homologação | 627 | tela83.mjs, tela84.mjs, tela85.mjs |
| Conhecimento e RAG | `bindings82.py` | sim | propose | approve, bind, publish | revoke | try | Aprovar entrega, Gerenciar modelo, Ler | simulação | 555 | tela82.mjs |
| Conhecimento · RAG | `rag81.py` | sim | ingest, wizard | dimension, provider, reindex, rollback | disable, remove | rate, search | Gerenciar modelo, Ler, Usar conexão | simulação | 1275 | tela81.mjs |
| Interoperabilidade | `interop78.py` | sim | import | — | — | export | Editar, Exportar, Ler | simulação, homologação | 21 | tela-area.mjs |
| Kit de Direção | `ceo77.py` | sim | plan | decide | — | — | — | simulação | 8 | — |
| Kit Jurídico | `legal76.py` | sim | — | approve, review | — | check, files | — | simulação | 20 | tela-area.mjs |
| Kit de Operações | `ops75.py` | sim | open, report | approve | — | communicate, execute, files | — | simulação | 23 | — |
| Kit de Finanças | `finance74.py` | sim | — | — | close | files | — | simulação | 10 | — |
| Kit de Dados | `data73.py` | sim | — | — | — | analyze | Usar conexão | simulação | 30 | — |
| Kit de Vendas | `sales72.py` | sim | — | approve, review | revoke | files, follow, lead, lose, proposal, qualify, win | — | simulação | 37 | — |
| Kit de Social & Conteúdo | `social71.py` | sim | agents, setup | approve, review | — | enroll, evaluate, files, generate, linguistic, pauta, produce, schedule, tick +1 | Autoria, Editar, Estrutura, Executar, Ler, Operações, Produto, QA | simulação | 182 | arquivos71.mjs, tela71.mjs |
| Kit de Marketing | `marketing70.py` | sim | agents, briefing, setup | approve, review | — | ads46, ethics, evaluate, files, generate | Autoria, Editar, Estrutura, Executar, Ler, Produto, QA | simulação | 129 | tela70.mjs |
| Kit de Design | `design69.py` | sim | agents, briefing, setup | approve, review | — | apply_theme, audit_html, canva, evaluate, files, generate, guide, handoff49, reset_theme +2 | Autoria, Editar, Estrutura, Executar, Ler, Produto, QA | simulação | 160 | tela69.mjs |
| Kit de Programação | `devkit68.py` | sim | agents, setup | approve_plan, qa, review | — | context7, demand, docs, evaluate, implement, memory_approve, memory_forget, memory_propose, memory_search +2 | Editar, Engenharia, Estrutura, Executar, Ler, QA | simulação | 256 | tela68.mjs |
| Ferramentas técnicas | `tech67.py` | sim | register | — | — | agent, lint | Editar, Executar, Ler | simulação | 2738 | tela67.mjs |
| Documentos locais | `documents66.py` | sim | — | approve | — | download, generate, inspect, template | Aprovar entrega, Editar, Editar skill, Exportar, Ler | simulação | 378 | tela66.mjs |
| Áudio local | `audio65.py` | sim | submit | approve, resume | cancel | contracts, download, video | Aprovar entrega, Executar, Exportar, Ler | simulação | 33 | tela65.mjs |
| Vídeo local | `video64.py` | sim | submit | approve, resume | cancel | download, preview | Aprovar entrega, Executar, Exportar, Ler | simulação | 288 | tela64.mjs |
| Estúdio de imagem | `image63.py` | sim | create | approve, edit | — | apply, contracts, export, preview, redimensionar, variar | Aprovar entrega, Editar, Exportar, Ler | todos | 393 | tela63.mjs |
| Revisão de texto | `text62.py` | sim | — | decide, review | — | guide, rewrite | Editar, Editar skill, Ler | simulação | 136 | tela62.mjs |
| Gateway de IA | `gateway61.py` | sim | register, submit | approve, resume | cancel | export, toggle | Aprovar entrega, Exportar, Gerenciar modelo, Ler, Usar conexão | simulação | 552 | tela61.mjs |
| Central MCP | `central60.py` | sim | create | change, review | revoke | build, call, discover, generate | Autorizar ferramenta, Editar, Ler, Usar conexão | simulação | 266 | tela60.mjs |
| Central de APIs | `api59.py` | sim | create, import | activate, edit, resume | revoke, suspend | call, flag, generate, inspect, pkce_finish, pkce_start, test, vault_add, vault_revoke | Acesso, Autorizar ferramenta, Editar, Ler, Usar conexão | todos, ensaio só na simulação | 1192 | tela59.mjs |
| Personas e kits | `kits57.py` | sim | create, submit | activate, approve, assign, edit, rollback | revoke, suspend | compare, flag, migrate, simulate, unassign | Acesso, Aprovar entrega, Autorizar ferramenta, Editar, Estrutura, Ler | todos, ensaio só na simulação | 5263 | tela57.mjs |
| Orquestração | `orch58.py` | sim | request | approve_plan, resume, review | cancel, pause | delegate, final, flag, reprocess, return_plan, tick | Acesso, Aprovar entrega, Editar, Executar, Ler | todos, ensaio só na simulação | 971 | tela58.mjs, tela79.mjs |
| Runtimes e formatos | `runtimes53.py` | sim | report | assign, validate | — | declare | Editar, Engenharia, Ler, QA | simulação, homologação | 21 | tela53.mjs |
| Analistas e BI | `bi52.py` | sim | report | review | — | ai, bi, compute, consent, export | Autoria, Engenharia, Operações, Produto, QA, Usar conexão | simulação, homologação | 61 | tela52.mjs |
| Suporte e logs | `support51.py` | sim | — | — | purge | analyze, authorize, export, inject, otlp, query | Aprovar entrega, Autoria, Operações, Usar conexão | simulação, homologação | 414 | tela51.mjs |
| QA e evidências | `qa50.py` | sim | case, grant, import | signoff | — | contract, fix, retest | Autoria, Autorizar ferramenta, Editar, Engenharia, Ler, QA | simulação, homologação | 189 | tela50.mjs |
| Design e UX | `design49.py` | sim | create | approve, review | — | asset, contract, deliver, journey, prototype, responsive, tokens, usability, wireframe | Autoria, Editar, Engenharia, Ler, Produto, QA | simulação, homologação | 385 | tela49.mjs |
| Bancos de dados | `databases48.py` | sim | register | — | revoke | metadata, query, test | Autorizar ferramenta, Usar conexão | simulação, homologação | 177 | tela48.mjs, tela52.mjs, tela85.mjs |
| Serviços e Git | `adapters46.py` | sim | link | — | — | browse, comment, resolve, sync | Autoria, Editar, Usar conexão | simulação, homologação | 0 | tela46.mjs |
| Notificações | `notify45.py` | sim | save | — | — | process, read | Ler | simulação, homologação | 105 | tela45.mjs |
| E-mail | `mail44.py` | sim | — | — | disable | account, deliver, forward, model, preview, receive, renew, route, test | Usar conexão | simulação, homologação | 26 | tela44.mjs |
| Entrada de incidentes | `inbox42.py` | sim | register | — | revoke | events, manual, queue, status, triage | Editar | simulação, homologação | 389 | tela42.mjs |
| Webhooks de saída | `webhooks41.py` | sim | — | rotate | pause | dispatch, retry, subscribe, test | Usar conexão | simulação, homologação | 828 | tela41.mjs |
| Clientes da API | `service40.py` | sim | create | — | revoke | deactivate, issue | Autoria, Ler, Usar conexão | simulação, homologação | 792 | tela40.mjs, tela43.mjs |
| Central de integrações | `connectors.py` | sim | install | publish, rotate | revoke | call, test | Autorizar ferramenta | simulação, homologação | 50 | tela39.mjs |
| Recuperação | `admin.py` | sim | — | — | — | — | Aprovar entrega, Operações, Produto | todos | 0 | tela38.mjs |
| Portabilidade | `portable.py` | sim | — | — | — | download, export, preview | Estrutura, Exportar | todos | 83 | tela36.mjs, tela37.mjs |
| Nova unidade | `units.py` | sim | import | — | undo | preview | Estrutura, Gerenciar modelo | todos | 0 | tela30.mjs |
| Fábrica de Software | `software.py` | sim | install | — | — | — | Gerenciar modelo | todos | 0 | tela28.mjs, tela30.mjs |
| Programação | `code_agent.py` | sim | report | — | — | — | Executar | todos | 0 | tela20.mjs, tela27.mjs |
| Coordenação | `delegation.py` | sim | create | resume, transfer | — | claim, delegate, deliver, doubt, escalate, fail | Aprovar entrega, Executar, Usar conexão | todos | 0 | tela26.mjs |
| Execução durável | `durable.py` | sim | — | — | — | switch | Aprovar entrega | todos | 0 | tela25.mjs |
| IA · Políticas de seleção | `routing.py` | sim | create | — | revoke | reserve, settle, simulate | Executar, Usar conexão | todos | 0 | tela21.mjs |
| IA · Modelos e perfis | `model_profiles.py` | sim | create | validate | — | check, compare | Gerenciar modelo | todos | 3 | tela20.mjs |
| IA · Local | `local_ai.py` | sim | create | review | — | discover, download, test | Gerenciar modelo | todos | 0 | tela19.mjs |
| IA · Conexões | `connections.py` | sim | create | rotate | revoke | test | Gerenciar modelo | todos | 2 | tela18.mjs |
| Pessoas e agentes | `roster.py` | sim | create | activate, transfer, validate | disable, drain, pause | — | Gerenciar modelo | todos | 135 | tela17.mjs, tela29.mjs, tela82.mjs |
| Biblioteca | `library.py` | sim | draft | clone, publish, review, rotate, validate | deprecate, revoke, suspend | preview, run | Engenharia | todos | 104 | tela15.mjs, tela16.mjs |
| Estrutura | `structure.py` | sim | create, link | edit, move | archive | preview | — | todos | 27 | tela-ciclo.mjs, tela22.mjs, tela23.mjs, tela24.mjs |
| Pessoas e acesso | `access.py` | sim | invite | role, unblock | block, revoke | rule | Acesso, Operações, Produto | todos | 0 | tela14.mjs, tela29.mjs, tela35.mjs |
| Skills (fora do menu) | `skills.py` | sim | compose, draft, import | activate, edit, restore, resume, review | block, disable | experiment, preview, start | Editar skill, Engenharia, Executar | todos | 81 | tela16.mjs |
| Memórias (fora do menu) | `memories.py` | sim | policy | restore | purge | exclude, index, search, switch | Gerenciar modelo, Ler | todos | 0 | tela107.mjs, tela22.mjs |
| Designer (fora do menu) | `designer.py` | sim | — | activate, approve, change, publish | cancel | distribute, escalate, kind, reject, release, return, simulate, start | Aprovar entrega, Editar, Gerenciar modelo | todos | 177 | — |
| Biblioteca editorial (fora do menu) | `editor47.py` | sim | draft, import, import-md, open | approve, reindex | archive, revoke | comment, comments, compare, export, export-folder, export-html, export-pdf, find, fragments +1 | Editar, Exportar | todos | 180 | tela47.mjs, tela84.mjs |
| Fábrica ao vivo (fora do menu) | `office.py` | sim | — | — | — | — | — | todos | 0 | tela29.mjs, tela35.mjs, tela42.mjs, tela58.mjs, tela83.mjs |

Módulos no menu: 87. Telas fora do menu: 5.
