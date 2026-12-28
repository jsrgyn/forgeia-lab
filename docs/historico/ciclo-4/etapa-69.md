# 69 · Kit de Design

Base b4f0ec9 (etapa 68, commit local). Sem fetch nem push (AGENTS.md).

Arquivos: apps/api/{design69.py,kit69/guia.json,kit69/temas.json,fonts69.lock,Dockerfile,skills68.py,admin.py}, .dockerignore, prepare69, apps/web/{DesignKit.jsx,theme69.js,Admin.jsx,Catalog.jsx}, tests/{design69.py,tela69.mjs}, índices e matriz.

## O que foi entregue

Persona Lia (designer de produto, responsável humana Ana) com o kit "Design · Lia" (6 skills avaliadas, 8 ferramentas) no agente exclusivo "Lia agente", e persona revisora Mila (revisora de design e acessibilidade, responsável humana Carla) com o kit "Revisão de design" no agente "Mila agente". A persona Lia do catálogo é uma persona, não a pessoa fictícia Lia da Autoria, que continua sendo quem prepara os rascunhos e escreve os briefings.

Fluxo de uma entrega: briefing (Autoria) → direção visual justificada → geração do app, pôster e arte pelo agente com as ferramentas do kit → revisão por outra pessoa (Qualidade) com a persona Mila → aprovação por Produto, diferente da autoria e da revisão → envio opcional ao fluxo da 49 pela autoria. Todo artefato leva o rótulo "Gerado por IA (simulação local) · revisão humana obrigatória antes de uso externo". Nada é publicado.

| Habilidade | Implementação | Nível | Fonte e licença |
|---|---|---|---|
| frontend-design | skill direcao_visual: escolhe uma das 5 direções do guia próprio pelos termos do briefing, justifica com os termos encontrados, o par de contraste mais próximo do mínimo e a licença das fontes, lista o que evitar e entrega tokens DTCG aceitos pela 49 | local real | anthropics/skills (frontend-design, licença por skill), comportamento reimplementado sem copiar texto |
| web-artifacts-builder | skill app_autocontido: um único HTML com CSS e JavaScript embutidos, dados em script JSON, CSP `default-src 'none'`, alvo de 44 px, foco visível e lang pt-BR; auditoria por análise da marcação (atributos de URL, CSS url/@import, script src, link, iframe/object/embed/base, APIs de rede, manipuladores inline); renderizado no Chromium isolado com preenchimento, clique e verificação de texto | local real | anthropics/skills (web-artifacts-builder), reimplementado; sem React nem empacotador |
| canvas-design | skill poster: pôster A4 1240×1754 com a arte da semente, ilustração opcional da 63 aprovada, título e rótulo de IA; PNG e PDF (Pillow, 150 ppp) conferidos | local real | Pillow 13.0.0 (MIT-CMU, já na imagem da 63); fontes DejaVu 2.37 |
| algorithmic-art | skill arte_generativa: gerador mulberry32 idêntico em Python e JavaScript; SVG gerado no servidor e Canvas desenhado no navegador isolado; a página Canvas publica o FNV-1a da geometria e o teste exige o mesmo valor calculado no servidor | local real | anthropics/skills (algorithmic-art), reimplementado; mulberry32 e FNV-1a são algoritmos de domínio público |
| ui-ux-guia-de-estilos | apps/api/kit69/guia.json: catálogo próprio com 8 categorias × 5 entradas (direção visual, layout, tipografia, cor, componentes, formulários, acessibilidade, movimento e retorno), cada uma com quando usar, evitar e como verificar | local real | catálogo próprio; ui-ux-pro-max (MIT) só como referência de formato, sem cópia |
| theme-factory | apps/api/kit69/temas.json: 12 temas (6 claros, 6 escuros) com 10 cores e tipografia; 13 pares aferidos por tema sem arredondar (texto 4,5:1 pelo 1.4.3; foco e bordas 3:1 pelo 1.4.11); fontes só do catálogo com licença livre; aplicação ao portal por Produto | local real | catálogo próprio; DejaVu (Bitstream Vera, alterações em domínio público) e Liberation (SIL OFL 1.1) |
| Canva | ferramenta canva-connect (efeito externo, API 59) em rascunho, fora do kit; operação canva só monta as chamadas `POST /rest/v1/exports` e afins a partir de entrega aprovada, `enabled=false`, `sent=false` | contrato local | https://www.canva.dev/docs/connect/ — integração externa não verificada |

Contagem documentada do guia: 40 entradas

