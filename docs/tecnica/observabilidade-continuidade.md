# Observabilidade, retenção e continuidade

## Onde olhar

| Pergunta | Fonte |
|---|---|
| O sistema está vivo? | `/api/liveness` |
| Pode receber uso? | `/api/readiness`: exige banco e batimento do worker |
| Quem fez o quê? | **Auditoria** em cada módulo |
| O que houve com esta resposta de IA? | **Observabilidade de IA → Ver detalhes** ou **Seguir** |
| Quem acessou dado ou fornecedor? | **Segurança e privacidade → Quem acessou** |
| Por que a requisição falhou? | `docker logs forgeia33-simulation-api-1`, pelo campo `trace` |

Os logs e traces guardam identificador, tempo, versão e contagem. Não guardam pergunta, resposta, corpo nem segredo.

## Retenção

| Dado | Prazo | Ao vencer |
|---|---|---|
| Diário `admin_log` | sem prazo | cresce; no laboratório chegou a 82 MB na etapa 117 |
| Passos de trace | configurável, padrão de 30 dias | deixam de aparecer; não são removidos |
| Texto de memória, manual, prova e conversa | definido em cada item | apagado de `conteudo107` |
| Anexo do portal | 180 dias | apagado |
| Cache de resposta | configurável, padrão de 60 minutos | apagado |
| Resultado de consulta SQL | 10 minutos | sai da memória |
| Cópia de segurança | decidida por Operações | apagada por uma pessoa |

Um texto apagado continua nas cópias anteriores até elas vencerem.

## Continuidade

| Medida | Valor observado na etapa 117 |
|---|---|
| Restaurar a simulação em banco vazio | 6,5 s, 27 comparações iguais |
| Restaurar homologação e produção local | menos de 2 s cada |
| Worker morto até outro concluir | 16,8 s |
| Banco parado | `readiness` 503 e volta sozinha |

São medidas de uma máquina com poucos dados. Não são metas de tempo nem de perda. A perda máxima de dados é o intervalo entre as suas cópias.

Falta para uma operação real: cópia fora da máquina, chave guardada em outro lugar, ensaio de perda total e alerta automático.
