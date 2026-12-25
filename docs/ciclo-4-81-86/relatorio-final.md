# Relatório do ciclo 81–86

O ciclo está pronto para uso supervisionado na simulação. Não foi integrado à `main`, porque o envio ao servidor aguarda autorização. Produção continua bloqueada.

## Requisito, implementação e evidência

| Etapa | Entrega | Evidência | Commits |
|---|---|---|---|
| 81 | Bases, índice, busca em três modos | `rag81`, `tela81` | 2dcec3f |
| 82 | Vínculos aprovados e recibo de contexto | `rag82`, `tela82`, `orch58` | 888960a |
| 83 | Perfis, avaliação, roteamento, arquivos, OCR e Google | `profiles83`, `library83`, `google83`, `tela83`, `tela83b`, `tela83c` | 97f4d30, f93afc4, 7d8fb85 |
| 84 | Editor Markdown com revisão e índice oficial | `markdown84`, `tela84`, `tela47` | db98999 |
| 85 | Biblioteca SQL, leitura restrita e liberação por versão | `sql85`, `databases48`, `tela85` | c76f58a, 7daea3e |
| 86 | Cenário integrado, transferência e documentação | `ciclo86`, `tela86`, `links.py` | bc8d2d1, f061551, ab73c49 e o commit documental |

## Testes

| Grupo | Resultado |
|---|---|
| Serviços e regressão | 22 de 22 |
| HTTP pelo portal | 1 de 1 |
| Telas | 9 de 9 |
| Restauração isolada | 26 comparações iguais |

## Configuração RAG ativa

Motor `termos-pt`, revisão 1, normalização L2, provedor local e índice no PostgreSQL. Na conferência havia 81 bases na Aurora (47 ativas) e 6 na Boreal (6 ativas), quase todas criadas por testes. A dimensão padrão é 256; 14 bases usam 128.

## Resultado por dialeto

| Dialeto | Resultado |
|---|---|
| PostgreSQL 17 e SQLite 3.46 | consultas executadas com conta de leitura |
| MySQL 5.7, MySQL 8, MariaDB, Oracle e SQL Server | somente validação estática |

## O que falta para uso real

| Pendência | Quem decide |
|---|---|
| Envio da branch e integração na `main` | usuário |
| Conta Google de teste e ligação do segredo ao cofre | administrador do Google Cloud |
| Modelo semântico e provedor de IA reais | administração, por custo e privacidade |
| Exposição dos módulos na API pública e no MCP | administração |
| Identidade oficial de produção | administração |

Os defeitos corrigidos na integração estão na [etapa 86](etapa-86.md).
