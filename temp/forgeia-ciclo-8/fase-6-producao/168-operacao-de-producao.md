# 168 · Operação de produção

Fase 6 · Depende de: 167 · Pedidos 18 e 22

## Objetivo

Deixar pronto o entorno que decide se a plataforma aguenta produção: fila, registro, custo por caso, alerta, volta e publicação controlada.

## Ponto de partida

- Produção é ensaio local. `SUBIR-PRODUCAO.md` lista o que impede uso real. Há cópia cifrada, saúde por serviço, observabilidade e publicação gradual dentro da plataforma. Não há integração contínua no repositório nem descrição para servidor.

## Construir

1. **Segundo plano**: tarefas agendadas, limpeza, avisos e consultas demoradas com fila, repetição limitada, fila de falhas e tela para reprocessar.
2. **Custo por caso**: do pedido à entrega, somando modelos, mídia, ferramentas e retrabalho, por fábrica, setor, equipe, agente e demanda. Compare com a fatura do provedor por meio de um valor digitado.
3. **Alerta de desvio**: gasto, voltas, erro, demora, recusa, queda de qualidade, ferramenta incomum e uso fora do horário, contra o padrão daquele agente. Cada alerta diz o que fazer, tem dono, e pode pausar o agente por política.
4. **Volta quando erra**: versão anterior de agente, equipe, fluxo, prompt, kit ou conexão com um comando; execução repetida a partir de um ponto; compensação declarada para efeito externo; e lista do que não pode ser desfeito.
5. **Segundo fator** por aplicativo de código, com códigos de reserva, obrigatório para dono e administrador em produção. Use o que já está instalado. Login corporativo continua pendente, com o ponto de encaixe descrito.
6. **Imagem e servidor**: Compose próprio para um servidor Linux, sem depender do Mac nem de pasta fixa, com segredo por arquivo, certificado do usuário e proxy documentado. Construa também para `amd64`, se a VM permitir, e registre o que não pôde ser testado. Nada é publicado.
7. **Nuvem**: guia neutro com requisitos, rede, disco, cópia fora da máquina, cofre e tamanho. Sem criar conta e sem provedor obrigatório.
8. **Integração contínua**: arquivos para o GitHub Actions com testes sem segredo, construção das imagens, lista de componentes, exame de falhas conhecidas e guarda contra credencial. Fixe as ações por hash e use permissão mínima. Só entram em vigor quando a branch for enviada, na 171. Rode os mesmos comandos localmente para provar.
9. **Configuração padrão** documentada em um só lugar: cada parâmetro, padrão, faixa, onde muda e efeito. Gerada do código.
10. **Prontidão**: a tela mostra o que falta para uso real, calculado, e o que é decisão humana.

## Pronto quando

- Um agente que passa a gastar o triplo gera alerta e é pausado pela política, com o trabalho preservado.
- Voltar a versão anterior de uma equipe leva menos de um minuto e não afeta execução em curso.
- O segundo fator passa em entrada, reserva, perda, relógio adiantado e tentativa repetida.
- A pilha sobe em pasta diferente da atual. Em servidor Linux de verdade, o registro diz se foi testado ou não.
- Os comandos da integração contínua passam localmente, sem rede para serviço pago e sem segredo.
- Restaurar uma cópia em outra instância traz equipes, fluxos e memória, com as credenciais pedindo novo cadastro.

## Commit

`feat(operacao): [168] preparar fila, custo por caso, alertas e retorno para produção`
