# Fase 3 · Provedores e agentes com modelo

- Etapas: 150 a 156.
- Fechamento: 29/12/2026 (UTC−3).
- O pedido dizia “fase 3 de 8”. O ciclo 8 tem seis fases, e foi executada a fase 3 dele, como no bloco de `INICIAR.md`.
- **Nada foi testado com serviço real, modelo real ou programa real.** Nenhuma chave foi pedida, nenhum gasto foi feito.
- Nada foi enviado a servidor remoto. A homologação do usuário não foi atualizada.

## 1. Etapas

| Etapa | Registro | Commit | Pronto quando |
|---|---|---|---|
| 150 | [Catálogo de provedores e conexões](etapa-150.md) | `b8be2d3` | Conferido item a item no registro |
| 151 | [Adaptadores de texto](etapa-151.md) | `553c4b3` | Conferido, contra o contrato |
| 152 | [Modelos locais](etapa-152.md) | `b1f9688` | Conferido, com imitação dos programas |
| 153 | [Ponte pessoal](etapa-153.md) | `c0934ee` | Conferido, com programa falso |
| 154 | [Motor dos agentes](etapa-154.md) | `9f6a990` | Conferido, contra o contrato |
| 155 | [Imagem, vídeo e áudio](etapa-155.md) | `03721d0` | Conferido, contra o contrato e na simulação |
| 156 | [Proteções dos agentes](etapa-156.md) | o que inclui este arquivo | Conferido, contra o contrato e na simulação |

## 2. Regressão

| Grupo | Resultado |
|---|---|
| Código final, em instância descartável | `escopos144`, `protecao156`, `motor154`, `texto151`, `midia155`, `provedores150`, `local152`, `espera152`, `cofre145`, `arquivos138`, `essencial122`, `tela150`, `tela154` e `ensaio156` |
| Código final, na simulação | A lista está no registro da [156](etapa-156.md#comandos) |
| Antes das correções da revisão, com o resto da 156 pronto | `cat115`, `qual96`, `access14`, `gateway61`, `rag81`, `kits57`, `text62`, `aval105`, `chat110`, `profiles83`, `crash25` e `recover25` |
| Antes da 156 | `ponte153`, `monitor139` e `vagas154`, com o código da 154 |
| Telas, na simulação | 65 de 85 na rodada geral. `tela155` e `tela42` passaram na repetição |

As 18 telas que não passaram:

| Tela | Motivo | É desta fase? |
|---|---|---|
| `tela14` a `tela30` (16 arquivos) | Abrem um laboratório antigo, na porta 4175, que não está no ar. Não estavam nas 71 da fase 2 | Não |
| `tela32` | Precisa do certificado de uma homologação que não existe neste computador | Não |
| `tela36` | Exportar um fluxo funciona. **Selecionar tudo** é recusado por tamanho: a base de ensaio juntou 327 itens | O limite é antigo e o código da tela não mudou. A causa exata do limite não foi investigada |

`links`, `ambiente122` e `memoria141` já falhavam antes desta fase.

## 3. Revisão independente

Uma sessão de agente recebeu o diff e os critérios e só leu o código. Os 14 achados corrigidos e o que ficou como está estão no registro da [156](etapa-156.md#revisão-independente-da-fase). O mais grave: quem fazia uma chamada podia baixar o próprio gasto no teto.

## 4. Cópia e restauração

Feitas na simulação, no código final: 53 tabelas na cópia e 54 comparações iguais na restauração.

## 5. Ensaio pela tela

`ensaio156`, em instância descartável, com o servidor de contrato no lugar dos provedores: termos aprovados, chave conferida, modelos liberados, trabalho pedido e entregue com modelo e custo, imagem gerada e gasto em Custos. A digitação da chave na tela foi provada em `tela150`.

```sh
. ./engine.sh
sh instancia criar staging f3
python3 -B tests/ensaio156.py f3
sh instancia remover f3
```

## Real, contrato e simulação

| Tipo | O que entrou |
|---|---|
| Serviço real | Nenhum |
| Servidor de contrato, na máquina | Conexões, texto, motor dos agentes, mídia e proteções |
| Imitação de programa | Modelos locais e ponte pessoal |
| Só simulação | Montagem do vídeo completo na tela, regras da casa e as telas da rodada geral |

## Decisões que dependem do usuário

1. Testar ou não com um serviço real. A chave é cadastrada por ele na tela, com teto baixo.
2. Testar ou não um modelo local e a ponte pessoal com os programas verdadeiros. O roteiro está em [modelos.md](../manuais/inteligencia/modelos.md).
3. Afrouxar ou não o filtro antigo das bases. Ele recusa documento comum que contém palavras como “senha” ou “tokens”: 2 de 24 textos do ensaio.
4. Manter ou não o modelo mais caro como escolha padrão para trabalho de julgamento, como QA e revisão. Dá para fixar outro por agente ou por política.
5. Base de conhecimento nova nasce **Restrita**. Para um agente com modelo externo usá-la, alguém precisa mudar para **Interna**.
