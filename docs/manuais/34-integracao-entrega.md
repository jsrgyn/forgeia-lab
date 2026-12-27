# 34 · Integração, pipelines, ambientes e publicação

- **Para quem:** Engenharia, QA e Operações.
- **Menus:** **Integração e entrega contínuas**, **Pipelines**, **Ambientes temporários**, **Artefatos e versões**, **Infraestrutura**, **Publicações**.
- **Situação:** execução real em contêiner local sem rede. Os serviços externos de CI e registro são contratos locais, sem conta.
- **Comece por:** [tutorial 8 · Primeiro pipeline](../tutoriais/08-primeiro-pipeline.md).

## Quatro palavras que não são sinônimos

| Palavra | O que acontece | Quem decide |
|---|---|---|
| Merge | O código entra na linha principal. Nada muda para quem usa | revisão do código |
| Entrega | O pacote fica pronto, testado e assinado | QA |
| Implantação (deploy) | A versão passa a rodar em um ambiente | Operações, com autorização do plano |
| Publicação gradual | Parte do uso vai para a versão nova | Operações, com métricas |

A implantação automática está desligada neste ciclo. Enviar código ao servidor Git não implanta nada.

## 1. Testar cada mudança

1. Como Rui, abra **Integração e entrega contínuas** e use **Cadastrar projeto**. O exemplo de frete já vem preenchido.
2. Use **Simular commit ou PR**, com evento `pr` e ramificação `feature/frete`.
3. No cartão da execução, clique em **Ver detalhes e logs**.
4. Como Carla, use **Decidir promoção**.

**Resultado:** a execução passa por compilar, testar, medir cobertura, qualidade, regressão de IA, empacotar e aguardar aprovação. Depois da decisão aparece "Pacote aprovado".

O executor aceita projetos Python de até sete arquivos. Projetos em [React e React Native](react-e-react-native.md) têm envio e etapas próprios. Ele roda sem rede, sem credenciais e sem acesso ao motor de contêineres.

## 2. Editar o pipeline

O diagrama e o YAML mudam o mesmo pipeline. Em **Pipelines**, use **Criar a partir de…**, edite pelo diagrama ou por **Editar YAML** e peça a outra pessoa de QA para clicar em **Publicar**.

```yaml
versao: 1
nome: padrao
parametros:
  minimo: 80
limites:
  minutos: 5
  paralelos: 2
cobertura:
  alterado: "${minimo}"
  projeto: "${minimo}"
etapas:
  - id: compilar
    tipo: compilar
```

Este trecho é só o começo do arquivo. Use **Baixar YAML** para ver um completo. Não há como pular testes, cobertura, qualidade, regressão de IA e aprovação: sem eles, o arquivo é recusado. Um campo desconhecido também é recusado. **Restaurar versão** traz de volta uma anterior.

Em um projeto publicado no GitHub Actions, GitLab, Jenkins, Forgejo ou Azure, o ForgeIA mostra o pedido que faria em **Ver pedido**. Nenhum é enviado.

## 3. Abrir um ambiente por PR

1. Em **Ambientes temporários**, use **Solicitar ambiente** e escolha a revisão.
2. No terminal, na raiz do laboratório, rode `sh efemero95 sync`. ⚠️ Este comando cria contêineres locais.
3. O cartão mostra o endereço em `127.0.0.1`. O código de acesso aparece só no terminal.
4. Ao terminar, clique em **Encerrar** e rode `sh efemero95 sync` de novo.

Cada ambiente tem rede própria, dados inventados, 96 MB e prazo. `sh efemero95 list` mostra os ativos. O limite é de quatro por projeto.

## 4. Guardar e assinar o pacote

1. Em **Artefatos e versões**, use **Publicar pacote aprovado** e informe a versão, por exemplo `1.0.0`.
2. Em **Segurança e privacidade**, Davi usa **Assinar pacote** com o digest.
3. Para homologação, use **Promover para homologação**. O arquivo é o mesmo, sem recompilar.

A mesma versão nunca muda de conteúdo. **Proteção para retorno** impede que a versão estável seja arquivada. Nexus, Harbor e GitHub Packages aparecem como contrato.

## 5. Planejar infraestrutura

1. Em **Infraestrutura**, use **Planejar Compose**. Planejar não altera nada.
2. Davi clica em **Autorizar este plano**. A autorização vale 24 horas e só para aquele texto.
3. No terminal:

```sh
sh iac99 validate            # leitura
sh iac99 inventory           # leitura
sh iac99 apply ID            # ⚠️ cria a pilha descartável
sh iac99 drift PILHA         # leitura: mostra o que mudou por fora
sh iac99 destroy PILHA       # ⚠️ remove a pilha descartável
```

**Ler plano do OpenTofu** e **Conferir manifesto Kubernetes** só analisam arquivos. Terraform, OpenTofu, Ansible, Helm e Kubernetes não estão instalados.

## 6. Publicar aos poucos

1. Em **Publicações**, use **Preparar publicação**: artefato, ambiente, estratégia e demandas aprovadas.
2. Davi clica em **Autorizar este plano**. Quem preparou não autoriza.
3. Use **Avançar**. No canário, o percentual cresce por etapas.
4. Observe a tabela de amostra, erro, p95, qualidade e custo.
5. **Voltar à versão anterior** devolve todo o uso à versão estável.

Menos de 50 amostras não liberam a etapa seguinte. Erro acima do limite interrompe sozinho. Na simulação, **Tráfego sintético** gera amostras e falhas controladas. Migração sem caminho de volta exige cópia e plano de recuperação.

**Definir flag** liga um recurso para um percentual de unidades, com validade. Flag vencida fica desligada.

## Se algo falhar

| Sinal | Causa e correção |
|---|---|
| Execução "Indisponível" | O executor `tools67` está parado: `FORGEIA_ENV=simulation sh lab32 health` |
| Cobertura abaixo do mínimo | Os detalhes mostram a linha sem teste |
| Regressão de IA ausente ou vencida | Execute a suíte e entregue o resultado ([guia 37](37-ia-observada.md)) |
| Plano mudou depois da autorização | Peça nova autorização |
| Demanda fora da seleção | Falta decisão de QA para aquela revisão ([guia 35](35-qualidade-seguranca.md)) |

Logs do worker: `(. ./engine.sh; docker logs forgeia33-simulation-worker-1)`.
