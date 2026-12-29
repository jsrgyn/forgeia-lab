# 155 · Imagem, vídeo e áudio

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `9f6a990`, da [etapa 154](etapa-154.md), branch `forgeia/ciclo-8-143-171`.
- Migração: nenhuma. Peças e produções são registros com versão no histórico que já existia, e já entram na cópia.
- **Não testado com o serviço real.** A prova usou o Simulador e o servidor de contrato.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Pedido e resposta | Uma tradução por provedor, a partir da ficha dele. Formatos lidos na documentação em 29/12/2026 | [geradores.py](../../apps/api/geradores.py), [provedores/](../../apps/api/provedores/) |
| Peças | Estado gravado antes de enviar. Pedido que pode ter sido cobrado não se repete sozinho | [midia.py](../../apps/api/midia.py) |
| Produção completa | Roteiro, imagens, fala, vídeo, montagem com legenda e revisão de marca | [midia.py](../../apps/api/midia.py) |
| Conferência e montagem | Serviço próprio, sem rede, com até 640 MB. Decodifica o arquivo inteiro antes de aceitar | [montagem.py](../../apps/api/montagem.py) |
| Preço | Por imagem, segundo, mil letras ou minuto. Reserva antes, acerto depois | [fin112.py](../../apps/api/fin112.py), [connections.py](../../apps/api/connections.py) |
| Agentes | Ilustrador, Diretor de vídeo, Locutor, Editor de vídeo e Revisor de marca. Sem modelo para o trabalho, não ativam e dizem por quê | [profissoes.py](../../apps/api/profissoes.py), [roster.py](../../apps/api/roster.py) |
| Saída | Envio de arquivo ao provedor, com o tipo de corpo restrito a uma forma só | [saida.py](../../apps/api/saida.py), [cofre.py](../../apps/api/cofre.py) |
| Telas | Aba **Produção com IA**, liberação de modelo de mídia, selo e origem em Arquivos produzidos. A caixa Resultado mostra a frase sem rótulo | [telas.json](../../apps/web/telas.json), [Connections.jsx](../../apps/web/Connections.jsx), [Arquivos.jsx](../../apps/web/Arquivos.jsx), [Colecao.jsx](../../apps/web/Colecao.jsx) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Contrato com resposta imediata, trabalho demorado, recusa, arquivo corrompido, tipo trocado, endereço vencido e queda no meio | OK. Os sete casos. Arquivo ruim nunca entra em Arquivos produzidos, e o custo fica lançado |
| Cadeia completa na simulação e no contrato, com peça final e trilha | OK. No contrato, 8 partes, cada uma com arquivo, versão e impressão digital |
| Worker reiniciado durante o vídeo não gera nem cobra de novo | OK. Mesmo pedido, uma reserva. Worker morto durante o envio: a peça fica **Sem resposta** e uma pessoa decide |
| Agente de vídeo em provedor sem vídeo não ativa e diz por quê | OK. "A OpenAI desligou a API de vídeo em 24/09/2026. Use outro provedor." |
| Modelo com data de desligamento mostra a data; desligado não é oferecido | OK. `gpt-image-2` mostra 10/02/2027. `sora-2` não aparece |
| Limites de arquivo revistos sem esgotar a memória da API | OK. Veja abaixo |

## Memória

Pico durante o ensaio inteiro no contrato, com vídeos de 5,4 MB:

| Serviço | Pico | Limite |
|---|---|---|
| Montagem | 239,8 MiB | 640 MiB |
| Worker | 129,0 MiB | 384 MiB |
| API | 215,4 MiB | 768 MiB |

Limites de arquivo: envio por pessoa continua em 10 MB; vídeo gerado vai até 20 MB; espaço por fábrica, 300 MB. A API entrega mídia em partes de 1 MB.

## Defeitos achados e corrigidos

- A conferência aceitava MP4 cortado no fim. Agora compara o tempo decodificado com o declarado.
- Peça cancelada ficava para sempre em **Precisam de você**.
- O resultado de um pedido aparecia com o nome interno do campo.

## Comandos

```sh
. ./engine.sh
sh lab32 build
FORGEIA_ENV=simulation sh lab32 up
sh tests/suite.sh midia155_sim
node tests/tela155.mjs
sh instancia criar staging f155
python3 -B tests/midia155.py f155     # cerca de 10 minutos
```

Também passaram na simulação: `sec97`, `fin112`, `rls`, `metr113`, `gov116`, `cat115`, `qual96`, `orch58`, `personas88`, `profiles83`, `access14`, `comp106`, `obs103`, `image63`, `audio65`, `video64`, `documents66`, `text62`, `gateway61`, `kits57`, `texto151_sim`, `docs118` e `inventario143`. Na instância descartável: `escopos144`, `provedores150`, `cofre145`, `texto151`, `local152`, `espera152`, `motor154`, `arquivos138` e `essencial122`.

`arquivos138` falhou uma vez: o ensaio sorteava o agente, e o de outro setor é recusado desde a etapa 144. O ensaio agora fixa o agente. `links` continua acusando referências antigas a `.local` em `docs/progresso.md`, de antes deste ciclo.

 `tela155` cobre 390, 800 e 1280 px. Os quadros do vídeo montado foram vistos: selo e legenda no lugar.

## Limites

- A OpenAI não tem vídeo, e a fala dela termina em 06/01/2027. Por isso só oferece imagem e transcrição aqui.
- Da documentação do Gemini não consta quanto dura o endereço do vídeo nem a forma da recusa. O código trata os dois casos, mas só o serviço real confirma.
- A revisão de marca lê roteiro e narração. Não assiste ao vídeo.
- Conexão cadastrada antes desta etapa precisa da chave de novo para usar mídia.
- O navegador do ensaio não toca MP4 (H.264). O arquivo foi conferido por quadros, não tocado na tela.

## Volta

`git revert` do commit desta etapa e `sh lab32 build`. As peças gravadas ficam no histórico e os arquivos continuam em Arquivos produzidos.
