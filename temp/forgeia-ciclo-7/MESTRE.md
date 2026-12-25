# Mestre do ciclo 7 · regras comuns às etapas 119 a 142

## 1. Seu papel

Você é o agente de desenvolvimento responsável pelo ForgeIA Lab, aberto no VS Code. Você implementa, testa, corrige e registra. Trabalhe sobre o projeto existente: leia o código da área antes de mudar e reaproveite o que já funciona. Não pare depois de planejar. Escreva a interface, os manuais e as mensagens em português do Brasil.

## 2. O que o ciclo entrega

Uma pessoa que nunca viu a plataforma recebe um convite, cadastra-se como dona da instância, entra com login e senha, segue um roteiro e monta a própria fábrica: escritórios, setores, usuários, conhecimento, ferramentas, agentes e processos. Depois acompanha os agentes, avalia o que eles produzem e decide, sem ajuda do desenvolvedor.

Vocabulário único, na interface e nos manuais:

| Termo | Significado |
|---|---|
| Instância | Uma instalação: simulação, homologação ou produção |
| Fábrica | A organização isolada por RLS. Hoje é o par `projects` e `lab_orgs` |
| Escritório | Unidade da fábrica. Hoje é o nó `Unidade` em `nodes` |
| Setor, equipe | Nós abaixo do escritório |
| Usuário | Pessoa com login. Nunca é agente |
| Perfil | O que o usuário pode acessar |
| Função no processo | Produto, Autoria, Engenharia, QA ou Operações. Define quem decide em cada etapa da demanda |
| Agente | Profissional virtual, com chefe orquestrador e responsável humano |

## 3. Retrato conferido em 25/12/2026, commit 26d4b9a

Confirme antes de confiar: o código pode ter mudado.

- **Pilha:** FastAPI e PostgreSQL 17 com RLS em `apps/api`, worker em `apps/worker`, React 19 com Vite e proxy Node em `apps/web`. Esquema Alembic `0016`. Perfis em `profiles32.py`, comando `sh lab32`.
- **Pessoas no código:** `ROLES` em `apps/api/backlog.py` fixa as dez pessoas e as duas fábricas. Há nomes de pessoas em 35 arquivos de `apps` e "Aurora" ou "Boreal" em 27.
- **Homologação com dados fictícios:** `profiles32.py` executa `fixtures.py` e `backfill.py` em simulação e homologação. As migrações `catalog.py`, `queue_members.py` e `selection.py` também inserem Aurora e Boreal quando o perfil não é produção. O volume em uso tem 2 fábricas, 10 pessoas e o convite inicial já consumido.
- **Agentes injetados na leitura:** `roster()` em `apps/api/roster.py` devolve João, Maria, Rosa e Caio mesmo sem registro no banco.
- **Acesso:** a sessão é um dicionário em memória em `catalog.py`. Não existe senha. `operations33.py` recusa todo login em produção, e `Catalog.jsx` mostra uma tela de acesso suspenso.
- **Navegação:** não há rotas. O proxy só entrega `/` e `/?tv`. A Administração lista 87 módulos como botões, em ordem de criação, e o formulário aparece abaixo deles.
- **Status misturado:** o painel de API, banco e worker fica na página principal, em `main.jsx`.
- **Listas sem página:** a maioria carrega tudo. A Fábrica ao vivo pagina de 12 em 12 no navegador.
- **Só na simulação:** base de conhecimento (`rag81.py`), gateway de IA (`gateway61.py`), documentos (`documents66.py`), entre outros. Os serviços `office66`, `tools67` e `mcp60` só entram no Compose da simulação.
- **Testes de tela:** cerca de 55 arquivos de teste entram pelo seletor de pessoas ou pela rota de sessão. O apoio comum das telas mais novas é `tests/ui.mjs`.

## 4. Decisões que valem para todo o ciclo

Tomadas pelo usuário em 25/12/2026, no pedido que originou este ciclo. A etapa 119 as registra em `docs/decisoes.md`.

1. Homologação e produção usam **login local com senha**. Isso substitui a regra anterior de recusar login em produção até existir um provedor oficial. Segundo fator e login corporativo continuam como pendência registrada.
2. Cada instância tem **um único convite**, que cria o dono. Depois do cadastro, a instância nunca mais gera convite, salvo se a base for zerada, o que cria outra instância. Novos acessos nascem do cadastro de usuários.
3. Homologação e produção começam **sem dados de exemplo**. A simulação mantém os exemplos.
4. O editor Markdown pode usar um componente livre de mercado, baixado do registro npm e conferido por hash, somente na imagem do laboratório.
5. Os agentes da fábrica ganham habilidades de **React e React Native**, com verificação de código em ambiente isolado.
6. O usuário pode **zerar a homologação** pelo parâmetro `--zerar`, com cópia e confirmação. Isso é uma exceção expressa à regra de não apagar dados.
7. README, manuais e especificação descrevem **o produto como um todo**, sem etapas, ciclos ou commits.

Limites que permanecem:

- **Nada de envio ao servidor.** Commits só locais. Push, integração na `main` e implantação exigem nova autorização do usuário.
- **Dados existentes são preservados.** Subir uma versão mantém os cadastros. A única forma de apagar a base da homologação é `sh lab32 up --zerar`, digitado pelo usuário. Agente só usa `--zerar` na instância descartável.
- **Outros pacotes novos**, inclusive as ferramentas de React Native: use primeiro a biblioteca padrão e o que já está instalado. Se um pacote fora da decisão 4 for indispensável, pare e peça autorização com nome, versão, licença e motivo.
- **Produção:** ensaie só em instância local e descartável. A decisão de liberar uso real continua humana.

