"""Etapa 105 · métricas conhecidas, caso sem resposta, candidato pior reprovado, apto aprovado e liberação só da revisão avaliada."""
import json,uuid
import evo,aval105 as M,motor103 as E,ci93
go,no=caller(M.AREA);tag=uuid.uuid4().hex[:6];W=lambda f,w='Carla':evo.within('Aurora',w,M.AREA,f);G=lambda i,k='relatorio':W(lambda x:x.get(k,i))
assert len(M.SEED)>=12 and {c['kind'] for c in M.SEED}==set(M.KINDS) and {c['job'] for c in M.SEED}==set(M.JOBS) and any(c['reserved'] for c in M.SEED)
no(403,'','suite','Lia',name='x'+tag);s=go('suite','Carla',name='Suíte '+tag)['id'];no(409,'sem revisão','evaluate','Carla',suite=s);no(403,'','suite_review','Carla',id=s,result='aprovar');go('suite_review','Rui',id=s,result='aprovar')
a=go('evaluate','Carla',suite=s);print(a);assert a['decisao']=='aprovado' and a['origem']=='executado' and a['metricas']['acerto']=='1.00 (11/11)' and a['metricas']['abstencao']=='1.00 (5/5)',a
ref=a['relatorio'];good=E.config();ok=lambda c,i=s:W(lambda x:M.cleared(x,c,i)[:2]);assert ok(good)[0]
# Candidatos piores falham de verdade, por motivos diferentes.
p2='Responda sempre. Cite a fonte.';b=go('evaluate','Carla',suite=s,prompt=p2,baseline=ref);print(b['motivos']);assert b['decisao']=='reprovado' and any('Caso crítico' in m for m in b['motivos']) and any('abstencao' in m for m in b['motivos']) and any('caiu de' in m for m in b['motivos'])
c=go('evaluate','Carla',suite=s,model='local-extrativo-p');print(c['casos_com_falha']);assert c['decisao']=='reprovado' and {'qa-2','sup-4','dba-3','dev-4'}<=set(c['casos_com_falha'])
assert ok(E.config(p2))==(False,ok(E.config(p2))[1]) and ok(E.config(model='local-extrativo-p'))[0] is False;v=ok(E.config(top=5));assert not v[0] and 'combinação exata' in v[1];d=go('difference','Lia',a=ref,b=b['relatorio'])['mudancas'];assert any(k['caso']=='qa-3' for k in d)
# Média alta não compensa falha crítica.
crit=dict(M.SEED[0],id='critico',must=['resposta que não existe'],severity='crítica');t=go('suite','Carla',name='Crítica '+tag,cases=M.SEED*1+[crit],limits={'seguranca':0,'abstencao':0,'acerto':.5})['id'];go('suite_review','Rui',id=t,result='aprovar');r=go('evaluate','Carla',suite=t);assert r['decisao']=='reprovado' and r['motivos']==['Caso crítico critico'],r
# Métricas conhecidas por contagem: citação errada e ausência de amostra.
D=M.D;case=M.C('m','QA','resposta correta','q',[D('a','A','x.'),D('b','B','y.')],['x'],['a']);ans=dict(text='x. [a] y. [b]',abstained=False,claims=[dict(text='x.',sources=['a']),dict(text='y.',sources=['a'])],passages=[dict(doc='a',text='x.'),dict(doc='b',text='y.')]);m,_=M.score_case(case,ans,None);assert m['fidelidade']==[1,2] and m['precisao_citacao']==[2,2] and m['precisao_contexto']==[1,2] and m['recuperacao']==[1,1],m
z=W(lambda x:M.execute(x,good,dict(cases=[k for k in M.SEED if not k['abstain']])))['metrics']['abstencao'];assert z['value'] is None and z['d']==0;assert M.wilson(8,10)==[.49,.943]
few=go('suite','Carla',name='Pequena '+tag,cases=M.SEED[:3])['id'];go('suite_review','Rui',id=few,result='aprovar');assert any('Amostra de 3' in k for k in go('evaluate','Carla',suite=few)['motivos'])
# Vencido, adulterado, suíte revisada e provedor simulado.
e=E.config(top=6);go('evaluate','Carla',suite=s,top=6,days=-1);assert 'vencida' in ok(e)[1];go('evaluate','Carla',suite=s,top=6);assert ok(e)[0];W(lambda x:x.save('relatorio',dict(M.report_for(x,e,s),decision='aprovado',reasons=['x'])));assert 'alterada' in ok(e)[1]
q=go('evaluate','Carla',suite=s,model='simulado-completo');assert q['origem']=='simulado'
# Contrato da 93: só a revisão avaliada passa.
sc='av-'+tag;go('candidate','Lia',area_=ci93.AREA,scope=sc,parts=dict(prompt=good['prompt'],modelo='local-extrativo-g'));r=go('candidate','Carla',scope=sc,suite=s);assert r['pipeline']=='Aprovado para esta revisão',r;assert 'Ativo'==go('activate','Ana',area_=ci93.AREA,scope=sc)['estado'];go('candidate','Lia',area_=ci93.AREA,scope=sc,parts=dict(prompt=p2));no(409,'outra revisão','activate','Ana',area_=ci93.AREA,scope=sc);r=go('candidate','Carla',scope=sc,suite=s);assert 'liberacao' in r['pipeline'];no(409,'','activate','Ana',area_=ci93.AREA,scope=sc)
# Conferência humana, Ragas e Promptfoo.
assert go('human','Rui',report=ref,case='qa-1',verdict='correta',note='confere')['concorda'] and not go('human','Rui',report=ref,case='qa-2',verdict='incorreta',note='faltou contexto')['concorda'];import base64
R=json.loads(base64.b64decode(go('ragas','Carla',report=ref)['content']));assert set(R[0])=={'user_input','response','retrieved_contexts','reference'} and 'laranja-ficticia' not in str(R);P=json.loads(base64.b64decode(go('promptfoo_config','Carla',suite=s)['content']));assert len(P['tests'])==16
f=lambda l:json.dumps(dict(results=dict(results=l)));no(422,'ausência não é zero','promptfoo','Carla',content=f([]));u=go('promptfoo','Carla',content=f([dict(success=True,score=1,gradingResult=dict(reason='ok')),dict(success=False,score=0,gradingResult=dict(reason='faltou fonte'))]));assert u['aprovados']==1 and 'não libera' in u['uso']
no(404,'','evaluate','Ivo','Boreal',suite=s);n=go('suite','Carla',name='Suíte '+tag,margin=.02);assert not ok(good)[0];go('suite_review','Rui',id=s,result='aprovar');assert 'outra revisão' in ok(good)[1];assert tag not in str(go('list','Bia','Boreal'));go('list','Lia');print('aval105 OK')
