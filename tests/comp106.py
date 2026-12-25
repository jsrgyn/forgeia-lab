"""Etapa 106 · comparação equivalente, tarefa simples × complexa, perda de elegibilidade, saída proibida, indisponibilidade e pergunta vaga."""
import uuid
import evo,comp106 as M,aval105,motor103 as E,obs103
go,no=caller(M.AREA);A=aval105.AREA;O=obs103.AREA;tag=uuid.uuid4().hex[:6]
s=go('suite','Carla',area_=A,name='Comparação '+tag)['id'];go('suite_review','Rui',area_=A,id=s,result='aprovar')
for m in E.MODELS:
    go('outage','Davi',model=m,down=False);go('profile','Rui',model=m,max_class='Pública' if E.MODELS[m]['external'] else 'Interna');no(403,'','profile_decide','Rui',id=m,result='habilitar');go('profile_decide','Davi',id=m,result='desabilitar' if m=='simulado-completo' else 'habilitar')
    go('tariff','Davi',area_=O,model=m,input={'local-extrativo-p':1,'local-extrativo-g':3,'simulado-rapido':2,'simulado-completo':9}[m],output=10,currency='BRL',source='Tarifa inventada para ensaio')
r=go('compare','Rui',suite=s);R={(k['modelo'],k['tarefa']):k for k in r['resultado']};[print(k) for k in r['resultado']];assert 'Sem vencedor' in r['conclusao'] and len(R)==8;assert R['local-extrativo-p','simples']['qualidade']=='12/12' and R['local-extrativo-p','complexa']['qualidade']=='0/4' and R['local-extrativo-g','complexa']['qualidade']=='4/4';assert {k['medicao'] for k in r['resultado']}=={'executada','simulada'}
no(409,'limite de chamadas','compare','Rui',suite=s,reps=3,max_calls=20)
C=lambda **k:go('choose','Lia',**dict(dict(question='Qual o prazo de troca do lote?'),**k))
a=C();assert a['tarefa']=='simples' and a['escolhido']=='local-extrativo-p' and all('não pode sair' in a['excluidos'][m] for m in ('simulado-rapido',)) and 'não habilitado' in a['excluidos']['simulado-completo'],a
b=C(question='O que o reteste e o aceite exigem? Compare as regras.');assert b['tarefa']=='complexa' and b['escolhido']=='local-extrativo-g' and 'Qualidade' in b['excluidos']['local-extrativo-p'],b
c=C(**{'class':'Pública'});assert 'simulado-rapido' in [c['escolhido'],*c['proximos']] and C(**{'class':'Sensível'})['escolhido']=='nenhum'
assert C(budget=0.0)['escolhido']=='nenhum';assert C(context=5000)['escolhido']=='local-extrativo-g' and 'não cabe' in C(context=5000)['excluidos']['local-extrativo-p']
W=lambda f:evo.within('Aurora','Lia',M.AREA,f);slow=lambda x:M.route(x,'simples','Interna',latency=.0001);assert not W(slow)[0] and 'limite' in str(W(slow)[1])
# Indisponível: escolhe outro permitido, nunca a nuvem com dado interno.
go('outage','Davi',model='local-extrativo-p',down=True);assert C()['escolhido']=='local-extrativo-g';go('outage','Davi',model='local-extrativo-g',down=True);z=C();assert z['escolhido']=='nenhum' and 'não pode sair' in z['excluidos']['simulado-rapido'];d=go('compare','Rui',suite=s,models=['local-extrativo-g'])['resultado'][0];assert d['qualidade']=='indisponível' and d['erros'];[go('outage','Davi',model=m,down=False) for m in ('local-extrativo-p','local-extrativo-g')];go('compare','Rui',suite=s)
# Resposta real pelo menor modelo; escalada por validação; revisão humana quando ninguém resolve.
D=aval105.SEED[0]['docs'];q=aval105.SEED[0]['question'];r=W(lambda x:M.answer(x,q,D));assert r['situacao']=='ok' and [p['modelo'] for p in r['caminho']]==['local-extrativo-p'],r
real=E.generate;E.generate=lambda m,*a:(lambda g:dict(g,claims=[dict(c,sources=[]) for c in g['claims']]) if m=='local-extrativo-p' else g)(real(m,*a));r=W(lambda x:M.answer(x,q,D,budget=1.0));assert [p['modelo'] for p in r['caminho']]==['local-extrativo-p','local-extrativo-g'] and 'escalado: afirmação sem fonte' in r['caminho'][1]['motivo'] and r['situacao']=='ok',r
E.generate=lambda *a:(lambda g:dict(g,claims=[dict(c,sources=[]) for c in g['claims']]))(real(*a));r=W(lambda x:M.answer(x,q,D));assert r['situacao']=='Revisão humana' and len(r['caminho'])==2 and 'retida' in r['resposta'];E.generate=real
assert go('ask','Lia',question='E aí?')['situacao']=='Preciso de mais detalhes'
# O barato perde a vez ao falhar na suíte.
t=[dict(k,id='novo-'+k['id'],must=['divergem','30 minutos'],task='simples',severity='alta') if k['id']=='sup-4' else k for k in aval105.SEED];go('suite','Carla',area_=A,name='Comparação '+tag,cases=t);assert C()['escolhido']=='nenhum' or 'Sem histórico' in str(C()['excluidos']);go('suite_review','Rui',area_=A,id=s,result='aprovar');go('compare','Rui',suite=s);z=C(quality=.95);assert z['escolhido']=='local-extrativo-g' and 'Qualidade' in z['excluidos']['local-extrativo-p'],z
# Contexto enxuto: repetição sai, regra do prompt fica.
N=[aval105.D(f'r{i}','Regra','O prazo de troca é de 30 dias.') for i in range(9)];assert len(E.retrieve('Qual o prazo de troca?',N,4))==1;assert W(lambda x:M.route(x,'simples','Interna',caps=('imagem',)))[0]==[];no(403,'','compare','Lia',suite=s);go('list','Bia','Boreal');go('list','Davi');print('comp106 OK')
