# Sistemas e APIs

Cadastra serviços de fora para uso dos agentes, com operações limitadas e aprovadas.

Menu: **Integrações → Sistemas e APIs**. Situação: simulado. Nenhum serviço externo é chamado. A aba **APIs** conversa só com uma loja fictícia local. **Conectores** e **Serviços e Git** só existem na simulação. **Google Workspace** nunca foi usado com uma conta real.

## Quem pode

| Ação | Quem |
|---|---|
| Ver | Perfis Administrador, Operador, Suporte e Auditor |
| Testar e usar uma conexão | Administrador e Operador |
| Cadastrar, ativar, suspender e revogar | Administrador |
| Ligar ou desligar a central | Administrador |

Quem criou uma conexão não ativa a própria.

## Antes de começar

A senha ou a chave nunca entra nesta tela. A conexão guarda só o nome de uma referência do cofre.

## APIs

### Conectar um serviço

1. Se o serviço pede credencial, use **Criar referência**. Escreva só o nome.
2. Abra **Nova conexão**.
3. Marque **Autorizar rede local** e escreva **Motivo do acesso local**.
4. Em **O que a conexão pode fazer**, marque leitura, escrita ou as duas.
5. Use **Criar conexão** e depois **Testar conexão**.
6. Abra **Importar operações**. Cole o contrato OpenAPI ou a coleção Postman 2.1. Vazio usa o contrato da loja fictícia.
7. Outra pessoa usa **Ativar como revisor**.

### Entregar uma operação a um agente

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

## Conectores

1. Use **Instalar integração** e escolha **Modelo pronto**.
2. Confirme em **Instalar desativada**.
3. Use **Testar conexão** e **Publicar leitura**.
4. Use **Consultar por alias**.

São modelos locais e só de leitura.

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

## Resultado

A conexão ativa mostra a versão e a situação. Cada chamada fica no **Histórico do módulo**, sem a credencial.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Servidor fictício só existe na simulação` | Conexão criada na homologação ou na produção | Use a simulação para o ensaio |
| `Autoaprovação recusada: ative com outra pessoa` | Quem criou tentou ativar | Peça a outra pessoa |
| `Escolha a referência do cofre` | A autenticação pede credencial | Crie e escolha a referência |
| `Operação alterada. Gere e aprove outra ferramenta` | O contrato mudou | Gere a ferramenta outra vez |
| `Ativação exige teste e outra pessoa` | O Google não foi testado ou é a mesma pessoa | Teste e peça a outra pessoa |

## Limites

- A opção de OAuth 2.0 com consentimento em **APIs** não tem como ser concluída pela tela.
- Certificado de cliente não é aceito.
- O contrato pode ter até 50 operações.

## Veja também

- [Ferramentas e habilidades](../cadastros/ferramentas.md)
- [Acesso externo à plataforma](externo.md)
- [Segurança e privacidade](../governanca/seguranca.md)
