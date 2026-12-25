# 123 · Convite único e dono da instância

Fase 2 · Depende de: 121 · Pedidos 2 e 24

## Objetivo

Quem instala gera um convite. Quem o recebe preenche o próprio cadastro e vira o administrador dono. Depois disso o convite deixa de existir para aquela instância.

## Ponto de partida

`access.py` gera convite por fábrica para Ana ou Bia, com validade de dez minutos, e o administrador pode gerar outros pela tela. `access.py` recusa produção. O convite só autentica uma pessoa que já existe.

## Construir

1. **Comando no terminal** por `sh lab32`, com o perfil definido. Vale em homologação e produção. Mostra o endereço e o convite uma única vez, só em terminal interativo. A simulação não usa convite.
2. **Regra de unicidade no banco:** no máximo um convite vigente e no máximo um dono criado por convite. Enquanto não houver dono, um convite vencido ou perdido pode ser trocado, e o anterior morre na hora. Com dono cadastrado, o comando recusa enquanto aquela base existir e explica como recuperar a senha. Só `up --zerar`, que cria outra instância, libera um convite novo.
3. **Guarde só o resumo criptográfico** do convite, com validade de 24 horas e limite de tentativas. A pessoa cola o convite na tela; ele não vai na URL.
4. **Tela de primeiro acesso** em `/primeiro-acesso`: convite, nome completo, e-mail, login, senha e confirmação. Mostre a regra da senha antes do erro, a força em texto e o botão de exibir. Valide no servidor todos os campos.
5. **Criação em uma transação:** consome o convite, cria o usuário dono com perfil Administrador, registra na auditoria e abre a sessão. Dois envios simultâneos resultam em um único dono.
6. **Depois do cadastro:** a rota de primeiro acesso leva ao login. A tela dá as boas-vindas e oferece criar a primeira fábrica.
7. **Retire o botão "Gerar convite"** e a operação correspondente. O acesso de novas pessoas passa pela etapa 126.
8. **Dono protegido:** não pode ser suspenso, rebaixado ou excluído. A transferência de propriedade para outro administrador ativo exige a senha atual e fica registrada.

## Senha

- Mínimo de 12 caracteres, com espaços e acentos aceitos e máximo de 128. Sem regra de símbolo obrigatório. Recuse senha comum, igual ao login, ao e-mail ou ao nome.
- Use `hashlib.scrypt` da biblioteca padrão, sal individual e parâmetros guardados com o resumo, para poder reforçá-los depois. Respeite o limite de memória do contêiner: por exemplo, N=2^15, r=8, p=3 consome cerca de 32 MB por cálculo. Limite os cálculos simultâneos e meça o tempo.

## Pronto quando

- Em instância descartável de homologação e de produção: gerar, cadastrar, entrar e tentar gerar outro convite, que é recusado.
- Convite errado, vencido, trocado e já usado recebem a mesma mensagem.
- Vinte envios simultâneos do mesmo convite criam um dono só.
- Reiniciar a API ou restaurar a cópia não reabre o convite.
- Senha e convite não aparecem em log, auditoria, listagem, URL nem na cópia em texto claro.
- A tela funciona por teclado e em 390 px.

## Commit

`feat(acesso): [123] criar o dono da instância por convite único`
