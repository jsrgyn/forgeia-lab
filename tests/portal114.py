"""Etapa 114 · solicitação de ponta a ponta até a reabertura, privacidade entre solicitantes e pesquisa única."""
import base64,uuid
import evo,portal114 as M,support89 as sup,sla102,glpi101
go,no=caller(M.AREA);t=uuid.uuid4().hex[:6];S=lambda op,w,**k:go(op,w,area_=sup.AREA,**k);W=lambda f,w='Davi':evo.within('Aurora',w,M.AREA,f);b=lambda v:base64.b64encode(v).decode();S('setup','Davi')
N=dict(kind='Demanda',title='Exportar pedidos '+t,text='Preciso exportar pedidos por período',need='Planilha com totais',key='k'+t)
no(422,'resultado esperado','ask','Lia',**dict(N,need=''));a=go('ask','Lia',**N);i=a['id'];r=go('ask','Lia',**N);assert r['repetida'] and r['id']==i;assert go('ask','Carla',**N)['id']!=i   # a chave é de cada pessoa
f=go('attach','Lia',id=i,file=b(b'pedido;valor\n1;10\n'),file_name='pedidos.csv')['id'];assert go('attach','Lia',id=i,file=b(b'pedido;valor\n1;10\n'),file_name='pedidos.csv')['repetido']
no(422,'corresponde','attach','Lia',id=i,file=b(b'MZ executavel'),file_name='foto.png');no(422,'Aceita','attach','Lia',id=i,file=b(b'x'),file_name='a.exe');no(422,'Aceita','attach','Lia',id=i,file=b(b'x'),file_name='../a.txt');no(413,'','attach','Lia',id=i,file=b(b'a'*400001),file_name='a.txt')
# Equipe pergunta, anota e anexa internamente. Quem pediu vê só a parte pública.
S('note','Davi',id=i,visibility='Interna',text='Segredo interno '+t);h=go('attach','Davi',id=i,file=b(b'analise'),file_name='analise.txt');assert h['interno'];go('question','Davi',id=i,text='Qual período?');no(403,'','question','Lia',id=i,text='Qual?!')
me=lambda w='Lia':str(go('list',w));V=me();assert 'Qual período?' in V and 'aguarda sua resposta' in V and '1 novidade' in V and 'Segredo interno' not in V and 'analise.txt' not in V;no(404,'','download','Lia',id=i,file=h['id']);assert base64.b64decode(go('download','Davi',id=i,file=f)['content']).startswith(b'pedido');assert 'pedidos.csv' in str(go('list','Davi'))
go('answer','Lia',id=i,text='Dezembro');go('read','Lia',id=i);assert 'novidade(s)' not in str([c for s in go('list','Lia')['sections'] for c in s['cards'] if t in c['title']])
# Outra pessoa que também pede serviços não vê nada, nem que existe.
for op,k in (('attach',dict(file=b(b'x'),file_name='a.txt')),('answer',dict(text='oi oi')),('read',{}),('confirm',{}),('reopen',dict(reason='quero ver')),('rate',dict(score=5,consent=True))):no(404,'indisponível',op,'Carla',id=i,**k)
no(404,'','download','Carla',id=i,file=f);o=me('Carla');assert 'pedidos.csv' not in o and 'Segredo' not in o and 'Qual período?' not in o;no(404,'','download','Eva',p='Boreal',id=i,file=f)
# Resolver, confirmar, reabrir e confirmar de novo: a pesquisa sai uma vez.
no(409,'','confirm','Lia',id=i);S('resolve','Davi',id=i,text='Exportação liberada no menu');no(403,'','confirm','Davi',id=i);assert go('confirm','Lia',id=i)['pesquisa']=='convite registrado';go('reopen','Lia',id=i,reason='Faltou o total');assert W(lambda x:x.get('chamado',i,sup.AREA))['status']=='Em atendimento';S('resolve','Davi',id=i,text='Total incluído na planilha');assert go('confirm','Lia',id=i)['pesquisa']=='já enviada antes'
assert sum(a['subject']==i and 'Avalie' in a['text'] for a in W(lambda x:list(x.items('aviso',sla102.AREA).values())))==1;no(409,'consentimento','rate','Lia',id=i,score=5);go('rate','Lia',id=i,score=4,consent=True);no(409,'Já avaliado','rate','Lia',id=i,score=1,consent=True)
# Artigo aprovado aparece sem a causa interna; rascunho não aparece.
def art(x):
    for s,n in (('Aprovado','Pronto'),('Em revisão','Rascunho')):x.save('artigo',dict(problem='x',title=f'{n} zebra{t} importação',text=f'Sintoma: zebra{t} para\n\nCausa: interna{t}\n\nComo contornar: repetir',state=s),'ensaio',glpi101.AREA)
W(art);q=str(go('search','Lia',query=f'zebra{t} importação'));assert 'Pronto' in q and 'Rascunho' not in q and 'interna'+t not in q
W(lambda x:[x.save('artigo',dict(a,state='Devolvido'),'encerrar ensaio',glpi101.AREA) for a in list(x.items('artigo',glpi101.AREA).values()) if 'zebra'+t in a['title']]);go('remove','Lia',id=i,file=f);no(404,'','download','Davi',id=i,file=f);assert W(lambda x:x.c.execute('SELECT count(*) n FROM conteudo107 WHERE id=%s',(f,)).fetchone()['n'])==0;go('list','Eva','Boreal');print('portal114 OK')
