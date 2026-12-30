# Ferramentas e habilidades

Ferramenta é uma ação que o agente pode executar. Habilidade é uma instrução testada que ele segue. O catálogo guarda recursos revisados para reaproveitar.

Menu: **Cadastros da fábrica → Ferramentas e habilidades**. Situação: real. As ferramentas executam só peças da própria plataforma. O código de um agente roda isolado, sem rede. Conectores com serviços de fora dependem de credencial no cofre.

## Quem pode

| Permissão ou função | O que faz |
|---|---|
| Quem lê Conhecimento | Vê ferramentas e habilidades |
| Ação Autorizar ferramenta | Cria e publica ferramentas |
| Ação Editar skill | Cria e ativa habilidades |
| Outra pessoa, diferente de quem criou | Revisa |
| Função Engenharia, com permissão para gravar em Conhecimento | Revisa ferramenta própria |
| Produto, Operações ou QA | Autoriza a chamada que espera uma pessoa |
| Quem lê Parâmetros da fábrica | Vê o catálogo |
| Funções Engenharia e QA | Revisam recursos do catálogo |
| Ação Gerenciar modelo | Ativa, importa e revoga no catálogo |

## Ferramentas

| Tipo | Para que serve |
|---|---|
| Ferramenta | Executa uma verificação ou consulta pronta. |
| Integração | Usa um conector. Pode pedir credencial. |
| Condição | Compara um valor e escolhe o caminho. |
| Referência | Aponta para um documento ou uma capacidade. |

### Criar e publicar

1. Abra a aba **Ferramentas** e escolha **Nova ferramenta**.
2. Escolha **Tipo** e **O que ela executa**.
3. Preencha nome, descrição e **Quem pode usar**. Vazio vale para todos os tipos de agente.
4. Escolha **Salvar rascunho** e depois **Conferir**.
5. Outra pessoa escolhe **Aprovar revisão**.
6. Escolha **Publicar**.
7. Na aba **Testar**, use **Executar**.

Depois, marque a ferramenta no passo **O que usa** do [agente](agentes.md). Publicar não concede.

### Vincular uma credencial

1. Guarde o segredo no cofre. Veja [Sistemas e APIs](../integracoes/sistemas.md).
2. Na ferramenta, escolha **Vincular credencial**.
3. Selecione a referência. O segredo nunca aparece.

### Tirar de uso

- **Suspender** interrompe e tem volta.
- **Marcar como antiga** avisa que há opção melhor.
- **Revogar** encerra de vez.

## Liberação para agentes

A aba **Liberação para agentes** é a lista única do que um agente pode usar no trabalho. A cada chamada o servidor confere, nesta ordem:

1. A ferramenta existe e está ativa.
2. A fábrica liberou.
3. O setor não bloqueou.
4. O agente recebeu.
5. A tarefa permite.
6. Os argumentos respeitam os limites.
7. A política de autonomia decide: fazer, pedir uma pessoa ou só simular.

O que o modelo escreve não muda nenhuma dessas respostas. A descrição da ferramenta também não.

### Liberar com limite

1. Em **Prontas**, abra o cartão da ferramenta e escolha **Liberar**.
2. Preencha os limites, separados por vírgula. Vazio não limita.
3. Se quiser, marque **Sempre pedir uma pessoa antes de usar**.
4. No [agente](agentes.md), marque a ferramenta no passo **O que usa**.

| Ferramenta pronta | O que faz |
|---|---|
| Listar, ler e gravar arquivo | Só na área da tarefa. Os arquivos internos da fábrica são só leitura. |
| Buscar na memória e buscar demandas | Só o que o agente alcança. |
| Executar código | Python ou JavaScript, até 10 segundos, sem rede. |
| Calcular, converter e validar dados | Não leem dado da fábrica. |
| Pedir imagem | Só registra o pedido em [Mídia](../producao/midia.md). Uma pessoa confere o custo e confirma antes de gerar. |

API, banco e MCP vêm de [Sistemas e APIs](../integracoes/sistemas.md): cada operação liberada lá vira uma ferramenta aqui. Navegador e mensagem aparecem em **De outras telas** com o motivo de ainda não funcionarem.

### Autorizar uma chamada

Quando a ferramenta pede uma pessoa, o trabalho pausa e aparece em **Esperam uma pessoa**, com os argumentos exatos.

1. Abra [Autonomia e emergência](../governanca/autonomia.md).
2. Em **Pedidos de ação**, abra **Decidir**.
3. Leia os argumentos, escolha e escreva o motivo.

