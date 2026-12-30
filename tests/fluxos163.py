"""Etapa 163 · o fluxo inteiro contra o servidor de contrato, com todos os serviços parados e religados em cada ponto gravado, e uma espera de cinco dias que atravessa a troca dos contêineres. Sem serviço real.
Uso: . ./engine.sh; python3 -B tests/fluxos163.py <instância de homologação ou de produção>"""
import json,sys,time
sys.path.insert(0,'tests')
import equipe_base
from equipe_base import *
# A base confere homologação; esta prova também corre em produção descartável, com o mesmo servidor de contrato.
src=(equipe_base.ROOT/'tests/motor154.py').read_text();src=src[:src.index("casos=['ok'")].replace('sys.argv[1]',repr(sys.argv[1])).replace("assert t.env=='staging'","assert t.env in ('staging','production')");g=dict(__name__='base');exec(src,g)
t,ok,ate,fim=(g[k] for k in ('t','ok','ate','fim'));q=t.sql;inicio=time.time()
APOIO=AJUDA+r'''
import corridas,fluxo,fluxos,partidas
from datetime import timedelta
EQ,FL='Equipes de agentes','Fluxos'
W=lambda fn,who=OWNER:evo.within(F,who,FL,fn)
contem=lambda v:dict(texto='contém '+v,confere='regra',regra='contem',valor=v)
diz=lambda n,v:f'RT{n}'+json.dumps(dict(diz=dict(entrega=v)),ensure_ascii=False)+'RT'
def cria(d):q=fluxo.canonica(d);i=op('salvar',FL,F=F,yaml=fluxo.texto(q))['id'];op('publicar',FL,F=F,id=i,base=1);return i
def aprova_(i,k):
    def quem(x):r=corridas.linha(x,i);s=next(s for s in corridas.etapas(x,i) if s['no']==k);return corridas.quem(x,r,corridas.nos(r)[k],s['pedido']),s['versao']
    L,v=W(quem);assert L,'ninguém pode decidir';W(lambda x:corridas.responde(x.c,x.org,x.project,L[0],i,k,v,'aprovar','Conferido'),L[0]);return L[0]
ini=lambda *g:dict(id='inicio',tipo='inicio',nome='Início',gatilhos=list(g) or ['manual'])
'''
def caixas():return [n for n in t.docker('ps','-a','--format','{{.Names}}').split() if n.startswith(t.project+'-') and n not in (r.TEST,r.DESK,r.box('saida'))]
def religa():
    """Para tudo de uma vez e liga de novo: banco, API, executor, portal, cofre e oficina."""
    C=[n for n in caixas() if t.docker('inspect',n,'--format','{{.State.Running}}')=='true'];t.docker('stop','-t','2',*C);assert not [n for n in C if t.docker('inspect',n,'--format','{{.State.Running}}')=='true'];db=t.project+'-db-1';t.docker('start',db);saude(db);t.docker('start',*[n for n in C if n!=db]);saude(t.project+'-api-1')
def saude(n):
    for _ in range(160):
        if t.docker('inspect',n,'--format','{{.State.Health.Status}}')=='healthy':return
        time.sleep(.5)
    raise AssertionError(n+' não voltou')
