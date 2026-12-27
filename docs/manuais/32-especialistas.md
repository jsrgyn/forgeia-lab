# 32 · Biblioteca de especialistas

- **Para quem:** quem administra agentes (Ana e Rui na Aurora) e quem revisa qualidade (Carla).
- **Menus:** **Cadastros da fábrica → Personas e especialidades → aba Personas prontas**, **Segurança e operação**, **Engenharia e tecnologias**.
- **Situação:** real na simulação. As respostas dos exercícios vêm de regras locais, sem modelo de linguagem.
- **Campos de cada formulário:** [referência 31](31-referencia-operacoes.md#biblioteca-de-personas).

Uma persona descreve como um especialista trabalha: finalidade, regras, ferramentas possíveis, exercício e resposta esperada. Ela não dá acesso. O acesso exige também uma concessão por ferramenta e por ambiente.

## Pacotes disponíveis

| Pacote | Quantidade | Cobre |
|---|---|---|
| Qualidade | 20 | Planejamento, API, interface, banco, carga, acessibilidade, dados e liderança de QA |
| Atendimento | 14 | N1, N2, N3, incidentes, problemas, conhecimento e GLPI |
| Segurança e operação | 18 | Segurança, DevOps, SRE, infraestrutura, observabilidade, custos de IA e privacidade |
| Engenharia | 12, mais 19 por tecnologia | Arquitetura, backend, frontend, legado, Delphi, Free Pascal, Python, React e outras |
| Produto e planejamento | 11 | Produto, requisitos, processos, documentação, implantação e treinamento |
| Páginas e aplicativos | 3 | Aplicativo React Native, revisão de interface web e revisão de aplicativo |
| Dados e relatórios | 6 | Dados, painéis e capacidade |

## Colocar um especialista para trabalhar

1. Entre como Rui e abra **Biblioteca de personas**.
2. Use **Instalar pacote** e escolha o pacote.
3. No cartão da persona, clique em **Executar exercício**. A nota mostra se as regras cobrem o caso.
4. Use **Atribuir personas** e escolha setor, processo, atividade ou agente.
5. Use **Conceder ferramenta** e escolha a ferramenta e o ambiente `simulation`.
6. Use **Verificar acesso** para confirmar.

**Como confirmar:** **Verificar acesso** responde "permitido" para a ferramenta concedida e recusa qualquer outra. Uma concessão da simulação não vale para produção.

## Mudar uma persona ou o gabarito

1. Use **Enviar nova revisão** ou **Registrar mudança** e marque o que ela afeta. O sistema convoca os especialistas necessários e diz por quê.
2. Cada especialista convocado usa **Registrar evidência**. Quem escreveu a mudança não registra.
3. Outra pessoa clica em **Aprovar mudança**.

A resposta esperada só muda por **Propor gabarito** e **Aprovar gabarito**, feitos por pessoas diferentes da Qualidade. Quem mudou a persona não pode aprová-la se também mudou o gabarito.

## Eventos de segurança e operação

Use para certificado vencendo, serviço degradado, dependência vulnerável, capacidade no limite, falha de cópia e regressão de IA.

1. Qualquer pessoa usa **Registrar evento**.
2. A primeira pessoa usa **Propor plano** e marca os pontos cobertos.
3. A segunda usa **Revisar plano**.
4. A terceira, do papel indicado no evento, clica em **Autorizar plano**.
5. A execução é feita à mão, fora do ForgeIA. Depois use **Registrar resultado**.

Aprovar fornecedor, alterar orçamento, acessar o servidor e implantar em produção nunca são permitidos a um agente. Confira em **Verificar capacidade**.

## Encaminhar um projeto por tecnologia

1. Em **Engenharia e tecnologias**, use **Encaminhar projeto** com a lista de arquivos, um por linha.
2. O resultado mostra o especialista e o arquivo que motivou a escolha.
3. Em **Configurar tecnologia**, informe versão, compilador e base de conhecimento.
4. **Verificar compilação** confere sintaxe Python. Para as demais, use **Registrar compilação externa** com a evidência.

Arquivos `.pas` sem projeto geram dúvida entre Delphi e Free Pascal. O sistema pergunta em vez de escolher. Decisões de arquitetura ficam em **Propor decisão**: a nova versão marca a anterior como substituída.

## Se algo falhar

| Mensagem ou sinal | O que fazer |
|---|---|
| Ferramenta sem concessão | Peça a concessão no ambiente certo |
| Plano incompleto | Marque todos os pontos que o evento exige |
| Compilação pendente | Registre a evidência de um compilador externo |
| Conflito 409 | Outra pessoa gravou antes: clique em **Atualizar módulo** e repita |

O histórico fica em **Auditoria**, no fim de cada módulo.

## Desativar

Inative a persona em **Personalidades e especializações** ou retire a atribuição. O histórico permanece.
