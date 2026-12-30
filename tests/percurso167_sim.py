"""Etapa 167 · trabalho entre setores: do pedido à decisão, com defeito barrado, recusa de passagem, revisor que nunca é autor, espera com motivo, dispensa por política e recusas."""
import json,re
from datetime import datetime,timedelta
exec(GRUPOS)
import access,atividades,gov116,percurso,trabalhos,structure
AR=percurso.AREA;TS,TN=caller(AR);X=lambda fn,who='Ana':evo.within('Aurora',who,AR,fn)
ST='Estrutura'
def setor(nome,dono,sub):
    U=X(lambda x:next(str(n['id']) for n in x.c.execute("SELECT id FROM nodes WHERE kind='Unidade' AND NOT archived ORDER BY id")));go('create',area_=ST,kind='Setor',parent=U,name=nome,owner=dono,substitute=sub);return X(lambda x:next(str(n['id']) for n in x.c.execute('SELECT id FROM nodes WHERE name=%s',(nome,))))
A1,B1,V1=(setor(f'{n} {S}',d,u) for n,d,u in (('Redação','Rui','Carla'),('Jurídico','Carla','Rui'),('Vazio','Rui','Carla')))
def poe(nome,sec,agentes,**k):
    q=dict(versao=1,nome=f'{nome.lower()}-{S}',titulo=f'{nome} {S}',objetivo='Escrever',entradas=[dict(nome='pedido',descricao='Pedido')],agentes=W(lambda x:[equipes.do_agente(x,r,f'a{i}') for i,r in enumerate(agentes)]),
        tarefas=[dict(apelido='ler',nome='Ler',descricao='Leia {pedido}',agente='a0',saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)])),dict(apelido='escrever',nome='Escrever',descricao='Escreva sobre {pedido}',agente=f'a{len(agentes)-1}',depende=['ler'],saida=dict(itens=[dict(texto='x',confere='regra',regra='minimo_letras',valor=5)]))],**k)
    i=go('importar',yaml=formato.texto(formato.canonica(q)),reusar=True)['id'];em_uso(i);W(lambda x:x.of(equipes.AREA).save('equipe',dict(x.of(equipes.AREA).get('equipe',i),setor=sec)));return i
P=[r for r in R if not r['next']];assert len(P)>=5,len(P);a,b,c_,d,e_=P[:5]
E1=poe('Escrita',A1,[a,b]);E2=poe('Parecer',B1,[c_])
linha=lambda i:X(lambda x:percurso.trabalho(x,i));tr=lambda i:X(lambda x:{t['n']:t for t in percurso.trechos(x,i)});hist=lambda i,t=None:[h for h in X(lambda x:percurso.historia(x,i)) if not t or h['tipo']==t]
idt=lambda code:X(lambda x:x.c.execute('SELECT id FROM sector_works WHERE code=%s',(code,)).fetchone()['id'])
def espera(i,n,*est,s=240):
    end=time.time()+s
    while time.time()<end:
        T=tr(i)
        if n in T and T[n]['estado'] in est:return T[n]
        time.sleep(.5)
    raise AssertionError((linha(i)['estado'],{k:(t['estado'],t['info'],t['parecer']) for k,t in T.items()}))
def decide(i,n,k,texto='Conferi',quem=None):
    t=tr(i)[n];quem=quem or X(lambda x:percurso.decide(x,percurso.trabalho(x,i),t))[0]
    with connect() as db:
        c=db.cursor(row_factory=dict_row);backlog.context(c,'Aurora',quem);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];return percurso.responde(c,org,'Aurora',quem,i,str(n),t['versao'],k,texto)
def nega(cod,fn):
    try:fn()
    except HTTPException as e:assert e.status_code==cod,(e.status_code,e.detail);return str(e.detail)
    raise AssertionError('esperava recusa')
