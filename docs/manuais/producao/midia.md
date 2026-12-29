# Texto, imagem, áudio, vídeo e documentos

Produza uma peça, peça a revisão de outra pessoa e baixe o arquivo aprovado.

Menu: **Produção por área → Texto, imagem, áudio, vídeo e documentos**.

| Aba | Situação |
|---|---|
| Produção com IA | real em homologação e produção, com um modelo de mídia liberado. Na simulação, as peças são ensaiadas |
| Texto, Imagem, Áudio, Vídeo | só na simulação. Nos outros ambientes a aba mostra **Indisponível neste ambiente.** |
| Documentos | real. Opcional: depende do serviço de documentos |
| Protótipos | real nos três ambientes |

## Quem pode

| Aba | Produzir | Aprovar | Baixar |
|---|---|---|---|
| Produção com IA | quem pode editar demandas | quem decide entregas em [Arquivos produzidos](../trabalho/arquivos.md) e não pediu a peça | os mesmos |
| Texto | Administrador, Operador | a própria autoria decide | não se aplica |
| Imagem, Áudio, Vídeo | Administrador, Operador | Administrador | Administrador |
| Documentos | Administrador, Curador de conhecimento | Administrador, Curador de conhecimento | os mesmos |
| Protótipos | Administrador, Operador | segue a função. Veja a seção da aba | não se aplica |

Quem aprova imagem, áudio, vídeo ou documento precisa da função Operações e não pode ser a autoria. O guia de estilo é mudado pelo Administrador. O modelo de documento é mudado pelo Administrador ou pelo Curador de conhecimento. Suporte e Auditor só consultam.

## Aba Produção com IA

Gera imagem, vídeo, fala e transcrição com o modelo que você conectou. Também produz um vídeo completo, do roteiro à montagem.

