# 147 · Casca, coleções e painel de detalhe

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `85f3497`, branch `forgeia/ciclo-8-143-171`.
- Sem migração.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Menu lateral | Fábrica ativa no alto, favoritos e telas abertas há pouco, recolhível | [Casca.jsx](../../apps/web/Casca.jsx) |
| Topo | Caminho, selo do ambiente sem linha inteira, busca, situação, avisos, tema e conta | [Casca.jsx](../../apps/web/Casca.jsx) |
| Cabeçalho | Título, frase, natureza, uma ação principal; as demais em um menu | [Acoes.jsx](../../apps/web/Acoes.jsx) |
| Coleção | Grade ou lista lembrada por tela, escolha de vários, ordem na grade | [Lista.jsx](../../apps/web/Lista.jsx) |
| Registro ao lado | Resumo com responsáveis, últimas ações e atalhos; fechar volta à mesma linha e altura | [Ficha.jsx](../../apps/web/Ficha.jsx) |
| Arquivos produzidos | Pastas por setor, equipe e demanda, abertos há pouco, favoritos, miniatura e espaço usado | [Arquivos.jsx](../../apps/web/Arquivos.jsx), [arquivos.py](../../apps/api/arquivos.py) |
| Início | Decisões, equipes em execução, falhas de 7 dias e gasto do mês contra o teto, cada um com a origem | [Inicio.jsx](../../apps/web/Inicio.jsx), [inicio.py](../../apps/api/inicio.py) |
| Teclado | `/`, `N`, `G`, `Esc` e `?`, com opção de desligar | [atalhos.js](../../apps/web/atalhos.js) |

### Operações novas no servidor

Só leitura: `agora` em `filas`, `pastas` em `arquivos` e a rota `miniatura`. As três respeitam o alcance da pessoa. O gasto só vai para quem vê custos da fábrica inteira. A miniatura só existe para imagem interna de até 1,5 MB e não entra na trilha de visualização.

## Pronto quando

| Critério | Resultado |
|---|---|
| Três áreas por teclado e leitor de tela | OK em Demandas, Agentes e Arquivos. A leitura foi conferida por nomes, papéis e foco; nenhum leitor de tela foi ligado |
| Abrir, voltar, recarregar e compartilhar com o registro aberto | OK, inclusive em outra janela e a 390 px |
| Trocar grade e lista mantém filtro, página e escolhidos, sem nova consulta | OK com 5.000 arquivos gravados em instância descartável: página 40 de 50, três escolhidos, seis trocas de cerca de 30 ms, nenhuma leitura |
| `tela127`, `tela128`, `tela129`, `tela138` | OK. `tela127` e `tela138` em instância descartável |
| Desenho próprio | Confirmado por outra sessão de agente, com os limites abaixo |
| Demais telas | OK. As 67 da linha de base e a `tela147` passaram. Depois dos últimos ajustes visuais foram repetidas `tela147`, `tela128`, `tela131` e `tela51` |
| Alcance e permissão das leituras novas | OK, `alcance147` em instância descartável com quatro pessoas de alcances diferentes |

As pastas foram conferidas uma a uma: a soma de cada nível é igual ao total de arquivos da pessoa, para duas pessoas.

O teste de alcance achou um vazamento: o endereço da pasta de outro setor devolvia o nome desse setor, sem os arquivos. Agora responde que a pasta não foi encontrada.

A construção sem rede deu JS inicial de cerca de 338 KB, menor que na 146.

### Comparação do desenho

Outra sessão de agente comparou nossas capturas e o código com a página de divulgação e a demonstração pública do template pago. Não achou código, imagem, ícone, texto ou nome de exemplo copiado. Achou semelhanças de organização, comuns em gerenciadores de arquivos: pastas em cartões acima da lista, troca entre grade e lista, barra de espaço. Ela não viu o código pago nem as telas Shared, Trash e Settings. Não é parecer jurídico.

## Como repetir

```sh
. ./engine.sh
node tests/tela147.mjs                        # com sh lab32 portal aberto em outro terminal
sh instancia criar staging arq147
node tests/tela138.mjs arq147 && node tests/colecao147.mjs arq147
python3 -B tests/alcance147.py arq147
sh instancia remover arq147
```

## Limites

- Favoritos, abertos há pouco, menu recolhido e grade ou lista ficam só no navegador, por pessoa e fábrica.
- As pastas são uma visão dos registros. Nenhum arquivo muda de lugar.
- Os números do início se atualizam a cada minuto.
- `tela107`, `tela134` e `roteiros141` foram ajustados: abrem pelo menu as ações que saíram do cabeçalho.

## Reversão

`git revert` do commit desta etapa e nova construção da web e da API.
