# Segurança do conhecimento

- **Público:** administração, Operações e auditoria
- **Menu:** Conhecimento → Bases de conhecimento
- **Situação:** real no laboratório, perfil de simulação

## Passos

1. Classifique cada documento e inclua só o que o agente precisa.
2. Prefira ligar a um **Agente**. Ligue ao **Setor** ou ao **Processo** só quando todos precisarem.
3. Para barrar um uso, crie a ligação com **Negar em vez de permitir**. A negação vence qualquer permissão.
4. Confira a aba **Histórico** da base depois de cada mudança.

## O que o sistema garante

- O banco isola as fábricas por política de linha. Uma fábrica não enxerga bases de outra.
- Só o motor local recebe conteúdo das bases.
- Trecho recuperado é dado e não instrução: um texto indexado não concede permissão nem altera regra.
- As regras obrigatórias da fábrica entram sempre, mesmo com a busca parada.
- Quem pede uma ligação não a aprova.
- Os registros guardam impressões digitais, versões e contagens, sem o conteúdo.
- A validade tira o documento dos resultados e não apaga cópias de segurança.

## Conferir

Na aba **Testar**, repita a pergunta com um agente sem ligação. O resultado esperado é nenhum trecho das bases.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Um agente viu mais do que deveria | Em **Quem usa**, filtre o agente e clique em **Tirar acesso**. Vale a partir da próxima atividade. |
| Texto com padrão de segredo recusado | Troque o valor por uma referência do cofre. Nunca cadastre senha ou token. |

## Desativar e desfazer

Tire o acesso, retire o documento e, se necessário, desative a base.

Veja também: [quem usa cada base](vinculacao-rag-agentes.md)