Antes, libere um modelo de mídia em [Conexões e modelos](../inteligencia/modelos.md#liberar-modelo-de-imagem-vídeo-ou-áudio). O trabalho sem modelo não aparece no formulário. O quadro **O que falta** diz o motivo.

### Pedir uma peça

1. Escolha **Gerar imagem**, **Editar imagem**, **Gerar vídeo**, **Gerar fala** ou **Transcrever áudio**.
2. Dê um **Título** e descreva o que quer. O preço aparece no formulário.
3. Diga se aparece pessoa real. Se aparecer, escreva quem autorizou, quando e para quê.
4. Envie. Vídeo, e qualquer peça acima do valor **Peça de mídia que pede confirmação**, espera: confira o valor e use **Confirmar custo**.
5. Quando ficar **Pronta**, abra o arquivo. Outra pessoa aprova ou reprova.

### Produzir um vídeo completo

1. Use **Produzir vídeo completo** e escreva o **Objetivo**.
2. Escolha a proporção e o número de cenas, de 2 a 6.
3. Se já tem o texto, cole em **Roteiro pronto**, uma cena por linha: `o que mostrar | o que narrar`. Vazio, um agente escreve.
4. Em **Cenas em movimento**, decida se usa o modelo de vídeo. É a parte mais cara.
5. Confira o custo estimado de imagem, fala e vídeo. Com cena em movimento, ou acima do valor **Peça de mídia que pede confirmação** da [estrutura](../cadastros/estrutura.md), a produção só começa com **Confirmar custo**.

A produção segue sozinha: roteiro, imagens, narração, vídeo, montagem com legenda e revisão de marca. O cartão mostra cada passo e o que ele custou. A revisão de marca lê o roteiro e a narração. Ela não assiste ao vídeo.

### Situações

| Situação | O que significa |
|---|---|
| Aguardando confirmação | nada foi gerado nem cobrado |
| Na fila, Enviando, Gerando | em andamento. Pode fechar a tela |
| Cancelando | o pedido já saiu. O provedor pode cobrar o que fez |
| Pronta | o arquivo está em Arquivos produzidos |
| Recusada | o provedor recusou o conteúdo. Mude o texto antes de pedir de novo |
| Falhou | o motivo está no cartão |
| Sem resposta | o pedido saiu e a resposta se perdeu. Pode ter sido cobrado. A plataforma não repete sozinha |

**Pedir de novo** cria outra peça, com outro custo. Vídeo e peça acima do valor de confirmação esperam **Confirmar custo** outra vez.

Se o preço do modelo subir depois do pedido, a peça para sem gastar e mostra o custo novo. Narração com dado pessoal também para antes de sair.

### Regras

- Conteúdo com menor de 18 anos é recusado.
- Voz clonada ou que imita alguém é recusada.
- Imagem, áudio ou vídeo enviado como base exige que você declare ter direito de uso.
- Toda peça leva a marca de que foi feita por IA. O vídeo montado mostra o selo na imagem.
- O arquivo vindo do provedor é guardado como chegou.

## Aba Texto

Aponta erros e termos fora do guia de estilo. Você decide cada sugestão.

1. Use **Revisar texto** e cole até 512 caracteres.
2. Em cada sugestão, aceite ou rejeite e escreva a justificativa.
3. Para outra versão, escolha o tom e o canal e use **Gerar versão**.

A versão gerada acrescenta uma abertura ao texto. Ela não reescreve o conteúdo. O **Guia de estilo da organização** guarda termos proibidos e trocas, uma por linha: `errado = certo`.

## Aba Imagem

Compõe peças com formas geométricas. Não gera fotografia.

1. Use **Gerar peça** e descreva o tema e as formas.
2. Confirme que não há pessoas identificáveis nem marcas de terceiros.
3. Escolha **Ver imagem** e, se precisar, **Aplicar edição**.
4. Outra pessoa usa **Aprovar peça**.
5. Use **Exportar peça** ou **Inserir imagem**.

Editar uma peça aprovada pede outra aprovação.

## Aba Áudio

Transforma um texto curto em sons de marcação. Não há voz humana.

1. Use **Gerar áudio** com um roteiro de até 150 bytes. Letra com acento conta como dois.
2. Use **Atualizar narração** até a situação **Concluído**.
3. Outra pessoa usa **Aprovar áudio**.
4. Use **Baixar WAV** ou **Usar no vídeo 16:9**, que aceita até 65 caracteres.

## Aba Vídeo

Monta cartões com legenda e som de marcação. Não há fala.

1. Use **Montar vídeo** e escreva uma cena por linha, com até 65 caracteres.
2. Escolha o formato e os segundos por cena. O total vai até 30 segundos e 10 cenas.
3. Confira em **Ver miniatura e legendas**.
4. Outra pessoa usa **Aprovar vídeo**.
5. Use **Baixar MP4**. As legendas saem em SRT e WebVTT.

## Aba Documentos

Gera DOCX, XLSX, PPTX, PDF, HTML, MD e CSV com o modelo da organização.

1. Use **Gerar documento** e escolha o formato.
2. Preencha o texto anterior, o texto proposto e as quantidades, separadas por vírgula.
3. Abra **Ver conferência**.
4. Outra pessoa usa **Aprovar documento**.
5. Use **Baixar arquivo**.

No DOCX, a mudança aparece como marca de revisão. Na planilha, o preço de cada unidade é sempre 2. Para conferir um arquivo recebido sem alterá-lo, use **Inspecionar original Office**, com até 300 kB. Arquivo com macro é recusado.

## Aba Protótipos

Leva uma ideia até um desenho aprovado. Nada é publicado fora.

| Função | O que faz |
|---|---|
| Autoria | cria o briefing e edita as etapas do próprio design |
| QA | registra o teste com pessoas |
| Produto | aprova o design de outra pessoa |
| Engenharia | recebe a entrega para desenvolvimento |

1. Autoria usa **Criar briefing**.
2. Em **Editar etapas**, preencha a jornada, com 3 a 12 passos.
3. Descreva os estados principal, vazio e erro.
4. Importe as cores e medidas em JSON e um desenho em SVG ou PNG, com licença.
5. Salve as larguras previstas e use **Gerar protótipo local**.
6. Use **Executar revisão automática**.
7. QA usa **Registrar teste com pessoas**, com consentimento.
8. Produto usa **Aprovar design**.
9. Engenharia usa **Receber entrega para desenvolvimento**.

Mudar o design depois do teste exige outro teste. A revisão automática confere a especificação e não substitui o teste com pessoas.

## Resultado

A peça aparece como aprovada, e as ações de baixar ficam disponíveis. Ela guarda autoria, quem aprovou e impressão digital.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Revisão independente obrigatória | você é a autoria da peça | peça a outra pessoa |
| Aprovar entrega exige a função Operações no processo | sua função é outra | peça a quem tem essa função |
| Direitos ou conteúdo recusados | a descrição cita pessoa, rosto ou marca | descreva só formas e tema |
| Política de dados pessoais | há e-mail, telefone, documento ou senha no texto | retire o dado |
| Duração máxima de 30 segundos | cenas ou segundos demais | reduza |
| Link externo recusado | o documento tem endereço da internet | retire o link |
| Nenhum modelo de mídia liberado ainda. | falta liberar um modelo | veja **O que falta** e libere em Conexões e modelos |
| Protótipo pendente | falta gerar o protótipo | siga a ordem das etapas |
| O serviço de documentos não está no ar neste ambiente. | serviço parado | veja [Operação da instalação](../../instalacao/operacao.md) |

## Limites

- Na aba Produção com IA: vídeo de até 20 MB, vídeo montado em 720p e até 4 imagens por pedido.
- Os arquivos contam no espaço da fábrica.
- Nas abas Texto, Imagem, Áudio e Vídeo, os créditos são fictícios e nada sai para um provedor.

## Veja também

- [Arquivos produzidos](../trabalho/arquivos.md)
- [Documentos](../conhecimento/documentos.md)
- [Referência de operações](../referencia-operacoes.md)
