# 134 · Conhecimento, habilidades, ferramentas e memória

Fase 4 · Depende de: 132 · Pedidos 12, 18 e 20

## Objetivo

Dar um caminho único para o que os agentes sabem e usam, com autor e responsável reais.

## Ponto de partida

- Conhecimento está em quatro lugares: `rag81.py` (bases), `bindings82.py` (ligação com agentes), `editor47.py` (documentos publicados) e `catalog.py` (regras, chamadas de DNA).
- Memória está em dois: `memories.py` e `mem107.py`.
- Habilidades e ferramentas estão em `skills.py`, `library.py`, `kits57.py` e no catálogo da 115.
- O vetor atual compara termos e não reconhece sinônimos.

## Construir

1. **Bases de conhecimento** com abas:
   - **Bases:** o que contém, responsável, sensibilidade e situação;
   - **Conteúdo:** documentos, origem, versão, aprovação e indexação;
   - **Quem usa:** agentes, setores e processos ligados, com permissão e motivo;
   - **Testar:** pergunta, trechos encontrados, fonte e o que o agente veria.
2. **Uma frase para cada conceito** na introdução: documento é o texto aprovado; base reúne documentos para busca; regra é obrigatória e não depende de busca; memória é o que se aprendeu no trabalho.
3. **Ligação nos dois sentidos:** da base para o agente e da ficha do agente para a base. É o mesmo registro.
4. **Parâmetros técnicos** (tamanho do trecho, sobreposição, relevância) em Avançado, com padrão, efeito explicado e aviso quando exigem reindexar. Informe com clareza o limite da busca atual.
5. **Memória** em uma tela: proposta, em revisão, vigente, contestada, vencida e esquecida, com origem, escopo e quem confirmou. Política e índice técnico ficam em Avançado.
6. **Habilidades** com finalidade, instruções em Markdown, exemplos, teste e versões. **Ferramentas** com o que fazem, efeito (lê, grava ou envia para fora), risco, credencial por referência e quem pode usar.
7. **Autor e responsável** são usuários em documento, base, regra, memória, habilidade, ferramenta e persona. O autor é quem criou e não é editável. O responsável é escolhido e pode mudar, com registro. O aprovador é outra pessoa.
8. **Migração** dos nomes gravados para a chave do usuário na exibição. Eventos antigos não são reescritos.
9. **Remova a duplicidade** de telas e de rotas depois de provar que todas as operações têm lugar.
10. **Pendências herdadas da etapa 83**, listadas na auditoria: avalie correção automática de inclinação e PDF pesquisável com o que já está instalado. Se exigirem pacote novo ou não couberem, mantenha registradas. Não oculte.

## Pronto quando

- Em instância vazia: criar documento, publicar por outra pessoa, criar base, indexar, ligar a um agente, testar e ver a citação na atividade.
- A busca pelo nome antigo de cada tela leva à nova. Não há dois itens de conhecimento no menu com o mesmo papel.
- Tirar o acesso do agente à base vale na próxima atividade. Regra obrigatória continua presente com a busca desligada.
- O responsável suspenso aparece na prontidão, e nenhum registro novo aceita nome livre.
- As suítes `rag81`, `rag82`, `mem107`, `kits57`, `markdown84` e as telas correspondentes passam.

## Commit

`feat(conhecimento): [134] unificar bases, memória, habilidades e ferramentas com responsáveis`