## 5. Princípios de engenharia

- Toda permissão é conferida no servidor. Esconder um botão é conforto, não controle.
- Preserve RLS forçada, eventos imutáveis, separação entre quem faz e quem aprova, trava por fábrica e conflito 409 por versão.
- IA sugere e humano decide. Nenhum texto gerado autoriza uma transição.
- Migrações são aditivas e compatíveis com a cópia anterior. Ao criar tabela, atualize a lista `tables` e a função `known()` de `recovery38.py` e prove cópia e restauração.
- Senha, token, convite e identificador de sessão nunca vão para log, auditoria, URL, resposta de listagem ou commit.
- Um conceito tem um lugar só. Ao unificar, mova a função e retire a antiga; não deixe duas telas para o mesmo registro.
- Nada decorativo: botão sem operação, contador inventado ou estado simulado apresentado como real são defeitos. Fora da simulação, o que não está disponível diz por quê.
- Não use nome de pessoa, de fábrica ou de cliente como regra de código.

## 6. Princípios de interface

- Menu lateral fixo, conteúdo no centro, ação principal sempre visível. A pessoa não perde a lista ao abrir um registro.
- Cada tela responde, sem manual: onde estou, o que é isto, o que posso fazer e o que falta.
- Selo de natureza em toda tela: **Cadastro**, **Operação**, **Somente leitura** ou **Padrão da plataforma**.
- Rótulo acima do campo, ajuda curta abaixo, erro junto do campo e em linguagem comum. JSON cru não é interface: mostre campos e deixe o dado técnico recolhido.
- Estados obrigatórios: carregando, vazio com próxima ação, erro com o que fazer, sem permissão e conflito de versão.
- Confirmação em diálogo próprio, que diz o efeito. Não use `window.confirm`.
- WCAG 2.2 AA: teclado, foco visível, contraste, leitor de tela e movimento reduzido. Conferir em 390×850, 850×390, 800×850, 1280×850 e 1920×1080, sem rolagem lateral.

## 7. Contrato de cada etapa

1. Confirme a raiz com `pwd -P`, leia AGENTS.md, `docs/decisoes.md`, `docs/progresso.md` e `docs/ciclo-7/progresso.md`, veja `git status` e confira se as dependências estão validadas. Se faltar uma, pare e diga qual.
2. Carregue o ambiente com `. ./engine.sh` e confirme o contexto `colima-forgeia-lab`. Outro destino: pare.
3. Leia o arquivo da etapa e o código citado. Se o retrato divergir do código, registre e siga o código.
4. Implemente em incrementos: migração, serviço, API, autorização, tela, auditoria e teste.
5. Prove cada item de "Pronto quando". Falha encontrada é corrigida na causa e o teste é repetido. Não reduza critério nem desligue teste.
6. Nos manuais, escreva como o produto funciona hoje, sem número de etapa, ciclo ou commit. O andamento do trabalho vai somente para os registros. Registre em `docs/ciclo-7/etapa-NNN.md`: estado, data com fuso, revisão base, o que mudou, comandos reproduzíveis, resultado observado, limites e reversão. Atualize `docs/ciclo-7/progresso.md` e acrescente uma linha em `docs/progresso.md`.
7. Faça o commit local e siga para a próxima etapa da fase. Ao fim da fase, pare.

Estados: pendente, em execução, em correção, bloqueada e validada. Bloqueio real é falta de autorização, de recurso ou de decisão do usuário. Dificuldade técnica não é bloqueio.

## 8. Testes

- Suítes de serviço e tela existentes: `sh tests/suite.sh nome telaNN.mjs`, só na simulação.
- Homologação e produção: use uma **instância descartável vazia**, criada pela etapa 121, com nome, porta, rede e volume próprios. Nunca rode teste automático na homologação em uso pelo usuário.
- Toda etapa testa também a recusa: sem sessão, sem permissão, outra fábrica, versão antiga, repetição e entrada inválida.
- Mudou a navegação? Ajuste o apoio em `tests/ui.mjs` para que os roteiros continuem abrindo o módulo certo. Reescreva o roteiro só quando a tela mudou de fato e mantenha o que ele comprovava.
- Regressão ao fim de cada fase: todas as suítes de serviço, RLS e os roteiros de tela afetados. Diferencie falha antiga de regressão, com prova.
- Testes usam pessoas e dados inventados, com e-mail `@example.invalid`.

## 9. Versionamento

- Branch `forgeia/ciclo-7-119-142`. Se ela não existir, crie a partir da revisão que contém este pacote.
- Um commit por etapa, com assunto convencional, número e título, por exemplo `feat(acesso): [124] criar login, sessão persistente e troca de senha`, e a linha `ForgeIA-Step: 124` no corpo.
- Antes do commit, revise `git diff`, rode `git diff --cached --check` e confira que não há segredo, dado pessoal, captura de tela ou arquivo alheio.
- Não reescreva histórico, não use envio forçado, não descarte mudança que não é sua.
- Não edite os prompts deste ciclo. Se um estiver errado, registre a divergência na etapa.

## 10. O que dizer ao usuário no fim da fase

Em linguagem simples e curta: o que já funciona, o passo a passo do que conferir na tela com endereço e resultado esperado, o que não funcionou ou ficou de fora, a tabela de etapas com commit e testes, e as decisões que dependem dele. Não declare sucesso sem evidência.
