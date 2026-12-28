# Transições da fila de demandas

Esta é a lista completa do que uma demanda pode fazer, a partir de cada situação. O código correspondente é `MATRIX`, em [backlog.py](../../apps/api/backlog.py). Um comando fora da lista é recusado.

A coluna Função mostra quem dá o comando. A função é diferente do perfil: o perfil abre a tela, a função decide a etapa. Veja [Permissões](permissoes.md).

## Regras de todo comando

- Exige a ação Editar no recurso Demandas e execuções. A leitura exige Ler.
- Exige sessão, fábrica, motivo, evidência, a versão que a pessoa leu e uma chave para não repetir.
- A criação parte da versão zero e exige um processo ativo.
- Repetir a mesma chave com o mesmo conteúdo devolve o resultado da primeira vez. A mesma chave com outro conteúdo é recusada.
- Aprovar, Devolver, Rejeitar e Validar exigem uma pessoa diferente de quem escreveu ou editou a demanda.
- Só a pessoa autora edita. Durante um afastamento, a pessoa substituta também pode.
- Uma edição devolve a demanda para Análise.
- Editar, Retomar, Devolver, Rejeitar, Cancelar, Bloquear e Falhar invalidam as decisões anteriores.
- Rejeitada, Cancelada e Publicada em laboratório são situações finais.

## Regras de alguns comandos

| Comando | Condição |
|---|---|
| Cadastrar, Editar | Com regra faltante ou dependência não publicada, a demanda vai para Bloqueada. Dependência inexistente ou circular é recusada |
| Especificar, Planejar, Programar, Aprovar, Retomar | As regras precisam existir e as dependências precisam estar publicadas |
| Programar | A especificação e o plano precisam ter aprovação vigente |
| Aprovar em QA | A decisão sobre aquela versão precisa estar registrada em **Qualidade → Qualidade e evidências** |
| Congelar | Se a seleção de testes estiver ligada, exige evidência válida |
| Aprovar em Autorização de implantação | A pessoa precisa também da ação Aprovar entrega no perfil |

Uma parada de emergência recusa todos os comandos, menos Cancelar e Bloquear. Consultar continua possível.

A última aprovação registra a situação Publicada em laboratório. É um registro: nenhum programa é implantado.

## Caminho principal

| Origem | Comando | Função | Destino | Evidência declarada |
|---|---|---|---|---|
| Início | Cadastrar | Autoria | Análise | Ficha da demanda |
| Análise | Especificar | Autoria | Especificação em revisão | Requisitos e critérios de aceite |
| Especificação em revisão | Aprovar | Produto | Viabilidade | Aceite da especificação |
| Viabilidade | Planejar | Autoria | Plano em revisão | Parecer de viabilidade e plano técnico |
| Plano em revisão | Aprovar | Engenharia | Desenvolvimento | Parecer sobre o plano |
| Desenvolvimento | Programar | Autoria | Revisão de código | Referência da implementação e testes |
| Revisão de código | Aprovar | Engenharia | Integração | Resultado da revisão independente |
| Integração | Integrar | Autoria | QA | Resultado da integração |
| QA | Aprovar | QA | Documentação | Cenários e resultados de QA |
| Documentação | Documentar | Autoria | Elegível | Referência do manual |
| Elegível | Congelar | Operações | Versão congelada | Identificador da versão |
| Versão congelada | Validar | QA | Validação final | Relatório da versão congelada |
| Validação final | Aprovar | QA | Autorização de implantação | Aceite final |
| Autorização de implantação | Aprovar | Operações | Publicada em laboratório | Confirmação humana da janela semanal simulada |

## Devolver e rejeitar

| Origem | Comando | Função | Destino | Evidência declarada |
|---|---|---|---|---|
| Especificação em revisão | Devolver | Produto | Devolvida | Pendência e correção solicitada |
| Especificação em revisão | Rejeitar | Produto | Rejeitada | Justificativa da rejeição |
| Plano em revisão | Devolver | Engenharia | Devolvida | Pendência e correção solicitada |
| Plano em revisão | Rejeitar | Engenharia | Rejeitada | Justificativa da rejeição |
| Revisão de código | Devolver | Engenharia | Devolvida | Pendência e correção solicitada |
| Revisão de código | Rejeitar | Engenharia | Rejeitada | Justificativa da rejeição |
| QA | Devolver | QA | Devolvida | Pendência e correção solicitada |
| QA | Rejeitar | QA | Rejeitada | Justificativa da rejeição |
| Validação final | Devolver | QA | Devolvida | Pendência e correção solicitada |
| Validação final | Rejeitar | QA | Rejeitada | Justificativa da rejeição |
| Autorização de implantação | Devolver | Operações | Devolvida | Pendência e correção solicitada |
| Autorização de implantação | Rejeitar | Operações | Rejeitada | Justificativa da rejeição |