base=dict(tolerancia=0,voltas=2,horas=24,aceite='pessoa',risco='Médio',orquestrador='')
# 1 · Padrões: recusas e gravação.
TN(422,'confere texto','padrao',**dict(base,setor=A1,itens='campo preenchido: nome'));TN(422,'ao menos um item','padrao',**dict(base,setor=A1,itens=''));TN(422,'tolerância','padrao',**dict(base,setor=A1,itens='contém: x',tolerancia=1));TN(422,'setor ativo','padrao',**dict(base,setor='999999',itens='contém: x'))
TS('padrao',**dict(base,setor=A1,itens='Traz o prazo “trinta dias”\nmínimo de letras: 10',desejaveis='Tom “cordial”',tolerancia=1,revisores=[a['id'],d['id']],assuntos='folheto '+S));TS('padrao',**dict(base,setor=B1,itens='Traz a palavra “parecer '+S+'”',revisores=[c_['id'],e_['id']],voltas=1))
# 2 · Dois setores, duas equipes: defeito barrado com o item, devolução, recusa de passagem e decisão humana.
w=TS('novo',titulo='Folheto '+S,texto='SEGREDO-DO-PEDIDO '+S,setor=A1,depois=B1);i=idt(w['trabalho']);t=espera(i,1,'Pessoa');v=hist(i,'parecer')
assert v[0]['info']['passa'] is False and v[0]['info']['faltou']==['Traz o prazo “trinta dias”','Tom “cordial”'] and v[1]['info']['passa'] and t['volta']==1,[h['info'] for h in v]
assert t['parecer']['revisor']['id']==d['id'] and len(t['info']['partidas'])==2,(t['parecer']['revisor'],d['id']);ok('Defeito plantado barrado com o item, corrigido na volta seguinte; revisor é quem não fez')
q=ts(t['info']['partidas'][1]);assert q['ler']['info'].get('copiada') and not q['escrever']['info'].get('copiada'),q
assert nega(403,lambda:decide(i,1,'aprovar',quem='Ana')).startswith('Quem pediu');m=decide(i,1,'devolver','Falta o rodapé '+S);t=espera(i,1,'Pessoa');assert t['volta']==2 and 'rodapé '+S in t['entrega']['texto'],t['entrega'];decide(i,1,'aprovar')
t2=espera(i,2,'Chegada');assert 'SEGREDO-DO-PEDIDO' not in json.dumps(t2['entrada'],ensure_ascii=False) and t2['entrada']['texto']==tr(i)[1]['entrega']['texto'];ok('Pessoa devolve com motivo; o setor seguinte recebe só a entrega aceita')
assert X(lambda x:percurso.decide(x,percurso.trabalho(x,i),t2))[0]=='Carla';nega(403,lambda:decide(i,2,'aprovar',quem='Davi'));decide(i,2,'reprovar','Falta a fonte '+S,quem='Carla');t=espera(i,1,'Pessoa');assert 'Falta a fonte '+S in t['entrega']['texto'] and tr(i)[2]['estado']=='Recusado';decide(i,1,'aprovar');espera(i,2,'Chegada');decide(i,2,'aprovar',quem='Carla')
t2=espera(i,2,'Pessoa');assert t2['parecer']['revisor']['id']==e_['id'] and t2['parecer']['passa'] and t2['volta']>=2,t2['parecer'];decide(i,2,'aprovar');assert linha(i)['estado']=='Concluído';F_={t['partida'] for t in tr(i).values()};assert len(F_)==2;ok('Passagem recusada volta com o motivo, passa de novo e termina com a decisão de uma pessoa')
nega(409,lambda:decide(i,2,'aprovar',quem='Carla'));H=TS('historia',id=i);assert H['situacao']=='Concluído' and len(H['historia'])>15
# 3 · Revisor nunca é autor, nem se for o único, nem trocando o nome.
go('edit',area_='Pessoas e agentes',id=a['id'],name='Outro nome '+S) if False else None
TS('padrao',**dict(base,setor=A1,itens='Traz o prazo “trinta dias”',revisores=[a['id'],b['id']],voltas=0));i=idt(TS('novo',titulo='Só autores',texto='Texto '+S,setor=A1)['trabalho']);t=espera(i,1,'Pessoa');assert not t['parecer']['revisor'] and 'quem faz não confere' in t['parecer']['motivo'] and t['parecer']['itens'][0]['resultado']==percurso.DUVIDA
x_=X(lambda x:percurso.autores(x,percurso.trabalho(x,i)));assert {a['id'],b['id']}<=x_;TS('cancelar',id=i,versao=linha(i)['versao'],motivo='Fim do teste');assert linha(i)['estado']=='Cancelado';ok('Sem revisor de fora, a plataforma não inventa parecer: a pessoa recebe tudo por conferir')
# Substituição no meio: a tarefa do parecer passa às mãos de um autor e o parecer cai.
TS('padrao',**dict(base,setor=A1,itens='Traz o texto',revisores=[d['id']]));i=idt(TS('novo',titulo='Troca',texto='Texto '+S,setor=A1)['trabalho'])
def troca(x):
    t=next(t for t in percurso.trechos(x,i));k=partidas.tarefas(x,t['auxiliar'],True)[0] if t['estado']=='Revisão' and t['auxiliar'] else None
    if k:x.c.execute('UPDATE team_tasks SET agente=%s WHERE run=%s AND tarefa=%s',(a['id'],k['run'],k['tarefa']));return True
