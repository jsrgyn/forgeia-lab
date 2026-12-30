"""Etapa 159 · cada campo da tarefa contra o servidor de contrato: correção, conferente, tetos, ferramentas, tarefas juntas, pessoa depois de reinício e de mais de 24 horas. Sem serviço real.
Uso: . ./engine.sh; python3 -B tests/tarefas159.py <instância>"""
import json,sys,time
sys.path.insert(0,'tests')
from equipe_base import *
g=prepara(sys.argv[1]);t,ok,ate,fim=(g[k] for k in ('t','ok','ate','fim'));q=t.sql
APOIO=AJUDA+r'''
import atividades,backlog,partidas,tarefa
from datetime import timedelta
EQ='Equipes de agentes'
W=lambda fn,who=OWNER:evo.within(F,who,partidas.AREA,fn)
def olha(who,fn):
    with connect() as db:c=db.cursor(row_factory=dict_row);backlog.context(c,F,who);return fn(atividades.Olhar(c,F,who))
ver=lambda who,k:olha(who,lambda o:atividades.ver(o,k))
def decide(who,k,d,texto='',versao=None):
    v=versao or ver(who,k)['versao'];return olha(who,lambda o:atividades.decidir(o,dict(id=k,decisao=d,versao=v,texto=texto,chave=uuid.uuid4().hex)))
def comeca(nome,tarefas,**k):
    d=formato.canonica(dict(versao=1,nome=nome+'-'+S,agentes=AG,tarefas=tarefas,**k));E=op('importar',EQ,F=F,yaml=formato.texto(d),reusar=True)['id'];em_uso(E);return op('comecar',EQ,F=F,id=E)['id']
def tf(n,itens,a=0,desc='',**k):
    s=dict(itens=itens,**k.pop('saida',{}));return dict(apelido=n,nome=n.capitalize(),descricao='Escreva '+n+' sobre o prazo do pedido sem estoque. '+desc,agente=AG[a]['apelido'],saida=s,**k)
contem=lambda v:dict(texto='contém '+v,confere='regra',regra='contem',valor=v)
diz=lambda n,v,**k:f'RT{n}'+json.dumps(dict(diz=dict(entrega=v,**k)),ensure_ascii=False)+'RT'
pede=lambda n,*p:f'RT{n}'+json.dumps(dict(pede=p),ensure_ascii=False)+'RT'
'''
with Rede(t,['roteiro']) as r:
    d=fabrica(g,r,['Análise','Revisão']);F,ag,P=d['F'],d['ag'],d['P'];ate('D01',fim)
    AG=json.loads(g['dentro'](AJUDA+f'ag={ag!r}\n'+r'''
FE='Ferramentas dos agentes'
for f in ('gravar_arquivo','ler_arquivo','executar_codigo','calcular'):op('liberar',FE,F=F,ferramenta=f)
ids=[ag]
for _ in range(3):
    op('duplicar','Pessoas e agentes',F=F,id=ag);ids.append(next(r['id'] for r in op('list','Pessoas e agentes',F=F)['records'] if r['id'] not in ids and r['status']=='Rascunho'))
for n,i in zip(('Um','Dois','Três','Quatro'),ids):ed(i,name='Agente '+n,tools=['gravar_arquivo','executar_codigo','calcular'])
print('X',json.dumps([equipes.formato.canonica(dict(versao=1,nome='x1',agentes=[tx(lambda c:equipes.do_agente(evo.Ctx(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],F,OWNER,EQ:='Equipes de agentes',{},0,admin.log),roster.roster(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],F)[i],a),F,OWNER)]))['agentes'][0] for a,i in zip(('um','dois','tres','quatro'),ids)]))''').split('X ',1)[1])
    dentro=lambda c:g['dentro'](APOIO+f'AG=json.loads({json.dumps(json.dumps(AG))})\n'+c);dado=lambda out:json.loads(out.split('X ',1)[1])
    T=lambda i:{x['tarefa']:x for x in json.loads(q(f'select json_agg(x) from team_tasks x where run={i}'))};R=lambda i:json.loads(q(f'select to_jsonb(x) from team_runs x where id={i}'))
    def espera(i,fn,s=90):
        end=time.time()+s
        while time.time()<end:
            if v:=fn(T(i),R(i)):return v
            time.sleep(.4)
        raise AssertionError(('tempo',R(i)['estado'],R(i)['motivo'],{k:(x['estado'],x['info'],q(f"select audit->-1 from jobs where id={x['job']}") if x['job'] else '') for k,x in T(i).items()}))
    parou=lambda T,R:R['estado'] in ('Parada','Concluída') and R;voltas=lambda i,k:json.loads(q(f"select coalesce(json_agg(json_build_object('tipo',tipo,'info',info) order by n),'[]') from agent_turns where job={T(i)[k]['job']}"))
    # Várias equipes de uma vez: cada uma prova um campo.
    I=dado(dentro(r'''
JU=lambda v:'\u005cu0052T0'+json.dumps(dict(diz=dict(itens=[dict(n=1,cumpre=False,falta=v)])),ensure_ascii=False)+'\u005cu0052T'
def esc(n,v):return diz(n,'@@').replace('@@',v.replace('"','\\"'))
dorme=['executar_codigo',dict(linguagem='python',codigo='import time;time.sleep(5);print(7)')]
o=dict(
 base=comeca('base',[dict(tf('aa',[contem('prazo')]),descricao='Falar de girassol e trombone')]),
 corrige=comeca('corrige',[tf('aa',[contem('prazo')],0,diz(0,'Sem a palavra')+diz(1,'Agora com prazo'))]),
 limite=comeca('limite',[tf('aa',[contem('prazo'),contem('valor')],0,''.join(diz(n,'Só o valor '+str(n)) for n in range(5)),tentativas=2)]),
 tipo=comeca('tipo',[tf('aa',[dict(texto='campos certos',confere='esquema')],1,diz(0,dict(nome='Ana'))+diz(1,dict(nome='Ana',idade=30)),saida=dict(tipo='json',campos=[dict(nome='nome'),dict(nome='idade',tipo='numero')]))]),
 juiz=comeca('juiz',[tf('aa',[dict(texto='explica quem é atendido',confere='agente',agente='dois')],0,esc(0,'Primeira. '+JU('não diz quem é atendido'))+diz(1,'Segunda, para clientes novos'))]),
 gasto=comeca('gasto',[tf('aa',[contem('prazo')],1,diz(0,'x'),gasto=.0001,minutos=3)]),
 mao=comeca('mao',[tf('aa',[contem('prazo')],2,pede(0,['calcular',dict(conta='2+2')],['executar_codigo',dict(linguagem='python',codigo='print(1)')])+diz(1,'com prazo'),ferramentas=['Calcular'])]),
 fim=comeca('fim',[tf('aa',[contem('prazo')],3,diz(0,'com prazo'),saida=dict(tipo='arquivo',arquivo='resumo.md'),ao_concluir=dict(aviso=True,ferramenta='Gravar arquivo'))]),
 juntas=comeca('juntas',[tf(n,[contem('feito')],a,pede(0,dorme)+diz(1,'feito '+n),ao_mesmo_tempo=True) for a,n in enumerate(('a1','b1','c1'))]+[tf('d1',[contem('feito')],3,diz(0,'feito d1'),contexto=['a1','b1'],depende=['c1'])]),
)
print('X',json.dumps(o))'''))
    C=lambda txt:[c for c in corpos(r) if txt in json.dumps(c,ensure_ascii=False)]
    i=I['corrige'];x=espera(i,parou);v=[x for x in voltas(i,'aa') if x['tipo']=='modelo'];e=T(i)['aa']['entrega'];assert x['estado']=='Concluída' and len(v)==2 and 'contém prazo' in v[0]['info']['fora'] and not v[1]['info'].get('fora') and e['conteudo']=='Agora com prazo' and e['itens'][0]['ok'] and not e['simulado'] and e['modelo']=='contrato-1' and e['custo'].startswith('USD') and len(e['hash'])==64,(v,e);ok('Um item não cumprido voltou, foi corrigido e passou: '+v[0]['info']['fora'])
    i=I['base'];x=espera(i,parou);assert x['estado']=='Parada' and 'base obrigatória' in x['motivo'],x['motivo'];ok('Base obrigatória sem resposta para a tarefa: '+x['motivo'])
    i=I['limite'];x=espera(i,parou);assert x['estado']=='Parada' and 'Parou depois de 2 correção' in x['motivo'] and 'contém prazo' in x['motivo'] and 'contém valor' not in x['motivo'].split('faltaram')[1] and sum(a['tipo']=='modelo' for a in voltas(i,'aa'))==3,x['motivo'];ok('Quem nunca cumpre para no limite: '+x['motivo'])
    i=I['tipo'];x=espera(i,parou);v=[a for a in voltas(i,'aa') if a['tipo']=='modelo'];assert x['estado']=='Concluída' and len(v)==2 and v[0]['info']['fora'] and T(i)['aa']['entrega']['conteudo']==dict(nome='Ana',idade=30),v;ok('Saída fora do tipo voltou com o motivo: '+v[0]['info']['fora'])
    i=I['juiz'];x=espera(i,parou);v=[a for a in voltas(i,'aa') if a['tipo']=='modelo'];e=T(i)['aa']['entrega'];assert x['estado']=='Concluída' and 'não diz quem é atendido' in v[0]['info']['fora'] and e['itens'][0]['por']=='Agente conferente dois' and v[0]['info']['conferentes'],(x,v);assert any('Você confere a entrega de outro agente' in json.dumps(c,ensure_ascii=False) for c in corpos(r));ok('Agente conferente recusou a primeira entrega e aceitou a segunda; o custo dele entrou na conta')
    i=I['gasto'];x=espera(i,parou);L=next(a for a in voltas(i,'aa') if a['tipo']=='contexto')['info']['limites'];assert x['estado']=='Parada' and 'teto de USD' in x['motivo'] and L['minutos']==3 and L['gasto']==.0001,(x['motivo'],L);ok('Gasto e minutos da tarefa valem sobre os do agente: '+x['motivo'])
    i=I['mao'];x=espera(i,parou);f=[a['info'] for a in voltas(i,'aa') if a['tipo']=='ferramenta'];assert x['estado']=='Concluída' and not f[0]['erro'] and f[1]['erro'] and f[1]['camada']=='tarefa',f;b=next(c for c in corpos(r) if 'Escreva aa sobre o prazo do pedido sem estoque. RT0' in json.dumps(c,ensure_ascii=False) and 'calcular' in json.dumps(c.get('tools',[])) and 'executar_codigo' in json.dumps(c['messages']));assert 'executar_codigo' not in {k['function']['name'] for k in b['tools']};ok('Só as ferramentas da tarefa são oferecidas; outra do mesmo agente é negada: '+f[1]['resumo'][:120])
    i=I['fim'];x=espera(i,parou);a=T(i)['aa'];assert x['estado']=='Concluída' and a['info']['depois']['estado']=='feita' and a['info']['arquivo'],a['info'];n=int(q(f"select count(*) from activity_notices where ref='equipe-{i}.aa' and note like '%foi entregue%'"));assert n==1 and int(q(f"select count(*) from files where execucao={a['job']}"))>=1;ok('Ao concluir: aviso, arquivo e a ferramenta permitida, uma vez cada')
    i=I['juntas'];x=espera(i,parou,120);J=T(i);tempo=lambda k:[float(v) for v in q(f"select extract(epoch from min(utc) filter(where fato='iniciada')),extract(epoch from max(utc) filter(where fato='entregue')) from agent_facts where execucao={J[k]['job']}").split('|')]
    A,B,D,E=(tempo(k) for k in ('a1','b1','c1','d1'));assert max(A[0],B[0],D[0])<min(A[1],B[1],D[1]) and E[0]>=max(A[1],B[1],D[1]),(A,B,D,E);c=next(json.dumps(c['messages'],ensure_ascii=False) for c in corpos(r) if 'Escreva d1' in json.dumps(c,ensure_ascii=False));assert 'feito a1' in c and 'feito b1' in c and 'feito c1' not in c;ok(f'Três ao mesmo tempo por {min(A[1],B[1],D[1])-max(A[0],B[0],D[0]):.1f} s; a quarta começou depois das três e recebeu só as duas declaradas')
    # Pergunta do agente e pessoa combinada no meio: reinício de tudo e mais de 24 horas.
    M=dado(dentro(r'''print('X',json.dumps(comeca('meio',[tf('aa',[contem('prazo')],0,pede(0,['calcular',dict(conta='3+4')])+diz(1,'',pergunta='Para qual público?')+diz(2,'com prazo, para clientes'),pessoa=dict(quando='durante',faz='aprovar',pergunta='O rascunho serve?',horas=2,sem_resposta='avisar'))])))'''))
    k=f'equipe-{M}.aa';espera(M,lambda T,R:T['aa']['estado']=='Pessoa');u=T(M)['aa'];assert u['pedido']['pergunta']=='Para qual público?' and u['pedido']['faz']=='responder';nomes=[c for c in t.docker('ps','--format','{{.Names}}').split() if c.startswith(t.project+'-')];assert len(nomes)>=6
    t.docker('restart','-t','3',*nomes);end=time.time()+90
    while time.time()<end and any(t.docker('inspect',c,'--format','{{if .State.Health}}{{.State.Health.Status}}{{else}}healthy{{end}}')!='healthy' for c in nomes):time.sleep(1)
    time.sleep(6);assert T(M)['aa']==u and q(f"select state from jobs where id={u['job']}")=='aguardando'
    dentro(f"""
W(lambda x:partidas.passo(x,{M},partidas.agora()+timedelta(hours=31)));p=W(lambda x:partidas.tarefas(x,{M}))[0];assert p['estado']=='Pessoa' and p['pedido']['venceu'] and p['entrega'] is None
v=ver(OWNER,{k!r});no(409,'',lambda:decide(OWNER,{k!r},'responder','x',str(int(v['versao'])-1)));decide(OWNER,{k!r},'responder','Clientes novos')""")
    espera(M,lambda T,R:T['aa']['estado']=='Pessoa' and T['aa']['pedido']['faz']=='aprovar');dentro(f"""
no(403,'',lambda:decide(OWNER,{k!r},'aprovar','',ver(OWNER,{k!r})['versao']));decide(P['Operações'],{k!r},'aprovar')""");x=espera(M,parou);v=voltas(M,'aa');assert x['estado']=='Concluída' and T(M)['aa']['job']==u['job'] and [a['tipo'] for a in v].count('ferramenta')==1 and [a['tipo'] for a in v].count('pessoa')==2,[a['tipo'] for a in v]
    assert 'Clientes novos' in json.dumps(corpos(r),ensure_ascii=False);ok(f'Pergunta do agente sobreviveu ao reinício de {len(nomes)} serviços e a 31 horas; ninguém aprovou no lugar da pessoa; nada foi refeito')
    seg=q(f"select coalesce(string_agg(fixo::text,' '),'') from team_runs where project='{F}'")+q(f"select coalesce(string_agg(info::text,' '),'') from team_events where project='{F}'");assert not any(k in seg for k in r.keys.values());ok('Nenhuma chave na partida nem na trilha')
print('tarefas159 OK')
