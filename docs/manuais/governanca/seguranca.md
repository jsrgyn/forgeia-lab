# Segurança e privacidade

Controla a saída de dados, fornecedores, acessos de serviço, pacotes e pedidos de titulares.

Menu: **Governança → Segurança e privacidade**. Situação: real nos três ambientes. A plataforma registra e bloqueia. Ela não procura falhas em sistemas nem dá parecer jurídico.

## Quem pode

| Ação | Quem |
|---|---|
| Ver | Perfis Administrador e Auditor |
| Propor e registrar | Administrador |
| Decidir fornecedor, termos e pedido de titular | Administrador com a função Produto, por quem não propôs |
| Assinar pacote | Administrador com a função Operações |
| Decidir exceção de segurança | Administrador com a função QA ou Produto, por quem não pediu |

Um perfil próprio que altere parâmetros também serve.

## Segurança e privacidade

### Aprovar um fornecedor

Sem fornecedor aprovado, nenhum dado sai. A regra vale também para uma [conexão de modelo](../inteligencia/modelos.md) com chave guardada.

1. Use **Propor fornecedor**. Informe finalidades, classe máxima, região, retenção, salvaguardas e validade.
2. Outra pessoa, com a função Produto, usa **Decidir**.
3. Use **Testar uma saída** com texto inventado. É um ensaio: nada é enviado.

**Revisar termos por finalidade** renova ou recusa o uso para cada finalidade. Senhas e dados pessoais comuns são removidos do texto antes da saída. A tabela guarda a decisão e a contagem do que foi removido, nunca o conteúdo.

O roteiro completo está em [Fornecedor e auditoria](../../tutoriais/fornecedor-e-auditoria.md).

### Conferir um pacote

1. Em **Código, dependências e pacotes**, use **Gerar SBOM** para listar os componentes.
2. Rode o verificador fora da plataforma e use **Importar relatório defensivo**. São aceitos SARIF, npm, OSV e Trivy.
3. Para um achado que não pode ser corrigido agora, use **Pedir exceção**, até 90 dias.
4. A função Operações usa **Assinar pacote**.
5. Use **Conferir pacote**. O resultado é liberado ou bloqueado, com os motivos.

Achado crítico ou alto bloqueia. Relatório ausente ou com mais de 30 dias também.

### Dar acesso a uma conta de serviço

1. Use **Conceder acesso de serviço** com conta, ação, recurso e validade de até 180 dias.
2. Confira com **Verificar acesso**.
3. De tempos em tempos, a função Produto usa **Revisar acessos**. O que não for marcado em **Manter** é revogado.

Em **Registrar referência de segredo**, escreva só o nome, no formato `cofre:nome`. A chave de um provedor de IA tem campo próprio, em **Conexões e modelos**. Em **Cadastrar certificado**, cole só o certificado público.

### Registrar privacidade

1. Use **Registrar tratamento** com finalidade, base legal, retenção e próxima revisão.
2. Use **Abrir solicitação de titular** quando alguém pedir acesso, correção, eliminação ou restrição. O nome vira pseudônimo.
3. Outra pessoa decide e registra a evidência. O prazo mostrado é de 15 dias.

A plataforma registra a decisão. Ela não apaga dados sozinha.

## Proteções dos agentes

Mostra o que a plataforma confere antes e depois de cada trabalho de agente.

A defesa principal é a permissão. Um texto malicioso pode enganar o modelo, mas não dá a ele nenhum poder novo.

| Proteção | Como funciona |
|---|---|
| Origem do texto | Documento, página, e-mail e resultado de ferramenta entram marcados como dado. O agente não recebe ordem deles |
| Ação para fora | Com conteúdo externo no contexto, sempre espera a aprovação de uma pessoa, mesmo que a política permita |
| Dado pessoal | Vira marcador, como `[email 1]`, antes de sair. O valor volta só na tela de quem pode ver, por 30 dias |
| Entrega | É conferida antes de existir para alguém. A tabela **Regras da plataforma** mostra a ação de cada regra |

Senha na entrega, instrução interna e nome de outra fábrica sempre bloqueiam. As outras regras têm quatro ações possíveis: avisar, corrigir uma vez, pedir pessoa ou bloquear. Mude em [Estrutura](../cadastros/estrutura.md), na configuração da fábrica, de um lugar ou de um agente. Vale a mais restritiva.

**O que foi achado** lista a regra, a origem e o que aconteceu. O conteúdo não é guardado ali.

### Criar uma regra da casa

1. Em **Regras da casa**, use **Propor regra**.
2. Escolha o tipo:
   - **Termos**: uma frase por linha. Use `*` no meio para saltar até 60 letras.
   - **Formato**: um JSON Schema que a entrega precisa cumprir.
   - **Agente conferente**: um modelo lê a entrega e dá um parecer. Só aconselha. O custo entra no trabalho e respeita os limites dele.
3. Escolha a ação e envie.
4. Outra pessoa, com perfil para alterar parâmetros ou aprovar entrega, usa **Decidir**. Encerrar uma regra também pede outra pessoa.

Antes de propor, use **Conferir texto** em **Experimentar um texto**. Nada é gravado.

### Ler o catálogo de falhas

**Catálogo de falhas** diz, para cada falha, a causa, se a plataforma repete, quem é avisado e o que fazer.

**Conexões em pausa** aparece quando um provedor falha cinco vezes seguidas. Veja [Conexões e modelos](../inteligencia/modelos.md#situações).

## Operação segura

Trata um evento de segurança ou operação com três pessoas diferentes.

Instale antes o pacote Segurança e operação em **Cadastros da fábrica → Personas e especialidades → Personas prontas**.

1. Use **Registrar evento** e descreva o que foi observado. A tela sugere orientações.
2. Use **Propor plano** com **Passos** e **Retorno**. Marque todos os pontos em **O plano cobre**.
3. Outra pessoa usa **Revisar plano**.
4. Uma terceira pessoa, com a função indicada, usa **Autorizar plano**.
5. Execute fora da plataforma e use **Registrar resultado**.

**Verificar capacidade** responde se uma pessoa ou um agente pode fazer algo. Aprovar fornecedor, alterar orçamento, acessar o servidor e implantar em produção nunca são de agente.

## Resultado

**Alertas** mostra certificados, referências, fornecedores e pedidos perto do vencimento. **Quem acessou** lista cada verificação de acesso.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Destino sem cadastro de fornecedor` | O fornecedor não existe | Proponha o fornecedor |
| `Termos sem revisão humana para: …` | Falta revisão desta finalidade | Revise os termos |
| `Classe … acima do aprovado` | O dado é mais sensível que o permitido | Reduza o dado ou peça outra aprovação |
| `Informe a referência no formato cofre:nome, nunca o valor` | Texto fora do formato | Escreva só o nome |
| `Propor, revisar e autorizar exigem três pessoas` | A mesma pessoa repetiu um papel | Chame outra pessoa |
| `Assinatura indisponível neste perfil` | A produção local não tem chave para assinar | Use a simulação ou a homologação para esse processo |

## Limites

- Os verificadores de código não vêm instalados.
- A remoção automática reconhece formatos comuns. Um dado pessoal em texto livre pode passar.
- O aviso de conteúdo que tenta dar ordem trabalha com frases conhecidas. Ele pode avisar à toa ou deixar passar. Por isso só avisa, e a permissão é que protege.

## Veja também

- [Autonomia e emergência](autonomia.md)
- [Trilha de registros](trilha.md)
- [Todas as operações e campos](../referencia-operacoes.md)
