# Projetos em React e React Native

- **Público:** Engenharia, QA e quem administra os agentes
- **Menus:** **Engenharia e tecnologias**, **Integração e entrega contínuas**, **Pessoas e agentes**
- **Situação:** real no laboratório. Instalador Android e aplicativo iOS dependem de SDK, aparelho e conta próprios

O agente recebe a demanda, envia o código e o ForgeIA verifica em um ambiente isolado, sem internet. O código não vai para loja nem para servidor.

## O que é verificado

| Verificação | React | React Native |
|---|---|---|
| Sintaxe, regras de hooks, acesso, segurança e pacotes | roda | roda |
| Tipos do TypeScript, em modo estrito | roda | roda |
| Testes de componente | roda, no navegador isolado | roda, sem aparelho |
| Pacote de JavaScript | roda | roda, para Android e iOS |
| Acessibilidade e fotos da tela em 390 e 1280 px | roda | não há prévia no navegador |
| Aplicativo Android | não se aplica | pendente: pede SDK e assinatura |
| Aplicativo iOS | não se aplica | pendente: pede macOS, Xcode e conta de desenvolvedor |

Pendente ou indisponível nunca conta como aprovado. A tabela **O que é verificado aqui**, em **Engenharia e tecnologias**, mostra a situação atual. As opções de tipos, testes e montagem são as do ForgeIA: mudar a configuração do projeto não afrouxa a verificação.

## 1. Preparar a fábrica

Faça uma vez para cada tecnologia. São necessárias duas pessoas, porque quem cria não aprova.

1. Em **Engenharia e tecnologias**, use **Preparar habilidades, ferramenta e fontes** e escolha a tecnologia.
2. Outra pessoa publica a ferramenta em **Ferramentas**.
3. Prepare de novo. Entram as habilidades: 9 de React ou 12 de React Native.
4. Outra pessoa da Engenharia aprova as habilidades. Depois, ative cada uma.
5. Outra pessoa publica o documento de fontes oficiais. Prepare mais uma vez para criar a base.

A resposta de cada preparo diz o próximo passo. O que já existe não é alterado.

## 2. Cadastrar o agente

1. Em **Pessoas e agentes**, clique em **Novo agente** e escolha a profissão **Desenvolvedor React** ou **Desenvolvedor React Native**.
2. No passo **O que sabe**, use **Marcar as sugestões** e escolha a base de fontes.
3. Siga até ativar, como em [Equipe virtual](05-equipe-virtual.md).

A demanda só vai para agente ativo com habilidade e ferramenta da tecnologia dela. O nome da profissão não basta. Se ninguém servir, a recusa diz o que falta em cada um.

## 3. Começar o projeto

1. Em **Engenharia e tecnologias**, use **Começar projeto pelo modelo** e informe a tecnologia, o nome e o código da demanda.
2. Peça a atividade de Programador da demanda.

O modelo é um viveiro de mudas inventado, com lista, detalhe, formulário, tela vazia, erro e testes. **Baixar modelo** entrega os arquivos sem criar projeto.

## 4. Enviar uma mudança

1. Em **Integração e entrega contínuas**, use **Enviar mudança em projeto React**. Vale para as duas tecnologias.
2. Escolha o projeto, o caminho do arquivo e o conteúdo novo. Cada envio muda um arquivo.
3. Aguarde a verificação, que costuma levar menos de um minuto. Abra a execução e leia cada etapa.
4. Use **Baixar arquivos da atividade** para receber código, relatório, fotos e pacote.

O envio é recusado quando há senha ou chave no código, e nada é guardado. Pacotes fora da lista do laboratório também são recusados.

## 5. Aprovar

QA decide em **Integração e entrega contínuas**, só quando todas as etapas passam e a pessoa não é quem enviou. Em aplicativo, a compilação nativa continua escrita como pendente. A evidência vale para a última revisão enviada. Uma revisão nova pede outra verificação.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Tipos "falhou" | Corrija o tipo no arquivo e na linha indicados |
| Etapa "indisponível" | A verificação não terminou no tempo ou na memória do executor. Envie de novo. Se repetir, reduza o projeto |
| Pacote "bloqueada" | Uma etapa anterior não passou. Leia a primeira que falhou |
| "Nenhum agente pode receber esta demanda" | Complete habilidade e ferramenta no cadastro do agente |
| "Peça primeiro a atividade de Programador" | A demanda ainda não foi para a fila |
| "Compilação nativa pendente" | Gere o aplicativo fora do ForgeIA, com SDK e conta próprios |

Veja também: [integração e entrega](34-integracao-entrega.md) · [especialistas](32-especialistas.md) · [qualidade](35-qualidade-seguranca.md)
