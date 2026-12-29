# Arquivos produzidos

Guarda os arquivos entregues por agentes e pessoas, com versões e decisões. Serve para ver, comentar, pedir ajuste e aprovar uma entrega.

Menu: **Meu trabalho → Arquivos produzidos**. Situação: real. A prévia de Word e de Excel antigo é opcional e depende do serviço Documentos.

## Quem pode

| Perfil ou permissão | O que faz |
|---|---|
| Quem lê Demandas e execuções | Vê e baixa, no seu alcance |
| Quem edita demandas | Envia arquivos e versões |
| Quem tem a ação Aprovar entrega, responde pelo agente, administra o setor ou recebeu pedido de revisão | Aprova, reprova e pede ajustes, se não enviou a versão |
| Quem tem a ação Exportar | Baixa arquivos com sensibilidade Restrita |
| Quem administra o setor | Vê a aba **Trilha** |

## Antes de começar

Se o arquivo pertence a uma [demanda](demandas.md), tenha o código dela.

## Campos

| Campo | O que escrever | Regra |
|---|---|---|
| **Arquivo** | O arquivo do computador | Até 10 MB. Executáveis e arquivos com macro são recusados. |
| **Demanda** | O código | Opcional. Precisa existir no seu alcance. |
| **Sensibilidade** | Interna ou Restrita | Restrita só aparece para quem pode ler conteúdo restrito. |
| **Legenda para áudio ou vídeo** | Arquivo WebVTT | Opcional. |

O tipo é reconhecido pelo conteúdo, não pelo nome do arquivo.

## Passos

### Achar um arquivo

A tela tem quatro visões:

| Visão | O que mostra |
|---|---|
| **Todos** | A lista inteira, com busca e filtros. |
| **Pastas** | Os mesmos arquivos separados por setor, equipe e demanda. |
| **Abertos há pouco** | Os últimos que você abriu neste navegador. |
| **Favoritos** | Os que você marcou no **Resumo** do arquivo. |

As pastas são uma forma de ver. Nada muda de lugar: a pasta sai do setor, da equipe e da demanda gravados no registro. Para um arquivo mudar de pasta, corrija o registro.

A tela mostra também quanto do espaço da fábrica já foi usado.

### Enviar um arquivo

1. Escolha **Enviar arquivo**.
2. Preencha os campos.
3. Escolha **Enviar**.

O arquivo entra como **Aguardando decisão**.

### Revisar

1. Abra o arquivo e confira a aba **Ver**.
2. Para apontar um lugar, use **Apontar esta página**, **Apontar esta célula** ou **Apontar este momento**.
3. Escolha **Aprovar**, **Reprovar** ou **Pedir ajustes**.
4. Escreva o motivo e confirme.

Arquivo feito por IA leva o selo **Gerado por IA**, ou **Peça simulada** na simulação. A ficha mostra o modelo e de que arquivos a peça saiu.

A aba **Decisões** guarda cada decisão com a versão a que ela se refere.

### Enviar uma correção

1. Abra o arquivo e escolha **Enviar nova versão**.
2. Selecione o arquivo corrigido.
3. Confirme.

A versão anterior continua guardada. A aprovação dela não vale para a seguinte.

### Pedir um ajuste ao agente

1. Escolha **Pedir ajustes** e escreva o pedido.
2. Em arquivo de texto, uma troca literal pode ser feita na hora. Escreva: trocar "texto atual" por "texto certo".
3. Se o agente perguntar algo, use **Responder**.
4. Para desistir, use **Cancelar pedido**.

O agente local só faz trocas literais em texto. Em qualquer outro caso ele pergunta, e uma pessoa envia a versão corrigida.

## Resultado

O arquivo mostra a situação: Aguardando decisão, Em revisão, Ajustes pedidos, Aprovado ou Reprovado. O pedido e a decisão também aparecem em [Minhas atividades](atividades.md).

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Você enviou esta versão. Outra pessoa precisa decidir.” | Autor não aprova. | Peça a outra pessoa. |
| “Você viu outro conteúdo. Abra o arquivo de novo antes de decidir” | Chegou outra versão. | Reabra e confira. |
| “O conteúdo é igual ao da versão atual” | O arquivo não mudou. | Envie o arquivo certo. |
| “Demanda não encontrada. Confira o código” | Código errado ou fora do alcance. | Confira em [Demandas](demandas.md). |
| “O serviço que converte documentos não está no ar. Baixe o arquivo para abrir” | Serviço opcional desligado. | Baixe o arquivo. |
| “Seu perfil só consulta os arquivos.” | Falta permissão. | Fale com um administrador. |

## Limites

- 10 MB por arquivo e 300 MB por fábrica.
- A conversão de Word e de Excel antigo aceita até 2 MB.
- **Abertos há pouco** e **Favoritos** ficam só no seu navegador.
- Na grade, a miniatura aparece para imagens internas de até 1,5 MB. Os demais mostram um ícone.
- Fórmulas de planilha não são calculadas. A prévia mostra as primeiras 60 colunas.
- Aprovar um arquivo não publica a demanda.

## Veja também

- [Texto, imagem, áudio, vídeo e documentos](../producao/midia.md)
- [Documentos](../conhecimento/documentos.md), para conteúdo que os agentes consultam
