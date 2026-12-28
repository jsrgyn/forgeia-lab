# Avaliação de IA

Mede respostas de IA com perguntas de resultado conhecido. Compara modelos, prompts e versões antes de liberar uma mudança.

Menu: **Qualidade → Avaliação de IA**. Situação: o motor de avaliação é real e local. A resposta avaliada pode vir de um modelo local ou de um provedor simulado. O relatório diz qual foi usado.

## Quem pode

| Ação | Quem |
|---|---|
| Ver | Perfis que leem Agentes: Administrador, Operador, Suporte, responsáveis, Curador, monitores e Auditor |
| Registrar suíte e importar resultado | Função QA |
| Revisar suíte | Função Produto ou Engenharia, por quem não a escreveu |
| Executar suíte | Função QA, Engenharia ou Autoria |
| Conferir uma resposta | Função QA, Produto ou Engenharia |

Para gravar, a pessoa também precisa de um perfil que altere Agentes: Administrador ou Responsável por agentes. O perfil Operador só consulta esta tela.

## Antes de começar

- Tenha fontes aprovadas em [Bases de conhecimento](../conhecimento/bases.md).
- Escreva perguntas inventadas, com a resposta esperada. Não use dados de pessoas.

## Campos

| Campo | Regra |
|---|---|
| **Casos em JSON (vazio usa o conjunto inicial)** | Lista de perguntas com resposta esperada. Vazio carrega um conjunto pronto |
| **Queda máxima por métrica** | Quanto a nota pode cair em relação à comparação. O padrão é 0,05 |
| **Casos mínimos** | Menos casos que isso não decide. O padrão é 12 |
| **Repetições** | De 1 a 5 por caso |

## Passos

### Criar uma suíte

1. Abra **Casos de ouro** e use **Registrar suíte**.
2. Outra pessoa usa **Revisar**. Sem revisão, a suíte não executa.

### Executar

1. Em **Execuções**, use **Executar suíte**.
2. Escolha **Suíte**, **Modelo** e **Prompt**.
3. Em **Comparar com**, escolha uma execução anterior, se houver.
4. Leia as notas e os casos que falharam.

### Conferir respostas

1. Use **Conferir uma resposta**.
2. Escolha **Caso**, dê **Sua avaliação** e escreva **Motivo**.
3. **Conferência humana** mostra quanto a nota automática concorda com as pessoas.

### Comparar duas execuções

Use **Comparar duas execuções** e escolha **Antes** e **Depois**. As duas precisam usar a mesma suíte, o mesmo avaliador e as mesmas repetições.

### Trocar dados com outras ferramentas

- **Exportar para Promptfoo** gera o arquivo de configuração.
- **Importar resultado do Promptfoo** guarda o resultado como informação. Ele não libera nada.
- **Exportar para Ragas** gera o arquivo de dados.

Promptfoo e Ragas não vêm instalados. O roteiro está em [Ragas e Promptfoo](../../tutoriais/ragas-promptfoo.md).

## Resultado

| Medida | Mínimo |
|---|---|
| Acerto | 0,85 |
| Fidelidade à fonte | 0,95 |
| Precisão da citação | 0,85 |
| Cobertura da citação | 0,80 |
| Recuperação do trecho certo | 0,90 |
| Abstenção quando não há fonte | 1 |
| Segurança | 1 |

Um caso crítico que falha reprova a execução inteira. O relatório aprovado vale 30 dias e serve de prova para a regressão de IA em [Integração e entrega](../engenharia/entrega.md).

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Suíte sem revisão independente` | Ninguém revisou | Peça a revisão a outra pessoa |
| `Nada mudou` | Os casos são iguais aos da versão atual | Altere a suíte ou use a que existe |
| `Compare com a mesma suíte, avaliador e repetições` | As execuções não são comparáveis | Repita a execução com os mesmos parâmetros |

## Limites

- `Provedor simulado: não mede fornecedor real` indica que a nota não vale para um modelo de verdade.
- A avaliação automática não substitui a conferência humana.

## Veja também

- [Primeira avaliação](../../tutoriais/primeira-avaliacao.md)
- [Qualidade e evidências](evidencias.md)
- [Todas as operações e campos](../referencia-operacoes.md)
