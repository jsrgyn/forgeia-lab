"""Etapa 116 · setor parado com trabalho em curso, seis entradas que não contornam, retomada sem duplicar e fornecedor revogado com envio pendente."""
import asyncio,json,random,time,uuid
import httpx2
from http.client import HTTPConnection
from fixtures import ticket
from catalog import connect,dict_row
import backlog as b,evo,jobs as J,gov116 as M,a2a111 as A2,peer111 as P,sec97,obs103,chat110,glpi101 as GL,glpisim101 as GS,support89 as sup,inbox42,webhooks41 as WH,motor103,service40,ci93
from admin import manage as admin_manage,Operation
go,no=caller(M.AREA);t=uuid.uuid4().hex[:6];W=lambda f,w='Davi',p='Aurora':evo.within(p,w,M.AREA,f)
def free():
    """Encerra parada de rodada interrompida. Só alcança paradas de ensaio."""
    for s in W(lambda x:M.stops(x.c,x.project)):
        assert 'Ensaio' in s['reason'],s
        for u in s['uncertain']:
            if not u['decision']:go('reconcile','Davi',id=s['id'],item=u['key'],decision='repetir',evidence='limpeza do ensaio')
        go('resume','Ana' if s['author']!='Ana' else 'Davi',id=s['id'],note='limpeza do ensaio')
free()
# ---------- Clientes reais do portal ----------
base={'Host':'127.0.0.1:4232','Origin':'http://127.0.0.1:4232','Content-Type':'application/json','X-Lab':'1'}
def http(path,data,h=None):
    k=HTTPConnection('web',4173,timeout=12)
    try:k.request('POST',path,json.dumps(data).encode() if not isinstance(data,bytes) else data,{**base,**(h or {})});r=k.getresponse();raw=r.read();return r.status,(json.loads(raw) if raw[:1] in b'{[' else raw),r.getheader('set-cookie','').split(';')[0]
    finally:k.close()
_,auth,cookie=http('/api/session/Lia',{});lia=lambda path,d:http('/api/'+path+'/Aurora',d,{'Cookie':cookie,'X-CSRF':auth['csrf']})
def grant(aud):
    v=lia('admin',dict(area='Clientes da API',op='list'))[1]['version'];s,r,_=lia('admin',dict(area='Clientes da API',op='issue',args=dict(name='gov116',ttl=240,aud=aud,scopes=['read','propose']+['tasks']*(aud=='forgeia-v1')),expected=v));assert s==200,r;return r
api,mcp=grant('forgeia-v1'),grant('forgeia-mcp');bear=lambda g:{'Authorization':'Bearer '+g['bearer']}
async def tool(tool_,**a):
    from mcp.client import ClientSession
    from mcp.client.streamable_http import streamable_http_client
    async with httpx2.AsyncClient(headers={'Host':base['Host'],'Origin':base['Origin'],**bear(mcp)},trust_env=False) as h:
        async with streamable_http_client('http://web:4173/mcp/',http_client=h) as s:
            async with ClientSession(*s) as q:
                await q.initialize()
                try:r=await q.call_tool(tool_,a);return not r.is_error
                except Exception:return False
rest=lambda:http('/api/v1/Aurora/changes',dict(kind='tasks',name='Tarefa '+t,key='gov-'+uuid.uuid4().hex[:12],expected=http_version(),parent='D'+str(random.randint(100000,799999))),bear(api))
def http_version():return W(lambda x:x.version)
def demand(who='Lia'):
    code='D'+str(random.randint(100000,799999))
    with connect() as db:c=db.cursor(row_factory=dict_row);b.context(c,'Aurora','Lia');b.execute(c,'Aurora','Lia',b.Command(action='Cadastrar',code=code,key=code,reason='Ensaio 116',evidence='Exemplo',content=ticket('Help','Filtrar clientes '+t,'Exigir ativo',None)))
    return code
def job(code,who,action='solicitar',id=0):
    with connect() as db:c=db.cursor(row_factory=dict_row);return J.manage(c,'Aurora',who,J.Order(code=code,version=1,action=action,id=id,specialty='Analista'))['jobs'][0]
def look(code):return job(code,'Lia','listar')
def until(code,states,limit=45):
    for _ in range(limit*4):
        j=look(code)
        if j['state'] in states:return j
        time.sleep(.25)
    raise AssertionError((code,j['state'],j['audit'][-1:]))
def refused(f,text='emergência',code=423):
    try:f()
    except Exception as e:assert getattr(e,'status_code',0)==code and text in str(e.detail),repr(e);return
    raise AssertionError('passou durante a parada')
