# Trilha de registros

Mostra quem fez o quê, em que módulo e quando. Serve para conferência e auditoria.

Menu: **Governança → Trilha de registros**. Situação: real nos três ambientes. Só leitura.

## Quem pode

| Perfil | Ver | Exportar |
|---|---|---|
| Administrador | Sim | Sim |
| Auditor | Sim | Sim |
| Suporte | Sim | Sim |
| Operador | Sim | Não |
| Os demais perfis prontos | Não | Não |

Ninguém altera nem apaga um registro por esta tela.

## Campos

| Campo | Regra |
|---|---|
| **De** e **Até** | Sem escolha, valem os últimos 30 dias. O período máximo é de um ano |
| **Pessoa** | Vazio mostra todas |
| **Módulo** | Vazio mostra todos |

Os dias seguem o fuso da fábrica.

## Passos

### Consultar

1. Em **Consultar**, escolha o período.
2. Escolha a pessoa e o módulo, se quiser.
3. Clique em **Filtrar**.
4. Leia **Registros**. A tabela mostra os 50 mais recentes e o total do período.

### Exportar

1. Em **Exportar**, repita o filtro.
2. Clique em **Exportar CSV**.
3. Abra o arquivo `trilha.csv`.

O arquivo traz número, data e hora, identificador, nome, módulo e ação. São até 20 mil registros. Se houver mais, a tela avisa e o arquivo traz os mais recentes. Divida o período para obter o restante.

### Achar o detalhe de um registro

A trilha não mostra o conteúdo do que foi gravado.

1. Anote o módulo e o horário.
2. Abra a tela desse módulo.
3. No fim da página, abra **Histórico do módulo**.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `A data inicial deve vir antes da final` | As datas estão trocadas | Inverta |
| `Escolha até um ano por vez` | O período é longo demais | Divida em partes |
| `Use uma data válida` | Data incompleta | Escolha no calendário |

## Limites

- A trilha cobre uma fábrica por vez.
- As decisões de uma demanda ficam também na ficha dela, em [Demandas](../trabalho/demandas.md).
- Os registros do servidor ficam no terminal. Veja [Operação](../../instalacao/operacao.md).

## Veja também

- [Guia do Auditor](../papeis/auditor.md)
- [Segurança e privacidade](seguranca.md)
- [Perfis e permissões](../cadastros/perfis.md)
