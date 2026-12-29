# 152 · Modelos locais

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `553c4b3`, da [etapa 151](etapa-151.md), branch `forgeia/ciclo-8-143-171`.
- Sem migração.
- **Não testado com modelo real.** Toda prova usou imitações de Ollama, LM Studio e llama.cpp neste Mac. Nenhum programa foi instalado e nenhum modelo foi baixado.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Três servidores | Ollama, LM Studio e llama.cpp são fichas de dados, com o contrato dos outros provedores | [provedores/](../../apps/api/provedores/) |
| Descoberta | Modelos instalados, tamanho, contexto, licença e capacidades | [local_ai.py](../../apps/api/local_ai.py) |
| Memória | O `lab32 up` informa a memória do Mac. A tela diz se o modelo cabe | [profiles32.py](../../profiles32.py), [local_ai.py](../../apps/api/local_ai.py) |
| Sugestões | Quatro modelos, com tamanho, licença e página de origem | [modelos_locais.json](../../apps/api/modelos_locais.json) |
| Escolha do modelo | Um lugar só decide. Dado Sensível só vai a modelo deste Mac | [escolha.py](../../apps/api/escolha.py) |
| Trabalho com modelo | O agente usa o modelo liberado, em uma volta. As voltas com ferramentas são da etapa 154 | [motor.py](../../apps/api/motor.py), [main.py](../../apps/worker/main.py) |
| Espera | Servidor fechado deixa o trabalho à espera, com motivo. Ele volta sozinho | [motor.py](../../apps/api/motor.py) |
| Tela | Guia, memória, servidores e sugestões na aba **Modelos locais**. O cadastro é a conexão | [LocalAI.jsx](../../apps/web/LocalAI.jsx), [Connections.jsx](../../apps/web/Connections.jsx) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Descoberta, conversa, ferramenta, formato fixo, vetor, servidor desligado, modelo ausente e demora, nos três | OK. `local152` |
| Pergunta a um servidor real pela bancada | **Não testado com modelo real.** O roteiro está em [modelos.md](../manuais/inteligencia/modelos.md), seção **Testar com um modelo real** |
| Desligar no meio do trabalho | OK. `espera152`: o trabalho espera com motivo, sem gastar tentativa, e termina sozinho quando o servidor volta |
| Sensível nunca vai a conexão externa | OK. `local152`: nenhum pedido chegou ao servidor externo, com o local no ar e fora dele |
| `lab32 up` sem servidor instalado | OK. A simulação e a instância descartável subiram sem nenhum servidor de modelos neste Mac |

## Defeitos da etapa 150 corrigidos aqui

O roteiro de tela desta etapa os encontrou:

- Com dois tipos de trabalho ou dois setores marcados, só o último era gravado.
- **Este modelo entende imagem** não era gravado.
- Preço, contexto e aviso de desligamento informados pelo provedor não chegavam ao formulário **Liberar modelo**.

`tela150` e `tela152` agora provam os três.

## Decisões

- Conteúdo da base de conhecimento usa a sensibilidade cadastrada nela. Texto de tarefa sem classificação conta como Sensível e só vai a modelo deste Mac.
- Queda temporária não troca o modelo por outro. O trabalho espera.
- A regra de memória é da casa: arquivo mais 20%. Até 50% da memória, cabe; até 70%, aperta.
- O roteiro da etapa supõe 16 GB. Este Mac informa 32 GB, e a tela usa o valor medido.

## Testes ajustados

- Saíram `local19`, `ciclo19` e `tela19`, e a linha **Cadastrar no catálogo** de `gravar131`. Eles provavam o cadastro antigo, que não existe mais. Os registros antigos seguem visíveis em **Cadastros antigos**.
- `provedores150` e `texto151` separam os 11 provedores externos dos 3 locais.
- `cofre145` conta só chaves de fábrica com valor vivo. A segunda execução na mesma instância falhava por causa da chave que o próprio ensaio revoga.

## Comandos

```sh
. ./engine.sh
sh lab32 build
sh instancia criar staging f152
python3 -B tests/local152.py f152      # um por vez: usam as portas dos servidores neste Mac
python3 -B tests/espera152.py f152
sh instancia criar staging t152
python3 -B tests/tela152.py t152       # pede instância vazia
```

Passaram também `provedores150`, `texto151`, `cofre145`, `tela150`, `essencial122`, `host:texto151_sim`, `fin112`, `sec97`, `jobs`, `obs103`, `gov116`, `gateway61`, `comp106`, `operations33`, `support51`, `gravar131` e `telas129`.

`sec97` e `jobs` travam uma à outra quando rodam juntas, porque gravam na mesma fábrica. Em série, passam.

## Limites

- O nome do executável do llama.cpp diverge entre páginas oficiais. A tela mostra o do guia e marca o ponto como não confirmado.
- Os tamanhos e as licenças das sugestões vêm da página do Ollama, lida em 29/12/2026.

## Volta

`git revert` do commit desta etapa e `sh lab32 build`. As conexões locais cadastradas ficam no banco, sem uso.
