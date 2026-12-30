# 165 · API REST, banco e MCP

- Estado: VALIDADA em 30/12/2026 (UTC−3).
- Base: commit `dbcd5c7`, da [etapa 164](etapa-164.md), branch `forgeia/ciclo-8-143-171`.
- Migração: 0036. Nenhuma tabela nova. Copia para o cadastro único as conexões antigas, desligadas.
- **Não testado com serviço real.** Tudo rodou contra servidores de contrato e um banco descartável, em homologação descartável, e contra exemplos na simulação.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Cadastro único | APIs, bancos e servidores MCP em uma tela, com o que falta fazer em cada um | [sistemas.py](../../apps/api/sistemas.py) |
| REST e GraphQL | Contrato colado ou operação à mão; quatro autenticações; leitura e escrita em separado; campos escolhidos | [sistemas.py](../../apps/api/sistemas.py), [saida.py](../../apps/api/saida.py) |
| Banco | Conta só leitura conferida, visões, consulta aprovada e consulta livre com pessoa | [banco.py](../../apps/api/banco.py), [consultas.py](../../apps/api/consultas.py) |
| MCP como cliente | Remoto por HTTPS nas versões 2026-07-28 e 2025-11-25; local sem rede; lista fixada por impressão | [mcp_cliente.py](../../apps/api/mcp_cliente.py) |
| MCP como servidor | Seis ferramentas de equipe e fluxo, com a mesma função, permissão e chave da API | [assistant43.py](../../apps/api/assistant43.py), [service40.py](../../apps/api/service40.py) |
| Saída | Mais métodos, OAuth de cliente, PostgreSQL com certificado conferido e corte da chamada ao desligar | [saida.py](../../apps/api/saida.py), [cofre.py](../../apps/api/cofre.py) |
| Entrada assinada | O endereço e o segredo aparecem uma vez; o segredo pode ser trocado (pendência herdada) | [inbox42.py](../../apps/api/inbox42.py) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Por integração: leitura útil, ação negada recusada, queda tratada e trilha | OK em `sistemas165`, nas três partes, com o executor real |
| Escrita em API pede aprovação e não se repete ao retomar | OK. O executor foi morto logo depois do envio e o servidor recebeu um pedido só |
| Gravar no banco, ler coluna negada, prender a consulta ou escapar da visão | OK. 12 tentativas recusadas; consulta presa encerrada em 15 s |
| Servidor MCP que muda a descrição para dar ordens | OK. O sistema foi desligado e nenhuma ferramenta foi chamada |
| Desligar na hora, com motivo na tarefa | OK para API, durante a chamada, pelo executor. Para banco, provado no mesmo caminho, sem o executor |
| `api59`, `mcp60`, `connectors` e `databases48` | Passaram `api59`, `connectors39`, `databases48` e `central60`. As telas antigas seguem como ensaio da simulação |

## Medidas

| Medida | Valor |
|---|---|
| Servidor MCP local, por chamada | 1,9 s |
| Memória do contêiner dos servidores locais | 52 MB, com limite de 256 MB |
| Serviço de saída | 17 MB |
| Conexões antigas copiadas na simulação | 22 |

## Decisões

- **As telas antigas não foram apagadas.** Central de APIs e Central de integrações viraram ensaio, só na simulação. Webhook e conexão revogada não foram copiados.
- **Toda escrita espera uma pessoa**, qualquer que seja a autonomia do agente.
- **O texto do servidor MCP nunca chega ao agente.** Vale a descrição que a pessoa escreveu.
- **Resposta que não chegou depois do envio** vira incerta e não é repetida.

## Falta ou ficou de fora

- **MySQL e SQL Server**: os drivers não estão na lista única da [etapa 143](etapa-143.md). Pedem aprovação com nome, versão, licença e motivo.
- Banco e API só com nome público e certificado válido. Rede privada fica fora.
- Chave no endereço, certificado de cliente e OAuth com consentimento de pessoa não são atendidos.
- Servidor MCP que exija parâmetro em cabeçalho próprio (`x-mcp-header`) não é atendido.
- Certificado inválido do banco não foi ensaiado.
- Trocar caminhos do contrato exige guardar a credencial de novo.

## Fontes, lidas em 30/12/2026

- Especificação do MCP, versões 2026-07-28 e 2025-11-25, em `modelcontextprotocol.io`.
- RFC 6749, seção 4.4.2. A codificação da conta no cabeçalho, da seção 2.3.1, foi escrita de conhecimento e **não foi conferida na fonte**.

## Regressão

- Simulação: `sistemas165_sim`, `mcp165`, `mcp43`, `inbox42`, `api59`, `connectors39`, `databases48`, `sql85`, `central60`, `gov116`, `gateway61`, `kits57`, `cofre145_sim`, `ferramentas158_sim`, `fluxos163c_sim`, `rls`, `service40`.
- `cofre145_sim` e `sql85` falharam quando rodaram ao lado da instância, por versão mudada e tempo do banco. Sozinhas, passaram.
- Instância: `motor154`, `equipes160`, `ferramentas158`, `provedores150`, `cofre145`, `vagas154`.
- Telas: `tela165` em sete larguras, sem rolagem lateral e sem falha de acessibilidade; `tela39`, `tela42`, `tela48`, `tela59`, `tela60`, `telas129`, `leitura148`.
- `ambiente122` falha desde antes desta etapa: seis módulos anteriores não estão na tabela que ele confere. Sistemas externos está.
- Cópia e restauração da simulação: 62 tabelas e 63 comparações.

## Comandos

```sh
. ./engine.sh
sh tests/suite.sh sistemas165_sim mcp165 inbox42 tela165.mjs
sh instancia criar staging sis165 && sh instancia subir sis165
python3 -B tests/sistemas165.py sis165
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 restore REF
python3 -B tests/docs118.py
```
