# Exportar e importar

Leva a configuração de uma fábrica para outro ambiente em um arquivo ZIP assinado.

Menu: **Sistema → Exportar e importar**. Situação: real na simulação e na homologação. Na produção local, a exportação não funciona por falta da chave de assinatura.

O arquivo leva configuração: estrutura, agentes, habilidades, regras, processos e modelos. Não leva demandas, contas, dados de clientes nem credenciais.

## Quem pode

| Ação | Quem |
|---|---|
| Exportar, conferir e importar | Perfil Administrador |

Um perfil próprio com as permissões Estrutura e Exportar em parâmetros também serve.

## Antes de começar

- Os ambientes precisam estar preparados neste computador. Cada um só aceita arquivos assinados pelos ambientes que conhece.
- Para levar documentos e bases, use [Transferir conhecimento](../conhecimento/transferencia.md).

## Passos

### Exportar

1. Marque **Incluir** em cada item. **Selecionar tudo** marca a lista inteira. No item de estrutura, o botão de ramo marca também o que está abaixo.
2. Clique em **Conferir dependências**. Os itens ligados entram sozinhos. Vínculo com setor inativo não entra. Ferramenta de agente entra só como referência.
3. Leia **Dependências e omissões**.
4. Clique em **Exportar ZIP assinado**. O arquivo se chama `forgeia-config.zip`.

### Importar

1. No ambiente de destino, abra **Importar e comparar ZIP**.
2. Escolha o arquivo em **Pacote assinado**, até 2 MB.
3. Clique em **Prévia sem aplicação**.
4. Em cada item, escolha **Ação**.
5. Onde aparecer **Nome local**, escreva um nome para a ligação. Nunca escreva a credencial.
6. Refaça a prévia se mudar algo.
7. Clique em **Aprovar e registrar versão**.

| Ação | O que faz |
|---|---|
| **Criar** | Guarda um item que não existe |
| **Ignorar** | Mantém o que já existe |
| **Atualizar** | Substitui o item guardado |
| **Duplicar** | Guarda com outro nome |
| **Ligar a outro** | Usa um item já guardado no lugar do que veio |

### Voltar a uma importação anterior

1. Clique em **Histórico de importações**.
2. Escolha a versão e use o botão de restaurar.

**Reexportar versão higienizada** gera outro ZIP do que foi importado, sem os nomes locais.

## Resultado

A tela informa quantos itens foram guardados. Eles ficam inativos, como versão de referência. A importação não cria agentes, setores nem conexões nos cadastros. Faça esses cadastros nas telas próprias.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Conteúdo suspeito. Revisão obrigatória antes de exportar.` | Um texto parece senha, chave, e-mail ou documento | Corrija o cadastro e repita |
| `Pacote incompatível ou sem integridade` | O arquivo mudou ou veio de origem desconhecida | Exporte outra vez |
| `Já existe no destino` | A ação de criar foi usada em item existente | Escolha outra ação |
| `Mapeie os recursos e aprove a prévia vigente` | Falta nome local ou a prévia mudou | Preencha e refaça a prévia |
| `Download expirado ou indisponível` | Passou mais de um minuto | Exporte outra vez |
| `Revise a seleção` | O cadastro mudou depois da conferência | Confira as dependências outra vez |

## Limites

- O arquivo não substitui a [cópia de segurança](copia.md).
- Um termo como "senha" ou "token" em qualquer item escolhido bloqueia a exportação.

## Veja também

- [Transferência entre fábricas](../../tutoriais/transferencia-entre-fabricas.md)
- [Acesso externo à plataforma](../integracoes/externo.md)
- [Todas as operações e campos](../referencia-operacoes.md)
