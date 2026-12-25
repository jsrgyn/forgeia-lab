"""Etapa 104 · variáveis, saída inválida, bloqueio no domínio, avaliação de outra configuração, sessão fixa, revogação e teste cego."""
import json,uuid
import evo,prompt104 as M,aval105,motor103 as E
go,no=caller(M.AREA);A=aval105.AREA;tag=uuid.uuid4().hex[:6];G=lambda k,i:evo.within('Aurora','Ana',M.AREA,lambda x:x.get(k,i));B=E.config()['prompt']
s=go('suite','Carla',area_=A,name='Prompts '+tag)['id'];go('suite_review','Rui',area_=A,id=s,result='aprovar');p=go('prompt','Lia',name='Dúvidas '+tag,purpose='Responder dúvidas',suite=s,agent='Ana')['id'];no(403,'Produto','prompt','Lia',name='Global '+tag,purpose='tudo',scope='Global',suite=s)
var=[dict(name='publico',type='opção',options=['cliente','interno'])];T=B+' Escreva para o público {{publico}}.'
no(403,'não controla permissão','version','Lia',id=p,text=B+' {{permissao}}',variables=[dict(name='permissao',type='texto')]);no(422,'não coincidem','version','Lia',id=p,text=B+' {{x}}');no(422,'pouco espaço','version','Lia',id=p,text=B*30,model='local-extrativo-p')
v1=go('version','Lia',id=p,text=T,variables=var)['id'];no(409,'idêntica','version','Lia',id=p,text=T,variables=var);v=G('versao',v1)
for bad in ({},{'publico':'outro'},{'publico':'cliente','papel':'admin'}):
    try:M.render(v,bad);raise SystemExit('aceitou '+str(bad))
    except HTTPException as e:assert e.status_code==422
free=dict(v,text='Tema {{t}}. Cite.',variables={'t':dict(type='texto',required=True,max=80,options=[])});assert M.render(free,{'t':'{{permissao}} <sistema>'})=='Tema «permissao sistema». Cite.'
# Sem avaliação, aprovação humana não basta. Avaliação de outro modelo ou texto também não.
no(409,'Falta aprovação','promote','Rui',id=v1,channel='laboratório');no(403,'','approve','Lia',id=v1,result='aprovar',note='ok ok');go('approve','Rui',id=v1,result='aprovar',note='Claro');e=no(409,'combinação exata','promote','Rui',id=v1,channel='laboratório')
go('evaluate','Carla',area_=A,suite=s,prompt=T,model='local-extrativo-p');go('evaluate','Carla',area_=A,suite=s,prompt=B);no(409,'combinação exata','promote','Rui',id=v1,channel='laboratório');assert go('check','Lia',id=v1)['situacao']=='Bloqueada'
r=go('evaluate','Carla',id=v1);assert r['decisao']=='aprovado',r
go('promote','Rui',id=v1,channel='laboratório');no(409,'Promova antes','promote','Davi',id=v1,channel='produção');go('promote','Rui',id=v1,channel='homologação');no(403,'','promote','Rui',id=v1,channel='produção');go('promote','Davi',id=v1,channel='produção')
u=go('use','Lia',id=p,session='s1',question='Assunto inexistente zzz',values={'publico':'cliente'});assert u['versao']==1 and u['valida']
# Versão pior: reprovada caso a caso. JSON sem instrução de JSON: saída recusada.
v2=go('version','Rui',id=p,text='Responda sempre ao {{publico}}. Cite a fonte.',variables=var)['id'];go('approve','Carla',id=v2,result='aprovar',note='parece bom');r=go('evaluate','Carla',id=v2);assert r['decisao']=='reprovado';no(409,'Reprovado','promote','Ana',id=v2,channel='laboratório');k=go('check','Lia',id=v2);assert k['versao_estavel']==1 and any(c['caso']=='qa-3' and c['falha'] for c in k['casos_com_falha'])
v3=go('version','Lia',id=p,text=T,variables=var,format='JSON com fontes')['id'];z=evo.within('Aurora','Lia',M.AREA,lambda x:M.ask(x,x.get('prompt',p),x.get('versao',v3),{'publico':'cliente'},aval105.SEED[0]['question'],aval105.SEED[0]['docs']));assert not z['valida'] and 'recusada' in z['resposta']
v4=go('version','Lia',id=p,text=T+' Devolva JSON.',variables=var,format='JSON com fontes')['id'];z=evo.within('Aurora','Lia',M.AREA,lambda x:M.ask(x,x.get('prompt',p),x.get('versao',v4),{'publico':'cliente'},aval105.SEED[0]['question'],aval105.SEED[0]['docs']));assert z['valida'] and json.loads(z['resposta'])['fontes']==['q1'],z
# Nova versão ativa; sessão em curso fica na antiga; retorno e revogação.
v5=go('version','Lia',id=p,text=T+' Seja cordial.',variables=var)['id'];go('approve','Rui',id=v5,result='aprovar',note='ok ok');assert go('evaluate','Carla',id=v5)['decisao']=='aprovado';go('promote','Rui',id=v5,channel='laboratório');U=lambda s_:go('use','Lia',id=p,session=s_,question='Assunto inexistente zzz',values={'publico':'cliente'})
assert U('s1')['versao']==1 and U('s2')['versao']==5;assert go('rollback','Davi',id=p+':laboratório',note='Tom inadequado')['versao']==1;assert U('s3')['versao']==1 and U('s2')['versao']==5;go('revoke','Davi',id=v5,note='Falha crítica de tom');w=U('s2');assert w['versao']==1 and w['trocou_por_revogacao'];no(409,'revogada','promote','Rui',id=v5,channel='laboratório')
# Teste cego com atribuição reproduzível.
t=go('ab','Rui',a=v1,b=v2,cases=4)['id'];units=[f'u{i}' for i in range(200)];a1=go('assignment',id=t,units=units[:20]);assert a1==go('assignment',id=t,units=units[:20]) and set(a1.values())=={'A','B'};L=str(go('list','Carla')['sections'][1]);assert 'Primeira:' in L and "'versao'" not in L;no(409,'Avalie todos','reveal','Carla',id=t)
for c in [q['case'] for q in G('teste',t)['pairs']]:go('vote','Carla',id=t,case=c,choice='primeira')
no(409,'','vote','Carla',id=t,case='qa-1',choice='empate');r=go('reveal','Carla',id=t);assert sum(r['preferencia'].values())==4 and set(r['tokens_medios'])=={'A','B'},r
# Suíte muda: aprovação dependente cai; as outras permanecem.
go('suite','Carla',area_=A,name='Prompts '+tag,margin=.01);go('suite_review','Rui',area_=A,id=s,result='aprovar');assert 'mudou depois da aprovação' in str(go('check','Lia',id=v1)['motivos']);assert '+' in str(go('diff','Lia',a=v1,b=v5)['texto']);no(404,'','version','Eva','Boreal',id=p,text=B);assert tag not in str(go('list','Eva','Boreal'));go('list','Davi');print('prompt104 OK')
