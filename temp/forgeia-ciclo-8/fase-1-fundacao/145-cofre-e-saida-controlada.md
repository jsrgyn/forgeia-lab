# 145 · Cofre de credenciais e saída controlada

Fase 1 · Depende de: 144 · Pedidos 2, 16, 17 e 18

## Objetivo

Guardar uma chave de verdade e deixar um pedido sair para um destino aprovado, sem dar internet à API, ao worker nem ao banco.

## Ponto de partida

- `library.secret` só deriva chave, e `sec97.secret` só registra a referência `cofre:nome`. Nenhum dos dois guarda um valor recebido.
- `factory_master` é a chave mestra da instância, em arquivo fora do banco. A cópia não a contém.
- `sec97.egress` decide a saída: fornecedor aprovado, finalidade, classe, termos, parada de emergência e gasto. Ela não envia nada.
- `profiles32.py` cria a rede como `internal` nos três ambientes. `servicos122.py` mostra como ligar serviço opcional.

## Construir

1. **Cofre.** Tabela com o valor cifrado (AES-GCM, `cryptography` já instalada), uma chave de dados por fábrica protegida pela chave mestra, identificador da chave, versão, criador, uso, prazo e último uso. Fábrica, escopo e versão entram como dado autenticado, para que um valor não seja aproveitado em outro lugar.
2. **Escrever sem ler.** A tela aceita a chave em campo próprio, envia uma vez e nunca mais a mostra: só os quatro últimos caracteres e a data. Não existe operação que devolva o valor. Trocar, revogar e expirar valem no próximo pedido.
3. **Quem lê é só o serviço de saída.** API e worker mandam a referência, nunca o valor. Decida e documente como o serviço obtém a chave de dados sem que a API possa decifrar o cofre.
4. **Serviço `saida`**, um contêiner próprio, o único em uma segunda rede com internet:
   - alcançado por canal local, como `office66` e `tools67`, sem porta publicada;
   - lista fechada de destinos por conexão: esquema HTTPS, nome, porta e caminho. Sem redirecionamento, endereço por número, rede interna ou resolução que aponte para dentro. Confere o certificado;
   - exige um recibo de `sec97.egress`, assinado, de uso único e com prazo curto. Sem recibo, não envia;
   - teto de tamanho, tempo e pedidos ao mesmo tempo por destino; resposta em partes repassada em tempo real;
   - registra destino, tamanho, tempo, situação e hash. Nunca o conteúdo, o cabeçalho de autenticação ou a chave;
   - usuário comum, somente leitura, sem privilégio, com limite de memória medido.
5. **Exceção para modelo local.** Um destino em `http` só é aceito para o servidor de modelos do próprio Mac, escolhido em uma lista fixa de portas. Prove como o contêiner chega ao Mac na VM Colima. Se não chegar com segurança, use uma ponte aberta pelo usuário no terminal, no modelo de `ponte.py`.
6. **Por ambiente.** Homologação e produção sobem com `saida` presente e sem destino nenhum: quem libera é o cadastro da conexão. A simulação sobe sem o serviço, e a recusa é conferida por teste.
7. **Emergência.** A parada de `gov116` corta pedido novo e encerra o que está em curso.
8. **Cópia.** O valor cifrado entra na cópia, e a chave mestra não. Ao restaurar em outra instância, a conexão volta como "Credencial precisa ser cadastrada de novo".

## Pronto quando

- De dentro de `api`, `worker`, `web` e `db`, nenhum endereço externo responde. De `saida`, só o destino liberado.
- São recusados: destino fora da lista, redirecionamento, IP interno, nome que resolve para dentro, certificado inválido, recibo ausente, vencido, repetido ou de outra fábrica.
- Uma chave de teste reconhecível é cadastrada, usada contra o servidor de contrato, trocada e revogada. Depois, a busca por ela em banco, registros, auditoria, respostas da API, cópia e memória de erro não encontra nada.
- Quem só tem o banco não decifra o cofre, e trocar uma linha de fábrica faz a leitura falhar.
- Com `saida` parado, a plataforma funciona e diz o motivo.
- `/status`, o validador de ambientes, a cópia e a instância descartável conhecem o serviço novo.

## Commit

`feat(seguranca): [145] guardar credenciais cifradas e controlar a saída de rede`
