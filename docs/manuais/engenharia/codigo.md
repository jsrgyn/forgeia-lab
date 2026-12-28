# Código e tecnologias

Encaminha projetos de software aos agentes, registra decisões de arquitetura e confere código e arquivos.

Menu: **Engenharia → Código e tecnologias**. Situação: real nas abas **Projetos e decisões** e **Formatos**. Opcional em **Verificações**. A aba **Agente de código** só existe na simulação.

## Quem pode

| Ação | Quem |
|---|---|
| Ver os projetos | Perfis Administrador, Operador, Suporte e Auditor |
| Encaminhar projeto e propor decisão | Administrador e Operador |
| Decidir uma decisão de arquitetura | Função Engenharia, por quem não a propôs |
| Registrar compilação externa | Função QA ou Engenharia, por quem não encaminhou o projeto |
| Declarar runtime | Função Engenharia |

A diferença entre perfil e função está em [Usuários](../cadastros/usuarios.md).

## Antes de começar

- Cadastre a [demanda](../trabalho/demandas.md). O projeto fica ligado ao código dela.
- Instale as personas da tecnologia em **Cadastros da fábrica → Personas e especialidades → Personas prontas**.
- Para **Verificações**, o serviço de ferramentas precisa estar no ar. Veja [Operação](../../instalacao/operacao.md).

## Projetos e decisões

### Encaminhar um projeto

1. Abra **Encaminhar projeto**.
2. Em **Lista de arquivos, um caminho por linha**, cole só os caminhos. A plataforma reconhece a tecnologia por eles.
3. Informe **Código da demanda**. Marque **Tratar como legado** se for manutenção de sistema antigo.
4. Confirme. O cartão do projeto mostra a tecnologia e a equipe sugerida.

### Conferir a compilação

1. No cartão, use **Verificar compilação**. Só a sintaxe de Python é conferida aqui, sem executar o código.
2. Para outra tecnologia, compile fora da plataforma.
3. Use **Registrar compilação externa** e informe **Resultado**, **Compilador e versão** e **Evidência**.

### Começar um projeto React ou React Native

1. Use **Preparar habilidades, ferramenta e fontes**. O que for criado nasce como rascunho.
2. Outra pessoa revisa e publica cada item. Repita a preparação até nada faltar.
3. Use **Começar projeto pelo modelo** e escolha a demanda.
4. Envie as mudanças em [Integração e entrega](entrega.md).

O pacote nativo de Android e iOS fica pendente: exige ferramentas que não estão instaladas.

### Registrar uma decisão de arquitetura

1. Abra **Propor decisão**. Preencha **Contexto**, **Alternativas**, **Consequências** e **Como voltar**.
2. Em **Versão atual (0 para nova)**, use 0 na primeira vez.
3. Outra pessoa, com a função Engenharia, usa **Decidir**.

## Verificações

Confere HTML, CSS, SVG, Markdown, JSON, YAML, SQL, Docker, Git, shell, PowerShell, SSH e prompts.

1. Escolha **Ferramenta** e cole o texto em **Entrada**, até 16 mil caracteres.
2. Clique em **Analisar entrada**.
3. Leia **Apontamentos**. O resultado diz se a entrada é válida ou recusada.

Os comandos rodam em um serviço isolado e sem rede. O verificador de SQL usa um banco registrado, que só existe na simulação.

## Formatos

- **Validar arquivo** confere XML, TXT, CSV, JSON ou YAML de até 64 KiB.
- **Declarar runtime do projeto** registra versão, arquivo de travas e comandos.
- **Importar relatório de execução** recebe o relatório do executor isolado, gerado no terminal.
- **Encaminhar a um agente** entrega o relatório a um agente especializado.
- **Registro de runtimes** mostra o que está instalado e o que está bloqueado.

## Agente de código

Lista de leitura com **Propostas de código**, **Mudança no código** e **Resultado dos testes**. Os dados são de um repositório de exemplo.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Nenhuma tecnologia do catálogo foi reconhecida` | Os caminhos não têm extensão conhecida | Inclua os arquivos de projeto na lista |
| `Demanda não encontrada` | O código não existe nesta fábrica | Confira em [Demandas](../trabalho/demandas.md) |
| `Limite de 30 análises por minuto` | Muitas análises seguidas | Espere um minuto |
| `O serviço de ferramentas técnicas não está no ar neste ambiente.` | Serviço opcional parado | Peça a quem opera o ambiente |

## Limites

- A plataforma não compila Java, C#, Delphi nem outras linguagens. Ela registra o resultado que você informa.
- Texto com padrão de senha ou chave é recusado.

## Veja também

- [Integração e entrega](entrega.md)
- [Personas e especialidades](../cadastros/personas.md)
- [Todas as operações e campos](../referencia-operacoes.md)