Integrações: tokens do tema validados por design49.tokens e usados no registro da 49; SVG da arte enviado como ativo da 49 e conferido pelo sanitizador da 49 (0 remoções); contraste pela luminância da 49 sem arredondar; ilustração do pôster só de peça da 63 com aprovação vigente e conteúdo idêntico ao aprovado; CSS do app e SVG da arte analisados pelas ferramentas técnicas da 67 (tinycss2 e sanitizador); navegador e captura pelo serviço tools67 da 68.

### Temas

| Tema | Modo | Título / corpo | Texto/fundo | Menor par de texto (≥ 4,5) | Menor par de componente (≥ 3) |
|---|---|---|---|---|---|
| Noite Aurora | escuro | DejaVu Sans / DejaVu Sans | 16.27:1 | 8.62:1 | 4.04:1 |
| Papel | claro | DejaVu Serif / DejaVu Serif | 16.08:1 | 6.37:1 | 4.26:1 |
| Oceano claro | claro | DejaVu Sans / Liberation Sans | 15.05:1 | 6.29:1 | 3.59:1 |
| Floresta | escuro | DejaVu Serif / DejaVu Sans | 15.25:1 | 8.56:1 | 4.47:1 |
| Solar | claro | DejaVu Sans / DejaVu Sans | 16.61:1 | 6.84:1 | 4.08:1 |
| Ameixa | escuro | DejaVu Serif / Liberation Sans | 15.94:1 | 8.78:1 | 4.10:1 |
| Grafite | escuro | DejaVu Sans / DejaVu Sans | 16.73:1 | 7.91:1 | 3.88:1 |
| Alto contraste | escuro | DejaVu Sans / DejaVu Sans | 21.0:1 | 10.81:1 | 15.79:1 |
| Areia | claro | DejaVu Serif / Liberation Serif | 14.04:1 | 6.65:1 | 3.66:1 |
| Coral | claro | DejaVu Sans / Liberation Sans | 16.19:1 | 6.13:1 | 3.99:1 |
| Índigo | escuro | DejaVu Sans / DejaVu Sans | 16.06:1 | 7.67:1 | 4.78:1 |
| Menta | claro | DejaVu Sans / Liberation Sans | 14.33:1 | 6.09:1 | 3.34:1 |

Fontes: DejaVu Sans, Serif e Sans Mono vêm do pacote Debian fonts-dejavu-core/fonts-dejavu-mono 2.37-8 (licença Bitstream Vera; alterações DejaVu em domínio público), presentes no navegador isolado e, para o pôster, extraídas por `sh prepare69` do .deb já conferido na 67 (SHA-256 em apps/api/tools67.lock) e copiadas para a imagem da API com o arquivo copyright e o lock apps/api/fonts69.lock (conferido por sha256sum no build, sem rede). Liberation Sans e Serif (SIL OFL 1.1, fonts-liberation 2.1.5-3) existem no LibreOffice isolado da 66; no pôster, quando o tema pede Liberation, o arquivo usado é o DejaVu equivalente e a entrega registra os dois ("fontes do tema" e "arquivos usados"). Nenhuma fonte é carregada da rede: no portal a família só aparece se estiver instalada no computador de quem usa; caso contrário vale a genérica (serif ou sans-serif).

## Testes reais

```sh
sh prepare69                                   # extrai e confere as fontes DejaVu (sem rede)
sh lab32 build && FORGEIA_ENV=simulation sh lab32 up
FORGEIA_ENV=simulation sh lab32 portal         # outro terminal (porta 4232)
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python - < tests/design69.py
node tests/tela69.mjs
```

Ensaio final cab683 em imagens reconstruídas (sem injeção de código); os ensaios 6645f2 e ca1529 deram o mesmo resultado:

