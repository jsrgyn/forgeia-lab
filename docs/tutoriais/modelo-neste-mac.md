# Modelo neste Mac

Você vai ligar um modelo que roda no próprio computador. Não há cobrança, e o dado não sai da máquina.

## Antes de começar

- Homologação no ar, com uma fábrica criada. Siga [homologação](../../SUBIR-HOMOLOGACAO.md).
- Pessoa com perfil Administrador.
- Espaço em disco e memória livres. O modelo aberto pede cerca de 20% além do tamanho do arquivo.
- A plataforma não instala programa nem baixa modelo. Isso é com você.

## Passos

1. Abra **Inteligência artificial → Conexões e modelos → Modelos locais**.
2. Abra o guia do Ollama, do LM Studio ou do llama.cpp. Um basta.
3. Veja em **Sugestões** o que cabe na memória. Siga o guia para instalar o programa, baixar o modelo e deixar o programa aberto.
4. Na aba **Conexões**, use **Cadastrar conexão** e escolha o programa.
5. Use **Conferir conexão**. A lista de modelos instalados aparece.
6. Em **Liberar modelo**, escolha o modelo, informe a origem, confira a licença e marque os tipos de trabalho.
7. Use **Conferir resposta**. A primeira vez pode levar minutos.
8. Em **Testar modelo**, envie `Diga bom dia em uma frase`.

## Resultado esperado

- A resposta aparece aos poucos, com o tempo no fim e sem custo.
- A conexão mostra **Pronta para agentes**.
- Trabalho com dado Sensível passa a poder andar, porque só vai a modelo deste Mac.

Agora feche o programa e envie de novo. A tela avisa que o servidor está desligado. Um trabalho de agente espera e volta sozinho quando o programa abre.

## Se não der certo

| O que aparece | O que fazer |
|---|---|
| Abra o programa que serve o modelo neste Mac | Abra o programa e use **Conferir conexão** |
| Não cabe com folga | Escolha um modelo menor |
| A memória do Mac não foi informada | Suba o ambiente com `sh lab32 up` |

## Limpeza

Use **Revogar** na conexão. Para liberar espaço, apague o modelo no próprio programa.

Mais detalhes em [Conexões e modelos](../manuais/inteligencia/modelos.md#aba-modelos-locais).
