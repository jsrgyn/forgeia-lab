# 14 · Portabilidade de configuração e recuperação

Manual para levar **configuração** de um ambiente a outro (ZIP assinado, prévia, promoção, restauração de versão) e para **recuperar o banco** a partir de backup cifrado. Fontes: [etapa 36](../ciclo-3/etapa-36.md), [etapa 37](../ciclo-3/etapa-37.md), [etapa 38](../ciclo-3/etapa-38.md), [etapa 54](../ciclo-3/etapa-54.md). Relacionados: [API](11-api-rest-graphql.md), [MCP](12-mcp.md), [Webhooks](13-webhooks-n8n.md).

Três coisas diferentes, que não se substituem: voltar **imagem** troca software; **Restaurar versão** (portabilidade) troca configuração importada; **recovery38 restore** recupera o conjunto consistente do banco.

## Situação

| Item | Situação |
|---|---|
| Exportação parcial e total com ZIP assinado (ECDSA P-256) | Real e testado (`tests/tela36.mjs`, `tests/portable36.py`, `tests/reject36.py`) |
| Importação, prévia, conflitos, remapeamento, histórico, restauração e reexportação pelo portal | Real e testado nos dois sentidos simulação ↔ homologação (`tests/promotion37.py`, `tests/tela37.mjs`, 58 objetos; 98 no ensaio da 54) |
| `transfer37` (staging ↔ production desconectado) | Simulado: testado só com chaves sintéticas em contêiner sem rede (`tests/offline37.sh`). A chave pública do aprovador independente **não está cadastrada**; o comando real recusa até existir |
| Ativação de objetos importados | Ausente por desenho: tudo entra inativo |
| `recovery38` backup, teste, restauração e cópia higienizada | Real e testado em volume local novo (simulação; 24 comparações) |
| Recuperação no perfil staging, perda do host, cofre externo | Não testado |
| Anexos binários, aliases, plugins e anexos de usuário no pacote | Ausente no laboratório inicial |

## Pré-requisitos

1. Imagens construídas e perfis no ar (`sh lab32 build`; `FORGEIA_ENV=simulation sh lab32 up`; idem `staging`). Na primeira instalação, repetir `up` depois que as três chaves públicas `.local/share/33/<perfil>/export_pub` existirem: cada API só confia nos emissores cujas chaves estavam presentes na subida.
2. Simulação http://127.0.0.1:4232; homologação https://127.0.0.1:4233 (login por convite temporário de uso único, ver [etapa 33](../ciclo-3/etapa-33.md)). Produção não exporta nem importa pelo portal.
3. Para recuperação: terminal na raiz, `. ./engine.sh`, contexto `colima-forgeia-lab`, espaço em disco.

## Perfil e permissão

| Função | Quem | Permissões verificadas no código |
|---|---|---|
| Exportar, importar, promover, restaurar versão | Ana (Aurora) no exemplo | Exportar **e** Estrutura; ambiente simulation ou staging |
| Painel Recuperação | Davi (Operações) | Papel Operações e Aprovar entrega. Ana recebe 403 |
| `recovery38` e `transfer37` | Operador local do host | Acesso ao motor exclusivo; fora do portal |

## Caminho de menu

**SIMULAÇÃO · PERFIL LOCAL** → Ana → **Administração** → **Portabilidade**. A exportação fica em **Portabilidade · Exportar**; a importação no painel recolhível **Importar e comparar ZIP**. Recuperação: Davi → **Administração** → **Recuperação**.

---

## 1. Exportação parcial e total

### Campos

| Elemento | Significado |
|---|---|
| Tipo de configuração | Filtro da lista (Escritórios, Layouts, Estrutura, Vínculos, Agentes, Perfis, Skills, Ferramentas, Regras, Fluxos, Eventos, Filas, Documentos, DNA, Contratos, Modelos, Memória, Templates, Aliases, Plugins, Conexões, Políticas) |
| Caixas de seleção | Raízes escolhidas: `tipo · rótulo · vN · Interna/Restrita` |
| Incluir ramo · &lt;rótulo&gt; | Em itens de Estrutura, inclui descendentes e vínculos |
| Selecionar tudo / Limpar seleção | Exportação total / cancelar seleção |