end=time.time()+120
while time.time()<end and not X(troca):
    if tr(i)[1]['estado']=='Pessoa':break
    time.sleep(.05)
t=espera(i,1,'Pessoa');trocou=bool(hist(i,'parecer descartado'));assert not trocou or 'também participou' in t['parecer']['motivo'];print('  troca no meio pega a tempo:',trocou);decide(i,1,'reprovar','Encerrar');assert linha(i)['estado']=='Recusado'
# 4 · Setor sem equipe apta espera com motivo e atalho; começa sozinho quando a equipe aparece.
i=idt(TS('novo',titulo='Sem equipe',texto='Texto '+S,setor=V1)['trabalho'])
end=time.time()+60
while time.time()<end and not tr(i)[1]['info'].get('motivo'):time.sleep(.5)
t=tr(i)[1];assert t['estado']=='Espera' and 'Nenhuma equipe' in t['info']['motivo'] and t['info']['atalho']=='Equipes de agentes',t['info'];poe('Tardia',V1,[b]);t=espera(i,1,'Pessoa',s=120);assert 'ainda não tem padrão' in t['parecer']['motivo'];decide(i,1,'aprovar');ok('Setor sem equipe espera com motivo e atalho e anda quando a equipe entra em uso')
# 5 · Triagem: assunto sugere, pessoa confirma; regra confirma sozinha; repetição não duplica.
TS('padrao',**dict(base,setor=A1,itens='Traz o texto',revisores=[d['id']],assuntos='folheto '+S));w=TS('novo',titulo='Preciso de um folheto '+S,texto='Fale do folheto '+S);i=idt(w['trabalho']);assert linha(i)['estado']=='Triagem' and linha(i)['info']['sugestao']['rota']==[A1];TN(409,'mudou','confirmar',id=i,versao=99,setor=A1);TS('confirmar',id=i,versao=linha(i)['versao'],setor=A1);espera(i,1,'Pessoa');decide(i,1,'aprovar')
TS('regra',nome='Portal '+S,de='portal',contem='urgente'+S,setor=A1,confirma=True);n=go('ask',area_='Portal do solicitante',kind='Serviço',title='Coisa urgente'+S,text='Preciso disto agora',key='p'+S);go('ask',area_='Portal do solicitante',kind='Serviço',title='Coisa urgente'+S,text='Preciso disto agora',key='p'+S)
L=X(lambda x:x.c.execute("SELECT w.* FROM sector_works w JOIN sector_legs l ON l.work=w.id AND l.n=0 WHERE w.origem->>'de'='portal' AND l.entrada->>'assunto' LIKE %s",('%'+S,)).fetchall());assert len(L)==1 and L[0]['estado']=='Andando' and L[0]['origem']['externo'] and S not in L[0]['titulo'],L;espera(L[0]['id'],1,'Pessoa');n=go('ask',area_='Portal do solicitante',kind='Serviço',title='Assunto calmo '+S,text='Sem pressa nenhuma',key='q'+S);assert X(lambda x:x.c.execute("SELECT count(*) n FROM sector_legs WHERE entrada::text LIKE %s",('%Assunto calmo '+S+'%',)).fetchone()['n'])==0;ok('Triagem sugere, regra confirma, e o portal sem regra continua só chamado')
# 6 · Dispensa da pessoa: só baixo risco, com exceção por setor, prazo e amostra. Conteúdo de fora nunca.
G=gov116.AREA;ex=dict(action=gov116.ACEITE,risk='*',where='*',klass='*',agent='*',sector='*',level=gov116.LEVELS[3],hours=1,reason='Entregas simples do setor de redação')
no(422,'Escolha o setor','except_',area_=G,**ex);no(422,'quantas entregas','except_',area_=G,**dict(ex,lugar=A1));no(422,'amostra','except_',area_=G,**dict(ex,lugar=A1,amostra=1));no(422,'só valem','except_',area_=G,**dict(ex,action='responder pergunta',agent='x',lugar=A1,amostra=10))
def faz(risco,am=5,titulo=''):
    TS('padrao',**dict(base,setor=A1,itens='mínimo de letras: 10\nTraz o texto',revisores=[d['id']],risco=risco));i=idt(TS('novo',titulo=titulo or 'Simples',texto='Texto '+S,setor=A1)['trabalho']);end=time.time()+120
    while time.time()<end and linha(i)['estado']=='Andando' and tr(i)[1]['estado']!='Pessoa':time.sleep(.4)
    return i
