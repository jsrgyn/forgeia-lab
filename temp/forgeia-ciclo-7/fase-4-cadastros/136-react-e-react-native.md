# 136 · Habilidades de React e React Native

Fase 4 · Depende de: 133, 134 e 135 · Pedido 25

## Objetivo

Os agentes da fábrica passam a planejar, escrever, testar e revisar aplicações React (web) e React Native (celular). A habilidade é comprovada por código que compila e passa em teste, não só por uma descrição.

Esta etapa dá a capacidade aos agentes. Ela não reescreve o portal da plataforma, que já é React, nem cria um aplicativo móvel do ForgeIA.

## Ponto de partida

- `eng91.py` tem a tecnologia React nas versões 17 a 19, ligada à persona `dev-react`, mas sem compilador: todo projeto fica em "Compilação pendente". `profiles83.py` tem a especialidade "Desenvolvedor React". React Native não existe em nenhum dos dois.
- `ci93.py` e o executor isolado atendem projetos Python pequenos. `runtimes53.py` executa TypeScript apenas removendo os tipos, sem verificá-los.
- O serviço `tools67` tem Node 20 e Chromium, sem rede. A imagem do portal tem React 19 e Vite 7 travados por hash.

## Construir

1. **Profissões e especialidades:** Desenvolvedor React, Desenvolvedor React Native, Revisor de interface web e Revisor de aplicativo móvel, no catálogo da etapa 133. Reaproveite a persona `dev-react`. Cada uma traz responsabilidades, limites, critérios e exercício com gabarito.
2. **Habilidades de React**, versionadas e em Markdown, no cadastro da 134: componentes e hooks, estado e dados, formulários, rotas, acessibilidade, desempenho, testes de componente, segurança no navegador e atualização entre versões.
3. **Habilidades de React Native:** componentes nativos e estilo, navegação, listas longas, formulários e teclado, armazenamento local e segredo no aparelho, uso sem conexão, permissões, notificações, diferenças entre Android e iOS, acessibilidade móvel, testes e preparação para as lojas.
4. **Conteúdo com fonte:** confira a documentação oficial de React, React Native e Expo na versão adotada. Registre endereço, versão e data. Escreva texto próprio e não copie trechos longos. Cadastre as fontes como base de conhecimento das habilidades.
5. **Modelos de projeto** pequenos e versionados: aplicação React com TypeScript e aplicativo React Native com TypeScript. Os dois têm lista, detalhe, formulário, estado vazio, erro e teste, com dados inventados.
6. **Ferramentas isoladas**, sem rede na execução e com dependências travadas por hash:
   - **React:** verificação de tipos, análise de código, testes de componente, compilação e captura de tela no Chromium;
   - **React Native:** verificação de tipos, análise de código, testes de componente e geração do pacote JavaScript para Android e iOS. Ofereça prévia web somente se o modelo for compatível, identificada como aproximação.
7. **Pacotes novos exigem autorização.** Antes de baixar, apresente ao usuário uma lista única com nome, versão, licença, tamanho e finalidade, conforme a seção 4 do mestre. Enquanto espera, entregue os itens 1 a 5 e a parte de React possível com o que já está travado no projeto.
8. **Ligação com o que existe:** `eng91.py` reconhece projeto React e React Native sem confundi-los, a fábrica de software encaminha ao agente certo, o pipeline roda as verificações e a aprovação de QA exige a evidência da revisão exata.
9. **Entrega:** código, relatório de testes, capturas e pacote entram como arquivos da atividade e seguem para o registro da etapa 138 quando ele existir.
10. **Limites claros na tela:** instalador Android exige SDK e assinatura; instalador iOS exige macOS com Xcode e conta de desenvolvedor. Sem esses recursos, a situação é "Compilação nativa pendente", nunca "aprovada". Publicação em loja está fora do escopo.

## Pronto quando

- Um agente React e um agente React Native são cadastrados pela tela com profissão, habilidades, ferramentas e base, e só ativam depois do exercício aprovado.
- O modelo React passa em tipos, análise, testes e compilação no executor sem rede. Erro de tipo, teste quebrado e falha de acessibilidade plantados reprovam a entrega.
- O modelo React Native passa em tipos, análise e testes e gera o pacote JavaScript das duas plataformas. Uso de elemento da web no aplicativo e segredo gravado no código são reprovados.
- Uma demanda de cada tipo vai do pedido à revisão humana, com evidência ligada à revisão.
- Agente sem a habilidade ou a ferramenta não recebe a atividade, e o motivo aparece.
- O registro da etapa separa o que foi executado, o que depende de autorização e o que depende de SDK, aparelho ou conta. Se os pacotes não forem autorizados, a etapa fica bloqueada nesse item, e não validada.
- Os testes de `eng91` e as telas correspondentes continuam passando.

## Commit

`feat(agentes): [136] habilitar agentes em React e React Native com verificação isolada`
