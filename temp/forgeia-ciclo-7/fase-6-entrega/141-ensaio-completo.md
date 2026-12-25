# 141 · Ensaio completo

Fase 6 · Depende de: 140 · Todos os pedidos

## Objetivo

Provar, em instância vazia e pela tela, que uma pessoa nova consegue implantar e operar a plataforma.

## Roteiros

1. **Do zero à entrega**, em homologação e produção descartáveis: gerar convite, cadastrar o dono, criar fábrica, dois escritórios, três setores, seis usuários, regras, documentos, base, ferramentas, orquestrador, três agentes e processo; abrir demanda; responder dúvida; devolver; aprovar; baixar o arquivo; inspecionar o agente.
2. **Acesso:** cada perfil faz o que pode e é recusado no que não pode, pela tela e pela API. Suspensão, troca de senha, sessão expirada e recuperação do dono.
3. **Duas fábricas** na mesma instância, com usuários em comum e isolamento completo.
4. **Simulação** com os exemplos, seletor de pessoas e todos os roteiros anteriores.
5. **Falhas provocadas:** banco parado, worker morto, API reiniciada, disco de arquivos no limite, conversão indisponível, conflito simultâneo e repetição de envio.
6. **Volume:** 500 usuários, 200 agentes, 5.000 atividades e 10.000 execuções inventados. Registre tempos e consumo.
7. **Recuperação:** cópia e restauração dos três perfis com as tabelas novas; restauração da cópia anterior ao ciclo; atualização que mantém os cadastros e subida com `--zerar`, ambas na instância descartável.
8. **Atualização:** instalação da versão anterior migra sem perder registro e sem ganhar dado de exemplo.
9. **Segurança:** revise sessão, senha, convite, CSRF, cabeçalhos, envio de arquivo, texto colado, permissões e segredos em log. Rode as ferramentas já disponíveis e um exame manual por outra sessão de agente.
10. **Acessibilidade e tela:** teclado, leitor de tela, contraste, movimento reduzido, dois temas e larguras do mestre.
11. **Localização:** peça ao usuário que tente, sem ajuda, cinco tarefas da lista da etapa 129. Registre onde ele parou. Se ele não puder participar, marque como não testado com pessoas.

## Construir

- Matriz com os 27 pedidos do LEIA-ME: etapa, tela, prova e situação. Pedido parcial é declarado parcial.
- Correção de todo defeito que impeça um roteiro, com teste que o reproduza. Volte à etapa de origem e use commit próprio.
- Decisão de prontidão por ambiente, com o que falta para uso real: segundo fator, login corporativo, modelo de IA conectado, infraestrutura e parecer. A decisão é humana.

## Pronto quando

- Os roteiros 1 a 8 passam em uma única rodada, a partir de imagens construídas do commit atual.
- A matriz não tem item sem prova ou sem justificativa.
- A homologação do usuário não foi usada nem alterada pelos testes.

## Commit

`test(forgeia): [141] ensaiar implantação e operação em instância vazia`
