# Google Drive e Workspace

- **Público:** responsável por integrações, com apoio de quem administra o Google Cloud
- **Menu:** Integrações → Sistemas e APIs → aba Google Workspace
- **Situação:** validado apenas contra servidor simulado local. Nenhuma conta Google real foi conectada, portanto consentimento, cotas e mensagens reais ainda não foram observados

## Preparar o projeto no Google Cloud

Estes passos são feitos fora do ForgeIA, por quem tem autoridade sobre a conta. Confira os nomes atuais na documentação do Google.

1. Crie um projeto separado para teste.
2. Ative somente as APIs das operações desejadas: Drive, Docs, Sheets, Slides ou Forms.
3. Configure a tela de consentimento e inclua só usuários de teste.
4. Crie um cliente OAuth do tipo aplicativo da Web.
5. Cadastre como URI de retorno exatamente o mesmo endereço HTTPS informado no ForgeIA. Um caractere diferente causa recusa.
6. Guarde o segredo do cliente no cofre. No ForgeIA entra só a referência.

> **Impedimento conhecido para conta real:** a referência do segredo do cliente é guardada, mas esta versão ainda não a resolve nem a envia ao provedor. O Google exige esse segredo em clientes do tipo Web, então a conexão real deve falhar na troca do código até que o cofre seja ligado e testado com uma conta autorizada.

## Escopos mínimos

O ForgeIA calcula os escopos a partir das operações marcadas.

| Operação | Escopo |
|---|---|
| Buscar, listar, ler e exportar do Drive | `drive.readonly` |
| Criar pasta, enviar, copiar e atualizar | `drive.file` |
| Ler Docs e Sheets | `documents.readonly`, `spreadsheets.readonly` |
| Escrever em Docs, Sheets e Slides | `documents`, `spreadsheets`, `presentations` |
| Criar formulário e ler respostas agregadas | `forms.body`, `forms.responses.readonly` |

## Conectar e ativar

1. Em **Nova conexão**, informe nome, alias, projeto, Client ID, referência do segredo, URI de retorno, pasta raiz e operações. Clique em **Cadastrar**.
2. Inicie o consentimento e abra o endereço mostrado em **Abra o consentimento**.
3. Conclua o retorno. Depois do consentimento, copie o endereço completo da barra do navegador, cole em **Endereço de retorno após o consentimento** e clique em **Concluir conexão**. O endereço contém um código de uso único: não o compartilhe.
4. Clique em **Testar sem alterar**. O teste confere escopos e pasta raiz.
5. Outra pessoa, com permissão de aprovar entrega, clica em **Ativar**.

## Atribuir a personas, skills e pastas

1. Em **Atribuir a agente, setor, líder…**, escolha destino, modo, persona, ações e pastas.
2. Confira **Acesso efetivo do agente**. O resultado é a interseção entre a conexão e todas as atribuições: cada nova regra só pode restringir.
3. No modo Manual, cada uso pede confirmação. Mover, compartilhar e excluir exigem autorização de uso único.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Arquivo fora do escopo | Ele não está sob a pasta raiz. Atalhos também são conferidos no destino |
| Reconexão necessária | A renovação foi revogada. Refaça o consentimento |
| Conflito de versão | O arquivo mudou no Drive. Leia de novo antes de atualizar |
| Conta de serviço não conecta | A troca de token por conta de serviço não está implementada. Use OAuth de usuário |

## Desconectar e revogar

**Desconectar** interrompe o uso. **Revogar** também invalida o token no provedor e tira do RAG os arquivos indexados. Depois, remova o acesso do aplicativo na conta Google e apague o cliente OAuth se não for mais usá-lo.
