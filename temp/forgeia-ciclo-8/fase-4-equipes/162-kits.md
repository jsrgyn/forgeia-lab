# 162 · Kits de trabalho real

Fase 4 · Depende de: 155, 158, 160 e 161 · Pedidos 3 e 15

## Objetivo

O kit deixa de ser exercício e vira um pacote pronto para instalar na fábrica: personas, habilidades, ferramentas, conhecimento e equipe, ajustados ao modelo que a fábrica tem.

## Ponto de partida

- Dez kits em `area_kit.py` e nos módulos de área: Direção, Jurídico, Operações, Finanças, Dados, Vendas, Social & Conteúdo, Marketing, Design e Programação. Só abrem na simulação, com dados inventados.
- `kits57.py` já versiona e aprova kit, habilidade e ferramenta.

## Construir

1. **Kit como pacote em YAML**: para que serve, equipe, personas, habilidades, ferramentas, modelos de tarefa, conferências, casos de avaliação e **capacidades exigidas** (texto, julgamento forte, contexto longo, imagem, vídeo, fala, ferramenta, saída estruturada).
2. **Compatibilidade antes de instalar.** A tela cruza as capacidades com as conexões da fábrica e mostra, por agente: atende, atende com limite ou falta. Sugere o modelo de cada papel, com custo estimado. A pessoa confirma.
3. **Variante por provedor** só onde faz diferença medida: instrução, limite de contexto, formato de saída. O restante é comum. Uma habilidade pode declarar para quais modelos foi avaliada.
4. **Converta os dez kits** para o formato, mantendo o exercício da simulação. Kit que toca em assunto sensível, como Jurídico e Finanças, conserva os avisos e a decisão humana.
5. **Instalar, ajustar, atualizar e remover.** Instala como rascunho no setor escolhido. Atualização mostra o que muda e preserva o ajuste local. Remover não apaga o que foi produzido.
6. **Kit próprio**: criar a partir de uma equipe que funciona, exportar assinado e importar em outra fábrica pelo caminho que já existe em `portable`.
7. **Habilidade certa na hora certa**: o agente recebe só a habilidade da sessão do fluxo em que está, e não o kit inteiro.
8. **Avaliação do kit** com seus casos, na conexão da fábrica, antes de ativar. Mostra nota, custo e tempo por modelo.

## Pronto quando

- Os dez kits instalam em homologação vazia, em instância descartável, e um caso de cada um vai da partida à entrega contra o servidor de contrato.
- Kit de Social sem conexão de imagem mostra o que falta e funciona só com texto, sem fingir.
- Trocar o provedor de uma fábrica recalcula a compatibilidade e pede nova avaliação do que mudou.
- Kit exportado de uma fábrica abre em outra, sem chave, memória nem dado da origem.
- Os exercícios da simulação e seus testes (`marketing70`, `social71`, `design69` e demais) continuam passando.

## Commit

`feat(kits): [162] instalar kits conforme os modelos da fábrica`