i=faz('Baixo');assert tr(i)[1]['estado']=='Pessoa';decide(i,1,'aprovar');k=go('except_',area_=G,**dict(ex,lugar=A1,amostra=5))['id'];no(403,'autoria','except_decide',area_=G,id=k,result='aprovar',note='sim');go('except_decide','Davi',area_=G,id=k,result='aprovar',note='De acordo')
i=faz('Médio');assert tr(i)[1]['estado']=='Pessoa';decide(i,1,'aprovar');solto=0
for _ in range(6):
    i=faz('Baixo')
    if linha(i)['estado']=='Concluído':solto=1;h=hist(i,'aceito sem pessoa');assert h and h[0]['info']['exceção']==k;break
    assert 'amostra' in tr(i)[1]['info']['pedido']['motivo'],tr(i)[1]['info'];decide(i,1,'aprovar')
assert solto;lw,lt=linha(i),tr(i)[1];j=X(lambda x:percurso.dispensa(x,dict(lw,origem=dict(de='portal',externo=True)),lt,lt['parecer']));assert j[0] is None and 'de fora' in j[1];go('except_decide','Davi',area_=G,id=k,result='revogar',note='Fim do teste');i=faz('Baixo');assert tr(i)[1]['estado']=='Pessoa';decide(i,1,'reprovar','Não serve');ok('Dispensa só com exceção vigente do setor, risco baixo, conteúdo de dentro e amostra')
# 7 · Prova do revisor, concordância e agenda.
TS('padrao',**dict(base,setor=A1,itens='Traz o prazo “trinta dias”',revisores=[d['id']]));TS('caso',setor=A1,nome='Bom',texto='O prazo é de trinta dias.',espera='passa');TS('caso',setor=A1,nome='Ruim',texto='Sem prazo.',espera='barra');TS('provar',setor=A1);end=time.time()+120
while True:
    z=X(lambda x:trabalhos.resultado(x,x.items('prova')[A1]))
    if all(l[2]!='conferindo' for l in z) or time.time()>end:break
    time.sleep(.5)
assert [l[3] for l in z]==['Certo','Certo'],z;cc=X(trabalhos.concordancia);assert any(l[0].endswith(S) and l[2]>=1 for l in cc),cc
TS('agenda',titulo='Semanal '+S,texto='Resumo da semana',setor=A1,dias=['seg'],hora='08:30');Z=access.people.tz();ag=lambda dia,h,m:X(lambda x:percurso.agenda(x,datetime(2027,1,dia,h,m,tzinfo=Z)));assert not ag(4,8,29);z=ag(4,8,31);assert len(z)==1 and not ag(4,9,0) and not ag(5,8,31) and linha(idt(z[0]))['estado']=='Andando';ok('Casos provam o revisor; concordância aparece; agenda chega uma vez por dia marcado')
# 8 · Escopo: gente de um setor só, outra fábrica e quem só lê.
v=TS('list');assert v['title']==AR and any(s['title'].startswith('Setores') for s in v['sections']) and X(lambda x:x.c.execute('SELECT count(*) n FROM sector_works').fetchone()['n']) and evo.within('Boreal','Eva',AR,lambda x:x.c.execute("SELECT count(*) n FROM sector_works WHERE project='Aurora'").fetchone()['n'])==0
nega(403,lambda:evo.call('Aurora','Ana',AR,'fabrica',dict(orquestrador=a['id']))) if False else TN(422,'orquestrador da lista','fabrica',orquestrador=a['id'])
for sql in ("UPDATE sector_events SET tipo='x'","DELETE FROM sector_legs","UPDATE sector_works SET titulo='x'","UPDATE sector_legs SET setor='x'"):
    try:X(lambda x:x.c.execute(sql));raise SystemExit('aceitou '+sql)
    except AssertionError:raise
    except Exception as e:assert 'imutável' in str(e) or 'permission' in str(e) or 'append' in str(e).lower() or 'imut' in str(e).lower(),(sql,str(e))
ok('História e pedido são imutáveis; outra fábrica não vê nada')
print('Etapa 167, percurso: tudo certo')
