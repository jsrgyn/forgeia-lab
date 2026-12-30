"""Etapa 160 · gerente, delegação, tetos, teste sem efeito, estimativa com preço e sugestão por modelo, contra o servidor de contrato. Sem serviço real.
Uso: . ./engine.sh; python3 -B tests/equipes160.py <instância>"""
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
    ENG=d['M'][d['a']+'|Análise']
    AG=json.loads(g['dentro'](AJUDA+f'ag={ag!r}\nENG={json.dumps(ENG)!r}\n'+r'''
FE='Ferramentas dos agentes'
for f in ('gravar_arquivo','ler_arquivo','executar_codigo','calcular'):op('liberar',FE,F=F,ferramenta=f)
ids=[ag]
for _ in range(3):
    op('duplicar','Pessoas e agentes',F=F,id=ag);ids.append(next(r['id'] for r in op('list','Pessoas e agentes',F=F)['records'] if r['id'] not in ids and r['status']=='Rascunho'))
for n,i in zip(('Um','Dois','Três','Quatro'),ids):ed(i,name='Agente '+n,tools=['gravar_arquivo','executar_codigo','calcular'],delegates=True,**(dict(engine=json.loads(ENG)) if n=='Quatro' else {}))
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
    I=dado(dentro(r'''
JUNTO=lambda *L:''.join(L);h=dict(processo='hierarquico',gerente='quatro')
def dentro_(txt):return txt.replace('RT','\u005cu0052T')
def aninha(n,ferr,args):return f'RT{n}'+json.dumps(dict(pede=[[ferr,args]]),ensure_ascii=False).replace('@@','\u005cu0052T')+'RT'
filho='@@0'+json.dumps(dict(pede=[['perguntar_a_colega',dict(colega='um',pergunta='E o prazo?')]]))+'@@'+' @@1'+json.dumps(dict(diz=dict(entrega='resposta do colega com prazo')))+'@@'
I=dict(
 bom=comeca('bom',[dict(tf('t1',[contem('prazo')],0,diz(0,'t1 com prazo')),agente='gerente'),tf('t2',[contem('prazo')],1,'CORRIJA:t2 '+diz(0,'t2 com prazo'),contexto=['t1']),dict(tf('t3',[contem('prazo')],2,diz(0,'t3 com prazo'),contexto=['t2']),agente='gerente'),tf('t4',[contem('prazo')],0,diz(0,'t4 com prazo'),contexto=['t3'])],limites=dict(gasto_gerente=5),**h),
 teimoso=comeca('teimoso',[tf('aa',[contem('prazo')],0,'RG'+json.dumps(dict(acao='distribuir',tarefas=[dict(tarefa='aa',agente='fulano',instrucoes='')],texto='',motivo='Quero o fulano'))+'RG')],limites=dict(gasto_gerente=5),**h),
 teto=comeca('teto',[tf('aa',[contem('prazo')],1,diz(0,'com prazo'))],limites=dict(gasto_gerente=.0001),**h),
 laco=comeca('laco',[tf('aa',[contem('prazo')],0,aninha(0,'delegar_a_colega',dict(colega='dois',tarefa='Diga o prazo do pedido sem estoque. '+filho,criterio='mínimo'))+aninha(1,'perguntar_a_colega',dict(colega='beltrano',pergunta='Oi?'))+diz(2,'com prazo, depois do colega'))]))
print('X',json.dumps(I))'''))
    parou=lambda T,R:R['estado'] in ('Parada','Concluída') and R;fatos=lambda i,k:json.loads(q(f"select coalesce(json_agg(json_build_object('tipo',tipo,'quem',quem,'info',info) order by n),'[]') from team_events where run={i} and tipo='{k}'"))
    i=I['bom'];x=espera(i,parou,150);D=[d['info'] for d in fatos(i,'decisão do gerente')];J=T(i);assert x['estado']=='Concluída' and [d['acao'] for d in D].count('corrigir')==1 and D[-1]['acao']=='concluir' and not fatos(i,'decisão recusada') and all(d['custo'].startswith('USD') and d['modelo']=='contrato-1' and d['motivo'] for d in D) and J['t2']['volta']==2 and J['t3']['entrega'] and J['@gerente']['entrega']['conteudo'].startswith('Resultado juntado'),(x['motivo'],D)
    assert any('Inclua o prazo revisto' in json.dumps(c,ensure_ascii=False) and 'Escreva t2' in json.dumps(c,ensure_ascii=False) for c in corpos(r));ok(f'Gerente com modelo: {len(D)} decisões com motivo e custo, uma correção pedida e o resultado juntado')
    i=I['teimoso'];x=espera(i,parou);assert x['estado']=='Parada' and 'insistiu 3 vezes' in x['motivo'] and 'fulano não faz parte' in x['motivo'] and len(fatos(i,'decisão recusada'))==3 and T(i)['aa']['job'] is None,x['motivo'];ok('Gerente que insiste em agente de fora: '+x['motivo'])
    i=I['teto'];x=espera(i,parou);assert x['estado']=='Parada' and 'teto' in x['motivo'],x['motivo'];ok('Gasto do gerente acima do teto: '+x['motivo'])
    i=I['laco'];x=espera(i,parou,150);J=T(i);f=[a['info'] for a in voltas(i,'aa') if a['tipo']=='ferramenta'];f2=[a['info'] for a in json.loads(q(f"select coalesce(json_agg(json_build_object('tipo',tipo,'info',info) order by n),'[]') from agent_turns where job={J['aa.1']['job']}")) if a['tipo']=='ferramenta'];assert x['estado']=='Concluída' and J['aa.1']['mae']=='aa' and J['aa.1']['entrega']['conteudo'].startswith('resposta do colega') and len([k for k in J if k.startswith('aa.')])==1,(x['motivo'],list(J));assert f2[0]['erro'] and f2[0]['camada']=='tarefa' and f[-1]['erro'] and f[-1]['camada']=='tarefa',(f,f2);assert any('resposta do colega com prazo' in json.dumps(c,ensure_ascii=False) and 'Escreva aa' in json.dumps(c,ensure_ascii=False) for c in corpos(r));ok('Um colega recebeu o pedido e respondeu; pedir de volta a quem pediu e pedir a quem é de fora foram recusados')
    # Teste sem efeito, estimativa com preço e sugestão.
    Z=dado(dentro(r'''
d=formato.canonica(dict(versao=1,nome='ensaio-'+S,agentes=AG,entradas=[dict(nome='caso',exemplo='pedido sem estoque')],tarefas=[tf('aa',[contem('prazo')],0,'{caso} '+pede(0,['gravar_arquivo',dict(caminho='a.md',texto='nota de ensaio')],['calcular',dict(conta='2+2')])+diz(1,'com prazo'),ao_concluir=dict(aviso=True,memoria=True,ferramenta='Gravar arquivo'))]));E=op('importar',EQ,F=F,yaml=formato.texto(d),reusar=True)['id']
e=op('estimar',EQ,F=F,id=E,teste=True);i=op('testar',EQ,F=F,id=E)['id'];import ferramentas;fora=W(lambda x:ferramentas.usa(x,dict(id=0,payload=dict(tarefa=dict(teste=True))),'','Interna','enviar',{},[dict(nome='enviar',acao='publicar')]));print('X',json.dumps(dict(E=E,e=e,i=i,fora=fora)))'''));i=Z['i'];x=espera(i,parou);f=[a['info'] for a in voltas(i,'aa') if a['tipo']=='ferramenta'];a=T(i)['aa'];assert 'USD' in Z['e']['custo'] and 'Estimativa inicial' in Z['e']['base'] and x['estado']=='Concluída' and x['fixo']['limites']['gasto']==1,(Z,x['motivo'])
    assert int(q(f"select count(*) from files where execucao={a['job']}"))==1 and not a['info'].get('memoria'),a['info'];assert len(f)==2 and not any(i['erro'] for i in f) and Z['fora'].get('simulada') and 'execução de teste' in Z['fora']['texto'],(f,Z);ok('Execução de teste: ação para fora só simulada, rascunho só na área da tarefa, sem a ferramenta de ao concluir nem memória, custo estimado '+Z['e']['custo'])
    Y=dado(dentro(r'''
sug=dict(titulo='Equipe sugerida',objetivo='Atender',entradas=[dict(nome='chamado',descricao='O chamado')],agentes=[dict(apelido='ana',nome='Atendente novo',profissao='atendente-suporte',papel='Atendente',objetivo='Responder')],tarefas=[dict(nome='Responder',descricao='Responda {{chamado}}',agente='ana',itens=['diz qual é o próximo passo'],recebe=[])])
z=op('sugerir',EQ,F=F,descricao='Responder chamados de clientes. '+'RT0'+json.dumps(dict(diz=sug),ensure_ascii=False)+'RT');e=W(lambda x:x.get('equipe',z['id'],area=EQ));op('ativar',EQ,F=F,id=Z_['E'],base=1);u=op('comecar',EQ,F=F,id=Z_['E'],e_caso='pedido')
print('X',json.dumps(dict(z=z,e=e,u=u)))'''.replace('Z_',repr(Z))));assert Y['e']['estado']=='Rascunho' and Y['e']['spec']['tarefas'][0]['descricao']=='Responda {chamado}' and 'contrato-1' in Y['z']['aviso'] and 'USD' in Y['z']['aviso'],Y['z'];i=Y['u']['id'];x=espera(i,parou);assert x['estado']=='Concluída';e=dado(dentro(f"print('X',json.dumps(op('estimar',EQ,F=F,id={Z['E']!r},e_caso='x')))"));assert 'Média das últimas 1' in e['base'] and 'USD' in e['custo'],e;ok('Sugestão de um modelo vira rascunho; depois da primeira partida, a estimativa usa a média: '+e['custo'])
    assert not any(k in q(f"select coalesce(string_agg(info::text,' '),'') from team_events where project='{F}'") for k in r.keys.values())
print('equipes160 OK')
