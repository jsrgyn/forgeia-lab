# Sistemas e APIs

Liga os agentes a APIs, bancos de dados e servidores MCP. Você escolhe cada operação, e nada nasce ligado.

Menu: **Integrações → Sistemas e APIs**. Situação:

| Aba | Situação |
|---|---|
| **Sistemas** | Real na homologação e na produção. Na simulação só respondem sistemas de exemplo |
| **Google Workspace** | Nunca foi usada com uma conta real |
| **Serviços e Git**, **Ensaio de APIs**, **Ensaio de conectores** | Só ensaio, na simulação |

A aba **Sistemas** foi provada contra servidores de teste. Ainda não foi usada com um serviço de verdade.

## Quem pode

| Ação | Quem |
|---|---|
| Ver | Perfis Administrador, Operador, Suporte e Auditor |
| Conferir e experimentar uma leitura | Administrador e Operador |
| Cadastrar, guardar credencial, liberar, ligar, desligar e revogar | Administrador |
| Aprovar o fornecedor | Quem pode decidir em **Segurança e privacidade** e não fez o cadastro |
| Aprovar uma consulta escrita | Função Engenharia, por quem não a escreveu |

## Antes de começar

- O sistema precisa ter nome público e HTTPS válido. Endereço da rede interna é recusado.
- Peça uma credencial própria para o ForgeIA, com o mínimo de acesso.
- Só você digita a credencial, na tela. Ela vai para o cofre e não volta a aparecer.
- A chave não pode ir no endereço. O sistema precisa aceitar cabeçalho.

## Ligar um sistema

1. Cadastre com **Cadastrar API**, **Cadastrar banco PostgreSQL** ou **Cadastrar servidor MCP**.
2. Use **Guardar credencial**, se não informou no cadastro.
3. Outra pessoa usa **Decidir sobre o fornecedor**.
4. Use **Liberar leitura** nas operações que o agente vai consultar.
5. Use **Experimentar leitura** ou o botão que confere o banco ou busca as ferramentas. Você vê o mesmo que o agente veria.
6. Use **Ligar para os agentes**.
7. No cadastro do agente, passo **O que usa**, marque as operações.

O cartão do sistema diz o que ainda falta fazer.

### API REST e GraphQL

- Cole o contrato OpenAPI 3 ou a coleção Postman 2.1. Sem contrato, use **Escrever operação à mão**.
- Em **Campos da resposta que o agente recebe**, liste só o necessário. O resto é cortado antes de chegar ao agente.
- Trocar o contrato ou acrescentar um caminho exige guardar a credencial de novo.

| Autenticação | O que digitar na credencial |
|---|---|
| **Bearer** | Só a chave, sem a palavra Bearer |
| **Usuário e senha** | `usuario:senha` |
| **Chave em cabeçalho** | A chave. Informe o nome do cabeçalho |
| **OAuth de cliente** | `id:segredo`. Informe o endereço do token |

### Banco PostgreSQL

1. Crie no banco uma conta que **só lê**. Conta que grava ou administra é recusada.
2. Cadastre com `usuario:senha` e use **Conferir conta e tabelas**.
3. Em **Escolher tabelas e colunas**, liste o que pode ser lido.
4. Crie a operação de uma destas formas:

| Forma | Quando usar |
|---|---|
| **Criar visão** | O agente só preenche os filtros. É a mais segura |
| **Escrever consulta com parâmetros** | A consulta é fixa e outra pessoa a aprova |
| **Permitir consulta escrita pelo agente** | O agente escreve o SELECT. Cada consulta espera uma pessoa, a menos que você dispense |

Toda leitura para em 15 segundos e em 200 linhas. MySQL e SQL Server ainda não funcionam.

### Servidor MCP

- Use **Buscar ferramentas do servidor** e libere uma por uma.
- Descreva a ferramenta com as suas palavras. O texto do servidor aparece só para você.
- Se o servidor mudar uma ferramenta, o sistema se desliga sozinho. Leia o motivo, busque de novo e libere outra vez.
- O **servidor MCP local** roda sem rede, sem banco e sem segredo.

## Quando o agente grava

- Escrita pede **Liberar escrita**, separada da leitura.
- Cada gravação espera uma pessoa, que vê os dados exatos.
- Uma gravação aprovada sai uma vez, mesmo que o trabalho caia e recomece.
- Se a conexão cair depois do envio, a tarefa avisa que a gravação **pode ter acontecido**. Confira no outro sistema antes de pedir de novo.

## Desligar

