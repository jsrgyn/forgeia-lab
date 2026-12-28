# Integração e entrega

Testa cada mudança de código, guarda o pacote aprovado e registra a liberação gradual.

Menu: **Engenharia → Integração e entrega**. Situação: os testes e os pacotes são reais e rodam isolados, sem rede. Os conectores externos só montam o pedido. As publicações registram decisões e não instalam nada em um servidor.

## Quem pode

| Ação | Quem |
|---|---|
| Ver | Perfis Administrador, Operador, Suporte e Auditor |
| Enviar mudança, solicitar ambiente, preparar publicação | Administrador e Operador |
| Decidir a promoção do pacote | Função QA ou Operações, por quem não enviou |
| Publicar pipeline | Função Engenharia ou QA, por quem não o editou |
| Autorizar publicação ou infraestrutura | Função Operações, por quem não preparou |

## Antes de começar

O caminho completo, com exemplo, está em [Primeiro pipeline](../../tutoriais/primeiro-pipeline.md). O pacote só avança com a decisão de [Qualidade e evidências](../qualidade/evidencias.md) e a conferência de [Segurança e privacidade](../governanca/seguranca.md).

## Integração

1. Use **Cadastrar projeto**. Sem arquivos, a plataforma cria um exemplo em Python.
2. Envie a mudança. Na simulação o botão é **Simular commit ou PR**. Na homologação é **Enviar mudança**. Projetos React usam **Enviar mudança em projeto React**.
3. Acompanhe em **Ver detalhes e logs**. A sequência é compilar, testar, medir cobertura, conferir qualidade, repetir a regressão de IA e montar o pacote.
4. Com tudo aprovado, a execução para em Aguardando aprovação. Outra pessoa usa **Decidir promoção**.
5. Use **Baixar pacote** se precisar do arquivo.

**Regressão de IA** guarda prompts e modelos ligados ao projeto. **Ver pedido** mostra a chamada que seria feita a GitHub Actions, GitLab, Jenkins e outros. Nada é enviado.

## Pipelines

1. Em **Novo pipeline**, escolha um dos três modelos e o projeto.
2. Ajuste em **Editar YAML** ou no diagrama. Comentários no YAML bloqueiam o diagrama. **Normalizar e remover comentários** libera.
3. Confira com **Simular commit** e **Simular PR**. A simulação não executa nada.
4. Outra pessoa usa **Publicar**. Sem pipeline publicado, vale a sequência padrão.

**Comparar versões** e **Restaurar versão** recuperam uma versão anterior.

## Ambientes

1. Use **Solicitar ambiente**: escolha **Revisão** e **Prazo em minutos**, de 1 a 240.
2. Quem opera o servidor roda `sh efemero95 sync`. O endereço e o código de acesso aparecem só no terminal.
3. Use **Renovar** até duas vezes, ou **Encerrar**.

São até quatro ambientes por fábrica, só para Python.

## Artefatos

1. Use **Publicar pacote aprovado** e informe **Versão semântica**.
2. **Conferir e baixar** valida a impressão digital antes de entregar o arquivo.
3. **Promover para homologação** exige função QA ou Operações, outra pessoa e as demandas aprovadas.
4. **Proteção para retorno** impede arquivar a versão que serve de volta.

Uma versão publicada nunca muda. A chegada à produção acontece só em **Publicações**.

## Publicações

1. Use **Preparar publicação**: artefato, ambiente, estratégia e demandas.
2. Outra pessoa usa **Autorizar este plano**.
3. Use **Avançar** para passar de 5% a 25%, 50% e 100%.
4. Se algo piorar, use **Pausar** ou **Voltar à versão anterior**.

A publicação para sozinha quando erro, tempo, qualidade ou custo passam do limite. O lote só avança com amostra suficiente. A produção exige pessoa e janela semanal, definida em **Políticas por ambiente**. O dia da semana segue o fuso da fábrica. **Mudanças de IA** e **Feature flags** seguem a mesma tela.

## Infraestrutura

1. Use **Planejar Compose** e leia o risco.
2. Outra pessoa usa **Autorizar este plano**. A autorização vale 24 horas.
3. Quem opera o servidor aplica no terminal com `sh iac99 apply ID`.

**Ler plano do OpenTofu** e **Conferir manifesto Kubernetes** só analisam o texto. **Recomendar** compara opções de hospedagem. Veja [Escolher hospedagem](../../tutoriais/escolher-hospedagem.md).

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Execução sem evidência completa` | Uma verificação falhou | Abra **Ver detalhes e logs** e corrija |
| `Falta etapa de aprovação` | O pipeline não tem decisão humana | Inclua a aprovação depois do pacote |
| `O artefato ainda não foi promovido para homologação` | A promoção não foi feita | Promova em **Artefatos** |
| `Amostra insuficiente do candidato` | Poucos pedidos medidos | Espere mais uso antes de avançar |
| `Fora da janela semanal de produção` | O dia não é o da política | Espere a janela |
| `Assinatura indisponível neste perfil` | A produção local não tem chave para assinar | Rode a integração na homologação |

## Limites

- O projeto Python aceita de 1 a 7 arquivos, até 40 KB no total.
- Na produção local, enviar mudança é recusado por falta da chave de assinatura.
- O tráfego sintético e a expiração antecipada só existem na simulação.
- Não há implantação automática.

## Veja também

- [Código e tecnologias](codigo.md)
- [Regressão e retorno](../../tutoriais/regressao-e-retorno.md)
- [Todas as operações e campos](../referencia-operacoes.md)
