# 81 · Central de recuperação local

Base 9052665. O catálogo anterior tinha uma memória de quatro indicadores sintéticos e um perfil de embeddings simulado. A consulta da simulação não encontrou perfis de embeddings cadastrados nem a extensão vector. A etapa usa o cadastro IA · Modelos e perfis e o modelo local termos-pt, revisão 1. É uma representação esparsa de frequência de termos com hashing e normalização L2, sem pesos externos. A similaridade depende das palavras, com possibilidade de colisões e sem garantia de reconhecer sinônimos. O motor LocalTerms permite trocar a implementação. Não há integração de pgvector, Qdrant, Milvus ou Weaviate nesta revisão.

## Operação

1. Na simulação, entre como Ana em Administração → Conhecimento · RAG. Abra Assistente de configuração. Use nome Manual da horta, alias horta-local, escopo Agente, Rui agente, coleção Manuais e dimensão 256. O perfil precisa estar ativo. O assistente cadastra ou reutiliza o perfil de embeddings local e valida a resposta da fonte Mudas antes de publicar a primeira geração.
2. Atualize a indexação e pergunte “Qual o prazo de revisão das mudas?”. Confira a versão, a seção e a resposta de quarenta dias. Compare Textual, Vetorial e Híbrida e registre a utilidade. A classificação por escopo nunca amplia a permissão para outros agentes. O responsável humano do agente e o gestor da base podem pesquisar. O gestor cadastra as fontes.
3. Em Fontes, documentos e biblioteca SQL, selecione MD, categoria Manuais e título Canteiro. Informe a licença, confirme autorização e cole o exemplo abaixo. Revise a entrada antes de enviar. SQL é indexado como texto. A busca não o executa.
4. Atualize o mesmo título para trocar lavanda por tulipas. Verifique a versão. Revogar fonte remove o conteúdo da geração ativa e anterior, preservando o número de versão no controle. Reindexar prepara uma nova geração fora da trava de publicação e a troca exige o mesmo identificador da tarefa. O retorno rejeita versões obsoletas. Trocar dimensão interrompe o uso até reconstrução.
5. Para interromper o uso escolha Desativar base. Na indisponibilidade simulada, restabeleça o provedor e reindexe. Se a API reiniciar durante a fila, solicite reindexação. O agendamento usa o executor local e não um serviço externo.

```md
# Rega
Regar lavanda nas manhãs.
```

## Limites de operação

A migração 0013 acrescenta rag81 com RLS por organização e projeto. O ambiente e o alias fazem parte da chave. O backup reconhece os inventários de 23, 24 e 25 tabelas. Para reversão desative as bases e mantenha a tabela e a versão do backup compatíveis. Não reverta apagando registros.

Os campos de escopo organizam as bases dentro do projeto. Cada configuração tem uma coleção e um vínculo restritivo. A ingestão faz a leitura e a validação inicial no pedido, seguida de fragmentação e indexação assíncronas, com duas tentativas. HTML é reduzido a texto. YAML entra como texto, sem desserialização. Git, Wiki, GLPI e metadados são exportações fornecidas pelo operador, sem consulta remota. PDF usa pypdf no office66 isolado, sem OCR. DOCX passa pela inspeção da etapa 66. Fragmentos de código ou tabelas acima do contexto são recusados. Até 40 fontes por configuração, 32 mil caracteres por fonte e 200 KB por arquivo na tela. A expiração exclui fontes dos resultados e não equivale a expurgo físico de cópias. Não armazene informações reais. Custo monetário indisponível.

## Reprodução no laboratório preparado

```sh
. ./engine.sh
docker info --format '{{.Name}}'
sh prepare66
sh lab32 build
FORGEIA_ENV=simulation sh lab32 up
for test in extract81 documents66 rag81; do
  docker exec -i forgeia33-simulation-api-1 python -Bu - < tests/$test.py || exit 1
done
node tests/tela81.mjs
FORGEIA_ENV=simulation sh recovery38 backup
```

Use a ponte da simulação na porta 4232 para o teste visual. A compilação do office66 usou pacotes já verificados localmente. A primeira implementação de leitura PDF ocultou a função de geração pelo nome de uma variável. Após a correção, as 15 representações e os sete formatos da bateria documents66 passaram. A bateria rag81 testa duas organizações, agente e perfil não autorizados, limites de fonte, versão, falha de provedor, troca de dimensão e revogação.

Verificação local em 2026-12-23T22:55:31-03:00. Base horta-039c7ab, Rui agente, 128 dimensões. Buscas textual 1, vetorial 0,70711 e híbrida 0,85355 no teste inicial. Tela jardim-my0wt0k7 em 390, 800 e 1280 px. Backup com 25 tabelas restaurado, 26 comparações sem despacho. Próxima etapa 82.
