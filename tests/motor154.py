"""Etapa 154 · motor dos agentes contra o servidor de contrato, em instância descartável de homologação. Sem serviço real e sem gasto.
Uso: . ./engine.sh; python3 -B tests/motor154.py <instância>"""
import json,re,subprocess,sys,threading,time
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
from rede150 import Rede
t=Instance(sys.argv[1]);assert t.env=='staging';ok=lambda s:print('·',s,flush=True);W=t.project+'-worker-1'
if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
src=(ROOT/'tests/essencial122.py').read_text();src=src[src.index("INSIDE=r'''")+11:];src=src[:src.index("demand('Autoria','Cadastrar',0,content=T);v=job")].replace("name='Manual de pedidos',agent=ag)","name='Manual de pedidos',agent=ag,sensitivity='Interna')")
base=(ROOT/'tests/provedores150_base.py').read_text()
MAIS=r"""
def ligada(prov,caso,trabalhos,preco=1):
    i=nova(prov,caso,F,who=P['Operações']);aprova(i,F,OWNER);op('liberar',F=F,id=i,modelo='contrato-1',trabalhos=list(trabalhos),contexto=32000,saida=2000,preco_entrada=preco,preco_saida=preco*2,preco_cache=.1,fonte='Tarifa de ensaio')
    if caso in ('ok','teimoso'):assert op('conferir',F=F,id=i)['ok']
    # O provedor respondia quando foi conferido e falha depois, durante o trabalho.
    else:tx(lambda c:admin.log(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],OWNER,CON,'conferir',dict(item=dict(connections.get(c,i),situacao='Verificada'))),F,OWNER)
    return i
modelos=lambda:{m['connection']+'|'+m['profile']:k for k,m in tx(lambda c:model_profiles.records(c),F,OWNER).items()}
"""
SPECIALTIES,TEAMS=json.loads(t.python('import json,agents;print(json.dumps([agents.SPECIALTIES,agents.TEAMS]))'))
def executa(code,prazo=170):return t.python(src.split("demand('Autoria'")[0]+base+MAIS+code,O='Pdonoinstancia',K=json.dumps(r.keys),prazo=prazo)
def dentro(code,prazo=120):
    """Outras chamadas na fábrica já criada."""
    return t.python(base.replace("A,RUI=crew('Fábrica Farol')","")+f"F={F!r};P=json.loads({json.dumps(json.dumps(P))})\nA=F\n"+MAIS+code,O='Pdonoinstancia',K=json.dumps(r.keys),prazo=prazo)
def see(code,spec='Analista'):
    x=t.sql(f"select row_to_json(j) from (select id,state,attempts,audit,result from jobs where project='{F}' and code='{code}' and specialty='{spec}') j");return json.loads(x) if x else None
def ate(code,good,spec='Analista',s=90):
    end=time.time()+s
    while time.time()<end:
        j=see(code,spec)
        if j and good(j):return j
        time.sleep(.3)
    raise AssertionError((code,spec,j and (j['state'],j['audit'][-2:])))
fim=lambda j:j['state'] not in ('fila','executando')
def pede(code,spec='Analista'):
    team=SPECIALTIES[spec];lead=TEAMS[team][0]
    t.sql(f"""insert into jobs(project,code,version,specialty,emergency,priority,requested_by,payload,audit) select project,'{code}',1,'{spec}',false,1,requested_by,
      payload||jsonb_build_object('especialidade','{spec}','setor','{team}','lider','{lead}','demanda',jsonb_build_object('projeto',project,'codigo','{code}','versao',1,'hash',(select event->>'hash' from demand_events where project='{F}' and code='{code}' and version=1))),
      (select jsonb_agg(a) from jsonb_array_elements(audit) a where a ? 'agent') from jobs where project='{F}' and code='D01' and specialty='Analista'""")
def fixa(param,valor):
    who=P['Operações'];t.sql(f"delete from scope_settings where param='{param}'"+(f";insert into scope_settings(org,level,target,param,value,changed_by) select org_id,'Fábrica','','{param}','{json.dumps(valor)}','{who}' from lab_orgs where project='{F}'" if valor is not None else ''))