with Rede(t,['roteiro']) as r:
    d=fabrica(g,r,['Análise','Revisão']);F,ag,P=d['F'],d['ag'],d['P'];ate('D01',fim)
    dentro=lambda c:g['dentro'](APOIO+c);dado=lambda out:json.loads(out.split('X ',1)[1])
    Z=dado(dentro(f'ag={ag!r}\n'+r'''
for f in ('gravar_arquivo','executar_codigo'):op('liberar','Ferramentas dos agentes',F=F,ferramenta=f)
ed(ag,name='Agente Um',tools=['gravar_arquivo','executar_codigo']);org=tx(lambda c:c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],F,OWNER)
AG=[equipes.formato.canonica(dict(versao=1,nome='x1',agentes=[tx(lambda c:equipes.do_agente(evo.Ctx(c,org,F,OWNER,EQ,{},0,admin.log),roster.roster(c,org,F)[ag],'um'),F,OWNER)]))['agentes'][0]]
tf=lambda n,**k:dict(apelido=n,nome=n.capitalize(),descricao='Escreva '+n+' sobre o prazo do pedido sem estoque: {caso}. '+diz(0,n+' com prazo'),agente='um',saida=dict(itens=[contem('prazo')]),**k)
E=op('importar',EQ,F=F,yaml=formato.texto(formato.canonica(dict(versao=1,nome='dupla-'+S,entradas=[dict(nome='caso',exemplo='x')],agentes=AG,tarefas=[tf('rascunho'),tf('final',contexto=['rascunho'])]))),reusar=True)['id'];em_uso(E)
Fx=cria(dict(versao=1,nome='completo-'+S,titulo='Compra completa',campos=[dict(nome='assunto',entrada=True),dict(nome='texto'),dict(nome='resumo')],nos=[ini(),
 dict(id='triar',tipo='roteador',nome='Triar',depois=['inicio'],agente=ag,le=['assunto'],pergunta='De que trata o prazo do pedido sem estoque? '+'RT0'+json.dumps(dict(diz=dict(entrega=dict(rota='compra',motivo='Fala de comprar'))))+'RT',rotas=[dict(nome='compra',descricao='Pedido de compra'),dict(nome='duvida',descricao='Pergunta')]),
 dict(id='dividir',tipo='divisao',nome='Dividir',depois=['triar:compra']),dict(id='escrever',tipo='equipe',nome='Escrever',depois=['dividir'],equipe='dupla-'+S,entradas=[dict(nome='caso',campo='assunto')],escreve=['texto']),dict(id='contar',tipo='ferramenta',nome='Contar',depois=['dividir'],agente=ag,ferramenta='executar_codigo',argumentos=[dict(nome='linguagem',valor='python'),dict(nome='codigo',valor='print(6*7)')],escreve=['resumo']),
 dict(id='juntar',tipo='juncao',nome='Juntar',depois=['escrever','contar']),dict(id='aprovar',tipo='aprovacao',nome='Aprovar',depois=['juntar'],mostra=['texto','resumo']),dict(id='guardar',tipo='ferramenta',nome='Guardar',depois=['aprovar'],agente=ag,ferramenta='gravar_arquivo',argumentos=[dict(nome='caminho',valor='relatorios/final.md'),dict(nome='texto',campo='texto')]),dict(id='outro',tipo='divisao',nome='Outro',depois=['triar:duvida','triar:nenhuma'],quando='qualquer'),dict(id='fim',tipo='fim',nome='Fim',depois=['guardar','outro'],quando='qualquer')],
 casos=[dict(nome='compra',entradas=[dict(nome='assunto',valor='Mesa')],respostas=[dict(no='triar',rota='compra')],passa_por=['guardar','fim'],nao_passa=['outro'])]))
Es=cria(dict(versao=1,nome='espera-'+S,campos=[dict(nome='pedido',entrada=True),dict(nome='n',tipo='numero')],nos=[ini(),dict(id='conta',tipo='calculo',nome='Conta',depois=['inicio'],contas=[dict(campo='n',conta='tamanho(pedido) * 2')]),dict(id='cinco',tipo='espera',nome='Cinco dias',depois=['conta'],dias=5),dict(id='fim',tipo='fim',nome='Fim',depois=['cinco'])],casos=[dict(nome='c',entradas=[dict(nome='pedido',valor='abc')],passa_por=['cinco','fim'])]))
b=op('comecar',FL,F=F,id=Es,e_pedido='abcde')['id'];a=op('comecar',FL,F=F,id=Fx,e_assunto='Comprar uma mesa no prazo')['id'];print('X',json.dumps(dict(a=a,b=b,Fx=Fx,Es=Es)))'''))
    a,b=Z['a'],Z['b'];pts=lambda:json.loads(q(f"select coalesce(json_agg(no order by n),'[]') from flow_points where run={a}"));st=lambda i:dict(json.loads(q(f"select json_object_agg(no,estado) from flow_steps where run={i}")));estado=lambda i:q(f'select estado from flow_runs where id={i}')
    # Trava de ensaio, só neste banco descartável: cada transação que grava ponto deixa a corrida pausada, para nenhum ponto passar sem a parada.
    q(f"""create or replace function ensaio_para() returns trigger language plpgsql security definer as $f$ begin update flow_runs set estado='Pausada' where id=new.run and estado='Executando'; return null; end $f$;
      drop trigger if exists ensaio_para on flow_points;create constraint trigger ensaio_para after insert on flow_points deferrable initially deferred for each row when (new.run={a}) execute function ensaio_para()""")
    vistos=0;paradas=[];quem='';end=time.time()+900;rodando=lambda:q(f"select count(*) from flow_steps where run={a} and info->'tool'->>'estado'='rodando' and estado='Trabalhando'")!='0'
    while estado(a) in ('Executando','Pausada'):
        assert time.time()<end,(pts(),st(a));p=pts()
        if len(p)>vistos:
            # A queda no meio da chamada tem prova própria em fluxos163b_sim; aqui a chamada curta termina e a parada vem logo depois.
            for _ in range(20):
                if not rodando():break
                time.sleep(.25)
            paradas.append('+'.join(p[vistos:]));vistos=len(p);religa();q(f"update flow_runs set estado='Executando' where id={a} and estado='Pausada'");continue
        if st(a)['aprovar']=='Pessoa' and not quem:
            religa();quem=dentro(f"print('X',json.dumps(aprova_({a},'aprovar')))").split('X ',1)[1];continue
        time.sleep(.25)
    q('drop trigger ensaio_para on flow_points;drop function ensaio_para()')
    R=json.loads(q(f'select to_jsonb(x) from flow_runs x where id={a}'));S_=st(a);assert R['estado']=='Concluída' and R['dados']['texto']['valor']=='final com prazo' and '42' in R['dados']['resumo']['valor'] and S_['outro']=='Pulada',(R['motivo'],R['dados'],S_,q(f"select json_agg(info) from flow_steps where run={a} and estado='Falhou'"))
    p=pts();assert len(p)==len(set(p))==9 and [k for g_ in paradas for k in g_.split('+')]==p[:len('+'.join(paradas).split('+'))] and p[len('+'.join(paradas).split('+')):] in (['guardar','fim'],['fim'],[]),(p,paradas)
    code=R['code'];part=q(f"select count(*) from team_runs where origem->>'corrida'='{code}' and origem->>'no'='escrever'");arq=q(f"select count(*) from files where origem->>'area'='{code}/guardar'");feitas=q(f"select count(*) from flow_events where run={a} and tipo='ferramenta começou'");corpo=[c for c in corpos(r) if 'Escreva' in json.dumps(c,ensure_ascii=False)];ent=q(f"select count(*) from team_tasks x join team_runs t on t.id=x.run where t.origem->>'corrida'='{code}' and x.estado='Concluída'")
    assert part=='1' and arq=='1' and feitas in ('1','2') and q(f"select count(*) from flow_events where run={a} and tipo='etapa concluída' and no in ('contar','guardar','escrever')")=='3',(part,arq,feitas);ok(f'{t.env}: roteador por modelo, divisão, equipe, ferramenta, junção e aprovação concluíram com {len(paradas)+1} paradas de todos os serviços ({", ".join(paradas)}); uma partida, {ent} tarefas, cada ferramenta usada uma vez, um arquivo')
    H=dado(dentro(f"h=op('historia',FL,F=F,id={a});print('X',json.dumps(dict(h=h,t=corridas.relato(h)),default=str))"));assert H['h']['decidiu'][0]['caminho']=='compra' and 'Fala de comprar' in json.dumps(H,ensure_ascii=False) and H['h']['aprovou'] and 'contrato-1' in json.dumps(H,ensure_ascii=False) and 'USD' in json.dumps(H['h']['custo']),H['h'];ok('A história diz o que entrou, o que decidiu o caminho, quem aprovou, o modelo e o custo')
    antes=q(f'select dados::text from flow_runs where id={b}')
