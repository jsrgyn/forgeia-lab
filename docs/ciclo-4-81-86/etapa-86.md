# 86 · Integração, transferência e documentação

Estado: validada localmente em 2026-12-24T22:21:25-03:00. Sem push (docs/decisoes.md).

## Entregue

- `apps/api/transfer86.py`, Administração → Transferência de conhecimento: pacote assinado com documentos, consultas, perfis e bases, prévia no destino e importação por tipo.
- `tests/ciclo86.py`: cenário integrado das etapas 81 a 85.
- Dezenove guias em `docs/manuais`, seis tutoriais, sete documentos técnicos e verificador de links (`tests/links.py`).

## Defeitos encontrados e corrigidos na integração

| Defeito | Correção |
|---|---|
| Pela tela, qualquer envio acima de 8 KB falhava em arquivos, perfis, SQL e pacotes, apesar do limite anunciado de 200 KB | Rota `/api/evo/`, restrita a essas áreas, com limite de 1,5 MB e mensagem clara |
| Clique em outro módulo durante a carga era perdido | O menu fica fora do bloqueio de carga |
| Conexão Google não podia ser concluída pela tela | Campo para o endereço de retorno, com recusa de estado incorreto |
| Exemplo de Client ID era recusado pela própria validação | Exemplo corrigido |
| Exportação de pasta acima de 8 documentos dizia "Acesso negado" | Mensagem informa a quantidade e o limite |
| A API da simulação morreu por memória com quatro suítes simultâneas | Limite de 768 MB só na simulação e três suítes por vez |
| `orch58` e `markdown84` dependiam de dados que mudaram | Testes usam área e pasta próprias |

## Verificação

```sh
sh lab32 build && FORGEIA_ENV=simulation sh lab32 up
FORGEIA_ENV=simulation sh lab32 portal   # outro terminal
sh tests/suite.sh ciclo86 sql85 rag81 rag82 library83 google83 profiles83 markdown84 webhooks41 mcp43 bi52 api59 central60 gateway61 text62 image63 video64 documents66 tech67 orch58 kits57 databases48 host:service40 tela47.mjs tela81.mjs tela82.mjs tela83.mjs tela83b.mjs tela83c.mjs tela84.mjs tela85.mjs tela86.mjs
python3 -B tests/links.py
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 restore ID
```

Observado: 32 de 32 suítes em 267 s. Backup com 25 tabelas e restauração isolada com 26 comparações iguais. Tela sem rolagem horizontal em 390×850, 850×390, 800 e 1280.

## Limites

Transferência testada entre organizações da simulação, não entre máquinas. A conexão real com Google exige ligar o segredo do cliente ao cofre. Módulos 81 a 86 não estão na API pública nem no MCP. Os tutoriais foram escritos a partir das telas e dos testes automáticos equivalentes; nenhum leitor externo os seguiu ainda.

## Reversão

Reverter os commits da 86. Os itens importados permanecem em revisão e podem ser arquivados.