Quem pediu o trabalho não decide. A autorização vale para uma chamada. Se o agente mudar o argumento, pede outra. A recusa volta a ele com o motivo.

### Criar uma ferramenta própria

1. Copie `apps/api/proprias/contar_palavras.py` com outro nome. O nome do arquivo é o nome da ferramenta.
2. Preencha `FERRAMENTA`, escreva pelo menos um caso em `TESTES` e a função `executar`.
3. Suba o ambiente de novo. Em **Próprias**, escolha **Testar** e depois **Pedir revisão**.
4. Uma pessoa de Engenharia lê o código e usa **Decidir revisão**.
5. Escolha **Liberar** e entregue ao agente.

Se o arquivo mudar, a revisão perde o valor e a ferramenta para.

### Saber por que um agente não pode

Use **Conferir permissão**. O resultado diz em qual das sete conferências parou, sem executar.

## Habilidades

### Escrever uma habilidade

1. Abra a aba **Habilidades** e escolha **Nova habilidade**.
2. Preencha nome, finalidade e **Instruções**, até 8.000 caracteres.
3. Dê exemplos e escreva **Como testar**.
4. Em **Vale para**, escolha onde ela se aplica.
5. Escolha **Salvar rascunho**.
6. Na aba **Testar**, use **Experimentar**.
7. Outra pessoa escolhe **Aprovar**.
8. Escolha **Ativar**.

Para mudar uma habilidade em uso, escolha **Criar nova versão**. **Bloquear** não tem volta.

### Combinar habilidades

1. Abra **Combinar**.
2. Escolha as habilidades e use **Ver a combinação**.
3. Resolva os conflitos.
4. Use **Iniciar trabalho com estas versões** para fixá-las.

### Trazer de um arquivo

Use **Trazer de arquivo** e **Trazer como rascunho**. O conteúdo passa pela mesma revisão.

## Catálogo

O catálogo aceita processos, modelos de fábrica, agentes, personas, habilidades, ferramentas, prompts e relatórios já aprovados.

### Publicar um recurso

1. Abra a aba **Catálogo** e escolha **Publicar no catálogo**.
2. Escolha o recurso, a licença e escreva o que mudou.
3. Outra pessoa, de Engenharia ou QA, aprova a versão.
4. Quem gerencia modelos ativa a versão neste projeto.

### Levar a outra fábrica

1. Use **Exportar pacote**. O arquivo é assinado. É preciso ter as ações Exportar e Estrutura.
2. No destino, confira com **Prévia do pacote**.
3. Use **Importar para revisão**.

Recursos com a licença “Uso interno (não exportar)” ficam de fora. Pessoas, permissões e segredos não viajam.

## Resultado

A ferramenta fica Publicada e a habilidade fica Ativa. **Quem usa** mostra os agentes ligados à ferramenta.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Vincule uma referência” | Falta a credencial. | Use **Vincular credencial**. |
| “Você não pode revisar…” | Você criou ou não tem permissão. | A mensagem diz quem pode. |
| “Só dá para testar depois de publicar.” | A ferramenta é rascunho. | Conclua a revisão. |
| “Conflito de finalidade. Inative a versão sobreposta.” | Duas habilidades ativas para o mesmo fim. | Inative uma. |
| “Variável desconhecida…” | O texto usa uma troca que não existe. | Use {demanda} ou {projeto}. |
| “A fábrica não liberou a ferramenta…” | Falta a liberação. | Use **Liberar**. |
| “O arquivo da ferramenta… mudou depois da revisão.” | O código não é mais o que foi lido. | Teste e peça outra revisão. |
| “Efeito incerto”, ou “pode já ter acontecido” | O ambiente caiu no meio da chamada. | Confira o efeito antes de pedir de novo. |
| “Instrução insegura…” | O texto tenta pular regra ou levar código. | Reescreva o trecho. |

## Limites

- Uma habilidade não dá acesso a ferramenta nem dispensa aprovação.
- O teste de ferramenta aceita até 80 caracteres e dura até 2 segundos.
- Ninguém envia código próprio por esta tela. Ferramenta própria entra pela pasta do projeto.
- Uma ferramenta que falha devolve o erro ao agente e conta no limite de ferramentas do trabalho.

## Veja também

- [Tutorial: do SQL à ferramenta](../../tutoriais/sql-ate-ferramenta.md)
- [Exportar e importar](../sistema/portabilidade.md)
