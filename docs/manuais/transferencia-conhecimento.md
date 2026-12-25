# Transferir conhecimento entre projetos ou ambientes

- **Público:** administração (exporta) e autoria do destino (importa documentos)
- **Menu:** Administração → Transferência de conhecimento
- **Situação:** real no laboratório, perfil de simulação. Testada de Aurora para Boreal; entre ambientes exige a chave pública de origem instalada como confiável

## Passos

1. Na origem, marque documentos, consultas, perfis e bases e clique em **Gerar pacote**. O navegador baixa `conhecimento-86.json`.
2. No destino, escolha o arquivo em **Prévia do pacote** e veja o que será criado, versionado ou recusado.
3. Prepare o destino: abra Personalidades e clique em **Criar dados iniciais** se for importar perfis.
4. Em **Importar tipo selecionado**, importe um tipo por vez. Para bases, escolha o agente de destino.
5. Revise e publique cada item no módulo dele.

## O que não viaja

Segredos, tokens, aliases de banco, vínculos com agentes, liberações, arquivos do Drive e resultados de consultas. O pacote tem limite de 900 KB.

## Conferir

Faça na nova base a mesma pergunta usada na origem e compare fonte e relevância.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Assinatura inválida | O arquivo foi alterado ou a origem não é confiável. Não tente corrigir; gere outro pacote. |
| Somente a autoria cria rascunhos | Importe documentos com o perfil de autoria do projeto, como Eva na Boreal. |
| Nível ausente no destino | Crie os dados iniciais de Personalidades antes. |
| Conflito: já existe | A base tem o mesmo alias. Importe em outro projeto ou renomeie na origem. |

## Desativar e desfazer

Tudo chega em rascunho ou revisão. Para desistir, arquive ou revogue o item importado.

Veja também: [exercício](../tutoriais/06-transferencia-ambientes.md) · [portabilidade geral](14-portabilidade-recuperacao.md)
