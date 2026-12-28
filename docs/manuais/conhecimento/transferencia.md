# Transferir conhecimento

Leva documentos, consultas, perfis e bases de uma fábrica ou ambiente para outro, em um arquivo assinado.

Menu: **Conhecimento → Transferir conhecimento**. Situação: real nos três ambientes. Nada é enviado pela rede. Você baixa o arquivo e o leva.

## Quem pode

| Tarefa | Quem |
|---|---|
| Gerar pacote | Administrador, Curador de conhecimento, Auditor |
| Exportar uma base | o responsável pela base, com um desses perfis |
| Importar | Administrador, Curador de conhecimento |
| Importar documentos | um desses perfis, com função Autoria ou Produto |

## Antes de começar

- A base precisa estar ativa.
- No destino, os níveis de perfil usados no pacote precisam existir.
- Entre ambientes, o destino precisa conhecer a chave pública da origem. Veja [Operação da instalação](../../instalacao/operacao.md).
- Para importar bases, tenha no destino um agente sob sua responsabilidade.

## Passos

### Gerar o pacote

1. Na origem, abra **Conhecimento → Transferir conhecimento**.
2. Marque os itens, com até 30 de cada tipo.
3. Escolha **Gerar pacote**.
4. Guarde o arquivo baixado.

O arquivo pode ter até 900 KB.

### Conferir e importar

1. No destino, abra a mesma tela e escolha o arquivo.
2. Leia a **Prévia do pacote**. Nada é gravado até aqui.
3. Escolha um tipo.
4. Se for base, escolha o **Agente de destino (bases)**.
5. Escolha **Importar tipo selecionado**.
6. Repita para os outros tipos.

| Na prévia | O que acontece ao importar |
|---|---|
| criar | o item nasce em rascunho ou revisão |
| versão | outra versão entra em revisão |
| cópia | o item entra com outro nome |
| conflito | o item já existe e não é importado |

### Colocar em uso

1. Peça a revisão de cada documento em [Documentos](documentos.md).
2. Confira o índice e as ligações em [Bases de conhecimento](bases.md).

## Resultado

Os itens aparecem nas telas deles, à espera de revisão. O índice da base é refeito no destino. A base importada nasce restrita.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Origem sem chave de confiança | o destino não conhece a origem | instale a chave pública da origem |
| Assinatura inválida: pacote alterado ou origem não confiável | o arquivo mudou ou veio de outro lugar | gere e baixe de novo |
| Nível ausente no destino | falta um nível de perfil | cadastre em [Personas e especialidades](../cadastros/personas.md) |
| A base não aparece para exportar | base desativada ou sob outra pessoa | peça ao responsável |

## Limites

- O pacote não leva segredos, vínculos com agentes, aprovações, arquivos de drive nem resultados de execução.
- A aprovação da origem não vale no destino.
- Para copiar a instalação inteira, use a cópia de segurança em [Cópia e recuperação](../sistema/copia.md).

## Veja também

- [Transferência entre fábricas](../../tutoriais/transferencia-entre-fabricas.md)
- [Portabilidade](../sistema/portabilidade.md)
- [Referência de operações](../referencia-operacoes.md)
