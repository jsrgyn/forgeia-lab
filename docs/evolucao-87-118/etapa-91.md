# 91 · Engenharia e bibliotecas por tecnologia

- Estado: validada localmente em 2026-12-24T22:35:39-03:00. Envio pendente.
- Menu: Administração → Engenharia e tecnologias; personas no pacote Engenharia.

## Entregue

- Doze personas de arquitetura e engenharia e dezenove especializações por tecnologia.
- `apps/api/eng91.py`: catálogo de versões, compiladores e compatibilidade; configuração por projeto com ferramentas, padrões e base RAG; encaminhamento por lista de arquivos; situação de compilação; ADR versionado.
- Delphi e Free Pascal têm personas e sinais separados. Arquivos `.pas` sem projeto geram dúvida, não escolha.
- Compilação externa só é aceita com evidência e registro de outra pessoa.

## Verificação

```sh
sh tests/suite.sh eng91 personas88 telas-evo.mjs
```

Observado: o ERP legado foi para Delphi, Legados, Refatoração, DBA e Revisor. O portal web foi para React, Python, Frontend, Backend, Full Stack e Integração. Delphi e React ficaram como "Compilação pendente". Uma versão nova de ADR marcou a anterior como substituída.

## Limites

- Só a sintaxe de Python é verificada aqui. As demais tecnologias dependem de compilador fora do ambiente.
- As versões do catálogo são ponto de partida e devem ser conferidas na fonte oficial.
- O encaminhamento usa nomes de arquivo, não o conteúdo.

## Reversão

Reverter o commit. Projetos e ADRs permanecem no histórico.