## Cancelar, editar, bloquear, falhar e retomar

| Origem | Comando | Função | Destino | Evidência declarada |
|---|---|---|---|---|
| Análise | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Análise | Editar | Autoria | Análise | Alteração material |
| Análise | Bloquear | Autoria | Bloqueada | Impedimento |
| Análise | Falhar | Operações | Falha | Registro de falha |
| Especificação em revisão | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Especificação em revisão | Editar | Autoria | Análise | Alteração material |
| Especificação em revisão | Bloquear | Autoria | Bloqueada | Impedimento |
| Especificação em revisão | Falhar | Operações | Falha | Registro de falha |
| Viabilidade | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Viabilidade | Editar | Autoria | Análise | Alteração material |
| Viabilidade | Bloquear | Autoria | Bloqueada | Impedimento |
| Viabilidade | Falhar | Operações | Falha | Registro de falha |
| Plano em revisão | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Plano em revisão | Editar | Autoria | Análise | Alteração material |
| Plano em revisão | Bloquear | Autoria | Bloqueada | Impedimento |
| Plano em revisão | Falhar | Operações | Falha | Registro de falha |
| Desenvolvimento | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Desenvolvimento | Editar | Autoria | Análise | Alteração material |
| Desenvolvimento | Bloquear | Autoria | Bloqueada | Impedimento |
| Desenvolvimento | Falhar | Operações | Falha | Registro de falha |
| Revisão de código | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Revisão de código | Editar | Autoria | Análise | Alteração material |
| Revisão de código | Bloquear | Autoria | Bloqueada | Impedimento |
| Revisão de código | Falhar | Operações | Falha | Registro de falha |
| Integração | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Integração | Editar | Autoria | Análise | Alteração material |
| Integração | Bloquear | Autoria | Bloqueada | Impedimento |
| Integração | Falhar | Operações | Falha | Registro de falha |
| QA | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| QA | Editar | Autoria | Análise | Alteração material |
| QA | Bloquear | Autoria | Bloqueada | Impedimento |
| QA | Falhar | Operações | Falha | Registro de falha |
| Documentação | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Documentação | Editar | Autoria | Análise | Alteração material |
| Documentação | Bloquear | Autoria | Bloqueada | Impedimento |
| Documentação | Falhar | Operações | Falha | Registro de falha |
| Elegível | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Elegível | Editar | Autoria | Análise | Alteração material |
| Elegível | Bloquear | Autoria | Bloqueada | Impedimento |
| Elegível | Falhar | Operações | Falha | Registro de falha |
| Versão congelada | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Versão congelada | Editar | Autoria | Análise | Alteração material |
| Versão congelada | Bloquear | Autoria | Bloqueada | Impedimento |
| Versão congelada | Falhar | Operações | Falha | Registro de falha |
| Validação final | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Validação final | Editar | Autoria | Análise | Alteração material |
| Validação final | Bloquear | Autoria | Bloqueada | Impedimento |
| Validação final | Falhar | Operações | Falha | Registro de falha |
| Autorização de implantação | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Autorização de implantação | Editar | Autoria | Análise | Alteração material |
| Autorização de implantação | Bloquear | Autoria | Bloqueada | Impedimento |
| Autorização de implantação | Falhar | Operações | Falha | Registro de falha |
| Devolvida | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Devolvida | Editar | Autoria | Análise | Alteração material |
| Devolvida | Retomar | Autoria | Análise | Resolução ou evidência de correção |
| Bloqueada | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Bloqueada | Editar | Autoria | Análise | Alteração material |
| Bloqueada | Retomar | Autoria | Análise | Resolução ou evidência de correção |
| Falha | Cancelar | Produto | Cancelada | Decisão de cancelamento |
| Falha | Editar | Autoria | Análise | Alteração material |
| Falha | Retomar | Autoria | Análise | Resolução ou evidência de correção |
