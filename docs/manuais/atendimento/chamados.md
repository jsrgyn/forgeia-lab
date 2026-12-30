# Chamados

Recebe pedidos de ajuda, organiza as filas de N1 a N3 e guarda a investigação até a resposta.

Menu: **Atendimento → Chamados**. Situação: real nas abas **Atendimento**, **Defeitos** e **Entrada de fora**. A aba **Registros técnicos** só recebe registros de ensaio da simulação.

## Quem pode

| Ação | Quem |
|---|---|
| Abrir chamado | Perfis Administrador, Operador e Suporte |
| Atender | Os mesmos perfis, com a função Operações ou Engenharia |
| Criar e configurar filas | Função Operações ou Produto |
| Autorizar correção | Função Operações ou Produto, por quem não a propôs |
| Abrir **Registros técnicos** | Perfis Suporte e Administrador |
| Abrir **Entrada de fora** | Função Autoria, com perfil que edita Atendimento |

Quem abriu o chamado vê só os próprios e as notas públicas.

## Antes de começar

- Instale o pacote Atendimento em **Cadastros da fábrica → Personas e especialidades → Personas prontas**. O diagnóstico depende dele.
- Uma pessoa com a função Operações ou Produto usa **Criar filas N1 a N3**. Sem filas, ninguém abre chamado.

## Atendimento

### Abrir

1. Use **Abrir chamado**.
2. Preencha **Assunto** e **O que aconteceu**.
3. Escolha **Impacto** e **Urgência**. A prioridade sai dos dois. A categoria sai do texto.

### Atender

1. Leia o chamado e use **Registrar diagnóstico**.
2. Se resolver, use **Resolver** e escreva a solução para quem pediu.
3. Se não resolver, use **Transferir**. O chamado sobe um nível por vez.
4. Use **Adicionar nota** e escolha **Visibilidade**: interna para a equipe ou pública para quem pediu.
5. Quem pediu usa **Confirmar encerramento** ou **Reabrir**.

### Levar a uma equipe de agentes

Use **Levar a um setor** no chamado. Ele vira um trabalho do setor, com conferência e decisão de uma pessoa. O chamado continua aberto e segue as regras dele. Veja [Trabalho dos setores](../trabalho/demandas.md#trabalho-dos-setores).

### Propor uma correção

1. No N3, use **Propor correção**. Informe **Risco** e **Como voltar**.
2. Outra pessoa usa **Autorizar correção**.
3. A correção é feita fora daqui, por uma pessoa. A plataforma nunca corrige sozinha.

### Organizar a equipe

Em **Filas e turnos**, use **Configurar fila** para definir **Titular**, **Substituto** e horário. Marque **Ausente hoje** quando o titular faltar.

## Registros técnicos

1. Em **Buscar registros**, defina o período, de 1 a 24 horas, e os filtros.
2. Leia **Linha do tempo** e **Ocorrências agrupadas**. Senhas e tokens aparecem como `[oculto]`.
3. Use **Pedir análise ao agente** para triagem, hipótese ou proposta.
4. A função Operações pode usar **Autorizar execução humana**, se o perfil permitir aprovar em Atendimento. Entre os perfis prontos, só o Administrador permite.

Os registros vêm da falha sintética, que só existe na simulação. Na homologação e na produção a busca volta vazia. Para investigar nesses ambientes, veja [Operação](../../instalacao/operacao.md).

## Defeitos

1. Abra uma demanda publicada na lista.
2. Use **Registrar defeito** e escreva **O que deu errado**, até 500 caracteres.

A versão publicada não muda. A correção segue como outra demanda.

## Entrada de fora

Recebe avisos de erro de outro sistema.

1. Use **Registrar origem**.
2. Em **Responsável**, deixe **Suporte humano** ou escolha um agente.
3. Marque **Abrir demanda de baixa prioridade para códigos de erro reconhecidos**, se quiser a abertura automática.
4. Acompanhe em **Recepções**. Use **Autorizar diagnóstico** no que esperar triagem.
5. **Pausar fila** segura o encaminhamento. **Revogar origem** encerra o endereço.

Só mensagens no formato `ERR_NOME` abrem demanda. Outro texto fica retido para triagem humana.

Ao registrar, a tela mostra o **Endereço** e o **Segredo da assinatura**. O segredo aparece uma vez só. Cadastre os dois no sistema que envia os avisos.

- Perdeu o segredo, ou alguém viu? Use **Trocar segredo**. O anterior deixa de valer na hora.
- A origem assina cada envio no padrão Standard Webhooks. O contrato está em [Contratos](../../tecnica/contratos.md).
- O endereço atende só no computador do ForgeIA. Um sistema em outra máquina não chega até ele.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Crie as filas antes de abrir chamados` | A fábrica não tem filas | Peça a Operações ou Produto |
| `Registre o diagnóstico do N1 antes de escalar` | Falta o diagnóstico do nível atual | Registre e transfira |
| `Transfira um nível por vez, para não pular o diagnóstico` | Salto do N1 ao N3 | Passe pelo N2 |
| `Atendimento é da equipe de suporte: Operações ou Engenharia` | A pessoa tem outra função | Peça a quem atende |
| `Quem propõe não autoriza` | A mesma pessoa tentou as duas decisões | Peça a outra pessoa |

## Limites

- O prazo de resposta fica em [Incidentes e mudanças](incidentes.md).
- Os registros técnicos ficam só na memória, por até 24 horas. Reiniciar a plataforma apaga todos.

## Veja também

- [Guia do Suporte](../papeis/suporte.md)
- [Meus pedidos](../trabalho/pedidos.md)
- [Todas as operações e campos](../referencia-operacoes.md)
