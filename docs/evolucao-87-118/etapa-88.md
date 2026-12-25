# 88 · Biblioteca de QA

- Estado: validada localmente em 2026-12-24T22:27:58-03:00. Envio pendente.
- Menu: Administração → Biblioteca de personas.

## Entregue

- `apps/api/personas88.py` e `personas/88.txt`: 20 personas de qualidade sobre o cadastro da 83. Cada uma tem finalidade, competências, ferramentas possíveis, regras em Markdown, saída estruturada, exercício, gabarito e escalonamento.
- Revisão por impacto: a mudança declara o que afeta e o sistema convoca os especialistas, com o motivo.
- Gabarito protegido: toda alteração passa por outra pessoa da Qualidade. Se o autor de uma mudança também alterou o gabarito usado nela, a aprovação é recusada.
- Atribuição por setor, líder, processo, atividade ou agente. O acesso exige persona e concessão por ferramenta e ambiente.

## Verificação

```sh
sh tests/suite.sh personas88 profiles83 tela88.mjs telas-evo.mjs tela83.mjs
```

Observado: 20 exercícios com nota 100; retirar uma regra da instrução baixou a nota para 50. Mudança com impacto em API e banco convocou QA API, QA Banco e QA Lead. Autora recusada ao registrar evidência e ao aprovar. Nova revisão zerou evidências. Persona sem concessão recusada; concessão de simulação não vale para produção. Quatro tamanhos de tela sem rolagem horizontal.

## Limites

As respostas vêm de regras locais, sem modelo. A nota 100 mostra que a instrução cobre o exercício, não que um modelo real se sairia bem. A ligação com a central de qualidade é feita na 96.

## Reversão

Arquivar os perfis em Personalidades e especializações ou reverter o commit.
