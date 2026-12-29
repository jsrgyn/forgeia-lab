# 153 · Ponte pessoal com Claude Code e Codex

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `b1f9688`, da [etapa 152](etapa-152.md), branch `forgeia/ciclo-8-143-171`.
- Sem migração.
- **Não testada com o programa real.** A prova usou um programa falso. O Claude Code deste Mac só foi consultado sobre versão e ajuda, sem login e sem pergunta.

## Termos, por programa

Páginas lidas em 29/12/2026.

### Claude Code: ponte feita, desligada por padrão

| Assunto | Trecho | Página |
|---|---|---|
| Permitido | "Nor does it prevent an end user from signing in to the unmodified Claude Code binary with their own Claude subscription" | [legal-and-compliance](https://code.claude.com/docs/en/legal-and-compliance) |
| Permitido | "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code and the Agent SDK." | a mesma |
| Permitido | O modo sem interação existe "as a CLI for scripts and CI/CD" | [headless](https://code.claude.com/docs/en/headless) |
| Proibido | "to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users" | legal-and-compliance |
| Proibido | "developers may not collect, store, or intermediate Claude.ai credentials or session tokens" | a mesma |
| Proibido | "The Claude Code binary must not be modified." | a mesma |

Conclusão: as páginas sustentam o uso de uma pessoa, no próprio Mac, para o próprio trabalho. Não sustentam a ponte para uma equipe. **Esta é uma leitura técnica, não um parecer jurídico.** A ponte só existe se a pessoa a abrir e aceitar os termos na tela.

### Codex: ponte não feita

| Assunto | Trecho | Página |
|---|---|---|
| Proibido | "Automatically or programmatically extract data or Output" | [termos da OpenAI](https://openai.com/policies/row-terms-of-use/) |
| Recomendado | Chave de API para automação | [auth](https://learn.chatgpt.com/docs/auth) |

Conclusão: o texto não sustenta a ponte com segurança. A tela explica e aponta a chave da OpenAI.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Comando | `sh lab32 ponte-ia`, no terminal da pessoa. Fechou, acabou | [ponte_ia.py](../../ponte_ia.py), [profiles32.py](../../profiles32.py) |
| Lado da plataforma | Soquete dentro de `api` e `worker`, sem porta e sem tabela | [pessoal.py](../../apps/api/pessoal.py) |
| Origem do trabalho | O pedido feito no portal leva a marca da tela. Sem ela, a ponte recusa | [jobs.py](../../apps/api/jobs.py), [motor.py](../../apps/api/motor.py) |
| Tela | Termos, código, teste e desligar | [Connections.jsx](../../apps/web/Connections.jsx) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Conclusão por programa, com endereço e data | OK, acima |
| Programa falso prova o caminho completo e as recusas | OK. `ponte153`: outra pessoa, agenda, falta da marca da tela, dado Pessoal ou Sensível, ferramenta, texto grande e segundo pedido ao mesmo tempo |
| Nenhum caminho de credencial lido | OK. Busca no código dentro de `ponte153`. O programa recebe um ambiente sem chave de API |
| Teste com o programa real | **Não testado.** Roteiro em [modelos.md](../manuais/inteligencia/modelos.md), seção **Ponte pessoal com Claude Code** |
| Programa sem ponte: explicação e caminho da chave | OK, para o Codex |

Também provado: o limite da assinatura e a ponte fechada deixam o trabalho à espera, sem passar para outra conexão. `tela153` cobre a tela em 390, 800 e 1280 px.

## Comandos

```sh
. ./engine.sh
sh lab32 build
sh instancia criar staging f153
python3 -B tests/ponte153.py f153
sh instancia criar staging t153
python3 -B tests/tela153.py t153       # pede instância vazia
```

Passaram também `espera152`, `jobs`, `gateway61` e `host:texto151_sim`.

## Limites

- O formato do erro de limite do programa não foi confirmado com o serviço real. Um texto não reconhecido vira falha genérica, e o trabalho espera do mesmo jeito.
- A ponte aceita só o Claude Code instalado em `~/.local/bin`, `/opt/homebrew/bin` ou `/usr/local/bin`.
- Produção exige o dono da instalação. Essa regra está no código e não foi ensaiada em instância de produção.

## Volta

`git revert` do commit desta etapa e `sh lab32 build`. Não há dado a desfazer.
