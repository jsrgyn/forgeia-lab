# 145 · Cofre de credenciais e saída controlada

- Estado: VALIDADA em 29/12/2026, 03:35 (UTC−3).
- Base: etapa 144, branch `forgeia/ciclo-8-143-171`.
- Esquema: 0029, aditivo.

## O que mudou

| Item | Onde |
|---|---|
| Serviço `saida`: cifra, decifra e envia. Único com internet | [saida.py](../../apps/api/saida.py) |
| Regra de destino, a mesma na API e no serviço | [destinos.py](../../apps/api/destinos.py) |
| Lado da API: guarda o valor cifrado, assina o recibo e lê a resposta | [cofre.py](../../apps/api/cofre.py) |
| Tabelas `vault_keys` e `vault_secrets`, com isolamento por fábrica e setor | [cofre145.py](../../apps/api/migrations/versions/cofre145.py) |
| **Destino e chave**, **Conferir conexão** e **Revogar a chave** | **Inteligência artificial → Conexões e modelos** |
| Segunda rede, só para `saida`, em homologação, produção e instâncias | `alvo.py`, `servicos122.py`, `profiles32.py` |
| Validador recusa outro serviço na rede externa, e recusa `saida` na simulação | `environment32.py` |
| Parada `interromper` corta o envio em curso | `gov116.py` |

### Quem consegue abrir o cofre

A chave mestra da saída, `saida_master`, só existe no contêiner `saida`. A API guarda e transporta o valor cifrado, mas não o abre. Fábrica, conexão, versão e destino fazem parte da cifra.

### Como o contêiner chega ao Mac

A rede comum do Colima alcança os programas abertos em 127.0.0.1 do Mac pelo endereço 192.168.5.2. A rede interna não alcança. Por isso, não foi preciso abrir ponte. O serviço só aceita esse caminho em `http` e nas portas 11434, 8080 e 8000.

## Pronto quando

| Critério | Resultado |
|---|---|
| Sem rede externa em `api`, `worker`, `web` e `db` | Nenhum endereço externo respondeu. `saida` só envia ao destino cadastrado e não alcança o banco |
| Recusas | Destino fora da lista, redirecionamento, IP interno, nome que resolve para dentro, certificado inválido ou de outro nome, recibo ausente, adulterado, vencido, repetido e de outra fábrica |
| Busca pela chave de teste | Cadastrada, usada no servidor de contrato, trocada e revogada. Não encontrada em 13 lugares: banco com a auditoria, respostas da API, registros de cada contêiner com as mensagens de erro, arquivos da API e cópia, cifrada e aberta |
| Quem só tem o banco | Não decifra, nem com todas as chaves da API. O mesmo programa, com a chave da saída, abre tudo. Linha levada a outra fábrica, conexão, versão ou destino não abre |
| `saida` parado | A plataforma funciona, a tela explica, e volta ao normal quando o serviço sobe |
| `/status`, validador, cópia e instância | Conhecem o serviço. A cópia leva o valor cifrado e não leva a chave mestra |
| Simulação | Sobe sem o serviço e recusa guardar chave |

Pico de memória do serviço: 73 MB, de um limite de 160 MB, com dez conteúdos de 8 MB ao mesmo tempo.

## Defeitos achados pela revisão independente e corrigidos

- Uma conexão Compatível podia apontar para o endereço da OpenAI e escapar da parada e do teto desse fornecedor.
- A ordem de parada disputava vaga com os envios. Agora passa na frente, e a tela diz quantos envios encerrou ou avisa que não confirmou.
- O serviço lia o conteúdo antes de conferir a vaga. Muitos pedidos grandes poderiam derrubá-lo.
- O portal desistia em 8 s, antes da resposta de um destino lento. Agora espera 30 s, e a conferência termina em 20 s.
- Pedido mal formado devolvia, na recusa, o valor enviado. Agora diz só o campo.
- Conferência em curso podia marcar como conferida uma chave trocada no meio.
- Revogar não encerrava o que já estava saindo com a chave.
- O corte de uma conexão podia, por um instante, enviar um trecho sem cifra. O fechamento agora não mexe no TLS.
- A prova de que o banco sozinho não abre o cofre era fraca. Foi refeita, com a chave certa abrindo pelo mesmo programa.

## O que foi real e o que foi de teste

| Tipo | O que |
|---|---|
| Rede externa real | Um pedido a `example.com`, sem dado nenhum, para provar que a saída funciona. Um nome público que aponta para dentro foi recusado |
| Servidor de contrato local | Todas as provas com chave. A chave era inventada |
| Provedor de IA | Nenhum foi chamado. Nenhum gasto |

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging cicserv
python3 -B tests/cofre145.py cicserv              # --externo inclui o pedido real, sem dado
sh tests/suite.sh cofre145_sim                    # recusa na simulação
sh instancia criar staging cictela                # outro terminal: sh instancia portal cictela
node tests/tela145.mjs cictela
```

## Limites

- Guardar a chave não faz o modelo responder. Os adaptadores são da etapa 149.
- Quem controlar a API consegue assinar um pedido em nome de uma conexão. Não lê a chave nem a manda a outro destino.
- A lista de destinos é aplicada pelo programa do serviço, e não por um bloqueio de rede. Quem tomasse o contêiner `saida` alcançaria a internet.
- Trocar a chave não interrompe um pedido que já tinha recibo. Ele vale por até 60 segundos, para o mesmo destino.
- A parada `drenar` corta pedidos novos e deixa terminar o que já saiu.
- O gasto no provedor é limitado na conta dele. O teto da plataforma passa a contar uso real na fase 3.
- A homologação e a produção do usuário não foram atualizadas. O serviço novo sobe no próximo `sh lab32 up` de cada uma.

## Reversão

`git revert` do commit e `sh lab32 up`. As duas tabelas ficam no banco, com valores cifrados sem uso. Antes de voltar, use **Revogar a chave** em cada conexão.
