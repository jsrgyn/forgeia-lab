# 170 · README, manuais e configuração

Fase 6 · Depende de: 169 · Pedido 23

## Objetivo

A documentação descreve o produto como ele ficou, do início rápido à operação, sem citar etapa, ciclo ou commit.

## Ponto de partida

- A estrutura da documentação já é por produto. `docs118.py`, `guarda142.py` e `manual142.py` conferem ligações, comandos e linguagem. Frases como "não há modelo de linguagem ligado" ficaram velhas.

## Construir

1. **README**: visão, imagem nova com dados inventados, conceito com a analogia da empresa, capacidades, arquitetura com o serviço de saída, início rápido, situação e limites.
2. **Subir cada ambiente**: simulação, homologação e produção, com serviço de saída, modelo local, segundo fator, atualização a partir da versão anterior e retorno.
3. **Provedores**, um guia por provedor: criar a chave no site oficial, permissões mínimas, limite de gasto também no provedor, cadastrar, testar, regras próprias, uso dos dados, custo, erros e revogação. Diga por que a assinatura comum não substitui a chave e como a ponte pessoal funciona, se existir.
4. **Modelo local**: instalar, escolher, ligar, medir e desligar.
5. **Equipes e fluxos**: agente, tarefa, equipe, processo, partida, ferramenta, memória, conhecimento, kit e fluxo. Quando usar cada um. Referência do YAML gerada do código, com exemplos que os testes executam.
6. **Integrações**, uma página por canal, com o que o agente pode fazer e como desligar.
7. **Segurança**: cofre, saída, conteúdo não confiável, aprovações e o que nunca colar na conversa.
8. **Configuração padrão**: a tabela da 168.
9. **Especificações** do produto e técnica, decisões de arquitetura novas, permissões, estados, dados e contratos.
10. **Guias por papel e por tela** revistos, com nomes e caminhos novos. A ajuda da tela aponta para o guia certo.
11. **Tutoriais novos**: primeira conexão, primeira equipe, primeiro fluxo com aprovação, primeira peça de imagem, equipe com vários provedores e modelo local. Cada um percorrido como está escrito.
12. **Licenças de terceiros** em um arquivo, com os componentes do TailGrids e os demais pacotes.
13. **Histórico**: mova os registros de `docs/ciclo-8` para `docs/historico/ciclo-8`, com relatório final. README e manuais não apontam para lá.

## Pronto quando

- Seguindo só o manual, os três ambientes sobem, com produção em instância descartável.
- Todos os exemplos de YAML e comandos rodam em teste.
- Todo item do menu tem guia, e todo guia aponta para tela que existe.
- A busca por frases antigas, como "nenhum modelo de linguagem ligado" ou "Aba Gateway", só encontra o que ainda é verdade.
- Os testes de documentação passam e recusam uma citação de etapa plantada.
- Uma sessão de agente sem contexto segue o tutorial da primeira equipe e registra onde travou. O texto foi corrigido.

## Commit

`docs(forgeia): [170] atualizar README, manuais e padrão de configuração`