### Passo a passo

1. Ana → **Administração → Portabilidade**.
2. **Parcial**: **Tipo de configuração** = `Fluxos`, marque `Fluxos · Modelo · Fábrica de Software`. **Total**: **Selecionar tudo**.
3. Clique em **Conferir dependências**. Leia `N configurações · M omitidas`, as contagens por tipo e **Dependências e omissões** (Selecionado / Dependência / Omitido).
4. Clique em **Exportar ZIP assinado**. O navegador salva `forgeia-config.zip`.
5. **Atualizar módulo** e abra **Auditoria**: ações `export` e `download`.

A autorização de download vale 60 s, na mesma sessão, uma vez só; reiniciar a API a invalida. O ZIP baixado não expira. Para **cancelar**, use **Limpar seleção** ou simplesmente não clique em exportar.

### Formato do ZIP (formato 1, mínimo 36)

`manifest.json` (origem, UTC, raízes, dependências, versões, arquivos), `config/obj-<24 hex>.json` (id, type, label, data, requires, version, sensitivity), `docs/obj-….md`, `assets/indice.txt`, `schemas/object.json`, `checksums.sha256` e `signature.bin` (ECDSA SHA-256 sobre `checksums.sha256`). Perfis, Conexões e Vínculos saem como Restrita; conexões só com referência lógica `vault/…` e desligadas. Sem histórico de tarefas, contas, dados de clientes ou credenciais.

### Verificar o ZIP fora do portal

```sh
python3 -B tests/portable36.py <ZIP_PARCIAL> <ZIP_TOTAL>
```

Confere hashes, assinatura com `.local/share/33/simulation/export_pub` (`Verified OK`), dependências e ausência de marcadores proibidos. O script recebe exatamente dois caminhos: o que contém `fluxo` no nome é conferido como exportação parcial (uma raiz) e o outro como exportação total.

---

## 2. Importação, comparação e promoção (portal)

### Campos

| Elemento | Significado |
|---|---|
| Pacote assinado | ZIP de até 2 MB |
| Ação (por item) | `criar`, `ignorar`, `atualizar`, `duplicar`, `remapear` |
| Novo nome | Para `duplicar` |
| Objeto receptor | Para `remapear` (mesmo tipo, já existente no destino) |
| Referência local | Alias obrigatório para itens sensíveis (Conexões, Perfis, Políticas, Vínculos, Plugins, Aliases, Agentes, Eventos, Fluxos, Templates, Filas): letra inicial, 2–49 caracteres `A-Z a-z 0-9 _ . -`, sem credencial |

### Exemplo: simulação → homologação → simulação

