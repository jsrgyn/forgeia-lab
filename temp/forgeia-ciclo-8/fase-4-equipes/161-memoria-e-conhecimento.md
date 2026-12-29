# 161 · Memória e conhecimento

Fase 4 · Depende de: 144, 151, 152 e 160 · Pedido 12

## Objetivo

O agente lembra o que muda decisão futura e consulta o que está escrito, cada um no seu alcance.

## Ponto de partida

- `mem107.py` tem titular, prazo, revisão, conflito, esquecimento real e alcance Pessoal, Equipe e Projeto. `memories.py` monta manifestos com sete alcances. São dois módulos para um assunto.
- `rag81.py` guarda o índice em JSON e compara vetores de frequência de termos, em Python. A busca não entende sinônimo.
- `compose.vector.yaml` cita uma imagem com `pgvector` que nunca entrou em uso. A cópia usa a mesma imagem do banco.

## Construir

1. **Memória de curto prazo**: contexto da execução, com resumo quando cresce. Acaba com ela.
2. **Memória de longo prazo** com alcance em Fábrica, Setor, Equipe, Orquestrador e Agente, resolvido pela 144. Junte `memories` e `mem107` em um só conceito, sem perder registro.
3. **Critério para guardar.** Só entra o que muda decisão futura, em uma das espécies: decisão, preferência confirmada, erro e solução, fato do cliente fictício ou limite descoberto. Cada item leva origem, data, autor, execução, confiança e validade. Conversa inteira nunca vira memória.
4. **Quem aprova**: o agente propõe. A política da fábrica diz o que entra direto (baixo risco, no alcance do próprio agente) e o que pede pessoa. O que nasceu de conteúdo não confiável sempre pede pessoa. Subir de alcance também.
5. **Repetido e contrário**: item parecido é unido com a origem de ambos. Item contrário abre conflito, e a pessoa decide.
6. **Conhecimento com embedding** de modelo, local ou de provedor, escolhido por base. Classe de dado decide se o texto pode sair. Mudar de modelo cria outro índice em segundo plano e só troca quando estiver pronto e avaliado.
7. **Busca vetorial no PostgreSQL** com `pgvector`, se aprovado, sob a mesma RLS. Se não, busca exata com limite de volume declarado. Combine com a busca por termos atual, que continua funcionando sozinha quando não há embedding.
8. **Fontes**: PDF, texto, Markdown, Word, planilha, HTML e página aprovada, com divisão por seção, versão, permissão por documento e remoção que apaga também o índice.
9. **Citação** obrigatória quando a resposta usa conhecimento, com trecho e versão. Sem trecho bom o bastante, o agente diz que não encontrou.
10. **Tela única** por alcance: o que este agente lembra e consulta, de onde veio, quando vence, e ações de corrigir, vencer e esquecer.

## Pronto quando

- Um fato guardado na execução 1 muda o resultado da execução 2, e a entrega cita a memória usada. Esquecido, deixa de influenciar.
- Matriz de alcance: cada nível lê só o que deve, no banco, na API e no contexto enviado ao servidor de contrato. Memória de um setor não aparece em outro.
- Conjunto de perguntas com sinônimo mede acerto antes e depois do embedding, com números. Sem modelo real disponível, use o servidor de contrato para o mecanismo e registre a qualidade como não medida.
- Documento removido some da busca, do índice e da memória derivada.
- Subida, cópia e restauração funcionam a partir da versão anterior com a extensão nova, na simulação e em instância descartável. Provado antes de qualquer orientação ao usuário para atualizar.
- `mem107`, `rag81`, `saberes134` e as telas de conhecimento passam.

## Commit

`feat(conhecimento): [161] organizar memória por alcance e buscar por significado`