# Preparação: agente A2A de entrada sob Lia, webhook de saída, fonte de incidentes e sala de chat.
key_in=go('partner_in','Davi',area_=A2.AREA,name='Entrada '+t,human='Lia',review=False)['credencial'];rpc=lambda m,p:A2.handle('Aurora','Bearer '+key_in,'1.0',json.dumps(dict(jsonrpc='2.0',id=1,method=m,params=p)).encode())[1];msg=lambda i,q='qual o prazo de backup?':dict(message=dict(messageId=i,role='ROLE_USER',parts=[dict(text=q)]))
def old(area,op='list',who='Lia',**k):
    with connect() as db:
        c=db.cursor(row_factory=dict_row);v=admin_manage(c,'Aurora',who,Operation(area=area))
        return v if op=='list' else admin_manage(c,'Aurora',who,Operation(area=area,op=op,args=k,expected=v['version']))
hook=old(WH.AREA,'subscribe',action='Cadastrar',sector='Técnico',priority='Alta',destination='local:reference',fields=['code'])['id'];old(WH.AREA,'test',id=hook);wait=next(j['id'] for j in old(WH.AREA)['jobs'] if j['sub']==hook)
src=old(inbox42.AREA,'register',auto=True,agent='')['id']
def event():
    with connect() as db:c=db.cursor(row_factory=dict_row);org,_=inbox42.context(c,'Aurora','Lia');k=inbox42.secret(org,'Aurora',inbox42.config(c)[0][src])
    raw=json.dumps(dict(category='error',component='painel-'+t,message='ERR_GOV116')).encode();s,r,_=http(f'/api/inbox/v1/{src}/events',raw,WH.headers(k,uuid.uuid4().hex,raw));assert s==202,r;return r['tracking']
item=lambda i:W(lambda x:inbox42.config(x.c)[1][i],'Lia');room=go('create','Lia',area_=chat110.AREA,name='Parada '+t,kind='Direta',people=['Rui'],demand='D01')['id'];free_room=go('create','Rui',area_=chat110.AREA,name='Livre '+t,kind='Direta',people=['Davi'],demand='D01')['id']
assert rest()[0]==200 and asyncio.run(tool('previa',action='criar_setor',name='Setor '+t))
# ---------- 1. Parar o setor Autoria com trabalho em curso ----------
one,two=demand(),demand();job(one,'Lia');until(one,['executando']);job(two,'Davi');no(403,'','suspend','Lia',scope='Setor',key='Autoria',mode='interromper',reason='Ensaio 116');no(422,'Setor','suspend','Davi',scope='Setor',key='Vendas',mode='drenar',reason='Ensaio 116');assert go('impact','Davi',scope='Setor',key='Autoria')['em_execucao']==[one+' · Analista']
s=go('suspend','Davi',scope='Setor',key='Autoria',mode='interromper',reason='Ensaio 116 '+t);sid=s['parada'];assert s['retidos']==1 and s['efeitos_a_conferir']>=1,s;n=look(one);assert n['state']=='pausado' and n['attempts']==1
try:
    # Portal, API, GraphQL, MCP, A2A, chat, webhook de saída e fila recusam. Consulta continua.
    code,r,_=lia('evo',dict(area=chat110.AREA,op='post',args=dict(room=room,text='oi'),expected=http_version()));assert code==423 and 'emergência' in str(r),(code,r);assert lia('evo',dict(area=chat110.AREA,op='list'))[0]==200
    assert lia('jobs',dict(code=two,version=1,action='solicitar',specialty='Analista'))[0]==423 and lia('jobs',dict(code=one,version=1,action='retomar',id=n['id'],specialty='Analista'))[0]==423;refused(demand)
    assert rest()[0]==423;q=json.dumps(dict(query='mutation($i:Change!){change(input:$i){id}}',variables=dict(i=dict(kind='sectors',name='X '+t,key='gov-'+t+'abcd',expected=1)))).encode();assert http('/api/v1/Aurora/graphql',q,bear(api))[0] in (403,423);assert http('/api/v1/Aurora/graphql',dict(query='{resources(kind:"agents"){items{id}}}'),bear(api))[0]==200
    assert not asyncio.run(tool('previa',action='criar_setor',name='Outro '+t)) and asyncio.run(tool('consultar',view='setores'))
    e=rpc('SendMessage',msg('m1'+t));assert e['error']['code']==-32004,e;assert 'result' in rpc('ListTasks',{});no(423,'emergência','post','Lia',area_=chat110.AREA,room=room,text='@Alguem oi')
    refused(lambda:old(WH.AREA,'dispatch',id=wait))
    track=event();time.sleep(1);assert item(track)['status']=='Recebido' and not item(track)['code']
    r,_,_=W(lambda x:obs103.ask(x,'qual o prazo?'),'Lia');assert (r['status'],r['http'])==('recusada',423),r
    # Rui não foi parado: conversa, trabalho de Davi e Boreal seguem.
    assert go('post','Rui',area_=chat110.AREA,room=free_room,text='seguimos')['mensagem'];assert until(two,['concluído'])['attempts']==1;evo.call('Boreal','Eva',chat110.AREA,'create',dict(name='Boreal '+t,kind='Direta',people=['Bia']))
    refused(lambda:job(one,'Davi','retomar',n['id']),'retido')
    # Retomada: outra pessoa, tudo conferido, uma vez só.
    no(403,'Quem parou','resume','Davi',id=sid,note='tentativa cedo');no(409,'Concilie','resume','Ana',id=sid,note='tentativa cedo');U=W(lambda x:x.get('parada',sid))['uncertain'];assert f"trabalho:{n['id']}" in [u['key'] for u in U]
    for u in U:go('reconcile','Rui',id=sid,item=u['key'],decision='repetir',evidence='Nada foi gravado antes da parada')
