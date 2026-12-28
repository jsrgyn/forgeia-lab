# Observabilidade e continuidade

## Onde olhar

| Pergunta | Fonte |
|---|---|
| O processo está vivo? | `/api/liveness` |
| Pode receber uso? | `/api/readiness`: exige o banco e um sinal do worker há menos de 30 segundos |
| Quem fez o quê? | **Governança → Trilha de registros** |
| O que cada agente está fazendo? | **Acompanhar → Monitor de agentes** |
| O que houve com esta resposta de IA? | **Acompanhar → Rastros de IA** |
| Quem acessou dado ou fornecedor? | **Governança → Segurança e privacidade** |
| Por que o pedido falhou? | registro do contêiner da API, pelo identificador do pedido |

Cada resposta da API traz `X-Request-ID`. O mesmo valor aparece no registro do contêiner.

Registros e rastros guardam identificador, tempo, versão e contagem. Não guardam pergunta, resposta, corpo do pedido nem segredo.

O envio de rastros para outra ferramenta é opcional. Há adaptadores para OTLP, Langfuse, Arize Phoenix e LangSmith. A rede do laboratório não tem saída, então um destino externo não recebe nada.

## Prazo de guarda

| Dado | Prazo | Ao vencer |
|---|---|---|
| Diário `admin_log` | sem prazo | cresce com o uso |
| Fatos dos agentes | a consulta alcança 90 dias | deixam de aparecer; não são removidos |
| Passos de rastro | configurável de 1 a 365 dias, padrão de 30 | deixam de aparecer; não são removidos |
| Memória, manual, prova e conversa | definido em cada item | o texto é apagado de `conteudo107` |
| Anexo de pedido | 180 dias | apagado |
| Cache de resposta | configurável até 24 horas, padrão de 60 minutos | apagado |
| Entradas e senhas erradas | 90 dias | apagadas |
| Resultado de consulta SQL | 10 minutos | sai da memória |
| Cópia de segurança | depois de 30 dias aparece como `revisar retenção` | uma pessoa decide se apaga |

Um texto apagado continua nas cópias anteriores enquanto elas existirem.

## Continuidade

| Situação | O que acontece |
|---|---|
| O worker cai | a posse vence em 8 segundos e outro processo assume o trabalho |
| O banco para | `/api/readiness` responde 503 e volta sozinho quando o banco volta |
| A API reinicia | sessões continuam; credenciais da API pública e resultados de consulta se perdem |
| Perda de dados | o limite é o intervalo entre as suas cópias |

A cópia é cifrada e assinada. A restauração cria um banco isolado, sem rede, compara cada tabela com a origem e o deixa parado para conferência. Os passos estão em [Operação](../instalacao/operacao.md).

Não existem no laboratório: cópia automática para fora da máquina, chave guardada em outro lugar, ensaio de perda total da máquina e alerta automático de queda. Uma operação real precisa deles.
