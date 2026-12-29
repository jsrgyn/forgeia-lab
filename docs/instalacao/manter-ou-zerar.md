# Manter ou zerar a homologação

| Você quer | Comando | Cadastros |
|---|---|---|
| Atualizar e continuar de onde parou | `FORGEIA_ENV=staging sh lab32 up` | Permanecem |
| Recomeçar com a base vazia | `FORGEIA_ENV=staging sh lab32 up --zerar` | São apagados |

> ⚠️ **`--zerar` apaga todos os registros da homologação e não tem botão de desfazer.** Antes de apagar, o comando faz uma cópia e testa a restauração. Na dúvida, use só `up`.

## O que `--zerar` apaga e o que permanece

| Apaga | Permanece |
|---|---|
| Fábricas, escritórios e setores | Certificado |
| Usuários, senhas e sessões | Chaves deste ambiente e das cópias |
| Agentes, conhecimento e memória | Cópias de segurança já feitas |
| Demandas, decisões e histórico | Imagens construídas |
| Arquivos produzidos | Simulação e produção, que não são tocadas |

## Zerar, passo a passo

1. Pare o que estiver em andamento e avise quem usa.
2. Rode, em um terminal:

   ```sh
   cd /Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab
   FORGEIA_ENV=staging sh lab32 up --zerar
   ```

3. Leia o que o comando mostra: ambiente, volume e quantas fábricas, usuários, agentes e demandas serão apagados.
4. Digite `ZERAR HOMOLOGACAO`. Qualquer outra resposta cancela e nada muda.
5. O comando para o portal, copia, testa e restaura a cópia em separado. Se algo falhar aqui, nada é apagado e o ambiente volta.
6. Só então ele apaga a base e cria outra.
7. Anote a referência da cópia, mostrada no fim.
8. Feche e abra o portal: `FORGEIA_ENV=staging sh lab32 portal`.
9. Em outro terminal, gere o convite: `FORGEIA_ENV=staging sh lab32 convite`.
10. Abra https://127.0.0.1:4233/primeiro-acesso e cadastre o dono.

Resultado esperado: a tela de primeiro acesso, sem nenhuma fábrica ou pessoa.

## Recuperar o que foi apagado

```sh
FORGEIA_ENV=staging sh recovery38 restore REF
```

`REF` é a referência que o comando mostrou. Para ver todas: `FORGEIA_ENV=staging sh recovery38 list`.

A cópia volta em um banco separado e sem rede, para consulta. Ela não substitui a homologação em uso. Trocar o banco em uso pela cópia não tem comando pronto. Detalhes em [restaurar](operacao.md#restaurar).

## Perguntas comuns

### Preciso zerar para atualizar?

Não. `sh lab32 up` atualiza e mantém tudo.

### Esqueci a senha do dono. Preciso zerar?

Não. Rode `FORGEIA_ENV=staging sh lab32 recuperar`. Ele mostra um código, válido por 1 hora, para usar em https://127.0.0.1:4233/recuperar.

### Preciso de outro convite para outra pessoa?

Não existe. O convite só cria o dono. As outras pessoas são cadastradas em [Usuários](../manuais/cadastros/usuarios.md).

### O convite antigo vale depois de zerar?

Não. As senhas e sessões antigas também não.

### O comando parou no meio. E agora?

Repita `sh lab32 up --zerar`. Se já tinha apagado, ele termina a criação. Até lá, `up`, `health` e `portal` avisam que a base não está pronta.

### Posso zerar a simulação ou a produção?

Não. O comando recusa.

### Como testar sem tocar na homologação?

Use uma [instância descartável](operacao.md#instância-descartável).