- Kit: 7 skills (6 de Lia e revisao-de-design de Mila) avaliadas em 100% antes do envio; persona, skills, ferramentas e kits enviados por Lia, aprovados por Ana e ativados por Davi; autoaprovação recusada. Agentes Lia agente e Mila agente com as personas efetivas Lia e Mila. Ferramentas efetivas de Lia: design-html, design-poster, design-arte, design-render, design-tema-portal, tec-html5, tec-css e tec-svg; canva-connect em rascunho e fora do kit. A skill frontend-design ganhou a versão 2 (texto da justificativa), reavaliada e reativada pelo mesmo fluxo.
- Guia: 40 entradas contadas = 40 declaradas no arquivo = 40 documentadas aqui, 8 categorias com 5 cada, ids únicos; a tela compara a contagem exibida com a linha "Contagem documentada do guia" deste arquivo.
- Temas: 12/12 aprovados; o teste recalcula as 156 razões com fórmula própria e confere com o módulo; tema de controle com cinza claro e "Fonte Comercial X" reprovado (contraste e licença). Tokens do tema Menta aceitos por design49.tokens.
- Briefing "Mutirão de cuidado da Clínica Aurora" (tom acolhedor, saúde, cuidado): direção DV-03 Natureza acolhedora, tema Menta, justificativa com os termos acolhedor, clínica, cuidado e saúde. Carla recusada ao criar briefing.
- Ilustração da 63: geração recusada enquanto a peça não tinha aprovação; aprovada por Davi, entra no pôster com o hash aprovado.
- App autocontido: 3 055 bytes, sem `http:`, `https:` nem `//`, sem script externo nem link, CSP `default-src 'none'`; no Chromium 156.0.8078.159 do tools67, preencher "Nova tarefa", clicar "Adicionar" e encontrar "4 tarefas na lista", com 0 requisições bloqueadas (nenhuma tentativa de rede). HTML hostil de controle: 7 achados; texto escapado citando `<script src=https://…>` não conta como recurso.
- Arte: semente 6907 gera SVG idêntico em três chamadas, geometria fnv1a 41fdfd0b; semente 6908 gera 5537f308 e SVG diferente. O Canvas no navegador publicou o mesmo fnv1a do servidor; as capturas PNG das duas execuções da semente 6907 são idênticas e a da 6908 difere. SVG com 0 remoções no sanitizador da 49 e aceito pelo tec-svg; variante maliciosa (script, image remota, onload) teve 3 remoções.
- Pôster: PNG com assinatura válida, 1240 × 1754; PDF com xref apontando para cada objeto, 1 página, MediaBox 595,2 × 841,92 pt (A4), imagem 1240 × 1754 e diferença média de 0,774 níveis por canal em relação ao PNG (compressão JPEG do PDF; entre 0,749 e 0,774 nos ensaios, conforme a ilustração da 63 de cada um). Arquivos em .local/tmp/design69/.
- Revisão: Lia recusada (autoria), Rui recusado (revisão pela Qualidade); Carla revisou com a persona Mila e a skill revisao-de-design aprovou 7/7 verificações (contraste, sem recurso remoto, SVG sanitizado, semente, Canvas igual ao SVG, PNG e PDF, rótulo de IA). Aprovação recusada para Lia e Carla; Ana aprovou.
- Etapa 49: Ana recusada no envio (só a autoria); Lia criou o design com jornada, estados principal/vazio/erro, tokens do tema, SVG da arte (0 remoções, licença Própria), pontos 320/390/1280 e protótipo; revisão automática da 49 aprovada com 14,33:1; Carla registrou teste com pessoas e Ana aprovou no fluxo da 49.
- Canva: contrato com as chamadas de designs, upload, exportação e autofill; `enabled=false`, `sent=false`; recusado para entrega não aprovada.
- Tema do portal: Lia recusada (aplicação por Produto); tema inexistente 404; Ana aplicou Papel, a leitura do tema devolveu a folha com `body{background:#faf7f2;color:#1d1b18…}`; Boreal continuou sem tema; restaurado ao padrão; restaurar de novo recusado (409).
- Kit suspenso: geração e aplicação de tema recusadas com "Kit suspenso"; retomado.
- Tela (tests/tela69.mjs, Ana): Lia e Mila ativas; contagem do guia 40 = 40 documentadas; arquivos da entrega aprovada regenerados e idênticos ao registro, captura do app com 390 px, SVG com 360 px e pôster com 1240 px; "Aplicar ao portal: Papel" mudou o fundo do corpo para rgb(250, 247, 242) com contraste do corpo e do botão ≥ 4,5:1; após recarregar, Bia (Boreal) viu o tema padrão e Ana de novo o Papel, vindo do servidor; sem rolagem horizontal em 390 e 1280 px (.local/tmp/tela69-390.png, tela69-1280.png, tela69-temas.png); "Restaurar tema padrão" voltou ao fundo rgb(16, 23, 35); nenhuma requisição fora de 127.0.0.1:4232.

Conferência visual: pôster (.local/tmp/design69/poster.png) com arte, ilustração emoldurada da 63, título em duas linhas e rótulo de IA; app (.local/tmp/design69/app.png) com campo rotulado, botão de 44 px e lista; capturas da tela com o tema Papel aplicado. Na tela, as famílias DejaVu não estão instaladas no navegador do host e caíram na genérica, como previsto.