- **Desligar para os agentes** vale na hora, inclusive para a chamada em curso. O motivo aparece na tarefa.
- **Revogar sistema** encerra de vez.
- **Chamadas recentes** mostra quem chamou, quando e o resultado, sem o conteúdo.

## Serviços e Git

1. Escolha o serviço e use **Consultar**. As respostas de Trello, GLPI, GitHub e outros são exemplos gravados.
2. Sincronize um cartão ou chamado para criar uma demanda.
3. **Propor alteração de código** monta um pedido de mudança local. Nada vai ao repositório.

## Google Workspace

1. Use **Nova conexão** com o identificador do aplicativo no Google e a pasta raiz.
2. Marque só as operações necessárias em **Operações permitidas**.
3. Use **Conectar (consentimento)**, copie o endereço final e use **Concluir conexão**.
4. Use **Testar sem alterar**. Outra pessoa usa **Ativar**.
5. Em **Quem pode usar esta conexão**, use **Atribuir**. Escolha a quem vale, o modo e as ações.

**Desconectar** apaga a credencial guardada. **Revogar** encerra a conexão de vez. Mover, compartilhar, excluir e publicar formulário exigem autorização específica. A tela ainda não oferece essa autorização, então essas ações ficam bloqueadas.

Na simulação, um servidor simulado local responde no lugar do Google. A opção **Conta de serviço** aparece no cadastro, mas segue o mesmo consentimento de usuário. Um uso real ainda depende de levar esta tela ao serviço de saída, de fornecedor aprovado e conta autorizada.

## Ensaio de APIs

Exercício da simulação com uma loja fictícia. Para uso de verdade, prefira a aba **Sistemas**.

### Conectar um serviço

1. Se o serviço pede credencial, use **Criar referência**. Escreva só o nome.
2. Abra **Nova conexão**.
3. Marque **Autorizar rede local** e escreva **Motivo do acesso local**.
4. Em **O que a conexão pode fazer**, marque leitura, escrita ou as duas.
5. Use **Criar conexão** e depois **Testar conexão**.
6. Abra **Importar operações**. Cole o contrato OpenAPI ou a coleção Postman 2.1. Vazio usa o contrato da loja fictícia.
7. Outra pessoa usa **Ativar como revisor**.

### Gerar uma ferramenta de ensaio

1. Na conexão, marque as operações e use **Gerar ferramentas em rascunho**.
2. Aprove a ferramenta e atribua o pacote em **Cadastros da fábrica → Personas e especialidades → Pacotes**.
3. Teste em **Usar uma ferramenta**. A leitura roda na hora.
4. A escrita mostra antes a prévia. Nada é enviado até **Confirmar escrita**.

### Mudar ou encerrar

- **Editar conexão** cria outra versão e volta a conexão para rascunho.
- **Suspender, retomar ou revogar** pede motivo e vale na hora para todos os agentes.
- Em **Manutenção**, o botão de desativar desliga todas as conexões da fábrica.

| Campo | Regra |
|---|---|
| **Chamadas por minuto** | De 1 a 600 |
| **Tentativas adicionais** | Até 5. Vale só para chamada que pode repetir |
| **Não repetir a mesma escrita** | Envia uma chave de idempotência |
| **Cabeçalhos públicos (JSON)** | Não aceita credencial |

## Ensaio de conectores

1. Use **Instalar integração** e escolha **Modelo pronto**.
2. Confirme em **Instalar desativada**.
3. Use **Testar conexão** e **Publicar leitura**.
4. Use **Consultar por alias**.

São modelos locais e só de leitura.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Libere pelo menos uma operação antes` | Nada foi liberado | Use **Liberar leitura** |
| `Confira o sistema antes de ligar` | Falta a conferência, ou a credencial mudou | Use **Experimentar leitura**, **Conferir conta e tabelas** ou **Buscar ferramentas do servidor** |
| `Na simulação só há sistemas de exemplo` | Sistema real na simulação | Cadastre na homologação |
| `Esta operação mudou. Ela precisa ser liberada outra vez.` | O contrato ou o servidor mudou | Confira e libere de novo |
| `Ativação exige teste e outra pessoa` | O Google não foi testado ou é a mesma pessoa | Teste e peça a outra pessoa |

## Limites

- Cada sistema tem até 50 operações.
- Certificado de cliente e OAuth com consentimento de pessoa não são aceitos na aba **Sistemas**.
- Um servidor MCP que exija parâmetro em cabeçalho próprio não é atendido.

## Veja também

- [Ferramentas e habilidades](../cadastros/ferramentas.md)
- [Acesso externo à plataforma](externo.md)
- [Segurança e privacidade](../governanca/seguranca.md)