1. Exporte em simulação como no item 1.
2. Entre em homologação (https://127.0.0.1:4233) como Ana → **Administração → Portabilidade → Importar e comparar ZIP**.
3. Em **Pacote assinado** escolha o ZIP e clique em **Prévia sem aplicação**. Confira `simulation / Aurora → Aurora · revisão N` e o hash SHA-256 exibido.
4. Abra cada item (`tipo · rótulo · Novo/Igual/Diferente · ação`). Ajuste a **Ação**. Nos sensíveis, preencha **Referência local**, por exemplo `equipeQA`. Isto é o **remapeamento de segredos**: o pacote nunca leva segredo; o destino recebe apenas um nome local a validar depois.
5. Após qualquer ajuste a tela mostra `Refaça a prévia`. Repita **Prévia sem aplicação** até `0 mapeamentos pendentes`.
6. Clique em **Aprovar e registrar versão**. A janela pergunta `Aprovar plano … para Aurora na revisão N?`. **Cancelar** não grava nada; **OK** grava.
7. Mensagem `Versão armazenada · N objetos inativos`.
8. Para a volta, em homologação use **Reexportar versão higienizada** (`reexportacao.zip`, sem `localBinding`) e importe em simulação pelos mesmos passos.

Corpo enviado pelo portal a `POST /api/promotion/Aurora` (ilustrativo; o ZIP vai em Base64):

```json
{"op": "preview", "zip": "<ZIP_BASE64>", "choices": {"obj-0123456789abcdef01234567": {"action": "criar"}}, "bindings": {"obj-0123456789abcdef01234567": "equipeQA"}}
```

### Conflitos e duplicidade

- `criar` sobre objeto existente → 409 `Já existe no destino`; `atualizar` sem destino → 409 `Destino ausente`.
- Referência sem destino após o plano → 409 `Dependência ausente`.
- Plano mudou desde a prévia (outra pessoa gravou, revisão avançou) → 409 `Mapeie os recursos e aprove a prévia vigente`: refaça a prévia.
- Aplicar de novo o mesmo pacote e escolhas → `Versão já registrada` (sem nova linha). Verificado.
- `duplicar` cria novo ID a partir do nome; o nome não pode colidir.

### Histórico, restauração e reativação

1. **Histórico de importações** lista `data · N itens` com **Restaurar versão &lt;seq&gt;**.
2. Restaurar pede confirmação e **acrescenta** um novo registro (inclusive para a base vazia); nada é apagado. Se o histórico mudou, 409 `Histórico mudou`: atualize e repita.
3. Objetos importados ficam inativos (`enabled: false`) num registro separado da configuração operacional. Nenhum acesso, agenda ou conector é ativado. **Reativar** significa validar cada referência local e configurar manualmente no módulo próprio, com as aprovações de [decisoes.md](../decisoes.md).

---

## 3. Transferência desconectada staging ↔ production (`transfer37`)

Situação: simulada. Exige `.local/share/33/<perfil>/approver.pub` de um aprovador independente, **não cadastrada**; sem ela o script sai com `Falta chave pública do aprovador local`. O pacote tem de vir do outro ambiente do par staging/production.

1. Pedido de prévia (arquivo local, sem segredos):

```json
{"op": "preview", "project": "Aurora", "zip": "<ZIP_BASE64>", "choices": {}, "bindings": {}}
```

2. `FORGEIA_ENV=production sh transfer37 < pedido.json` → `{"plan": {...}, "missing": [...]}`. Revise `plan` e `missing`.
3. O aprovador assina os bytes UTF-8 de `plan` em JSON com chaves ordenadas e sem espaços (ECDSA, SHA-256), fora deste laboratório.
4. Reenvie com `"op": "apply"` e `"approval": "<ASSINATURA_BASE64>"`. Resposta `{"count": N, "revision": R}`.
5. Para retornar: `{"op": "export", "project": "Aurora"}`.

Qualquer falha responde `Transferência recusada. Confira o destino, a assinatura e a revisão.` (projeto trocado foi recusado no ensaio). Revisões em `transfer/<projeto>`, com bloqueio e troca atômica. Não há implantação.

---

## 4. Backup e restauração do banco (`recovery38`)

Abrange as 23 tabelas públicas do PostgreSQL 17 (diário, versões, vínculos, decisões, efeitos, jobs). Ficam fora: credenciais do cluster, sessões, concessões de download, chaves, arquivos de `transfer37` e o cofre.

```sh
. ./engine.sh
export FORGEIA_ENV=simulation
sh recovery38 init          # uma única vez: par RSA em .local/recovery-keys/simulation
sh recovery38 backup        # imprime JSON com "ref"
sh recovery38 list          # ref e "reter" ou "revisar retenção" (30 dias)
sh recovery38 test <REF>    # verifica assinatura e recusa cópia truncada e chave ausente
sh recovery38 restore <REF> # novo volume forgeia38-…, PostgreSQL sem rede
sh recovery38 sanitize <REF> # só simulação: omite principals
```

Arquivos `<REF>.cms` (CMS AES-256-GCM) e `<REF>.sig` em `.local/recovery/<ambiente>`. `sh recovery38 schedule` roda em primeiro plano a cada hora; **Ctrl+C** cancela. Sem expurgo automático.

**Verificar**: o JSON final traz `Restauração verificada`, `volume`, `comparisons` (24), `outbox`, `effects` e `"dispatch": false`. Davi vê o mesmo estado em **Administração → Recuperação** (alerta se ausente ou com mais de 70 min). O banco restaurado fica parado e preservado; nada é trocado automaticamente.

**Duplicidade de efeitos**: antes de liberar qualquer fila, concilie IDs de `effects`, `event_outbox` e `jobs` com os recibos do consumidor; isole os incertos para revisão humana. O ensaio manteve os mesmos 43 registros de outbox, sem reenvio.

**Reativação após restauração**: o cofre é recuperado separadamente com o custodiante; emitir novas credenciais de banco e TLS, invalidar sessões e convites e validar cada alias. Nunca gerar nova chave para abrir backup antigo ([etapa 38](../ciclo-3/etapa-38.md), item 5).

---

## Logs e auditoria

- **Portabilidade → Auditoria**: `export`, `download`, `reexport`.
- Importações: registros `base`, `apply`, `restore` (área Promoções), visíveis em **Histórico de importações**.
- `recovery38`: saída JSON no terminal e `.local/share/33/<perfil>/recovery/status.json` (lido pelo painel). Falha: `Falha de recuperação` com categoria e código não zero.

## Erros comuns

| HTTP / mensagem | Causa | Correção |
|---|---|---|
| 403 | Sem Exportar/Estrutura, produção, ou Ana em Recuperação | Usar perfil autorizado |
| 403 `Download expirado ou indisponível` | Passaram 60 s, outra sessão ou já baixado | Exportar de novo |
| 409 `Atualize a prévia` / `Revise a seleção` | Revisão mudou ou seleção alterada | **Atualizar módulo** e conferir de novo |
| 409 `Dependência ausente ou fora da organização` | Raiz fora da organização | Revisar seleção |
| 413 | ZIP acima de 2 MB, ou corpo acima de 3 000 000 caracteres no proxy | Exportar parcial |
| 422 `Conteúdo suspeito. Revisão obrigatória antes de exportar.` | Padrão de senha, token, e-mail, URL com credencial ou número longo | Corrigir o cadastro de origem |
| 422 `Pacote incompatível ou sem integridade` / `Formato recusado` | Assinatura de emissor não confiável, hash, nome de arquivo, link, executável, versão desconhecida | Usar ZIP original; subir de novo com as chaves públicas |
| 429 | Mais de 16 downloads pendentes | Aguardar 60 s |
| `Material já provisionado` | `init` repetido | Não gerar outra chave |
| `Ambiente inválido` / `Fora do laboratório` | `FORGEIA_ENV` ou contexto errado, raiz diferente | Conferir raiz e `. ./engine.sh` |

## Desfazer

- Configuração importada: **Restaurar versão** anterior (acrescenta registro).
- Banco: restaurar em volume novo e só então Operações decide a troca. Volumes `forgeia38-…` não são apagados.
- Software: voltar às imagens da etapa anterior sem remover cópias, volumes ou chaves ([etapa 38](../ciclo-3/etapa-38.md)).

## Pacotes e memória

O [guia 17](17-personas.md) descreve o ZIP de kits assinado. O backup do esquema com memory68 verifica 24 tabelas e as políticas. A [etapa 79](../ciclo-4/etapa-79.md) confere também cópias anteriores de 23 tabelas. Não promova cópias antigas sem revisão de retenção da memória.
