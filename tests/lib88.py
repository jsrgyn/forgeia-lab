"""Apoio dos testes das etapas 88+: chamada por área e recusa esperada."""
import evo
from fastapi import HTTPException
def caller(area,project='Aurora'):
    def go(op='list',who='Ana',p=project,area_=area,**k):return evo.call(p,who,area_,op,k)
    def no(code_,text_,op,who='Ana',p=project,area_=area,**k):
        try:go(op,who,p,area_,**k)
        except HTTPException as e:
            assert e.status_code==code_ and text_ in str(e.detail),(e.status_code,e.detail);return str(e.detail)
        raise AssertionError('esperava recusa: '+text_)
    return go,no
def em_uso(ident,who='Ana',project='Aurora'):
    """Põe a versão atual de uma equipe em uso sem a execução de teste, para provar outra coisa."""
    def fn(x):e=x.get('equipe',ident);return x.save('equipe',dict(e,estado='Ativa',ativo={k:e[k] for k in ('version','spec','agentes','hash','nome')}),'ativar equipe')
    return evo.within(project,who,'Equipes de agentes',fn)
def pack(number,count):
    """Instala o pacote, confere os gabaritos contra os gatilhos e exige nota 100 de cada persona."""
    import personas88
    go,_=caller(personas88.AREA);go('install',pack=number);cat=personas88.catalog(number);assert len(cat)==count,len(cat)
    for a,c in cat.items():
        r=go('exercise',persona=a)
        if r['nota']<100:go('gold_approve','Carla',id=go('gold','Lia',persona=a,scenario=c['scenario'],expected=c['gold'])['id']);r=go('exercise',persona=a)
        assert r['nota']==100,(a,r)
    return cat
# Apoio das provas de fluxo: o mesmo começo para suítes que correm ao mesmo tempo.
CORRIDAS=r'''
S=uuid.uuid4().hex[:5];go,no=caller(fluxos.AREA);ok=lambda t:print('·',t,flush=True);W=lambda fn,who='Ana':evo.within('Aurora',who,corridas.AREA,fn)
run=lambda i:W(lambda x:corridas.linha(x,i));st=lambda i:W(lambda x:{s['no']:s for s in corridas.etapas(x,i)});fatos=lambda i,t=None:[e for e in W(lambda x:corridas.eventos(x,i)) if not t or e['tipo']==t];pts=lambda i:[p['no']+(':'+p['resultado']['rota'] if p['resultado']['rota'] else '') for p in W(lambda x:corridas.pontos(x,i))]
def ate(i,cond,s=60):
    end=time.time()+s
    while time.time()<end:
        r=run(i);T=st(i)
        if cond(r,T):return r
        if r['estado'] in ('Parada','Cancelada','Recusada'):break
        time.sleep(.4)
    raise AssertionError((r['estado'],r['motivo'],{k:(t['estado'],t['info']) for k,t in T.items()}))
fim=lambda i,s=80:ate(i,lambda r,T:r['estado']=='Concluída',s);espera=lambda i,k:ate(i,lambda r,T:T[k]['estado']=='Pessoa')
def decide(i,k,como='aprovar',quem='Davi',texto='Conferido'):s=st(i)[k];return W(lambda x:corridas.responde(x.c,x.org,x.project,quem,i,k,s['versao'],como,texto),quem)
def mao(i,hora=None,cai=False):
    """Um passo dado por este teste. Entre os passos a corrida fica pausada para o executor da simulação, que não conhece as ferramentas daqui."""
    def fn(x):
        x.c.execute("UPDATE flow_runs SET estado='Executando' WHERE id=%s AND estado='Pausada'",(i,));r=corridas.passo(x,i,hora)
        if r['estado']=='Executando':x.c.execute("UPDATE flow_runs SET estado='Pausada' WHERE id=%s",(i,))
        if cai:x.after.clear()      # caiu depois de gravar e antes de chamar
    W(fn);return st(i)
def segura(i):W(lambda x:x.c.execute("UPDATE flow_runs SET estado='Pausada' WHERE id=%s AND estado='Executando'",(i,)))
def cria(q,publica=True,**k):
    q=fluxo.canonica(q);r=go('salvar',yaml=fluxo.texto(q));f=dict(id=r['id'],q=q)
    if publica:go('publicar',id=r['id'],base=1)
    return f
comeca=lambda f,**k:go('comecar',id=f['id'],**{'e_'+a:b for a,b in k.items()})['id'];A=lambda d,r='':dict(nome=d,valor=r)
R=W(lambda x:[r for r in roster.roster(x.c,x.org,x.project).values() if r['status']=='Ativo' and r['validated']]);livre=[r for r in R if not r['tools']];ana=livre[0]['id'];FE='Ferramentas dos agentes'
ini=dict(id='inicio',tipo='inicio',nome='Início',gatilhos=['manual','api','demanda']);end=lambda *d,**k:dict(id='fim',tipo='fim',nome='Fim',depois=list(d),**k)
go('liberar',area_=FE,ferramenta='executar_codigo');go('liberar',area_=FE,ferramenta='calcular');go('liberar',area_=FE,ferramenta='gravar_arquivo');ag=lambda op,**k:go(op,area_='Pessoas e agentes',**k)
bot=next((r for r in R if {'executar_codigo','calcular','gravar_arquivo'}<=set(r['tools'])),None)
if not bot:
    b=next(r for r in R if r['function']=='Documentador' and r['name'].endswith('agente') and not r['next'] and not r['tools']);ag('edit',id=b['id'],tools=sorted({*b['tools'],'executar_codigo','calcular','gravar_arquivo'}));ag('activate',id=b['id'],conferir=True);bot=W(lambda x:roster.roster(x.c,x.org,x.project)[b['id']])
B=bot['id']
'''
