# Cópia e recuperação

Mostra se a cópia de segurança está em dia e os comandos para quem opera o servidor.

Menu: **Sistema → Cópia e recuperação**. Situação: real nos três ambientes. A tela só mostra. Copiar e restaurar são feitos no terminal.

## Quem pode

| Ação | Quem |
|---|---|
| Ver a situação | Perfil Administrador, com a função Operações |
| Copiar e restaurar | Quem tem acesso ao terminal do servidor |

Um perfil próprio que possa aprovar entrega em parâmetros também abre a tela, com a mesma função.

## Antes de começar

A chave das cópias é criada uma vez por ambiente. O passo está em [Operação](../../instalacao/operacao.md).

## Passos

### Conferir se há cópia recente

1. Abra a tela.
2. Leia a frase de situação. Ela mostra o último resultado registrado.
3. Confira **Última verificação** e **Ambiente**.
4. Se aparecer um alerta, siga os passos abaixo.

A tela avisa quando não há cópia ou quando a última verificação passou de 70 minutos.

### Fazer uma cópia

No terminal do servidor, na pasta do projeto e com o ambiente definido:

```sh
sh recovery38 backup
```

O comando mostra a referência da cópia. Teste-a em seguida:

```sh
sh recovery38 test REF
```

Troque `REF` pela referência. Depois, use **Atualizar módulo** na tela.

### Restaurar

1. Leia o procedimento em [Operação](../../instalacao/operacao.md).
2. Restaure sempre em um destino vazio.
3. Confira os dados antes de liberar o trabalho dos agentes.

**Comandos para o operador** repete os comandos na própria tela.

## Resultado

| Informação | O que significa |
|---|---|
| **Última verificação** | Data e hora do último comando que registrou resultado |
| **Duração** | Quanto o comando levou |
| **Idade da cópia testada** | Quanto tempo a cópia tinha quando foi testada |

## Erros comuns

| Situação | Causa | O que fazer |
|---|---|---|
| `Sem comprovante de cópia` | Nenhuma cópia foi feita neste ambiente | Faça a primeira |
| `Confira o agendamento e a última cópia.` | A última passou de 70 minutos | Faça outra cópia ou deixe o agendamento aberto |
| A tela não aparece no menu | Falta a permissão ou a função Operações | Veja [Perfis e permissões](../cadastros/perfis.md) |

## Limites

- O agendamento só funciona enquanto o terminal dele estiver aberto.
- As cópias ficam no mesmo disco. Leve uma cópia e a chave para outro lugar.
- As chaves não entram na cópia e não aparecem no portal.
- Para levar só a configuração, use [Exportar e importar](portabilidade.md).

## Veja também

- [Operação](../../instalacao/operacao.md)
- [Manter ou zerar](../../instalacao/manter-ou-zerar.md)
