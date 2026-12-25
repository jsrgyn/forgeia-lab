"""Etapa 117 · Fluxo C: comparação de agentes → custos → relatório → exportação, com os mesmos números em cada passagem."""
import base64,csv,io,re,time,uuid,zipfile
import evo,comp106 as M,aval105,obs103,fin112,bi113,motor103 as E
go,no=caller(M.AREA);A,O,F,B=aval105.AREA,obs103.AREA,fin112.AREA,bi113.AREA;t=uuid.uuid4().hex[:6];W=lambda f,w='Davi',a=B:evo.within('Aurora',w,a,f);m=bi113.m;t0=time.perf_counter()
s=go('suite','Carla',area_=A,name='Fluxo C '+t)['id'];go('suite_review','Rui',area_=A,id=s,result='aprovar')
for k,v in (('local-extrativo-p',1),('local-extrativo-g',3)):go('outage','Davi',model=k,down=False);go('profile','Rui',model=k,max_class='Interna');go('profile_decide','Davi',id=k,result='habilitar');go('tariff','Davi',area_=O,model=k,input=v,output=10,currency='BRL',source='Tarifa inventada para ensaio')
# 1. Mesmos casos para os dois; só qualidade medida escolhe.
since=time.time();r=go('compare','Rui',suite=s,models=['local-extrativo-p','local-extrativo-g']);assert 'Sem vencedor' in r['conclusao'];Q={(k['modelo'],k['tarefa']):k['qualidade'] for k in r['resultado']};assert Q['local-extrativo-p','complexa']=='0/4' and Q['local-extrativo-g','complexa']=='4/4';print('01 comparação:',Q)
# 2. Custo: a soma das requisições é a mesma da razão financeira, sem contar duas vezes.
R=W(lambda x:[q for q in x.items('requisicao').values() if since<=q['ts']<time.time() and q['feature']=='avaliação'],a=O);cost=lambda q:q['usage']['custos'].get('BRL',0);total=sum(map(cost,R));I={q['id'] for q in R};L=W(lambda x:[k for k in fin112.ledger(x) if k['id'] in I or since<=k['ts']<time.time() and k['kind']=='avaliação'],a=F);led=sum(k['money'].get('BRL',0) for k in L);assert len(R)==len(L)==32 and total>0 and abs(led-total)<1e-6,(len(R),total,led);print(f'02 custo: BRL {total:.6f} em {len(R)} requisições; razão igual')
# 3. Relatório com revisão de QA e publicação pelo Produto.
D=dict(title='Agentes e custo '+t,header='Uso interno',footer='Dados do laboratório',landscape=False,blocks=[dict(title='Por modelo',source='requisicoes',dims=['modelo'],measures=[m('Requisições','contagem()'),m('Custo (BRL)','soma(custo_brl)'),m('Latência média','media(latencia_ms)')])])
i=go('save_report','Lia',area_=B,definition=D)['id'];K=go('submit','Lia',area_=B,id=i)['conferencia'];assert all(k['situacao']=='ok' for k in K),K;no(403,'','qa','Lia',area_=B,id=i,result='aprovar',note='eu mesma');go('qa','Carla',area_=B,id=i,result='aprovar',note='Confere');go('publish','Ana',area_=B,id=i);print('03 relatório: revisado por QA e publicado pelo Produto')
# 4. Exportações iguais ao que a tela calcula.
raw=W(lambda x:list(x.items('requisicao',O).values()));T=W(lambda x:bi113.run(x,bi113.clean(D)['blocks'][0]));N={q[0]:q for q in T['rows']}
for k in ('local-extrativo-p','local-extrativo-g'):
    mine=[q for q in raw if q['model']==k];assert N[k][1]==len(mine),(k,N[k],len(mine))
X=lambda f:base64.b64decode(go('export','Davi',area_=B,id=i,format=f)['content']);rows=list(csv.reader(io.StringIO(X('CSV').decode('utf-8-sig'))));assert [q[:len(T['columns'])] for q in rows[2:2+len(T['rows'])]]==[['' if v is None else str(v) for v in q] for q in T['rows']]
z=zipfile.ZipFile(io.BytesIO(X('XLSX')));assert str(N['local-extrativo-g'][1]) in re.findall(r'<v>([^<]+)</v>',z.read('xl/worksheets/sheet1.xml').decode());assert X('PDF')[:5]==b'%PDF-';print('04 exportação: CSV, XLSX e PDF com os totais da tela')
no(404,'','export','Eva','Boreal',area_=B,id=i,format='CSV');print(f'fluxoC117 OK em {time.perf_counter()-t0:.1f} s')
