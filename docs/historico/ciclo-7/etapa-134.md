# 134 · Conhecimento, habilidades, ferramentas e memória

- Estado: validada localmente em 2026-12-26 (America/Sao_Paulo).
- Base: commit da etapa 132, branch `forgeia/ciclo-7-119-142`. A ordem da fase é 132, 134, 133.

## O que mudou

| Item | Onde |
|---|---|
| **Bases de conhecimento** com Bases, Conteúdo, Quem usa e Testar | [saberes.py](../../../apps/api/saberes.py), [Bases.jsx](../../../apps/web/Bases.jsx) |
| Uma ligação só entre base e agente, setor ou processo, vista e feita dos dois lados | [Ligacoes.jsx](../../../apps/web/Ligacoes.jsx), aba **Conhecimento** do agente |
| Ajuste técnico em **Avançado**, com padrão, efeito e aviso de reindexação; o limite da busca aparece na tela | Bases |
| **Memória** em uma tela, com seis situações, prazo, origem e quem confirmou | [Memoria.jsx](../../../apps/web/Memoria.jsx), [mem107.py](../../../apps/api/mem107.py) |
| **Habilidades** com rascunho editável, teste, comparação de versões, baixar e trazer | [Skills.jsx](../../../apps/web/Skills.jsx), [skills.py](../../../apps/api/skills.py) |
| **Ferramentas** com efeito, risco, credencial por referência, quem pode usar e quem usa | [Library.jsx](../../../apps/web/Library.jsx), [library.py](../../../apps/api/library.py) |
| Autor fixo e responsável escolhido em documento, base, regra, memória, habilidade, ferramenta e persona | [Autoria.jsx](../../../apps/web/Autoria.jsx), [responsaveis.py](../../../apps/api/responsaveis.py) |
| Endereços e nomes antigos levam ao lugar novo | [telas.json](../../../apps/web/telas.json) |
| Leitura de arquivos corrige inclinação e gera PDF pesquisável, sem pacote novo | [office66.py](../../../apps/api/office66.py), [FileLibrary.jsx](../../../apps/web/FileLibrary.jsx) |

As telas antigas `Retrieval.jsx` e `Bindings.jsx` saíram depois que todas as operações ganharam lugar. Nenhuma tabela nova.

## Decisões

- Quem pede uma ligação não a aprova. Pedido de quem não responde pela base é decidido pelo responsável dela. Para tirar o acesso basta responder pela base ou pelo agente, ou poder aprovar.
- Os nomes gravados em eventos antigos não mudam. A tela mostra a pessoa pela chave do usuário.
- A conferência de versão vale para o registro, não para o módulo inteiro. Antes, uma mudança em outra base fazia a tela pedir atualização.
- Agentes, setores e etapas escritos à mão no documento foram substituídos pela ligação da base. O que já estava gravado continua no histórico.

## Defeitos achados e corrigidos

- A etapa 132 deixou uma referência inválida no gerador do Kit de Finanças. Só aparecia ao refazer a imagem do serviço de documentos. Corrigido e coberto por `finance74`.
- A lista de ligações levava mais de 10 s com 191 bases. Agora leva 0,8 s.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/saberes134.py ensaio
sh tests/suite.sh rag81 rag82 mem107 kits57 library83
sh tests/suite.sh tela81.mjs tela82.mjs tela107.mjs tela134.mjs
```

## Resultado

| Critério | Resultado |
|---|---|
| Documento, publicação por outra pessoa, base, índice, ligação, teste e citação na atividade | Aprovado em instância vazia (`saberes134`) |
| Nome antigo leva à tela nova; menu sem dois itens com o mesmo papel | Aprovado (`tela134`, `telas129`) |
| Tirar o acesso vale na próxima atividade | Aprovado em instância vazia e na tela |
| Regra obrigatória presente com a busca parada | Aprovado (`saberes134`, `rag82`) |
| Responsável suspenso na Prontidão; nome livre recusado | Aprovado |
| Operações das telas | 1.023 conferidas, nenhuma perdida |
| Larguras, contraste, nomes e alvos | Aprovados nas cinco larguras |
| Suítes de serviço | rag81, rag82, mem107, kits57, markdown84, library83, documents66, finance74, editor47, lib88, cat115, graph108, profiles83, personas88, orch58 e extract81 |
| Em instância vazia | saberes134, dependencias130, faltas130 e essencial122 |
| Telas | tela47, tela57, tela81, tela82, tela83, tela83b, tela83c, tela84, tela88, tela107, tela129, tela134, gravar131 e tutoriais118 |

`rag82` e `mem107` falharam uma vez cada, por sobra de rodada interrompida e por código sorteado sem número. Os dois testes foram tornados independentes disso.

## Limites

- A busca compara palavras. Ela não reconhece sinônimos, e a tela avisa.
- A correção de inclinação vai até 12 graus.
- O PDF pesquisável é entregue até 2 MB. Acima disso a tela informa o tamanho.
- O roteiro automático cobre os tutoriais 7 a 17. O texto dos tutoriais 1, 3 e 5 foi refeito para as telas novas. As telas têm teste próprio, mas esses três não foram seguidos passo a passo.
- PPT antigo continua sem leitura: exigiria trocar o LibreOffice validado.

## Reversão

`git revert` do commit desta etapa. As ligações com setor ou processo não são lidas pela versão anterior e ficam sem efeito.
