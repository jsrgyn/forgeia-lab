# 127 · Rotas, menu lateral e página de status

- Estado: validada localmente em 2026-12-26T04:56:48-03:00.
- Base: commit da etapa 126, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Registro único de telas: categoria, nome, natureza, descrição e palavras de busca. Menu, busca, endereços e proxy leem dali | [telas.json](../../../apps/web/telas.json), [telas.js](../../../apps/web/telas.js) |
| Roteador sobre o histórico do navegador, com guarda para alteração por salvar | [rotas.js](../../../apps/web/rotas.js), [Elo.jsx](../../../apps/web/Elo.jsx) |
| Topo, menu lateral, gaveta no celular, busca, avisos, conta e título fixo | [Casca.jsx](../../../apps/web/Casca.jsx) |
| Início por perfil | [Inicio.jsx](../../../apps/web/Inicio.jsx) |
| Página de status e a consulta que a alimenta | [Status.jsx](../../../apps/web/Status.jsx), [situacao.py](../../../apps/api/situacao.py) |
| Módulo baixado só quando a tela abre | [carga.js](../../../apps/web/carga.js), [Modulo.jsx](../../../apps/web/Modulo.jsx) |
| Cor, espaço, letra e foco em um lugar, temas claro e escuro | [tokens.css](../../../apps/web/tokens.css) |
| Estilo das telas ainda não migradas, contido em `.legado` | [legado.css](../../../apps/web/conteudo.css) |
| 404 para caminho desconhecido e política de segurança de conteúdo | [server.js](../../../apps/web/server.js) |
| O que cada módulo pede além de ler. O menu e a prévia do perfil usam a mesma tabela | [matriz.py](../../../apps/api/matriz.py) |
| Ponte do portal com um só processo no contêiner | [ponte.py](../../../ponte.py) |

Saíram `Admin.jsx`, `Catalog.jsx`, `Queue.jsx` e as seis folhas de estilo globais. O conteúdo passou para os arquivos acima.

## Decisões

- `/api/health` e `/api/readiness` respondem só se está no ar. Versão e serviço ficam em `/status`, para administrador e quem tem Editar em Atendimento.
- A consulta de situação não usa a trava da fábrica. Com a trava, uma operação demorada faria a plataforma parecer fora do ar.
- O tema da etapa 69 agora troca os valores da base visual em vez de reescrever cada elemento.
- "Pedidos" deixou de ser página à parte: quem só faz pedidos começa no Início, com o atalho.
- As telas de módulo continuam com o desenho antigo até as etapas 128 a 131.

## Números

| Arquivo inicial | Antes | Agora |
|---|---|---|
| JavaScript | 1.310.705 bytes | 273.490 bytes |

O editor, com 655 KB, só é baixado ao abrir a tela que o usa.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/usuarios126.py ensaio
python3 -B tests/status127.py ensaio
python3 -B tests/menu127.py ensaio
node tests/tela127.mjs ensaio
node tests/tela34.mjs
```

## Resultado observado

| Critério | Resultado |
|---|---|
| Abrir, recarregar, voltar e compartilhar endereço | Conferido, com filtros mantidos. Sem sessão, vai ao login e volta à tela pedida |
| Sem permissão | A tela diz o que falta e quem pode conceder |
| Lista longa | Título, ação principal e menu à vista com a lista no fim, em 420 px de altura |
| Executor parado | O atalho muda para "Com problema"; o status mostra a última batida e o que fazer |
| Status sem entrar | Só a situação. Monitor e sessão falsa também não veem o detalhe |
| Teclado | Pular para o conteúdo, busca com setas, menu, gaveta com foco preso e Esc |
| Larguras | 103 telas em sete tamanhos, de 320 a 3840 px, sem rolagem lateral |
| Menu e servidor de acordo | 1.819 aberturas de perfil, função e módulo, nenhuma recusada |
| Instância vazia | 101 telas; 21 fechadas, todas com motivo |
| Roteiros antigos | 60 telas abrem pela busca nova. Só `tela36` falhou, como antes do ciclo |

## Falhas encontradas e corrigidas nesta etapa

- O menu oferecia nove módulos que o servidor recusava a certos perfis ou funções, como "Nova unidade" e "Suporte e logs". `menu127` compara os dois lados.
- A ponte do portal abria um processo por conexão. Com 12 conexões ao mesmo tempo, 192 de 200 pedidos falhavam. Agora passaram 300 de 300.
- Depois de criar uma pessoa, a senha provisória não aparecia: a tela era remontada na volta à lista. `tela126` acusou.
- `conta.py` e `convite.py` comparavam o ambiente fora da tabela. `ambiente122` acusava desde a etapa 124.

## Limites

- Os portais já abertos nas portas 4232 e 4233 seguem com a ponte antiga até serem fechados e abertos de novo.
- O servidor aceita 600 pedidos por minuto, somando todas as pessoas. Cada tela nova gasta de dois a três.
- `profiles32` pede os três portais abertos e não rodou.
- A regressão completa dos serviços fica para o fechamento da fase, na etapa 131.

## Reversão

`git revert` do commit desta etapa e novo `sh lab32 build`. Não há migração.
