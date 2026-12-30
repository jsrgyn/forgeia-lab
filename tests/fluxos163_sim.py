"""Etapa 163 · o fluxo na simulação: conferência, caminho igual ao do teste, equipe, ferramenta, aprovação presa ao conteúdo, versões, cópia de teste, processo existente e história."""
import json,time,uuid
from datetime import timedelta
import atividades,backlog,corridas,designer,equipes,evo,ferramentas,fluxo,fluxos,formato,partidas,roster
exec(CORRIDAS)
# 1 · Conferência: cada defeito é acusado na etapa certa.
def acusa(q,*frases):
    r=go('conferir',desenho=dict(dict(versao=1,nome='erro-'+S,campos=[dict(nome='a',entrada=True),dict(nome='b')]),**q));t='; '.join(r['frases'])
    for f in frases:assert f in t,(f,t)
    assert not r['pronto']
acusa(dict(nos=[ini,dict(id='solto',tipo='divisao',nome='Solta'),end('inicio')]),'nada leva até ele','nada vem depois dele')
acusa(dict(nos=[ini,dict(id='x1',tipo='divisao',nome='X',depois=['inicio','x2']),dict(id='x2',tipo='divisao',nome='Y',depois=['x1']),end('x2')]),'ciclo sem limite')
acusa(dict(nos=[ini,dict(id='x1',tipo='decisao',nome='X',depois=['inicio'],se='b = "z"'),end('x1:sim')]),'campo sem origem','a rota “nao” não tem destino')
acusa(dict(nos=[ini,dict(id='x1',tipo='roteador',nome='X',depois=['inicio'],rotas=[dict(nome='um',se='a = "1"')]),end('x1:um')]),'a rota “nenhuma” não tem destino')
acusa(dict(nos=[ini,dict(id='x1',tipo='calculo',nome='X',depois=['inicio'],contas=[dict(campo='b',conta='a')]),dict(id='x2',tipo='calculo',nome='Y',depois=['inicio'],contas=[dict(campo='b',conta='a')]),end('x1','x2')]),'ao mesmo tempo que')
acusa(dict(nos=[ini,dict(id='x1',tipo='ferramenta',nome='X',depois=['inicio'],agente=ana,ferramenta='calcular',argumentos=[dict(nome='conta',campo='a')]),end('x1')]),'permissão que falta')
no(422,'não existe no formato','conferir',yaml='versao: 1\nnome: oi-tudo\nxis: 2\n');no(422,'','conferir',yaml='versao: 1\nnome: oi-tudo\nnos:\n  - id: inicio\n    tipo: qualquer\n    nome: X\n');ok('Nó solto, ciclo sem limite, campo sem origem, rota sem destino, escrita simultânea e permissão que falta são acusados')
# 2 · O exemplo pronto: publicar pede casos; o teste dá o mesmo caminho vinte vezes.
M=go('modelo')['id'];q=W(lambda x:fluxos.fluxos(x)[M])['spec'];assert len({json.dumps(fluxo.prova(q),sort_keys=True) for _ in range(20)})==1 and all(c['ok'] for c in fluxo.prova(q));no(409,'Publique','comecar',id=M,e_pedido='x',e_quantidade=1,e_preco=1);no(403,'','publicar','Davi',id=M,base=1)
q2=dict(q,casos=[dict(q['casos'][0],passa_por=['aprovar'])]);r=go('salvar',id=M,base=1,desenho=q2);no(409,'Há caso que não passa','publicar',id=M,base=2);no(409,'versão 2','salvar',id=M,base=1,desenho=q);go('salvar',id=M,base=2,desenho=q);assert go('publicar',id=M,base=3)['casos']=='3 passaram'
i=go('comecar',id=M,e_pedido='Uma cadeira',e_quantidade=1,e_preco='80,5')['id'];fim(i);assert pts(i)==['inicio','somar','valor:nao','fim'] and run(i)['dados']['total']['valor']==80.5;no(422,'use um número','comecar',id=M,e_pedido='x',e_quantidade='dez',e_preco=1);no(422,'Preencha','comecar',id=M,e_quantidade=1,e_preco=1);ok('Exemplo pronto: caso que falha barra a publicação, vinte rodadas iguais e a corrida faz o caminho do teste')
# 3 · Aprovação: quem pediu não aprova; versão velha não vale; o conteúdo que muda derruba o pedido.
i=go('comecar',id=M,e_pedido='Dez cadeiras',e_quantidade=10,e_preco=80)['id'];espera(i,'aprovar');v=st(i)['aprovar'];assert set(v['pedido']['ve'])=={'pedido','total'}
def nega(cod,parte,fn):
    from fastapi import HTTPException
    try:fn()
    except HTTPException as e:assert e.status_code==cod and parte in str(e.detail),(e.status_code,e.detail);return
    raise AssertionError(parte)
