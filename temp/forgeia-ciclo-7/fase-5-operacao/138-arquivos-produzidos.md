# 138 · Arquivos produzidos

Fase 5 · Depende de: 137 · Pedido 22

## Objetivo

Todo arquivo gerado pela fábrica pode ser visto, baixado e avaliado em um lugar, com registro de quem decidiu.

## Ponto de partida

- Documentos, imagens, áudio, vídeo, relatórios e pacotes são gerados por módulos distintos e guardados em base64 no diário ou refeitos na hora. O download é feito por JavaScript a partir de JSON.
- `art98.py` já tem registro imutável com hash e leitores autorizados.
- O proxy limita o tamanho do corpo e responde como texto, o que não serve para arquivo binário.
- `office66` converte e confere documentos; a etapa 122 definiu onde ele está disponível.

## Construir

1. **Registro único de arquivo:** nome, tipo, tamanho, hash, atividade, agente, setor, versão, situação, sensibilidade e origem. Os módulos produtores passam a registrar nele. Reaproveite o conteúdo já guardado, sem copiar em dobro.
2. **Armazenamento:** defina, com medição, onde ficam os binários e o limite por arquivo e por fábrica. O conteúdo entra na cópia e na restauração. Explique a escolha em ADR.
3. **Download por rota própria**, binária, com permissão conferida a cada pedido, nome seguro, tipo correto e envio em partes para áudio e vídeo. Ajuste o proxy só para essa rota.
4. **Visualização na plataforma:**

   | Tipo | Como |
   |---|---|
   | PDF | Leitor do navegador, isolado |
   | DOCX, DOC | Conversão para PDF em `office66` |
   | XLSX, XLS, CSV | Tabela paginada por planilha, sem executar fórmula ou macro |
   | TXT, MD, JSON, XML, código | Texto com formatação segura |
   | PNG, JPG, WEBP, SVG | Imagem; SVG sanitizado |
   | Áudio e vídeo | Reprodutor com legenda quando houver |
   | Outros | Informações e download |

   Se a conversão não estiver disponível, diga isso e ofereça o download. Avise quando a visualização for uma versão convertida.
5. **Segurança:** tipo conferido pelo conteúdo, não pela extensão. Nada do arquivo executa na origem da plataforma. Limite tamanho, páginas, tempo e descompactação.
6. **Decisão no arquivo:** aprovar, reprovar, pedir ajustes ou pedir nova revisão a outra pessoa, com comentário. Permita apontar página, planilha ou minuto. A decisão guarda usuário, data, versão e hash, e segue as regras da etapa 137.
7. **Versões lado a lado** e nova versão ligada ao pedido de ajuste. Aprovação não passa para a versão seguinte.
8. **Lista de arquivos** com filtros por tipo, situação, agente, setor e período, paginada, e acesso também pela atividade.
9. **Trilha** de quem visualizou, baixou e decidiu, visível a quem administra o setor.

## Pronto quando

- Um exemplo inventado de cada tipo da tabela é gerado ou carregado, visto, baixado com o mesmo hash e avaliado.
- Pedir ajuste gera atividade para o agente; a nova versão aparece ligada ao pedido e precisa de nova decisão.
- Arquivo com extensão trocada, macro, SVG com script e compactado exagerado são recusados ou exibidos sem risco.
- Pessoa sem acesso não baixa por endereço copiado. Perda de acesso vale na hora.
- Vídeo avança sem baixar tudo. O limite por fábrica é respeitado com mensagem clara.
- Cópia e restauração devolvem os mesmos hashes.

## Commit

`feat(arquivos): [138] visualizar, baixar e avaliar arquivos produzidos com trilha`
