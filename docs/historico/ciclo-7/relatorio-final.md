# Relatório final do ciclo 7

As 24 etapas, da 119 à 142, estão validadas. O [ensaio completo](etapa-141.md) foi aprovado, e os manuais foram seguidos como estão escritos. Dois pedidos continuam parciais, e a localização dos menus não foi testada com pessoas.

Os commits foram enviados ao servidor, na branch `forgeia/ciclo-7-119-142` e na `main`, por avanço direto. Quem enviou foi a sessão “Forgeia ciclo 7 fase 7 final”, com a autorização que o usuário deu a ela em 27/12/2026. O envio começou antes do fim do ensaio, com o `b2b92d6`, que ainda tinha um defeito conhecido, corrigido no `b9004a8`. A primeira versão com o ensaio completo aprovado é a `b32418b`. Nada foi implantado. Atualizar a homologação é decisão do usuário.

## Pedidos

São 27 pedidos. A matriz completa, com tela e prova de cada um, está no [registro do ensaio](etapa-141.md#matriz-dos-27-pedidos).

| Situação | Pedidos |
|---|---|
| Atendidos | 25, contando o 26, que são estes manuais |
| Parciais | 12 e 25 |

- **12, nomes de menu fáceis de achar:** os nomes e o roteiro existem. Ninguém de fora os testou.
- **25, agentes com React e React Native:** o código é verificado e empacotado em ambiente isolado. Nenhum aparelho foi usado e não há modelo de linguagem ligado para escrever o código.

## Provas

| Prova | Resultado |
|---|---|
| Rodada única do ensaio, em `b32418b` | 15 passos, todos aprovados, com imagens do mesmo commit |
| Homologação e produção vazias, descartáveis | Do convite à entrega, acesso, duas fábricas, falhas, cópia, restauração e volume: aprovados nas duas |
| Simulação | 71 testes de serviço e 67 de tela |
| Atualização da versão anterior | Sem perder linha, do esquema 0016 ao 0027 |
| Manuais seguidos como escritos | Simulação, homologação (manter e zerar) e produção |
| Regressão depois dos manuais | No [registro da etapa 142](etapa-142.md#resultado) |
| Homologação do usuário | Idêntica antes e depois. Não foi atualizada |
| Localização com pessoas | **Não testada** |

## Etapas e commits

| Etapa | Entrega | Commits | Registro |
|---|---|---|---|
| 119 | Linha de base, cópias e decisões | b2c912d | [registro](etapa-119.md) |
| 120 | Pessoas, funções e fábricas no banco | bed3df0 | [registro](etapa-120.md) |
| 121 | Homologação e produção vazias; subir zerado | 1217095 | [registro](etapa-121.md) |
| 122 | Módulos essenciais fora da simulação | 8a34fcf, 90db23b, ddddf73 | [registro](etapa-122.md) |
| 123 | Dono por convite único | e8d7684 | [registro](etapa-123.md) |
| 124 | Login, sessão e senha | edd29c9, 3d1efef, 3cb305c | [registro](etapa-124.md) |
| 125 | Perfis com alcance e matriz de permissões | a518fc7, 1e12cfa | [registro](etapa-125.md) |
| 126 | Gestão de usuários | 35c0b48, 957b3d8 | [registro](etapa-126.md) |
| 127 | Rotas, menu lateral e página de status | 28eaa38, d876a5b | [registro](etapa-127.md) |
| 128 | Padrão de cadastro, formulário e paginação | 5c79813, 6da04ae | [registro](etapa-128.md) |
| 129 | Menu por categoria, sem telas duplicadas | 0e995e4 | [registro](etapa-129.md) |
| 130 | Roteiro de implantação | cad5bac, c2d5b36 | [registro](etapa-130.md) |
| 131 | Telas restantes no padrão | d023a48, b5770c7, d3b2ab8, f2fa212, 6ac8592, b32418b, 6c5b7fd | [registro](etapa-131.md) |
| 132 | Fábrica, escritórios e setores | ecc31c9, 289d36a | [registro](etapa-132.md) |
| 133 | Agente como profissional | ff47db0 | [registro](etapa-133.md) |
| 134 | Conhecimento, habilidades, ferramentas e memória | d628568, fd14907, 41875e2 | [registro](etapa-134.md) |
| 135 | Editor Markdown | ddbff5d, 4f0294a | [registro](etapa-135.md) |
| 136 | React e React Native | 3a789d9 | [registro](etapa-136.md) |
| 137 | Minhas atividades | ca78e9c, 01b7271, 107639a, fd7b3c0, b9004a8 | [registro](etapa-137.md) |
| 138 | Arquivos produzidos | 1c77f7d, 89cbab3, 18501b9 | [registro](etapa-138.md) |
| 139 | Monitor de agentes | baec8b3, b2b92d6 | [registro](etapa-139.md) |
| 140 | Fábrica ao vivo | fc77686, eca5ab1, 2960cf8, 4b08645 | [registro](etapa-140.md) |
| 141 | Ensaio completo | `git log --grep "ForgeIA-Step: 141"` | [registro](etapa-141.md) |
| 142 | Manuais e entrega | `git log --grep "ForgeIA-Step: 142"` | [registro](etapa-142.md) |

## Defeitos corrigidos no ensaio

Estão na [lista do ensaio](etapa-141.md#defeitos-corrigidos), cada um com commit e teste próprios.

## Limites conhecidos do produto

| Assunto | Limite |
|---|---|
| Inteligência | Nenhum modelo de linguagem ligado. Fora da simulação, um motor local copia regras aprovadas e cita as fontes |
| Acesso | Sem segundo fator e sem login corporativo |
| Produção | Não assina pacotes: integração contínua, exportação e troca entre instâncias são recusadas |
| Google Workspace | Consentimento e permissão por arquivo não têm botão. Fora da simulação, não há saída de rede |
| Chamados | A tela não mostra o segredo da entrada assinada, então um sistema de fora ainda não consegue enviar |
| Mudanças | Decidir uma mudança exige a ação Aprovar entrega dentro de Atendimento. Entre os perfis prontos, só o Administrador tem |
| Planos | A aprovação final aparece em Minhas atividades só para a função Operações. A tela Orquestradores aceita quem tem Aprovar entrega |
| Alcance limitado | Projetos, comparação de agentes e parte dos custos ficam incompletos para quem cuida só de um setor |
| Escolha de modelo | A política só escolhe a conexão simulada |
| Fábrica de software | A lista “Demandas atuais” lê só quatro códigos de exemplo |
| Registros técnicos | A busca fica vazia fora da simulação |
| Regras | Uma regra pendente não pode ser recusada, só substituída por outra versão |
| Credencial de API | Pode valer até 10 minutos depois de a senha ser redefinida |
| Instalação | A pasta do laboratório é fixa nos comandos. Outra máquina ou pasta não foi testada |

## Riscos

| Risco | Como está |
|---|---|
| Uso real antes da hora | Produção é só ensaio local. A lista do que falta está no [guia de produção](../../../SUBIR-PRODUCAO.md#o-que-impede-o-uso-real) |
| Perder dados ao atualizar | A cópia da versão anterior foi atualizada sem perder registro, em instância descartável. Ainda assim, copie antes |
| Falhas conhecidas em pacotes | Não conferidas, porque exigem consulta à rede |
| Instrução escondida em documento | Não ensaiada do começo ao fim com agente |

## Decisões que ficam com o usuário

1. Atualizar a homologação: [manter ou zerar](../../instalacao/manter-ou-zerar.md).
2. Testar a localização dos menus com pessoas: cinco tarefas no [registro do ensaio](etapa-141.md#localização-com-pessoas).