nega(403,'Quem pediu não decide',lambda:decide(i,'aprovar',quem='Ana'));nega(409,'mudou enquanto',lambda:W(lambda x:corridas.responde(x.c,x.org,x.project,'Davi',i,'aprovar',v['versao']-1,'aprovar','ok'),'Davi'));segura(i)
def troca(x):r=corridas.linha(x,i,True);corridas.grava(x,r,dados=fluxo.escreve(r['fixo']['spec'],r['dados'],'somar',dict(total=9000)))
W(troca);W(lambda x:x.c.execute("UPDATE flow_runs SET estado='Executando' WHERE id=%s",(i,)));velho=v['pedido']['hash'];ate(i,lambda r,T:T['aprovar']['pedido'] and T['aprovar']['pedido']['hash']!=velho);assert fatos(i,'aprovação pedida de novo');decide(i,'aprovar');fim(i);assert fatos(i,'aprovou')[0]['info']['hash']==st(i)['aprovar']['info']['hash']!=velho;ok('Aprovação presa ao que a pessoa viu: quem pediu não decide, versão velha é recusada e conteúdo novo pede de novo')
i=go('comecar',id=M,e_pedido='Vinte',e_quantidade=20,e_preco=80)['id'];espera(i,'aprovar');decide(i,'aprovar','reprovar',texto='Caro demais');ate(i,lambda r,T:1) if run(i)['estado']=='Executando' else 0;end_=time.time()+20
while run(i)['estado']=='Executando' and time.time()<end_:time.sleep(.3)
assert run(i)['estado']=='Recusada' and 'Caro demais' in run(i)['motivo'];ok('Recusa sem caminho próprio termina o fluxo com o motivo')
# 4 · Fluxo completo: roteador por agente, divisão, equipe, ferramenta, junção e aprovação.
T=formato.texto(formato.canonica(dict(versao=1,nome='dupla-'+S,titulo='Dupla '+S,entradas=[dict(nome='assunto',descricao='Assunto')],agentes=W(lambda x:[equipes.do_agente(x,roster.ahead(equipes.pool(x)[r['id']]),a) for r,a in zip(livre[:2],('um','dois'))]),tarefas=[dict(apelido='texto',nome='Escrever',descricao='Escreva sobre {assunto}',agente='um',saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)])),dict(apelido='final',nome='Rever',descricao='Reveja',agente='dois',contexto=['texto'],saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)]))])))
E=go('importar',area_=equipes.AREA,yaml=T,reusar=True)['id'];em_uso(E)
COD='import json\nprint(json.dumps({"letras":1}))'
grande=dict(versao=1,nome='completo-'+S,titulo='Completo '+S,campos=[dict(nome='assunto',descricao='Assunto',entrada=True,exemplo='compra'),dict(nome='texto'),dict(nome='letras',tipo='numero'),dict(nome='resumo')],nos=[ini,dict(id='triar',tipo='roteador',nome='Triar',depois=['inicio'],agente=ana,pergunta='Qual é o assunto de {assunto}?',rotas=[dict(nome='compra',descricao='Compra de algo'),dict(nome='duvida',descricao='Pergunta')]),
    dict(id='dividir',tipo='divisao',nome='Dividir',depois=['triar:compra']),dict(id='escrever',tipo='equipe',nome='Escrever',equipe='dupla-'+S,depois=['dividir'],entradas=[dict(nome='assunto',campo='assunto')],escreve=['texto']),dict(id='contar',tipo='ferramenta',nome='Contar',depois=['dividir'],agente=B,ferramenta='executar_codigo',argumentos=[dict(nome='linguagem',valor='python'),dict(nome='codigo',valor=COD)],escreve=['resumo']),
    dict(id='juntar',tipo='juncao',nome='Juntar',depois=['escrever','contar']),dict(id='aprovar',tipo='aprovacao',nome='Aprovar',depois=['juntar'],mostra=['texto','resumo']),dict(id='guardar',tipo='ferramenta',nome='Guardar',depois=['aprovar'],agente=B,ferramenta='gravar_arquivo',argumentos=[dict(nome='caminho',valor='relatorios/final.md'),dict(nome='texto',campo='texto')]),dict(id='outro',tipo='divisao',nome='Outro assunto',depois=['triar:duvida','triar:nenhuma'],quando='qualquer'),end('guardar','outro',quando='qualquer')],
    casos=[dict(nome='Compra',entradas=[A('assunto','x')],respostas=[dict(no='triar',rota='compra')],passa_por=['escrever','contar','aprovar','guardar','fim'],nao_passa=['outro']),dict(nome='Nenhuma',entradas=[A('assunto','x')],respostas=[dict(no='triar',rota='inventada')],passa_por=['triar:nenhuma','outro'],nao_passa=['escrever'])])
