"""Etapa 136 · React e React Native. Em instância descartável.
Do cadastro do agente à revisão humana: quem pode receber, o que roda no executor isolado, defeitos plantados e evidência presa à revisão.
Uso: . ./engine.sh; python3 -B tests/react136.py <instância>"""
import sys
sys.path.insert(0,'tests')
from apoio123 import Instance
INSIDE=r'''
import json,time,uuid,os,types
from fastapi import HTTPException
import access,admin,backlog,catalog,ci93,eng91,jobs,people,personas88,evo,qual96,rag81,react136 as M,roster,skills,library,zipfile,io,base64
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True);OWNER=os.environ['O'];AG='Pessoas e agentes'
def tx(fn,p=None,w=None):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if p:people.enter(c,p,w)
        r=fn(c)
        if p:assert c.execute('SELECT lab_person() p').fetchone()['p']==w,'a transação terminou em nome de outra pessoa'
        return r
def no(code,part,fn):
    try:fn()
    except HTTPException as e:
        text=json.dumps(e.detail,ensure_ascii=False);assert e.status_code==code and part in text,(e.status_code,text);return text
    raise AssertionError('não recusou: '+part)
def crew(name):
    def go(c):
        F=people.create_factory(c,OWNER,name+' '+S,'Geral','Produto');P={'dono':OWNER}
        for n,f,r in (('Íris Paz','Autoria',['curador','operador']),('Noé Lima','Engenharia',['curador','operador']),('Gil Costa','Operações',['operador']),('Nair Luz','QA',['curador','operador'])):
            k=n.split()[0];P[k]=people.add_person(c,F,f'{n} {name[-3:]} {S}');people.link(c,F,P[k],f,lead=True,roles=r)
        return F,P
    return tx(go)
A,P=crew('Fábrica Horta');B,Q=crew('Fábrica Vizinha')
def op(o,area=AG,who=OWNER,F=None,velho=False,**a):
    F=F or A
    # O índice da base termina em segundo plano e muda a versão do módulo no meio: como na tela, atualiza e repete.
    for i in range(6):
        try:return evo.finish(tx(lambda c:admin.manage(c,F,who,admin.Operation(area=area,op=o,args=a,expected=access.version(c))),F,who))
        except HTTPException as e:
            if i==5 or e.status_code!=409 or not str(e.detail).startswith(('Atualize a','Dados alterados','Módulo alterado')):raise
            time.sleep(.3)
ver=lambda i,**k:op('ver',id=i,**k)


ENG,CI,Q96,LIB,SK,DOC,PER=eng91.AREA,ci93.AREA,qual96.AREA,library.AREA,skills.AREA,'Biblioteca editorial',personas88.AREA
MW,MN=M.modelo('React'),M.modelo('React Native')
# 1 · Modelos pequenos, com dados inventados, e as habilidades com fonte.
assert open('/srv/teste136.tsx').read()==MW['src/apoio/teste.tsx'],'o apoio do modelo precisa ser o do executor'
for F_ in (MW,MN):M.limpa(F_);assert {'src/telas/Lista.tsx','src/telas/Detalhe.tsx','src/telas/Formulario.tsx','src/App.test.tsx'}<=set(F_) and 'Ainda não há mudas' in F_['src/telas/Lista.tsx'] and 'Tentar de novo' in F_['src/App.tsx']
H={t:M.habilidades(t) for t in M.TIPOS};assert [len(v) for v in H.values()]==[9,12] and all('https://' in h['sources'] for v in H.values() for h in v);ok('Modelos completos; 9 habilidades de React e 12 de React Native, com fonte')

# 2 · Reconhecer sem confundir.
D_=lambda *f:set(eng91.detect(list(f))[0])
assert 'React' in D_('web/package.json','web/src/App.tsx') and 'React Native' not in D_('web/package.json','web/src/App.tsx') and D_(*MN)=={'React Native'} and 'React Native' not in D_(*MW)
two=eng91.detect(['web/package.json','web/a.tsx','app/package.json','app/metro.config.js','app/b.tsx'])[0];assert two['React']['files']==['web/a.tsx'] and 'web/a.tsx' not in two['React Native']['files'] and 'app/b.tsx' in two['React Native']['files']
assert D_('package.json','app.json','App.tsx')=={'React Native'} and 'React Native' not in D_('pubspec.yaml','ios/Podfile','android/build.gradle','lib/a.dart');ok('React e React Native reconhecidos sem confusão, também lado a lado')

# 3 · Setor, regras e demanda até o desenvolvimento.
unit=op('create','Estrutura',kind='Unidade',name='Centro',owner=OWNER)['id'];N=op('create','Estrutura',kind='Setor',name='Técnico',parent=unit,owner=OWNER)['id'];orq=op('create',name='Orquestra',profession='orquestrador',level='Orquestrador',human=P['Noé'],node=N,ativar=True)['id']
TEXT={'global':'Responder em português','sistema':'Registrar quem decidiu','modulo':'Conferir o pedido antes de enviar','metamodelo':'pedido','fisico':'item.id → pedido.id','codigo':'Validar antes de gravar'}
for k,v in TEXT.items():
    d=tx(lambda c:catalog.run(c,A,OWNER,catalog.Action(op='start',first=k,lines=v)),A,OWNER);tx(lambda c:catalog.run(c,A,P['Nair'],catalog.Action(op='approve',id=d['id'],text='Conferido')),A,P['Nair'])
T=dict(problema='Mudas anotadas em papel',objetivo='Cadastrar mudas pela tela',perfis='Viveiro',fluxo='Abrir a lista e cadastrar',regras='Quantidade é número inteiro a partir de 1',referencias='V-01',prioridade='Alta',responsavel=P['Íris'],dependencias=[])
def go(code,who,action,content=None):
    n=tx(lambda c:len(backlog.history(c).get(code,[])),A,who);return tx(lambda c:backlog.execute(c,A,who,backlog.Command(action=action,code=code,expected=n,key=str(uuid.uuid4()),reason='Motivo',evidence='Evidência',content=content and backlog.Ticket(**content))),A,who)
def pronta(code):
    for who,a,c in ((P['Íris'],'Cadastrar',T),(P['Íris'],'Especificar',None),(OWNER,'Aprovar',None),(P['Íris'],'Planejar',None),(P['Noé'],'Aprovar',None)):e=go(code,who,a,c)
    assert e['state']=='Desenvolvimento',e['state'];return e['version']
VER={c:pronta(c) for c in ('D01','D02','D03')}
def pede(code):return tx(lambda c:jobs.manage(c,A,P['Íris'],jobs.Order(code=code,version=VER[code],action='solicitar',specialty='Programador')),A,P['Íris'])
ok('Três demandas em desenvolvimento, aprovadas por pessoas diferentes')

# 4 · Personas, ferramenta, habilidades, fontes e base: rascunho por uma pessoa, conferência por outra.
no(409,'Páginas e aplicativos',lambda:op('comecar',ENG,technology='React Native',name='Aplicativo do viveiro',demand='D02'))
op('seed','Personalidades e especializações');[op('install',PER,pack=p) for p in ('91','136')]
for a,c in personas88.catalog('136').items():
    r=op('exercise',PER,persona=a)
    if r['nota']<100:g=op('gold',PER,persona=a,scenario=c['scenario'],expected=c['gold'])['id'];op('gold_approve',PER,who=P['Nair'],id=g);r=op('exercise',PER,persona=a)
    assert r['nota']==100,(a,r)
TOOL,SKILL={},{}
for t,k in M.TIPOS.items():
    r=op('preparar',ENG,technology=t);assert any('Ferramenta' in f for f in r['preparado']) and any('publica a ferramenta' in f for f in r['proximo']),r
    again=op('preparar',ENG,technology=t);assert again['preparado'][0].startswith('Nada novo'),again
    i=next(i['id'] for i in tx(library.items,A,OWNER).values() if i['adapter']==k['ferramenta']);no(403,'',lambda:op('review',LIB,id=i));op('review',LIB,who=P['Noé'],id=i);op('publish',LIB,who=P['Noé'],id=i);TOOL[t]=i
    doc=next(d for d in op('list',DOC)['records'] if d['slug']=='fontes-'+k['base']);no(403,'',lambda:op('approve',DOC,id=doc['id']));op('approve',DOC,who=P['Noé'],id=doc['id'])
    r=op('preparar',ENG,technology=t);assert any('habilidades' in f for f in r['preparado']) and any('Base' in f for f in r['preparado']),r
    mine=[s for s in tx(skills.records,A,OWNER).values() if s['tools']==i];assert len(mine)==len(H[t]) and all(s['status']=='Rascunho' for s in mine);SKILL[t]=[s['id'] for s in mine]
    no(403,'',lambda:op('review',SK,id=mine[0]['id']))
    for s in mine:op('review',SK,who=P['Noé'],id=s['id']);op('activate',SK,id=s['id'])
for _ in range(60):
    b={x['id']:x for x in op('lista',rag81.AREA)['itens'] if x['id'].startswith('fontes-')}
    if len(b)==2 and all(x['situacao']=='Ativa' for x in b.values()):break
    time.sleep(.5)
assert all(x['situacao']=='Ativa' for x in b.values()),b
hit=op('search',rag81.AREA,alias='fontes-react-native',question='O cofre do aparelho guarda valores grandes?')['hits'];assert hit and 'cofre' in hit[0]['text'];ok('Ferramenta, habilidades e base conferidas por outra pessoa; a base responde com a fonte')

# 5 · Agente cadastrado com profissão, habilidades, ferramenta e base. Só ativa depois do exercício.
sug={p['id']:p for p in op('opcoes')['profissoes']};assert set(sug['desenvolvedor-react']['habilidades'])==set(SKILL['React']) and sug['desenvolvedor-react-native']['ferramentas']==[TOOL['React Native']] and not sug['programador']['habilidades']
def agente(nome,prof,t=None,**k):
    i=op('create',name=nome,profession=prof,human=P['Noé'],superior=orq,node=N,**(dict(skill_ids=SKILL[t][:9],tools=[TOOL[t]],bases=['fontes-'+M.TIPOS[t]['base']]) if t else {}),**k)['id'];no(409,'Faça o exercício',lambda:op('activate',id=i));r=op('validate',id=i);assert r['aprovado'],r;op('activate',id=i);return i
comum=agente('Programa Tudo','programador',priority=9);so=agente('Rita React','desenvolvedor-react',priority=8);op('edit',id=so,versao=op('ver',id=so)['versao'],tools=[TOOL['React']])
e=op('comecar',ENG,technology='React',name='Página do viveiro',demand='D01');assert any('Especialista React:' in x for x in e['equipe']) and any('Revisor de interface web' in x for x in e['equipe']) and not any('React Native' in x for x in e['equipe']),e
no(409,'já tem projeto',lambda:op('comecar',ENG,technology='React',name='Outra',demand='D01'));no(404,'Demanda não encontrada',lambda:op('comecar',ENG,technology='React',name='Outra',demand='D99'))
e=no(409,'Nenhum agente pode receber esta demanda de React',lambda:pede('D01'));assert 'Programa Tudo: sem habilidade de React em uso, sem a ferramenta Verificar projeto React' in e and 'Rita React: ' in e,e;ok('Sem habilidade ou ferramenta a atividade não é entregue, e a recusa diz o motivo de cada agente')
web=agente('Lia Web','desenvolvedor-react','React');app=agente('Teo Aplicativo','desenvolvedor-react-native','React Native')
P_={p['demand']:p for p in tx(lambda c:evo.Ctx(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],A,OWNER,CI,{},0,None).items('projeto'),A,OWNER).values()};no(409,'Peça primeiro a atividade',lambda:op('mudar',CI,who=P['Íris'],id=P_['D01']['id']))
pede('D01');e=op('comecar',ENG,technology='React Native',name='Aplicativo do viveiro',demand='D02');assert any('Especialista React Native' in x for x in e['equipe']) and any('aplicativo móvel' in x for x in e['equipe']) and not any('Especialista React:' in x for x in e['equipe']),e
pede('D02');own=lambda code:tx(lambda c:M.atividade(c,A,code)[1],A,OWNER);assert own('D01')==web and own('D02')==app,(own('D01'),own('D02'));pede('D03');assert own('D03')==comum;ok('Cada demanda foi para o agente certo; demanda comum continua com o programador')
op('project',ENG,name='Dois lados',files='web/package.json\nweb/a.tsx\napp/package.json\napp/metro.config.js\napp/b.tsx',demand='D03')
# A demanda D03 já tem atividade; o filtro é conferido direto.
no(409,'Separe em duas',lambda:tx(lambda c:M.escolhe(c,A,'D03',[]),A,OWNER))

# 6 · Revisão de verdade no executor isolado. O que roda, roda; a compilação nativa continua pendente.
run=lambda i:op('detail',CI,id=i);st=lambda r:{k:v['status'] for k,v in r['stages'].items()}
C={}
def push(code,files=None,who='Íris',**k):
    p=C.get(code) or P_.get(code) or next(p for p in tx(lambda c:evo.Ctx(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],A,OWNER,CI,{},0,None).items('projeto'),A,OWNER).values() if p.get('demand')==code);C[code]=p
    return run(op('push',CI,who=P[who],id=p['id'],type='pr',branch='mudanca',files=files or p['files'],**k)['execucao'])
r=push('D01');s=st(r);assert all(s[k]=='passou' for k in ('sintaxe','tipos','qualidade','testes','compilar','acessibilidade','captura','pacote')) and r['state']=='Aguardando aprovação',s
assert (r['demand'],r['agent']['name'],r['technology'])==('D01','Lia Web','React') and r['stages']['testes']['count']['passou']==7 and 'modo estrito' in r['stages']['tipos']['log'],r
web0=r
m=push('D02');s=st(m);assert all(s[k]=='passou' for k in ('sintaxe','tipos','qualidade','testes','compilar','pacote')) and s['nativa']=='pendente' and m['state']=='Aguardando aprovação' and m['stages']['testes']['count']['passou']==5 and 'android:' in m['stages']['compilar']['log'] and 'ios:' in m['stages']['compilar']['log'] and m['agent']['name']=='Teo Aplicativo' and 'Xcode' in m['stages']['nativa']['log'],s
ok('Página e aplicativo passam em todas as etapas de verdade e esperam uma pessoa; a compilação nativa segue pendente')

# 7 · Defeitos plantados, um por vez.
def troca(F,f,*ab):
    s=F[f]
    for a,b in ab:assert a in s,(f,a);s=s.replace(a,b)
    return {**F,f:s}
for nome,etapa,F in (('tipo errado','tipos',troca(MW,'src/tipos.ts',('quantidade: number','quantidade: string'))),('sintaxe','sintaxe',troca(MW,'src/App.tsx',('<main>','<main'))),('teste quebrado','testes',troca(MW,'src/App.test.tsx',('=== 3','=== 4'))),('sem rótulo','acessibilidade',troca(MW,'src/telas/Lista.tsx',('<ul className="lista">','<><input /><ul className="lista">'),('</ul>','</ul></>'))),
    ('hook em condição','qualidade',troca(MW,'src/App.tsx',('const rota = useRota()',"const rota = servico ? useRota() : ''"))),('acesso à rede','captura',troca(MW,'src/main.tsx',('const raiz',"fetch('https://exemplo.invalid/x').catch(() => 0)\nconst raiz"))),('pacote novo','qualidade',troca(MW,'package.json',('"react": "19.2.4"','"react": "19.2.4", "axios": "1.0.0"')))):
    b=push('D01',F);assert b['stages'][etapa]['status']=='falhou' and b['state']=='Reprovada',(nome,st(b));print('   ',nome,'→',b['stages'][etapa]['log'].splitlines()[0][:110])
for nome,etapa,F in (('tipo errado no aplicativo','tipos',troca(MN,'src/tipos.ts',('quantidade: number','quantidade: string'))),('teste quebrado no aplicativo','testes',troca(MN,'src/App.test.tsx',("'Pitangueira'","'Baobá'"))),('arquivo que não existe','compilar',troca(MN,'index.js',('./src/Raiz','./src/Sumiu')))):
    b=push('D02',F);assert b['stages'][etapa]['status']=='falhou' and b['state']=='Reprovada',(nome,st(b));print('   ',nome,'→',b['stages'][etapa]['log'].splitlines()[0][:110])
no(422,'',lambda:push('D01',{**MW,'node_modules/react/index.js':'x'}))
b=push('D02',troca(MN,'src/telas/Detalhe.tsx',('<View>','<div>'),('</View>','</div>')));assert b['state']=='Reprovada' and 'elemento da web' in b['stages']['qualidade']['log'],b['stages']['qualidade'];b=push('D02',MW|{'package.json':MN['package.json']});assert b['stages']['qualidade']['status']=='falhou'
no(422,'segredo escrito em src/servico.ts',lambda:push('D02',troca(MN,'src/servico.ts',('export const EX',"const apiKey = 'abcd1234efgh5678'\nexport const EX"))));no(422,'segredo escrito',lambda:push('D01',troca(MW,'src/servico.ts',('export const EX',"const chave = 'sk_live_abcdefgh1234'\nexport const EX"))))
b=push('D01',troca(MW,'src/tipos.ts',('nome: string','nome: string\n  senha?: string')));assert b['stages']['qualidade']['status']=='passou','campo de senha não é segredo'
no(422,'',lambda:push('D01',{**MW,'../fora.ts':'x'}));no(422,'',lambda:push('D01',{**MW,'a.sh':'x'}));no(422,'Falta o package.json',lambda:push('D01',{'src/a.ts':'x'}));ok('Todo defeito plantado foi recusado; segredo nem chega a ser gravado')

# 8 · Mudança de um arquivo pela tela e arquivos da atividade.
r=op('mudar',CI,who=P['Íris'],id=C['D01']['id'],path='src/telas/Lista.tsx',content=MW['src/telas/Lista.tsx'].replace('Mudas cadastradas','Mudas do viveiro'));r=run(r['execucao']);assert r['stages']['testes']['status']=='falhou' and 'src/telas/Lista.tsx' in r['arquivos'];no(404,'não existe',lambda:op('mudar',CI,who=P['Íris'],id=C['D01']['id'],path='src/nada.ts',remove=True));no(403,'',lambda:op('mudar',CI,who=Q['Íris'],id=C['D01']['id'],path='src/a.ts',content='x'))
def abre(i):f=op('arquivos',CI,id=i);return f,zipfile.ZipFile(io.BytesIO(base64.b64decode(f['content'])))
f,z=abre(web0['id']);n=z.namelist();assert {'RELATORIO.md','EVIDENCIA.json','capturas/celular.png','capturas/computador.png','pacote/index.html','pacote/app.js','codigo/src/App.tsx'}<=set(n) and z.read('capturas/celular.png')[:4]==b'\x89PNG',n;ev=json.loads(z.read('EVIDENCIA.json'));rel=z.read('RELATORIO.md').decode()
assert ev['demanda']=='D01' and ev['revisao']==web0['sha'] and ev['situacao']=='Aguardando aprovação' and ev['agente']['name']=='Lia Web' and '| tipos | passou |' in rel;zm=abre(m['id'])[1];assert 'Compilação nativa pendente' in zm.read('RELATORIO.md').decode() and all(b'__d(' in zm.read(f'pacote/{k}.js') for k in ('android','ios'));ok('Código, relatório, capturas e pacote em um arquivo, com a situação real escrita')

# 9 · A qualidade não aceita evidência parcial, de outra revisão nem de quem enviou.
op('requirement',Q96,who=P['Nair'],code='D01',title='Cadastrar mudas',criteria='Cadastrar pela tela')
for s_,n_ in (('positivo','Formulário salva e abre a muda nova'),('negativo','Formulário recusa campo errado e não salva')):op('case',Q96,who=P['Nair'],requirement='D01',criterion='CA1',name=n_,scenario=s_,steps='Abrir e cadastrar',expected='Muda na lista')
FR=troca(MW,'src/tipos.ts',('quantidade: number','quantidade: string'));ruim=push('D01',FR);assert st(ruim)['testes']=='passou' and st(ruim)['tipos']=='falhou',st(ruim);op('from_ci',Q96,who=P['Nair'],run=ruim['id']);dig=ci93.package(FR,ruim['name'],ruim['sha'][:12])[0]
no(409,'sem evidência completa',lambda:op('decide',CI,who=P['Nair'],id=ruim['id'],result='aprovar',note='quero passar'));no(409,'não gerou pacote',lambda:op('decide',Q96,who=P['Nair'],requirement='D01',sha=ruim['sha'],digest=dig,result='aprovar',note='parece bom'));ok('Teste verde sozinho não libera: a revisão parcial é recusada pela qualidade')

# 10 · Caminho completo, com todas as etapas de verdade.
op('requirement',Q96,who=P['Nair'],code='D02',title='Cadastrar mudas no aplicativo',criteria='Cadastrar pela tela')
for s_,n_ in (('positivo','Formulário salva e abre a muda nova'),('negativo','Formulário recusa campo errado')):op('case',Q96,who=P['Nair'],requirement='D02',criterion='CA1',name=n_,scenario=s_,steps='Abrir e cadastrar',expected='Muda na lista')
for code in ('D01','D02'):
    a=push(code);assert a['state']=='Aguardando aprovação' and a['stages'].get('nativa',{}).get('status') in (None,'pendente'),st(a);no(403,'Função exigida',lambda:op('decide',CI,who=P['Íris'],id=a['id'],result='aprovar',note='minha'))
    op('from_ci',Q96,who=P['Nair'],run=a['id']);q=dict(requirement=code,sha=a['sha'],digest=a['digest'],result='aprovar',note='Vi as capturas e os testes')
    # Revisão nova depois da evidência: a antiga deixa de valer.
    nova=troca(C[code]['files'],'LEIA-ME.md',('# Modelo','# Projeto'));b=push(code,nova);no(409,'não é da última revisão',lambda:op('decide',Q96,who=P['Nair'],**q));no(409,'revisão mais nova',lambda:op('decide',CI,who=P['Nair'],id=a['id'],result='aprovar',note='antiga'))
    op('from_ci',Q96,who=P['Nair'],run=b['id']);q.update(sha=b['sha'],digest=b['digest'])
    for who,ac in ((P['Íris'],'Programar'),(P['Noé'],'Aprovar'),(P['Íris'],'Integrar')):go(code,who,ac)
    no(409,'Portão de qualidade',lambda:go(code,P['Nair'],'Aprovar'));op('decide',Q96,who=P['Nair'],**q);op('decide',CI,who=P['Nair'],id=b['id'],result='aprovar',note='Revisão conferida');assert go(code,P['Nair'],'Aprovar')['state']=='Documentação'
    pr=next(c['key'] for s_ in op('list',ENG)['sections'] for c in s_['cards'] if any('Demanda '+code==l for l in c['lines']));t='React' if code=='D01' else 'React Native';bb=op('build',ENG,who=P['Noé'],id=pr,technology=t);assert bb['status']==('Verificada no ForgeIA' if code=='D01' else 'Compilação nativa pendente'),bb
ok('Do pedido à revisão humana nos dois tipos, com evidência só da última revisão')

# 11 · Quem perde a ferramenta deixa de enviar; outra fábrica não vê nada; pipeline próprio não troca as etapas.
op('suspend',LIB,who=P['Noé'],id=TOOL['React Native']);lost=tx(lambda c:M.falta(c,roster.roster(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],A)[app],'React Native'),A,OWNER);assert any('fora de uso' in x for x in lost),lost;no(409,'está em cancelado',lambda:push('D02'))
assert not op('list',CI,who=Q['Íris'],F=B)['sections'][0]['cards'];no(404,'',lambda:op('arquivos',CI,who=Q['Íris'],F=B,id=web0['id']))
import pipe94
no(409,'sequência fixa',lambda:op('yaml',pipe94.AREA,who=P['Noé'],target=C['D01']['id'],yaml=pipe94.dump(pipe94.TEMPLATES['Integração por commit e PR'])))
# Sobra uma demanda com projeto e atividade, para o roteiro da tela (tela136).
VER['D04']=pronta('D04');op('comecar',ENG,technology='React',name='Página da horta',demand='D04');pede('D04');print('react136 OK')
'''
i=Instance(sys.argv[1])
if i.sql('select count(*) from people where owner')=='0':i.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
r=i.python(INSIDE,prazo=900,O=i.sql('select person from people where owner'));print(r);assert 'react136 OK' in r
