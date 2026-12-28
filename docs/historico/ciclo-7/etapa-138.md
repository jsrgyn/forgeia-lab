# 138 · Arquivos produzidos

- Estado: validada localmente em 2026-12-27 (America/Sao_Paulo).
- Base: commit da etapa 137, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Registro único, com nome, formato, tamanho, hash, demanda, execução, agente, setor, versão, situação, sensibilidade e origem | [arquivos.py](../../../apps/api/arquivos.py), migração [arquivos138.py](../../../apps/api/migrations/versions/arquivos138.py) |
| Módulos produtores registram ao gravar, por um gancho no diário. O que já existia foi registrado pela origem, sem copiar o conteúdo | [admin.py](../../../apps/api/admin.py), [backfill.py](../../../apps/api/backfill.py) |
| Tipo conferido pelo conteúdo, limites de compactado, planilha sem cálculo e SVG limpo | [formatos.py](../../../apps/api/formatos.py) |
| Download e reprodução em trechos, com permissão conferida a cada pedido | arquivos.py, [server.js](../../../apps/web/server.js) |
| Conversão de DOCX e DOC para PDF | [office66.py](../../../apps/api/office66.py) |
| Decisão, pedido de ajuste, revisão por outra pessoa, versões lado a lado e trilha | [Arquivos.jsx](../../../apps/web/Arquivos.jsx) |
| Ajuste e revisão aparecem em Minhas atividades | [atividades.py](../../../apps/api/atividades.py) |
| O agente atende o ajuste e pergunta quando não entende | [worker](../../../apps/worker/main.py), arquivos.py |

O armazenamento foi medido e está na decisão 18 dos [ADRs](../../tecnica/adrs.md).

## Decisões

- Quem enviou não decide sobre o próprio arquivo. A decisão vale para uma versão e um hash; a versão seguinte começa sem aprovação.
- Só a tela **Ver** e o **Baixar** entram na trilha. Navegar pela lista não conta como leitura.
- PDF com conteúdo ativo não abre na tela. A pessoa pode baixar.
- Quem responde por um agente alcança o que ele produziu, mesmo para outro setor. É a regra de alcance que já valia.
- O estilo da comparação de textos saiu do editor e passou para as peças comuns: fora do editor ela aparecia sem estilo.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/arquivos138.py ensaio
node tests/tela138.mjs ensaio
sh instancia remover ensaio
```

## Resultado

| Critério | Resultado |
|---|---|
| Um exemplo de cada tipo visto, baixado com o mesmo hash e avaliado | Aprovado (`arquivos138`, 18 arquivos inventados; `tela138`) |
| Ajuste vira atividade do agente; a nova versão fica ligada ao pedido e pede nova decisão | Aprovado (`arquivos138`, `tela138`), inclusive com dúvida e resposta |
| Extensão trocada, macro, SVG com script e compactado exagerado | Recusados ou mostrados sem risco (`arquivos138`) |
| Endereço copiado e perda de acesso | 404 na hora (`arquivos138`, `tela138`) |
| Vídeo avança sem baixar tudo | Aprovado: o navegador pediu trechos de até 1 MB |
| Limite por fábrica | Recusado com o uso e o limite na mensagem (`arquivos138`) |
| Cópia e restauração com os mesmos hashes | Aprovado: 46 tabelas, 47 comparações iguais; arquivo truncado e chave ausente recusados |
| Desempenho | Gravar 10 MB em 0,04 s, ler em 0,10 s, listar entre 5.000 arquivos em 0,03 s |
| Larguras, contraste, nomes e alvos | Aprovados nas cinco larguras |
| Simulação atualizada | 1.027 arquivos existentes registrados na migração |
| Regressão na simulação | design49, documents66, library83, markdown84, tech67, kits57, audio65, video64, cancela137, limites131, tela49, tela66, tela83, tela84, telas129 |
| Regressão em instância vazia | tela137, atividades137, usuarios126, status127, matriz125, tela125, vazio121 |

`documents66`, `library83` e `markdown84` pararam por espera quando rodaram junto com uma instância em criação. Sozinhas, passaram.

`campaign79` passa em Marketing e para em Programação por um defeito aberto na simulação desde 25/12, já registrado na [etapa 119](etapa-119.md).

## Limites

- O agente local só faz troca literal de texto. Outro pedido vira pergunta.
- A conversão aceita documento de até 2 MB.
- Conteúdo lido do diário não conta no limite da fábrica.
- PPTX aparece só com informações e download.

## Reversão

`git revert` do commit desta etapa. As tabelas permanecem e são ignoradas. O conteúdo que os módulos já guardavam continua no diário; o que foi enviado por esta tela fica só em `file_blobs`.
