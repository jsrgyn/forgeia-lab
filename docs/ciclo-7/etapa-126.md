# 126 · Gestão de usuários

- Estado: validada localmente em 2026-12-25T22:06:58-03:00.
- Base: commit da etapa 125, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Lista, cadastro, ficha, situação, senha, sessões e troca de responsável | [usuarios.py](../../apps/api/usuarios.py), migração `0021` |
| O que está sob a responsabilidade de alguém e como passa a outra pessoa | [responsaveis.py](../../apps/api/responsaveis.py) |
| Uso contado direto das sessões e do diário, com retenção de 90 dias | [sessao.py](../../apps/api/sessao.py) |
| Página `/usuarios` e o campo de escolha de pessoa, `UserPicker` | [Usuarios.jsx](../../apps/web/Usuarios.jsx) |
| Aviso e números de uso em Minha conta | [Conta.jsx](../../apps/web/Conta.jsx) |
| "Pessoas e acesso" fica só com acesso efetivo e regras adicionais. Cadastro e perfis têm um lugar só | [Admin.jsx](../../apps/web/Admin.jsx) |

## Decisões

- A sessão já guardava abertura, último uso com intervalo de um minuto e motivo do fim. O uso é contado dela. Só a senha errada ganhou registro novo.
- A data do último acesso sobrevive aos 90 dias em `last_use`. O detalhe é apagado na próxima entrada de qualquer pessoa.
- Documento, skill, ferramenta e demanda guardam autoria ou versão conferida. Ao passar a responsabilidade, o registro não muda: `stewards` diz quem responde agora. Setor, equipe, agente, base e chamado mudam no próprio cadastro, porque a operação lê dali.
- "Volta prevista" é lembrete. Reativar sozinho devolveria acesso sem ninguém decidir.
- O diário de administração ganhou índices por módulo, sequência e autor. A simulação já passa de 86 mil linhas e cada leitura percorria a tabela inteira.
- Trocar a função não derruba a sessão. Suspender, inativar e redefinir senha derrubam.
- O administrador gerencia pessoas de todas as fábricas sem abrir os dados delas. As responsabilidades mostram só o nome do item.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/usuarios126.py ensaio
node tests/tela126.mjs ensaio
```

## Resultado observado

| Critério | Resultado |
|---|---|
| Cinco pessoas com perfis diferentes | Cada uma entrou com a senha provisória, trocou a senha e viu só o próprio menu |
| Suspender com a pessoa conectada | A chamada seguinte respondeu 401. Reativar não reabriu a sessão antiga |
| Mudar o próprio perfil, suspender ou inativar a si mesmo | Recusado. O dono também não é suspenso |
| Login e e-mail repetidos | Recusados com maiúsculas, em oito cadastros simultâneos (um aceito) e direto no banco |
| Uso | Acessos, saídas, senhas erradas e ações por módulo iguais à contagem no banco. Acesso de 91 dias some na entrada seguinte |
| 500 usuários | 509 em 21 páginas, sem repetir nem faltar. Consulta mais lenta da última rodada: 0,021 s |
| Responsabilidades | Suspender sem escolher destino é recusado. As decisões registradas ficaram idênticas depois da troca |
| Segredo | Senha não aparece em lista, ficha, histórico nem log |
| Telas | Cinco tamanhos, sem rolagem lateral, com escolha de pessoa e abas pelo teclado |

## Falhas encontradas e corrigidas nesta etapa

- Ao digitar um nome e confirmar rápido, o seletor aceitava alguém da busca anterior. O substituto da suspensão saía trocado. Agora a lista some a cada letra e só volta com o resultado novo.
- Depois de criar a pessoa, a senha provisória aparecia fora da vista. A página agora vai até ela.
- A ficha não abria: o histórico era ordenado por uma coluna inexistente.
- Vinha da etapa 125: a permissão Acesso, do administrador, deixou de valer dentro de outros módulos. E-mail e as integrações recusavam o administrador, e desligar Personas e kits, Central de APIs e Orquestração seria recusado. `mail44` e `adapters46` acusaram. `access14` passou a cobrir os cinco módulos.
- Também da etapa 125: a resposta de todo módulo ganhou o campo `can`, que já existia na Biblioteca SQL. Na tela, executar, salvar, exportar e liberar consulta ficavam desabilitados para todos. `tela85` acusou, e o campo geral passou a se chamar `permissao`.

## Regressão da fase 2

| Rodada | Resultado |
|---|---|
| Simulação, serviços, na imagem final | 77 suítes. 75 passaram em paralelo; `backlog` e `sec97` passaram repetidas sozinhas |
| Simulação, testes isolados | Os quatro fluxos de ponta a ponta, os kits, `adapters46`, processos, painéis, runtimes e migrações passaram. `devkit68` falha desde antes do ciclo |
| Simulação, telas | 62 telas. 61 passaram; `tela82` e `tela85` só na segunda execução, pelas razões abaixo. `tela36` falha desde antes do ciclo |
| Homologação descartável | `vazio121`, `zerar121`, `essencial122`, `trabalho122`, `tela122`, `convite123`, `tela123`, `sessao124`, `tela124`, `matriz125`, `tela125`, `usuarios126` e `tela126` passaram |
| Produção descartável | `convite123`, `vazio121`, `essencial122` e `sessao124` passaram |
| Banco descartável, cópia da simulação | `pessoas120` passou. O histórico ficou idêntico antes e depois da migração |
| Cópia e restauração | 40 tabelas na cópia, 41 comparações iguais no banco restaurado |

- `tela82` precisa do nome da base criada pela `tela81`. Com ele, passou.
- `tela85` achou o defeito do campo `can`, corrigido. As 62 telas rodaram antes dessa correção. Depois dela foram repetidas `tela34`, `tela35`, `tela81`, `tela84`, `tela85`, `tela110`, `tela114`, `telas-evo` (31 áreas) e `tela122` (98 telas).
- `backlog` colide com outro teste que usa o mesmo código de demanda em transação desfeita. Na aplicação a trava da fábrica vem sempre antes. `sec97` esperou a trava de outra suíte.
- `profiles83` sorteava nomes curtos e repetiu um já existente. O nome ficou mais longo.
- `tela122` e `essencial122` dão a quem é de Operações também a administração: módulos de parâmetros pedem a função e o perfil. `pessoas120` esperava um erro do banco; agora quem não administra não alcança a linha, e o teste confere que nada mudou.
- Com os índices do diário, os serviços caíram de mais de uma hora para menos de dez minutos. Parte da diferença é o repouso do computador na rodada anterior.
- Não rodaram: `tela32`, `tela37`, `tela79`, `roster17`, `recover25`, `vault15`, `ciclo14` e `tela29`, da pilha antiga ou sem base para eles, e `promotion37`, que usaria a homologação em uso.

## Pendências

- As telas antigas da administração ainda mostram a chave da pessoa em alguns campos de responsável. O campo novo entra nelas nas próximas etapas.
- `responsavel` da demanda é texto. Se não for a chave nem o nome exato da pessoa, o item não aparece na ficha dela.

## Reversão

`git revert` do commit e a cópia feita antes da migração `0021`.
