"""Etapa 117 · Fluxo B: erro no GLPI → N1 → N2 → N3 → problema → artigo → solução → satisfação."""
import json,time,uuid
import evo,glpi101 as M,glpisim101 as G,support51,support89,sla102,portal114,art98,obs103
go,no=caller(M.AREA);S,L,W_=support89.AREA,sla102.AREA,portal114.AREA;t=uuid.uuid4().hex[:6];st=G.server().state;t0=time.perf_counter();trail=[]
def step(n,v):trail.append(n);print(f'{len(trail):02} {n}: {v}')
T=lambda i:evo.within('Aurora','Davi',S,lambda x:x.get('chamado',i));I=lambda k:evo.within('Aurora','Davi',M.AREA,lambda x:dict(x.items(k)))
go('setup','Davi',area_=S);c=go('connection','Davi',name='GLPI '+t,base='contrato local',tools=M.TOOLS)['id'];go('test','Davi',id=c)
for k,e,i in (('entidade','1','Aurora'),('usuário','1','Lia'),('usuário','2','Davi'),('categoria','1','ERP'),('fila','1','N1'),('fila','2','N2'),('fila','3','N3')):go('mapping','Davi',id=c,type=k,external=e,internal=i)
go('switch','Davi',id=c)
# 1. Erro chega por evento assinado; duplicado não cria outro.
n=st.add('Ticket',dict(name='Frete trava '+t,content='<p>Frete trava ao gravar '+t+'</p>',impact=4,urgency=4,entities_id=1,itilcategories_id=1,_users_id_requester=1));b=json.dumps(dict(item=dict(items_id=n),n=t));sig=go('sign_event','Davi',body=b)['assinatura'];assert go('event','Davi',id=c,body=b,signature=sig)['resultado']['novos']==1 and 'repetido' in go('event','Davi',id=c,body=b,signature=sig)['situacao']
mine=lambda:[k for k in evo.within('Aurora','Davi',S,lambda x:list(x.items('chamado').values())) if t in k['title']];assert len(mine())==1;i=mine()[0]['id'];K=dict(conn=c,ticket=i);step('erro no GLPI','um chamado, apesar do evento repetido')
# 2. N1 → N3 com diagnóstico em cada nível; nota interna não chega ao solicitante.
go('t_comment','Davi',**K,visibility='Interna',text='Suspeita sigilosa '+t)
for l,nx in (('N1','N2'),('N2','N3')):no(409,'diagnóstico','transfer','Davi',area_=S,id=i,level=nx,reason='pular etapa agora');go('diagnose','Davi',area_=S,id=i,note='Conferido no '+l);go('transfer','Davi',area_=S,id=i,level=nx,reason='Exige o próximo nível');go('t_assign','Davi',**K)
assert T(i)['level']=='N3' and 'sigilosa' not in str(go('list','Lia',area_=S)) and 'sigilosa' not in str(go('list','Lia',area_=W_));step('N1 a N3','diagnóstico obrigatório e nota interna preservada')
# 3. Problema com causa e evidência, correção já publicada como versão e artigo revisado por outra pessoa.
tr=uuid.uuid4().hex;[support51.index('Aurora','Suporte','ERROR','ERR_FRETE','Falha token=abcdef123456',tr,component='erp') for _ in range(2)];r=go('logs','Davi',ticket=i,trace=tr);assert r['registros']==2 and 'abcdef' not in str(T(i))
p=go('problem','Rui',title='Frete trava '+t,tickets=[i])['id'];go('analyse','Rui',id=p,**{f'why{q}':f'Motivo de nível {q}' for q in range(1,6)},cause='Transação longa ao gravar o frete',cause_type='Código',evidence='trace '+tr[:8],workaround='Gravar o pedido antes do frete');d=go('demand','Lia',id=p)['demanda'];a=evo.within('Aurora','Davi',art98.AREA,lambda x:next(iter(x.items('artefato')),None));assert a,'rode art98 ou fluxoA117 antes';go('fix','Davi',id=p,artifact=a)
go('prevention','Rui',id=p,text='Teste de carga do frete',owner='Rui',due='2027-01-15');go('prevention_done','Rui',id=p,action=next(iter(I('problema')[p]['actions']))['id'],evidence='Teste incluído na suíte');pm=go('postmortem','Rui',id=p,impact='Um chamado',good='Trace localizou',bad='Sem teste de carga')['id'];go('review','Carla',kind='postmortem',id=pm,result='aprovar',note='Completo');step('problema',f'causa, demanda {d}, versão e prevenção ligadas')
ar=go('suggest','Rui',id=p)['id'];assert 'sigilosa' not in str(I('artigo')[ar]);no(403,'','review','Rui',kind='artigo',id=ar,result='aprovar',note='eu mesmo');go('review','Carla',kind='artigo',id=ar,result='aprovar',note='Claro');go('t_link','Davi',**K,article=ar);go('finish','Davi',id=p);step('artigo','revisado por outra pessoa e ligado ao chamado')
# 4. Solução proposta, confirmação do solicitante e satisfação só com consentimento.
go('t_solve','Davi',**K,text='Corrigido na versão nova, pode testar');assert T(i)['status']=='Resolvido';no(409,'consentimento','rate','Lia',area_=W_,id=i,score=5);go('confirm','Lia',area_=W_,id=i);go('rate','Lia',area_=W_,id=i,score=5,comment='Resolvido, obrigado',consent=True);no(409,'Já avaliado','rate','Lia',area_=W_,id=i,score=1,consent=True);assert T(i)['status']=='Fechado';step('satisfação','nota 5 com consentimento, uma vez')
# 5. O artigo passa a responder a próxima pessoa, com fonte.
r=evo.within('Aurora','Lia',obs103.AREA,lambda x:obs103.ask(x,'O que fazer quando o frete trava '+t+'?')[:2]);assert r[0]['status']=='ok' and r[0]["docs"]["citados"] and 'sigilosa' not in r[1]['text'];step('conhecimento reaproveitado',r[1]['text'][:80])
no(404,'','sync','Teo','Boreal',id=c);assert t not in str(go('list','Teo','Boreal'));go('switch','Davi',id=c);print(f'fluxoB117 OK · {len(trail)} passagens em {time.perf_counter()-t0:.1f} s')