G=cria(grande);i=comeca(G,assunto='uma compra de cadeiras');espera(i,'aprovar');s=st(i);assert s['outro']['estado']=='Pulada' and s['escrever']['partida'] and 'imulada' in run(i)['dados']['texto']['valor'] and '"letras"' in run(i)['dados']['resumo']['valor'] or run(i)['dados']['resumo'],run(i)['dados'];decide(i,'aprovar');fim(i)
cod=run(i)['code'];n=W(lambda x:x.c.execute("SELECT count(*) n FROM files WHERE origem->>'area'=%s",(cod+'/guardar',)).fetchone())['n'];assert n==1;H=go('historia',id=i);assert H['decidiu'][0]['caminho']=='compra' and H['aprovou'][0]['quem']=='Davi' and any('Dupla' in v for v in H['versoes']) and H['entrou']['assunto'] and H['custo'];txt=corridas.relato(H);assert 'Quem decidiu' in txt and 'Davi aprovou Aprovar' in txt and go('baixar_historia',id=i)['name'].endswith('.md');ok('Roteador por agente, divisão, equipe, ferramenta, junção e aprovação concluem; a história diz o que entrou, o caminho e quem aprovou')
# 5 · Versão nova não mexe em quem está correndo; a cópia de teste não toca nada.
i2=comeca(G,assunto='outra compra');espera(i2,'aprovar');q=dict(G['q'],nos=[dict(k,nome='Aprovar de novo') if k['id']=='aprovar' else k for k in G['q']['nos']]);go('salvar',id=G['id'],base=1,desenho=q);go('publicar',id=G['id'],base=2);assert run(i2)['fixo']['versao']==1 and corridas.nos(run(i2))['aprovar']['nome']=='Aprovar';decide(i2,'aprovar');fim(i2)
i3=go('repetir',id=i2,no='aprovar',teste=True)['id'];assert run(i3)['fixo']['teste'] and pts(i3)[:3]==pts(i2)[:3] and st(i3)['escrever']['info']['copiada']==run(i2)['code'] and run(i3)['dados']['texto']['valor']==run(i2)['dados']['texto']['valor'];espera(i3,'aprovar');go('controla',id=i3,acao='cancelar');t0=time.time()
while run(i3)['estado']!='Cancelada':assert time.time()-t0<20;time.sleep(.3)
ok('Publicar outra versão não muda a corrida em curso; a cópia de teste começa do ponto escolhido')
print('Etapa 163 na simulação: tudo certo')
