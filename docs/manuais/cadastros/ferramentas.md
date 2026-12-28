# Ferramentas e habilidades

Ferramenta é uma ação que o agente pode executar. Habilidade é uma instrução testada que ele segue. O catálogo guarda recursos revisados para reaproveitar.

Menu: **Cadastros da fábrica → Ferramentas e habilidades**. Situação: real. As ferramentas executam só peças da própria plataforma. Conectores com serviços de fora dependem de credencial no cofre.

## Quem pode

| Permissão ou função | O que faz |
|---|---|
| Quem lê Conhecimento | Vê ferramentas e habilidades |
| Ação Autorizar ferramenta | Cria e publica ferramentas |
| Ação Editar skill | Cria e ativa habilidades |
| Outra pessoa, diferente de quem criou | Revisa |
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
| “Instrução insegura…” | O texto tenta pular regra ou levar código. | Reescreva o trecho. |

## Limites

- Uma habilidade não dá acesso a ferramenta nem dispensa aprovação.
- O teste de ferramenta aceita até 80 caracteres e dura até 2 segundos.
- Ninguém envia código próprio por esta tela.

## Veja também

- [Tutorial: do SQL à ferramenta](../../tutoriais/sql-ate-ferramenta.md)
- [Exportar e importar](../sistema/portabilidade.md)
