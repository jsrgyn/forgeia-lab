# 157 · Agente: papel, objetivo e história, em YAML

Fase 4 · Depende de: 154 e 156 · Pedidos 8 e 9

## Objetivo

Definir o comportamento do agente por papel, objetivo e história, o custo por modelo e temperatura, e revisar tudo isso como arquivo.

## Ponto de partida

- `roster.py` cadastra o agente em sete passos, com profissão, chefia, versão e exercício. `personas88` e `profiles83` guardam personas. `prompt104` versiona prompts.
- `pipe94.py` já lê YAML como dado, com lista fechada de campos, comparação e desenho.

## Construir

1. **Campos do agente**: papel, objetivo, história, conexão e modelo, temperatura quando aceita, teto de saída, máximo de voltas, tempo, pedidos por minuto, gasto, ferramentas, conhecimento, memória, idioma, **pode delegar**, **modo verboso** e formato de data. Use os padrões do CrewAI do [FONTES.md](../FONTES.md) como referência; delegação e modo verboso começam desligados.
2. **Persona e papel não se repetem.** A persona da biblioteca é um modelo de papel, objetivo e história. O agente parte dela, e a mudança cria versão. Mostre a diferença para a persona de origem.
3. **Instrução final visível**: a tela mostra o texto que o modelo recebe, por parte e origem.
4. **YAML** da equipe inteira, com versão do formato: agentes, tarefas, processo, ferramentas e limites. Lista fechada de campos, sem etiqueta especial, âncora excessiva, código ou variável de ambiente. Segredo é recusado; conexão entra pelo apelido.
5. **Tela e arquivo são a mesma coisa.** Editar em um muda o outro. Importar mostra a diferença antes de gravar e entra como rascunho. Exportar gera arquivo estável, com a mesma ordem. Comentário escrito pela pessoa é preservado ou a tela avisa que será perdido.
6. **Importar de um projeto CrewAI**: leia `agents.yaml` e `tasks.yaml`, traduza o que tiver equivalente e liste o que não tiver. Nada é executado.
7. **Avaliação antes de ativar** continua. Mudar papel, objetivo, modelo ou ferramenta pede novo exercício. Mudar só o texto de apresentação, não.
8. **Comparar versões** do mesmo agente nos casos de `aval105`: qualidade, custo e tempo lado a lado.

## Pronto quando

- Um agente criado pela tela, exportado, importado em outra fábrica e exportado de novo gera o mesmo arquivo, salvo as referências locais.
- YAML com campo desconhecido, etiqueta, bomba de expansão, segredo ou referência inexistente é recusado com linha e motivo.
- Um exemplo público no formato do CrewAI, escrito para o teste, é importado com a lista do que não foi traduzido.
- Mudar papel ou temperatura muda o pedido enviado ao servidor de contrato.
- Agente com delegação desligada não consegue passar trabalho, nem pedindo no texto.
- Os 39 agentes de exemplo e os testes `agentes133` e `personas88` continuam válidos.

## Commit

`feat(agentes): [157] definir agentes por papel, objetivo e história em tela e YAML`