casos=['ok','saldo','indisponivel','formato','devagar','teimoso','calmo']
with Rede(t,casos) as r:
    try:
        out=executa(r"""
a=ligada('OpenAI','ok',['Análise']);b=ligada('Anthropic','ok',['Raciocínio complexo','Revisão','QA']);c_=ligada('Gemini Developer','ok',['Programação'])
for n in range(1,21):demand('Autoria','Cadastrar',0,code=f'D{n:02}',content=T)
v=job('Autoria');assert v['vagas']['comuns']==6 and 'contrato-1 · OpenAI'==v['engines']['Analista']['name'],v
job('Autoria','solicitar',specialty='Analista');print('DADOS',json.dumps(dict(F=F,P=P,a=a,b=b,c=c_,M=modelos(),H=HEAD)))""")
    except AssertionError as e:print(str(e)[-3000:]);raise SystemExit(1)
    d=json.loads(out.split('DADOS ')[1]);F,P,M=d['F'],d['P'],d['M']
    api=lambda who,**k:t.post('jobs/'+F,dict(dict(code='D01',version=1),**k),d['H'][who]['Cookie'],d['H'][who]['X-CSRF'])
    calls=lambda c:[x for x in r.seen() if x['caso']==c and x['metodo']=='POST']
    # 1 · Cada especialidade, do pedido à entrega.
    ate('D01',fim)
    for s in SPECIALTIES:
        if s!='Analista':pede('D01',s)
    casa={'Análise':'OpenAI','Raciocínio complexo':'Anthropic','Revisão':'Anthropic','QA':'Anthropic','Programação':'Gemini Developer'};import importlib
    TR={'Arquiteto':'Raciocínio complexo','Líder técnico':'Raciocínio complexo','Programador':'Programação','DBA':'Programação','QA':'QA','Acessibilidade':'QA','Revisor de dados':'Revisão'}
    for s in SPECIALTIES:
        j=ate('D01',fim,s,150);assert j['state']=='concluído',(s,j['state'],j['audit'][-2:]);o=j['result']['saida'];m=o['metricas']
        assert casa[TR.get(s,'Análise')] in m['conexao'] and len(m['ferramentas'])==2 and m['voltas']==2 and m['custo'].startswith('USD 0,') or m['custo'].startswith('USD 0.'),(s,m)
        assert len([k for k in o if k not in ('metricas','agente','fontes','recuperacao')])>=2,(s,o)
    st,v,*_=api('Autoria');E=v['equipe'];assert st==200 and len(E)==16 and {x['conexao'].split(' · ')[0] for x in E}=={'OpenAI','Anthropic','Gemini Developer'},E
    n=int(t.sql(f"select count(*) from (select distinct on(registro) info from admin_log where area='Custos e orçamento' and tipo='reserva' order by registro,seq desc) x where info->>'state'='Conciliada' and info->>'project'='{F}' and info->'scope'->>'Execução' is not null"));assert n==32,n
    ok(f'{len(SPECIALTIES)} especialidades do pedido à entrega, com 2 ferramentas, formato fixo e custo lançado ({n} chamadas no razão); equipe com três provedores no relatório')
    assert t.sql(f"select count(*) from jobs where project='{F}' and audit::text like '%nota%'")!='0'
    seen=json.dumps([json.loads(x['corpo']) for x in calls('ok')],ensure_ascii=False);assert all(k in seen for k in ('Responder em português','Validar antes de gravar','Analista da casa','dois dias úteis')) and r.keys['ok'] not in seen;ok('Regras aprovadas, cadastro do agente, demanda e fonte chegam ao modelo')
    # 2 · Tetos.
    def teto(code,param,valor,frase):
        fixa(param,valor);pede(code);j=ate(code,fim);fixa(param,None);e=j['audit'][-1];assert j['state']=='falhas' and frase in e['erro'] and j['attempts']==1,(j['state'],e['erro']);p=e['saida']['parcial'];st,v,*_=api('Autoria',code=code);k=v['jobs'][0];assert k['erro']==e['erro'] and k['parcial']==p and not j['result'];return p,e['erro']
    p,e=teto('D02','voltas',1,'limite de 1 volta(s)');assert len(p['ferramentas'])==2 and p['voltas']==1;ok('Voltas: '+e)
    p,e=teto('D03','gasto',.0051,'teto de USD');assert p['voltas']==1 and p['custo'].startswith('USD');ok('Dinheiro: '+e)
    p,e=teto('D04','chamadas',1,'limite de 1 ferramenta(s)');assert len(p['ferramentas'])==1;ok('Ferramentas: '+e)
    p,e=teto('D05','tokens',1000,'limite de 1000 tokens');ok('Tokens: '+e)
    extra=json.loads(dentro("print('X',json.dumps(dict(dev=ligada('OpenAI','devagar',['Análise'],9),tei=ligada('OpenAI','teimoso',['Análise'],9),cal=ligada('OpenAI','calmo',['Análise'],9),M=modelos())))").split('X ')[1]);M=extra['M'];mod=lambda i,p='Análise':M[i+'|'+p]
    fixa('modelo',mod(extra['dev']));p,e=teto('D06','minutos',.03,'minuto(s) de trabalho');assert any(x['cortado'] for x in calls('devagar'));ok('Tempo: '+e+' O provedor viu o corte.')
    fixa('modelo',mod(extra['tei']));pede('D07');j=ate('D07',fim);e=j['audit'][-1];assert j['state']=='falhas' and 'repetiu três vezes a mesma ferramenta' in e['erro'] and len(calls('teimoso'))==3,(e['erro'],len(calls('teimoso')));ok('Repetição: '+e['erro'])
    # 3 · Worker morto entre duas voltas.
    fixa('modelo',mod(extra['cal']));antes=len(calls('calmo'));q="(select id from jobs where project='%s' and code='D08' and specialty='Analista')"%F
    lock=threading.Thread(target=lambda:t.sql(f"begin;do $$ begin for i in 1..6000 loop exit when exists(select 1 from agent_turns where job={q} and tipo='modelo');perform pg_sleep(.005);end loop;end $$;lock table admin_log in share mode;select pg_sleep(4);commit"));pede('D08');lock.start()
    end=time.time()+40
    while t.sql(f"select count(*) from agent_turns where job={q} and tipo='ferramenta'")!='2' and time.time()<end:time.sleep(.05)
    t.docker('kill',W);lock.join();mid=len(calls('calmo'))-antes;t.docker('start',W);j=ate('D08',fim,s=90);assert j['state']=='concluído',j['audit'][-2:];tot=len(calls('calmo'))-antes
    turns=t.sql(f"select string_agg(tipo,',' order by n) from agent_turns where job={q}");notas=sum('nota' in a for a in j['audit'] if isinstance(a,dict));assert (mid,tot)==(1,2) and turns=='contexto,modelo,ferramenta,ferramenta,modelo' and notas==1 and any('posse expirado' in str(a.get('erro')) for a in j['audit'] if isinstance(a,dict)),(mid,tot,turns,notas)
    ok(f'Worker morto depois da primeira volta: {mid} chamada antes, {tot} no total, {notas} nota; passos: {turns}')
    # 4 · Falha do provedor nunca vira entrega.
    for code,caso,state in (('D09','indisponivel','aguardando'),('D10','formato','aguardando'),('D11','saldo','aguardando')):
        x=json.loads(dentro(f"i=ligada('OpenAI','{caso}',['Análise'],9);print('X',json.dumps(dict(i=i,M=modelos())))").split('X ')[1]);M,r_id=x['M'],x['i'];fixa('modelo',mod(r_id));pede(code);j=ate(code,fim);assert j['state']==state and not j['result'] and mod(r_id)==next(a['modelo_escolhido'] for a in j['audit'] if 'modelo_escolhido' in a),(caso,j['state'],j['audit'][-1]);ok(f"{caso}: {state}. {(j['audit'][-1].get('motivo') or j['audit'][-1].get('erro'))[:150]}")
        if caso=='indisponivel':fora=r_id
    assert t.sql(f"select count(*) from activity_notices where note like 'D11 espera.%sem saldo%'")!='0'
    # 5 · Reserva escolhida pela pessoa.
    fixa('modelo_reserva',mod(d['a']));pede('D12');j=ate('D12',fim);m=j['result']['saida']['metricas'];assert j['state']=='concluído' and m['troca'][0]['para'].startswith('OpenAI · ok') and 'saldo' in m['troca'][0]['motivo'].lower(),m;assert 'saldo' in m['troca'][0]['de'];ok('Reserva, conexão já sem saldo: '+m['troca'][0]['de']+' → '+m['troca'][0]['para']);fixa('modelo',mod(fora));pede('D17');j=ate('D17',fim);m=j['result']['saida']['metricas'];assert j['state']=='concluído' and 'indisponivel' in m['troca'][0]['de'] and 'OpenAI · ok' in m['conexao'] and m['motivo'].startswith('Modelo reserva'),m;st,v,*_=api('Autoria',code='D17');assert v['equipe'][0]['troca'];ok('Reserva, falha no meio do trabalho: '+json.dumps(m['troca'][0],ensure_ascii=False));fixa('modelo_reserva',None);fixa('modelo',None)
    # 6 · Modo verboso: só com permissão e só quando ligado.
    fixa('verboso',True);pede('D13');j=ate('D13',fim);fixa('verboso',None);st,v,*_=api('Produto',code='D13',action='conteudo',id=j['id']);assert st==200 and [x['tipo'] for x in v['conteudo']]==['contexto','modelo','ferramenta','ferramenta','modelo'] and 'Confirmar pedido' in json.dumps(v,ensure_ascii=False) and v['conteudo'][1]['partes']['Resumo do raciocínio']=='O provedor não informou',(st,v)
    st,v,*_=api('Autoria',code='D13',action='conteudo',id=j['id']);assert st==403,(st,v);j=see('D12');st,v,*_=api('Produto',code='D12',action='conteudo',id=j['id']);assert st==404,(st,v)
    t.sql(f"alter table agent_turns disable trigger fixed;update agent_turns set ate=created where job=(select id from jobs where project='{F}' and code='D13' and specialty='Analista');alter table agent_turns enable trigger fixed");t.python("import motor;print(motor.limpa())");assert t.sql(f"select count(*) from agent_turns where guarda is not null and project='{F}' and job in (select id from jobs where code in ('D12','D13'))")=='0';ok('Verboso: conteúdo só para quem gerencia modelo, e apagado no fim do prazo')
    # 7 · Resposta reaproveitada, só quando ligada.
    sem_maos="insert into admin_log(org,actor,area,action,info) select org,actor,area,action,jsonb_set(info,'{item,tools}','%s') from (select * from admin_log where area='IA · Modelos' and info->'item'->>'id'='"+mod(d['a'])+"' order by seq desc limit 1) x"
    area=t.sql("select distinct area from admin_log where info->'item'->>'id'='"+mod(d['a'])+"'");t.sql((sem_maos%'false').replace('IA · Modelos',area));fixa('cache',True);n=len(calls('ok'));pede('D14');ate('D14',fim);assert len(calls('ok'))==n+1;pede('D15');j=ate('D15',fim);m=j['result']['saida']['metricas'];assert len(calls('ok'))==n+1 and 'reaproveitada' in m['cache'] and m['custo']=='zero, veio da resposta guardada',m
    fixa('cache',None);pede('D16');ate('D16',fim);assert len(calls('ok'))==n+2;t.sql((sem_maos%'true').replace('IA · Modelos',area));ok('Cache: pedido igual reaproveitado e avisado; desligado, chama de novo')
    if '-m' in sys.argv:
        # Memória do worker com muitas vagas ocupadas ao mesmo tempo, em conversas lentas.
        mem=lambda:t.docker('stats','--no-stream','--format','{{.MemUsage}}',W).split(' /')[0];zero=mem()
        for n in (6,12,30):
            t.sql(f"insert into instance_settings(key,value,changed_by) values('vagas','{json.dumps(dict(comuns=n,fabrica=n,setor=n,provedor=n))}','Pdonoinstancia') on conflict(key) do update set value=excluded.value");fixa('modelo',mod(extra['dev']))
            if n==6:[pede(c,s) for c in ('D18','D19') for s in SPECIALTIES]
            time.sleep(12);print('· Memória:',t.sql("select count(*) from jobs where state='executando'"),'trabalhos em curso,',mem(),'(parado:',zero+')')
        t.sql("update jobs set state='cancelado',slot=null,token=null,lease=null where state in ('fila','executando');delete from instance_settings where key='vagas'")
    log=subprocess.run(['docker','logs',W],capture_output=True,text=True);assert not any(k in log.stdout+log.stderr for k in r.keys.values());fixa('modelo',None);fixa('verboso',True);pede('D20');ate('D20',fim);fixa('verboso',None);print('motor154 OK',F)
