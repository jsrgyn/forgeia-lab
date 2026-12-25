"""Etapa 113 · fórmulas, acesso, junção, ciclo com QA, exportações iguais à tela, distribuição após revogação e TV sem pessoas."""
import base64,csv,io,re,uuid,zipfile,zlib
import evo,bi113 as M,metr113 as S,pdf113,backlog,sec97
from fastapi import HTTPException
go,no=caller(M.AREA);t=uuid.uuid4().hex[:6];W=lambda f,w='Davi',p='Aurora':evo.within(p,w,M.AREA,f);m=M.m
C=S.SOURCES['chamados']['cols'];f=lambda e,R:M.compile_(e,C)(R);R=[dict(horas=1.0,situacao='Aberto'),dict(horas=3.0,situacao='Fechado'),dict(horas=None,situacao='Aberto')]
assert f('media(horas)',R)==2 and f('contagem()',R)==3 and f("100*contar_se(situacao,'Aberto')/contagem()",R)==200/3 and f('soma(horas)/(contagem()-3)',R) is None and f('media(horas)',[]) is None
for bad in ("__import__('os')",'horas.real','(lambda:1)()','contagem','soma(titulo)','soma(nada)','2**9','open("x")','[1]','a if b else c','soma(horas,1)'):
    try:M.compile_(bad,C);raise SystemExit('aceitou '+bad)
    except HTTPException as e:assert e.status_code==422
D=dict(title='Teste '+t,header='Interno (A)',footer='Rodapé',landscape=False,blocks=[dict(title='Por prioridade',source='chamados',join='prazos',dims=['prioridade'],measures=[m('Chamados','contagem()'),m('Violação (%)',"100*contar_se(violado,'sim')/preenchidos(violado)")],chart='barras'),dict(title='Por responsável',source='chamados',dims=['responsavel'],pivot='situacao',measures=[m('Chamados','contagem()')])])
no(422,'repetiria','preview','Lia',definition=dict(D,blocks=[dict(D['blocks'][0],source='execucoes',join='defeitos',dims=['situacao'],measures=[m('n','contagem()')])]));no(422,'Fonte','preview','Lia',definition=dict(D,blocks=[dict(source='admin_log; DROP',measures=[m('n','contagem()')])]));go('preview','Lia',definition=D)
# Totais conferidos direto nos chamados, sem usar o construtor.
raw=W(lambda x:list(x.items('chamado','Central de atendimento').values()));r=W(lambda x:M.run(x,M.clean(D)['blocks'][0]));assert r['total'][1]==len(raw)==sum(q[1] for q in r['rows']);from collections import Counter;assert {q[0]:q[1] for q in r['rows']}==dict(Counter(q['priority'] for q in raw))
# Restrito: QA só vê os próprios chamados; pessoa mascarada para Engenharia, inclusive em filtro.
own=W(lambda x:M.run(x,M.clean(D)['blocks'][0]),'Carla');assert own['total'][1]==sum(q['requester']=='Carla' for q in raw)<len(raw);e=W(lambda x:M.run(x,M.clean(D)['blocks'][1]),'Rui');assert [q[0] for q in e['rows']]==['restrito'];fl=dict(D['blocks'][1],dims=[],pivot='',filters=[dict(col='responsavel',op='igual',value='Davi')]);assert W(lambda x:M.run(x,M.clean(dict(D,blocks=[fl]))['blocks'][0]),'Rui')['sample']==0<W(lambda x:M.run(x,M.clean(dict(D,blocks=[fl]))['blocks'][0]))['sample']
# Ciclo: autor não aprova, versão é imutável, volta para a anterior.
i=go('save_report','Lia',definition=D)['id'];no(403,'não publicado','show','Rui',id=i);K=go('submit','Lia',id=i)['conferencia'];assert all(k['situacao']=='ok' for k in K) and any('totais' in k['item'] for k in K),K;no(409,'aprovação','publish','Ana',id=i);no(403,'','qa','Lia',id=i,result='aprovar',note='sim');go('qa','Carla',id=i,result='aprovar',note='Confere');go('publish','Ana',id=i);go('show','Rui',id=i)
go('save_report','Lia',id=i,definition=dict(D,title='Teste dois '+t));go('submit','Lia',id=i);go('qa','Carla',id=i,result='aprovar',note='Confere');go('publish','Ana',id=i,version=2);assert go('show','Rui',id=i)['versao']==2;assert go('rollback','Ana',id=i)['publicada']==1 and go('show','Rui',id=i)['versao']==1;c=go('copy_report','Rui',id=i)['id'];assert c!=i
wide=dict(D,blocks=[dict(source='chamados',dims=['chamado','categoria','prioridade','nivel'],measures=[m(str(k),'contagem()') for k in range(8)])]);w=go('save_report','Lia',definition=dict(wide,title='Largo '+t))['id'];go('submit','Lia',id=w);no(409,'legibilidade','qa','Carla',id=w,result='aprovar',note='sim')
# Exportações iguais ao cálculo da tela.
X=lambda fmt,who='Davi':base64.b64decode(go('export',who,id=i,format=fmt)['content']);rows=list(csv.reader(io.StringIO(X('CSV').decode('utf-8-sig'))));assert [q[:len(r['columns'])] for q in rows[2:2+len(r['rows'])]]==[[*map(lambda v:'' if v is None else str(v),q)] for q in r['rows']],rows[:4]
z=zipfile.ZipFile(io.BytesIO(X('XLSX')));sheet=z.read('xl/worksheets/sheet1.xml').decode();assert [float(v) for v in re.findall(r'<v>([^<]+)</v>',sheet)][:-len(r['total'])+1]==[float(v) for q in r['rows'] for v in q if type(v) in (int,float)]
pdf=X('PDF');text=''.join(zlib.decompress(s).decode('latin-1') for s in re.findall(rb'stream\n(.*?)\nendstream',pdf,re.S));assert pdf[:5]==b'%PDF-' and pdf.endswith(b'%%EOF');said=[a.encode('latin-1').decode('cp1252').replace('\\(','(').replace('\\)',')') for a in re.findall(r'Td \((.*)\) Tj',text)];assert all(pdf113.num(v) in said for q in r['rows'] for v in q),said[:30];assert 'Interno (A)' in said and any(s.startswith('Página 1 de') for s in said);open('/tmp/r113.pdf','wb').write(pdf)
# PDF sem cortes: textos longos, muitas linhas e muitas colunas ficam dentro da margem e nenhum caractere some.
for land in (False,True):
    d=pdf113.Doc('Título '*8,'C'*200,'R'*300,True,land);d.para('Título '*20,16,True);big=[['Palavra '*12,'X'*90+str(k),k*1.5,None,'§'*30] for k in range(120)];d.table(['Nome','Código sem espaço','Valor','Vazio','Outro'],big,['Total','','9',None,'']);d.bars([('Rótulo muito longo para a coluna '*3,k) for k in range(15)]);out=d.bytes();assert len(d.pages)>3 and all(d.m-.5<=a and b<=d.w-d.m+.5 and 20<=y<=d.h-d.m+1 for _,a,y,b,_ in d.boxes),[k for k in d.boxes if k[1]<d.m-.5 or k[3]>d.w-d.m+.5][:3];every=''.join(k[4] for k in d.boxes);assert every.count('X')==90*120 and every.count('§')==30*120
    heads={p for p,_,_,_,s in d.boxes if s=='Nome'};assert len(heads)>=len(d.pages)-1