Falhas encontradas e corrigidas: (1) skills com teste de entrada vazia (`{}`) foram recusadas pela 57 ("ao menos um teste com entrada"); os testes passaram a ter entrada explícita. (2) A primeira auditoria por expressão regular contava `src=https://` em texto escapado como recurso remoto; passou a analisar a marcação com html.parser e os dados do app foram para um script JSON. (3) A fonte padrão do Pillow (Aileron reduzida) não tem acentos; o pôster passou a usar DejaVu extraída do pacote já verificado. (4) O rodapé do pôster ultrapassava a margem; agora quebra em linhas. (5) A tela chamava de "menor razão" o par mais próximo do mínimo (por exemplo borda 4,04:1 contra 3:1); o texto passou a dizer "par mais próximo do mínimo" com o mínimo do par.

Regressão afetada: ver a seção Regressão.

## Mudanças em módulos anteriores

- skills68: `KIT_TECH['Design']=('HTML5','CSS','SVG')` para incluir as ferramentas técnicas da 67 no kit da área.
- admin.py: despacho da área "Kit de Design".
- Admin.jsx: tela "Kit de Design" e mensagens próprias. Catalog.jsx: ao entrar com um perfil, lê o tema do portal do projeto (operação de leitura `theme`, que nunca grava) e aplica a folha validada; sem tema ou com erro, mantém o padrão.
- Dockerfile da API e .dockerignore: cópia das fontes DejaVu de .local/deps69 com conferência sha256sum. Nenhum pacote novo baixado.

## Restrições

- O PDF é raster (imagem JPEG de 150 ppp dentro de uma página A4), sem texto selecionável; a conferência compara a imagem do PDF com o PNG.
- As fontes não são embutidas no HTML nem no portal: fora do navegador isolado, vale a fonte instalada ou a genérica.
- Contraste aferido por pares declarados do tema; componentes de módulos antigos com cores próprias em linha (por exemplo, estados específicos de outras telas) não são reaferidos pelo tema do portal.
- Canva só em contrato local: exige integração registrada e autorização em docs/decisoes.md. Integração externa não verificada.
- Executor simulado: direção, app, pôster e arte são determinísticos a partir do briefing e da semente, sem modelo de IA.

## Personas, skills e ferramentas para a etapa 80

Lia (pessoa, Autoria) prepara os rascunhos em Kit de Design → Preparar rascunhos; Ana cria os agentes e aprova; Davi ativa em Personas e kits; Ana atribui os kits às personas e as personas aos agentes. Lia escreve o briefing e gera; Carla revisa com a persona Mila; Ana aprova a entrega e aplica ou restaura o tema do portal; Lia envia ao fluxo da 49, onde Carla registra o teste com pessoas e Ana aprova. Skills: frontend-design, web-artifacts-builder, canvas-design, algorithmic-art, ui-ux-guia-de-estilos, theme-factory e revisao-de-design. Ferramentas: design-html, design-poster, design-arte, design-render, design-tema-portal, tec-html5, tec-css e tec-svg; canva-connect em rascunho.

## Reversão

Restaurar o tema do portal (Kit de Design → Restaurar tema padrão) antes de reverter. Reverter o commit, rodar `sh lab32 build` e subir o perfil. Os registros ficam no diário append-only; nenhuma migração nem volume novo. .local/deps69 pode ser mantido (fora do Git).

## Regressão

Em imagens reconstruídas, sem injeção:

- Servidor: design69, kits57, devkit68 (inclui a espera de 61 s da memória), design49, image63 e tech67 passaram.
- Tela: tela69, tela68, tela67, tela66, tela65, tela63, tela62, tela60, tela59, tela57, tela49, tela45, tela44 e tela58 (depois de orch58) passaram. Na primeira rodada em sequência, logo após a regressão de servidor, tela64 e tela61 estouraram o limite de 10 s esperando a tela do módulo carregar; repetidas sozinhas e de novo na sequência tela66→tela61, as duas passaram sem alteração de código ou de teste. Registrado como lentidão momentânea do serviço, não como regressão; nenhum teste foi afrouxado.
- A leitura do tema ao entrar (Catalog.jsx) não mudou o resultado de nenhuma tela; com o tema restaurado ao padrão, o portal fica idêntico ao anterior.

## Publicação

Commit local na branch forgeia/ciclo-4-56-80, sem push (AGENTS.md). Sem CI obrigatória detectada.
