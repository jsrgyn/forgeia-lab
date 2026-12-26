# Segurança do conhecimento

- **Público:** administração, Operações e auditoria
- **Menu:** Conhecimento → Bases de conhecimento → aba Bases e coleções e Conhecimento → Bases de conhecimento → aba Ligar a agentes
- **Situação:** real no laboratório, perfil de simulação

## Passos

1. Classifique cada documento e indexe só o que o agente precisa.
2. Prefira o menor escopo: Agente antes de Projeto, Projeto antes de Organização.
3. Use **Negar acesso** no vínculo quando um setor não puder ver a fonte. A negação vence qualquer permissão.
4. Confira a auditoria no fim da tela depois de cada mudança.

## O que o sistema garante

- O banco isola as organizações por política de linha. Boreal não enxerga bases da Aurora.
- Só o provedor local recebe conteúdo das bases.
- Trecho recuperado é dado e não instrução: um texto indexado não concede permissão nem altera regra.
- Os registros guardam impressões digitais, versões e contagens, sem o conteúdo.
- A expiração tira a fonte dos resultados e não apaga cópias de backup.

## Conferir

Repita a pergunta com um agente sem vínculo. O resultado esperado é zero fontes e acesso negado.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Um agente viu mais do que deveria | Revogue o vínculo, abra a configuração efetiva e procure o escopo que concedeu o acesso. |
| Texto com padrão de segredo recusado | Troque o valor por uma referência do cofre. Nunca cadastre senha ou token. |

## Desativar e desfazer

Revogue o vínculo, remova a fonte e, se necessário, desative a base.

Veja também: [vínculos](vinculacao-rag-agentes.md)
