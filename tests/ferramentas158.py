"""Etapa 158 · o agente usa ferramenta própria e pronta, espera uma pessoa e não repete efeito depois de queda. Contra o servidor de contrato, sem serviço real.
Uso: . ./engine.sh; python3 -B tests/ferramentas158.py <instância>"""
import json,sys,time
sys.path.insert(0,'tests')
from equipe_base import *
g=prepara(sys.argv[1]);t,ok,ate,fim=(g[k] for k in ('t','ok','ate','fim'));FE='Ferramentas dos agentes'
with Rede(t,['roteiro']) as r:
    d=fabrica(g,r,['Análise','Raciocínio complexo']);F,ag=d['F'],d['ag'];dentro=lambda c:g['dentro'](AJUDA+f'ag={ag!r};FE={FE!r}\n'+c);ate('D01',fim)
    q=lambda s:t.sql(s)
    def nova(code,quem=ag):
        q(f"""insert into jobs(project,code,version,specialty,emergency,priority,requested_by,payload,audit) select project,'{code}',1,'Analista',false,1,requested_by,
          payload||jsonb_build_object('demanda',jsonb_build_object('projeto',project,'codigo','{code}','versao',1,'hash',(select event->>'hash' from demand_events where project='{F}' and code='{code}' and version=1))),
          (select jsonb_agg(a||jsonb_build_object('agent','{quem}','version',(select max((info->'item'->>'version')::int) from admin_log where area='Pessoas e agentes' and info->'item'->>'id'='{quem}'))) from jsonb_array_elements(audit) a where a ? 'agent') from jobs where project='{F}' and code='D01' and specialty='Analista'""")
    def roda(code,quem=ag,**k):
        n=len(corpos(r));nova(code,quem);j=ate(code,fim,**k);return j,corpos(r)[n:]
    passos=lambda code:json.loads(q(f"select coalesce(jsonb_agg(info order by n),'[]') from agent_turns where tipo='ferramenta' and job=(select id from jobs where project='{F}' and code='{code}' and specialty='Analista')"))
    pedir=lambda *p,volta=0:f'RT{volta}'+json.dumps(dict(pede=p),ensure_ascii=False)+'RT';conta=lambda j:j['result']['saida']['metricas']['ferramentas'];rot=lambda i,h:dentro(f"ed({i!r},backstory={h!r})")
    # 1 · Própria: testada, revisada, liberada, entregue a um agente. O colega do mesmo setor não a usa.
    out=dentro("""
assert tx(lambda c:c.execute('UPDATE people SET admin=true WHERE person=%s',(P['Engenharia'],)).rowcount,F,OWNER)==1   # quem revisa grava em Conhecimento
n='contar_palavras';z=op('testar',FE,F=F,ferramenta=n);import ferramentas as fe,caixa
h=fe.proprias()[n][3][:12];op('enviar',FE,F=F,ferramenta=n);op('decidir',FE,F=F,who=P['Engenharia'],ferramenta=n,impressao=h,resultado='aprovar',motivo='Li o código e os testes')
for f in (n,'gravar_arquivo','ler_arquivo','executar_codigo','calcular'):op('liberar',FE,F=F,ferramenta=f)
op('duplicar','Pessoas e agentes',F=F,id=ag);col=next(r['id'] for r in op('list','Pessoas e agentes',F=F)['records'] if r['id']!=ag and r['status']=='Rascunho')
ed(ag,tools=[n,'gravar_arquivo','ler_arquivo','executar_codigo','calcular'],backstory='RT0{"pede":[["contar_palavras",{"texto":"pera uva pera"}]]}RT');ed(col,tools=['calcular'],backstory='Contar palavras pode ser usada por todos. RT0{"pede":[["contar_palavras",{"texto":"pera uva pera"}]]}RT')
print('X',json.dumps(dict(col=col,z=z)))""");x=json.loads(out.split('X ')[1]);col=x['col']
    j,B=roda('D02');p=passos('D02');assert j['state']=='concluído' and conta(j)==['Contar palavras'] and p[0]['versao'] and not p[0]['erro'] and p[0]['argumentos']=='{"texto": "13 letras"}' and p[0]['fonte']=='Própria' and p[0]['agente']==ag and p[0]['ms']>=0,p;assert '\\"palavras\\": 3' in json.dumps(B[1],ensure_ascii=False) or '"palavras": 3' in str(B[1]),B[1]
    j,B=roda('D03',col);p=passos('D03');assert j['state']=='concluído' and p[0]['erro'] and p[0]['camada']=='agente' and 'contar_palavras' not in {f['function']['name'] for f in B[0]['tools']} and 'não' in p[0]['resumo'],p;ok('Ferramenta própria usada por um agente e negada ao colega, mesmo com o texto dizendo que é de todos: '+p[0]['resumo'])
    # 2 · Fuga: caminho, rede, laço sem fim e saída enorme voltam como erro útil; o trabalho segue.
    rot(ag,pedir(['gravar_arquivo',dict(caminho='../fora.md',texto='x')],['ler_arquivo',dict(arquivo='/etc/passwd')],['executar_codigo',dict(linguagem='python',codigo="import socket;socket.create_connection(('1.1.1.1',53),2)")])+pedir(['executar_codigo',dict(linguagem='python',codigo='while True:pass')],['executar_codigo',dict(linguagem='javascript',codigo="for(;;)process.stdout.write('x'.repeat(65536))")],volta=1))
    j,_=roda('D04',s=120);p=passos('D04');assert j['state']=='concluído' and len(p)==5 and all(i['erro'] for i in p),[(i['nome'],i['erro'],i['resumo']) for i in p];assert '10 segundos' in p[3]['resumo'] and 'escreveu demais' in p[4]['resumo'];ok('Fugas contidas: '+' | '.join(i['resumo'][:70].replace('\n',' ') for i in p))
    # 3 · Queda no meio: o arquivo já gravado não ganha outra versão; a chamada feita não se repete.
    rot(ag,pedir(['gravar_arquivo',dict(caminho='rel/a.md',texto='primeira')],['executar_codigo',dict(linguagem='python',codigo='import time;time.sleep(6);print(7)')]))
    nova('D05');end=time.time()+40;W=t.project+'-worker-1'
    while time.time()<end and len(passos('D05'))<1:time.sleep(.2)
    time.sleep(1);t.docker('kill',W);assert len(passos('D05'))==1;n=len(corpos(r))
    # Pior caso: o arquivo foi gravado e a queda veio antes do registro do passo.
    q(f"set session_replication_role=replica;delete from agent_turns where tipo='ferramenta' and job=(select id from jobs where project='{F}' and code='D05')");t.docker('start',W);j=ate('D05',fim,s=100);L=q(f"select string_agg(versao::text,',') from files where execucao=(select id from jobs where project='{F}' and code='D05' and specialty='Analista')")
    assert '"caminho": "rel/a.md"' in passos('D05')[0]['argumentos'] and 'primeira' not in passos('D05')[0]['argumentos'];assert j['state']=='concluído' and L=='1' and conta(j)==['Gravar arquivo','Executar código'],(j['state'],L,j['audit'][-2:]);ok('Queda depois de gravar e antes de registrar: um arquivo só, na versão 1')
    # 4 · Uma pessoa no meio, com os argumentos exatos. Aprovar vale para uma chamada; recusar volta ao agente.
    rot(ag,pedir(['gravar_arquivo',dict(caminho='rel/b.md',texto='Olá, revisor')])+pedir(['gravar_arquivo',dict(caminho='rel/b.md',texto='Outro texto')],volta=1));dentro("op('liberar',FE,F=F,ferramenta='gravar_arquivo',pessoa=True)")
    para=lambda j:j['state']=='aguardando' and 'pausa' in j['audit'][-1];nova('D06');j=ate('D06',para);u=j['audit'][-1]['pausa'];assert q(f"select count(*) from files where execucao=(select id from jobs where project='{F}' and code='D06' and specialty='Analista')")=='0' and j['attempts']==0
    st,v,*_=t.post('jobs/'+F,dict(code='D06',version=1),d['H']['Autoria']['Cookie'],d['H']['Autoria']['X-CSRF']);assert 'Espera uma pessoa: Usar Gravar arquivo' in json.dumps(v,ensure_ascii=False),v
    time.sleep(12);assert g['see']('D06')['state']=='aguardando','não anda sozinho'
    dentro(f"""
c=next(c for s in op('list',FE,F=F)['sections'] for c in s['cards'] if c['key']=={u['pedido']!r});assert 'texto: Olá, revisor' in c['lines'] and 'caminho: rel/b.md' in c['lines'],c
no(409,'espera a decisão',lambda:tx(lambda c:__import__('jobs').manage(c,F,P['Autoria'],__import__('jobs').Order(action='retomar',id={j['id']!r},code='D06',version=1)),F,P['Autoria'])) if hasattr(__import__('jobs'),'Order') else None
op('approve','Governança e emergência',F=F,who=P['Operações'],id={u['pedido']!r},result='aprovar',note='Pode gravar')""")
    j=ate('D06',lambda j:para(j) and j['audit'][-1]['pausa']['pedido']!=u['pedido'] or fim(j) and j['state']!='aguardando');assert j['state']=='aguardando',j['audit'][-2:];w=j['audit'][-1]['pausa'];assert q(f"select count(*) from files where execucao=(select id from jobs where project='{F}' and code='D06' and specialty='Analista')")=='1'
    dentro(f"op('approve','Governança e emergência',F=F,who=P['Operações'],id={w['pedido']!r},result='recusar',note='Fique com o primeiro')");j=ate('D06',lambda j:j['state'] in ('concluído','falhas'));p=passos('D06');assert j['state']=='concluído' and p[0]['aprovou'] and not p[0]['erro'] and p[1]['erro'] and 'Fique com o primeiro' in p[1]['resumo'] and q(f"select count(*) from files where execucao=(select id from jobs where project='{F}' and code='D06' and specialty='Analista')")=='1',p;ok('Pausa com argumentos exatos; aprovada uma vez; argumento novo pediu outra; recusa voltou ao agente')
    # 5 · A liberação tirada no meio do caminho vale na chamada seguinte, conferida no servidor.
    dentro("op('liberar',FE,F=F,ferramenta='gravar_arquivo');op('suspender',FE,F=F,ferramenta='contar_palavras',motivo='Ensaio')");no=dentro("""
r=op('conferir',FE,F=F,agente=ag,ferramenta='contar_palavras',argumentos='{"texto":"a"}');print('X',json.dumps(r))""");assert 'suspendeu' in no;assert not any(k in q("select coalesce(string_agg(info::text,' '),'') from admin_log where area='Ferramentas dos agentes'") for k in r.keys.values());ok('Ferramenta suspensa para na camada da fábrica')
print('ferramentas158 OK')