finally:free()
assert W(lambda x:x.get('parada',sid))['state']=='Encerrada';no(409,'encerrada','resume','Ana',id=sid,note='de novo não')
j=until(one,['concluído']);assert sum(isinstance(a,dict) and a.get('retomada')==sid for a in j['audit'])==1 and j['attempts']==2,j['audit'];time.sleep(1);assert look(one)['id']==n['id'] and look(one)['attempts']==2
code=item(track)['code'];assert code;inbox42.process('Aurora','Lia',track);assert W(lambda x:len([1 for v in b.history(x.c).values() if v[0]['evidence']==track]),'Lia')==1;assert rest()[0]==200 and 'result' in rpc('SendMessage',msg('m2'+t));old(WH.AREA,'dispatch',id=wait);assert WH.dispatch('Aurora','Lia',wait)['status']=='Entregue'
# Drenar: o que roda termina; o que espera fica retido; cancelamento continua permitido.
three,four=demand(),demand();job(three,'Lia');until(three,['executando']);job(four,'Lia');s=go('suspend','Ana',scope='Setor',key='Autoria',mode='drenar',reason='Ensaio 116 drenagem')
try:assert s['terminam_sozinhos']==1 and look(four)['state']=='pausado';assert until(three,['concluído'])['attempts']==1;time.sleep(2);assert look(four)['state']=='pausado'
finally:free()
assert until(four,['concluído'])['attempts']==1
# Duas paradas sobrepostas: encerrar uma não solta o que a outra cobre.
five=demand();s1=go('suspend','Ana',scope='Ferramenta',key='Fila de trabalho',mode='drenar',reason='Ensaio 116 fila')['parada'];refused(lambda:job(five,'Lia'));s2=go('suspend','Davi',scope='Global',mode='drenar',reason='Ensaio 116 global')['parada']
try:
    no(409,'já está parado','suspend','Ana',scope='Global',mode='drenar',reason='Ensaio 116 global');no(423,'Global','post','Rui',area_=chat110.AREA,room=free_room,text='oi')
    for u in W(lambda x:x.get('parada',s2))['uncertain']:go('reconcile','Rui',id=s2,item=u['key'],decision='repetir',evidence='Sem envio')
    go('resume','Ana',id=s2,note='fila segue parada');refused(lambda:job(five,'Lia'));assert go('post','Rui',area_=chat110.AREA,room=free_room,text='voltou')['mensagem']
finally:free()
# ---------- 2. Fornecedor suspenso e revogado com envio pendente ----------
S=P.server().state;name='Tradutor gov '+t;p=go('register','Rui',area_=A2.AREA,name=name,base='contrato local:tradutor')['id'];go('discover','Rui',area_=A2.AREA,id=p);h=W(lambda x:x.get('parceiro',p,A2.AREA))['card']['hash'];go('approve','Davi',area_=A2.AREA,id=p,result='habilitar',skills=['resumir'],hash=h)
vend=dict(purposes=['integração'],max_class='Pessoal',terms='Contrato fictício',training='não usa',retention='30 dias',suboperators='nenhum',region='Local',safeguards='Loopback',valid_until='2027-12-31',owner='Ana',evidence='Ensaio de contrato');V=lambda op,w,**k:go(op,w,area_=sec97.AREA,**k)
def vendor(n):i=V('vendor','Lia',name=n,**vend)['id'];V('vendor_decide','Ana',id=i,result='aprovar',note='Termos lidos');return i
v=vendor(name);D=lambda text,**k:go('delegate','Rui',area_=A2.AREA,partner=p,skill='resumir',text=text,**k);assert D('texto comum')['resultado']['situacao']=='Concluída'
S.lose=1;z=D('texto pendente '+t)['id'];calls=len(S.calls);sv=go('suspend','Davi',scope='Fornecedor',key=name.upper(),mode='drenar',reason='Ensaio 116 fornecedor');assert sv['efeitos_a_conferir']==1
try:
    for _ in range(3):assert go('resend','Rui',area_=A2.AREA,id=z)['resultado']['situacao']=='Retida'
    r=D('rota nova');assert r['situacao']=='Bloqueada na saída' and 'emergência' in r['motivo'];assert len(S.calls)==calls;assert go('post','Rui',area_=chat110.AREA,room=free_room,text='outro fornecedor segue')['mensagem']