# Troca dos contêineres, como numa atualização: os de antes saem e outros nascem sobre o mesmo volume.
velho=t.docker('inspect',t.project+'-api-1','--format','{{.Id}}');dentro(f"""
def fn(x):f=fluxos.fluxos(x)[{Z['Es']!r}];q=dict(f['spec'],nos=[dict(n,dias=1) if n['id']=='cinco' else n for n in f['spec']['nos']]);return q
q2=W(fn);op('salvar',FL,F=F,id={Z['Es']!r},base=1,desenho=q2);op('publicar',FL,F=F,id={Z['Es']!r},base=2)""")
t.docker('rm','-f',*[t.project+f'-{s}-1' for s in ('api','worker','web')]);code,out=t.plain('subir',t.name);assert not code,out[-1500:];assert t.docker('inspect',t.project+'-api-1','--format','{{.Id}}')!=velho
Y=dado(dentro(f"""
i={b}
def olha(x):return corridas.linha(x,i)
r=W(olha);h=r['created'];W(lambda x:corridas.passo(x,i,h+timedelta(days=4,hours=23)));r1=W(olha);W(lambda x:corridas.passo(x,i,h+timedelta(days=5,minutes=2)));r2=W(olha)
print('X',json.dumps(dict(v=r['fixo']['versao'],e1=r1['estado'],e2=r2['estado'],d=r2['dados'])))"""))
assert Y['v']==1 and Y['e1']=='Executando' and Y['e2']=='Concluída' and Y['d']==json.loads(antes) and Y['d']['n']['valor']==10,Y
ok('Espera de cinco dias atravessou a troca dos contêineres e a publicação de outra versão: continuou na versão 1, com o mesmo estado')
print(f'fluxos163 OK em {t.env} · {time.time()-inicio:.0f} s')