# Distribuição: quem perdeu acesso não recebe nem baixa o que já estava pronto.
no(403,'','schedule','Lia',id=i,to=['Rui']);a=go('schedule','Ana',id=i,to=['Rui','Carla'],every='semanal',format='CSV')['id'];q=go('deliver','Davi',id=a)['entregas'];assert {(k['pessoa'],k['situacao']) for k in q}=={('Rui','Disponível'),('Carla','Disponível')};E=lambda who:[k for k in W(lambda x:list(x.items('entrega').values())) if k['schedule']==a and k['to']==who][-1];assert b'restrito' in base64.b64decode(go('receive','Rui',id=E('Rui')['id'])['content']);no(404,'','receive','Lia',id=E('Rui')['id']);assert go('deliver','Davi',id=a)['entregas']=='Nada vencido'
def block(v):
    with evo.connect() as db:c=db.cursor(row_factory=evo.dict_row);backlog.context(c,'Aurora','Ana');c.execute('UPDATE principals SET blocked=%s WHERE person=%s',(v,'Rui'))
old=E('Rui')['id'];block(True)
try:
    q=go('deliver','Davi',id=a,ahead=8*86400)['entregas'];assert {k['pessoa']:k['situacao'] for k in q}=={'Rui':'Recusada','Carla':'Disponível'},q;no(403,'','receive','Rui',id=old)
finally:block(False)
go('unschedule','Ana',id=a)
# Painel: mover, conflito de revisão, detalhamento autorizado, cache por permissão e TV sem pessoas.
p=go('panel_save','Lia',name='Painel '+t,widgets=[dict(report=i,block=0,width=1),dict(report=i,block=1,width=2)])['id'];G=lambda:W(lambda x:dict(x.get('painel',p)));v=G();go('panel_move','Lia',id=p,rev=v['rev'],widget=v['widgets'][1]['id'],to=0);assert G()['widgets'][0]['id']==v['widgets'][1]['id'];no(409,'mudou','panel_move','Lia',id=p,rev=v['rev'],widget=v['widgets'][1]['id'],to=1);no(403,'','panel_move','Rui',id=p,rev=2,widget=v['widgets'][1]['id'],to=1)
see=lambda who,**k:go('list',who,panel=p,**k)['sections'];own=[str(see(q)[0]['widget']['widgets']) for q in ('Davi','Davi')];assert "'cached': True" in own[1];assert "'Davi'" in own[1] and "'Davi'" not in str(see('Rui')[0]['widget']['widgets'])
tv=see('Davi',tv=True);people=[n for n in W(lambda x:list(backlog.people.names('Aurora'))) if n!='Agente'];assert len(tv)==1 and not any(repr(n) in str(tv) for n in people) and not any(q['title'] in str(tv) for q in raw) and 'restrito' in str(tv)
k=r['rows'][0][0];d=go('drill','Rui',id=i,block=0,group=[k]);assert d['linhas']==r['rows'][0][1] and all(q['Responsável']=='restrito' for q in d['registros']);assert go('drill','Lia',id=i,block=0,group=[k])['linhas']<=d['linhas']
# Modelos prontos: criados em revisão, aprovados por QA e publicados.
go('models','Lia')
for r_ in W(lambda x:[dict(q) for q in x.items('relatorio').values() if q['name'] in [k['title'] for k in M.MODELS]]):
    if not r_['live']:go('qa','Carla',id=r_['id'],result='aprovar',note='Conferido com amostra');go('publish','Ana',id=r_['id'])
    for q in M.FORMAT:go('export','Davi',id=r_['id'],format=q)
assert go('list','Eva','Boreal')['title']==M.AREA;no(404,'','show','Eva','Boreal',id=i);print('bi113 OK')