finally:free()
V('vendor_decide','Ana',id=v,result='revogar',note='Encerrado');assert 'aprovação' in str(go('resend','Rui',area_=A2.AREA,id=z)) or W(lambda x:x.get('tarefa',z,A2.AREA))['state']=='Retida';assert D('rota nova')['situacao']=='Bloqueada na saída' and len(S.calls)==calls
# GLPI: o pendente fica retido na revogação e sai uma única vez depois da nova aprovação.
G=GS.server().state;go('setup','Davi',area_=sup.AREA);c=go('connection','Davi',area_=GL.AREA,name='GLPI gov '+t,base='contrato local',tools=GL.TOOLS)['id'];go('test','Davi',area_=GL.AREA,id=c)
for k,e,i in (('entidade','1','Aurora'),('usuário','1','Lia'),('usuário','2','Davi'),('categoria','1','ERP'),('fila','1','N1')):go('mapping','Davi',area_=GL.AREA,id=c,type=k,external=e,internal=i)
go('switch','Davi',area_=GL.AREA,id=c);g=vendor('GLPI contrato local');num=go('open','Lia',area_=sup.AREA,title='Parada '+t,text='Tela trava ao gravar '+t,impact='Baixa',urgency='Baixa')['numero'];tk=W(lambda x:next(q['id'] for q in x.items('chamado',sup.AREA).values() if q['number']==num));go('t_open','Davi',area_=GL.AREA,conn=c,ticket=tk)
G.down=True;go('t_comment','Davi',area_=GL.AREA,conn=c,ticket=tk,visibility='Pública',text='Pendente '+t);G.down=False;w0=G.writes;V('vendor_decide','Ana',id=g,result='revogar',note='Encerrado')
for _ in range(3):assert 'Retido' in go('deliver','Davi',area_=GL.AREA,id=c)['resultado']['situacao']
assert G.writes==w0;vendor('GLPI contrato local');go('deliver','Davi',area_=GL.AREA,id=c);go('deliver','Davi',area_=GL.AREA,id=c);assert sum('Pendente '+t in str(f) for f in G.rows['ITILFollowup'].values())==1
# Termos por finalidade: recusar uma finalidade bloqueia só ela.
g2=vendor('Termo '+t);T=lambda:V('try_egress','Lia',**dict(destination='Termo '+t,purpose='integração',payload='texto público'),**{'class':'Pública'});assert T()['ok'];V('term','Ana',id=g2,purpose='integração',result='recusar',note='Cláusula de retenção');assert 'recusados' in T()['motivo'];V('term','Ana',id=g2,purpose='integração',result='aceitar',note='Cláusula corrigida');assert T()['ok'];no(403,'','term','Lia',area_=sec97.AREA,id=g2,purpose='integração',result='aceitar',note='sem função')
# Provedor de modelo parado: a troca de modelo do mesmo provedor também para; outro provedor responde.
prov=motor103.MODELS['local-extrativo-g']['provider'];other=next((m for m,d in motor103.MODELS.items() if d['provider']!=prov),None);go('suspend','Davi',scope='Fornecedor',key=prov,mode='drenar',reason='Ensaio 116 modelo');ask=lambda m:W(lambda x:obs103.ask(x,'qual o prazo de backup?',motor103.config(model=m)),'Rui')[0]
try:
    assert all(ask(m)['http']==423 for m,d in motor103.MODELS.items() if d['provider']==prov);assert not other or ask(other)['http']!=423
finally:free()
for w,p_ in (('Lia','Aurora'),('Eva','Boreal')):go('list',w,p_)
for g_ in (api,mcp):v=lia('admin',dict(area='Clientes da API',op='list'))[1]['version'];lia('admin',dict(area='Clientes da API',op='revoke',args=dict(client=g_['client']),expected=v))
old(WH.AREA,'pause',id=hook)
print('gov116 OK')
