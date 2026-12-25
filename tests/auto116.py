"""Etapa 116 · quatro níveis de autonomia, negação por padrão, limite diário, exceção temporária e aprovação humana que política não dispensa."""
import time,uuid
import evo,gov116 as M,support89 as sup,chat110,obs103
go,no=caller(M.AREA);t=uuid.uuid4().hex[:6];W=lambda f,w='Davi':evo.within('Aurora',w,M.AREA,f)
room=go('create','Rui',area_=chat110.AREA,name='Autonomia '+t,kind='Direta',people=['Davi'],demand='D01')['id']
# ---------- 3. Autonomia ----------
dec=lambda a,k='Interna',ag='',s='':W(lambda x:M.decide(x,a,k,ag,s));bot='bot'+t;assert dec('abrir chamado','Interna',bot)['nivel']==M.LEVELS[0] and 'negado por padrão' in dec('abrir chamado','Interna',bot)['motivos'][0]
def rule(level,who='Rui',**k):i=go('policy',who,name=level+' '+t,level=level,agent=bot,**k)['id'];no(403,'','policy_decide',who,id=i,result='aprovar',note='autoria');go('policy_decide','Ana' if who!='Ana' else 'Davi',id=i,result='aprovar',note='revisada');return i
det=lambda n:dict(title=f'Pedido {n} {t}',text='Tela trava ao gravar '+t,impact='Baixa',urgency='Baixa');Q=lambda n,a='abrir chamado',who='Lia',**k:go('request',who,**dict(dict(action=a,agent=bot,details=det(n),key=f'{n}-{t}'),**k));made=lambda n:W(lambda x:sum(q['title']==f'Pedido {n} {t}' for q in x.items('chamado',sup.AREA).values()))
assert Q('zero')['situacao']=='Registrado' and made('zero')==0;sim=go('simulate','Rui',action='abrir chamado',agent=bot,level=M.LEVELS[3]);assert sim['combinacoes']==20,sim
auto=rule(M.LEVELS[3],action='abrir chamado',daily=2);r=Q('um');assert r['resultado']['situacao']=='Executado' and made('um')==1,r;assert Q('um')['repetido'] and made('um')==1;Q('dois');r=Q('tres');assert r['nivel']==M.LEVELS[2] and 'Limite diário' in r['motivos'][0] and made('tres')==0
no(403,'','approve','Lia',id=r['id'],result='aprovar',note='eu mesma');go('approve','Carla',id=r['id'],result='aprovar',note='conferido');assert made('tres')==1;no(409,'decidido','approve','Carla',id=r['id'],result='aprovar',note='de novo')
less=rule(M.LEVELS[1],action='abrir chamado',sector='Autoria');assert Q('quatro')['situacao']=='Sugerido';assert dec('abrir chamado','Interna',bot,'QA')['nivel']!=M.LEVELS[1]
x=go('except_','Rui',action='abrir chamado',agent=bot,level=M.LEVELS[3],hours=1,reason='Mutirão de ensaio');no(403,'','except_decide','Rui',id=x['id'],result='aprovar',note='eu mesma');go('except_decide','Ana',id=x['id'],result='aprovar',note='por uma hora');assert dec('abrir chamado','Interna',bot,'Autoria')['exception']==x['id'];W(lambda y:y.save('excecao',dict(y.get('excecao',x['id']),until=time.time()-1),'relógio do ensaio'));assert dec('abrir chamado','Interna',bot,'Autoria')['nivel']==M.LEVELS[1]
# Risco alto e dado sensível nunca passam sem pessoa, nem com política ou exceção automática.
rule(M.LEVELS[3],action='publicar relatório');assert dec('publicar relatório','Interna',bot)['nivel']==M.LEVELS[2] and dec('abrir chamado','Sensível',bot,'QA')['nivel']==M.LEVELS[2]
# Agente do chat obedece: política "sugerir" impede a resposta automática.
go('agent','Rui',area_=chat110.AREA,room=room,handle=bot,skills=['analisar'],human='Davi');cala=rule(M.LEVELS[1],action='responder pergunta');go('post','Rui',area_=chat110.AREA,room=room,text='@'+bot+' qual o prazo de backup?');assert W(lambda y:[k for k in y.items('requisicao',obs103.AREA).values() if k['refs'].get('agente')==bot][-1])['http']==423;go('policy_decide','Ana',id=cala,result='encerrar',note='fim do ensaio')
for w,p_ in (('Lia','Aurora'),('Eva','Boreal')):go('list',w,p_)
print('auto116 OK')
