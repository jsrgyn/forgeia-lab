"""Etapa 153 · ponte pessoal com um programa falso no lugar do Claude Code. Não usa o programa oficial, login nem assinatura.
Uso: . ./engine.sh; python3 -B tests/ponte153.py <instância>"""
import json,os,re,signal,subprocess,sys,tempfile,time
from pathlib import Path
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
t=Instance(sys.argv[1]);assert t.env=='staging';ok=lambda s:print('·',s,flush=True)
# Nenhum caminho de credencial no código da ponte.
for f in ('ponte_ia.py','apps/api/pessoal.py'):
    s=(ROOT/f).read_text();assert not re.search(r'credentials|keychain|security find|\.claude/|\.claude\b(?!\.com)|auth\.json|OAUTH|API_KEY|CLAUDE_CONFIG|\.codex|setup-token',s,re.I),f
r=subprocess.run(['sh','lab32','ponte-ia'],cwd=ROOT,env=dict(os.environ,FORGEIA_ENV='simulation'),capture_output=True,text=True);assert r.returncode and 'simulação não oferece' in r.stderr,r
ok('Nenhum caminho de credencial no código; a simulação não oferece a ponte')
if t.sql("select count(*) from people where person='Pdonoinstancia'")=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
D=Path(tempfile.mkdtemp(prefix='ponte153-'));fake=D/'claude';log=D/'log';limite=D/'limite'
fake.write_text(f'''#!{sys.executable}
import json,os,sys,time
if '--version' in sys.argv:print('9.9.9 (falso)');sys.exit()
p=sys.stdin.read();open({str(log)!r},'a').write(json.dumps(dict(argv=sys.argv[1:],env=sorted(os.environ),pasta=os.listdir('.'),cwd=os.getcwd(),texto=p,pid=os.getpid()))+'\\n')
def diz(t,erro=False):print(json.dumps(dict(type='result',is_error=erro,result=t,usage=dict(input_tokens=40,cache_read_input_tokens=5,output_tokens=9))));sys.exit(int(erro))
if 'DEMORA' in p:time.sleep(25)
if os.path.exists({str(limite)!r}):diz('You have hit your usage limit',True)
if 'QUEBRA' in p:print('nada');sys.exit()
if 'alternativas' in p:diz(json.dumps(dict(alternativas=['A','B'],recomendação='A',objetivo='Confirmar',pergunta='')))
if 'esquema' in p:diz(json.dumps(dict(objetivo='Confirmar o pedido',entrevista={{k:'Atendimento' for k in ('Quem usa?','Qual problema?','Qual fluxo?','Como validar?')}},pergunta='')))
diz('Bom dia da ponte')
''');fake.chmod(0o755)
vistos=lambda:[json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []
def abre():
    p=subprocess.Popen([sys.executable,'-u','-B','-c',f'import ponte_ia;ponte_ia.servir({t.project!r},{str(fake)!r})'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True,env=dict(os.environ,ANTHROPIC_API_KEY='nao-pode-chegar'))
    for l in p.stdout:
        if m:=re.search(r'uso único: (\S+)',l):return p,m[1]
    raise AssertionError(p.stderr.read())
def fecha(p):os.killpg(p.pid,signal.SIGTERM);p.wait(15)
src=(ROOT/'tests/essencial122.py').read_text();src=src[src.index("INSIDE=r'''")+11:];src=src[:src.index("demand('Autoria','Cadastrar',0,content=T);v=job")].replace("name='Manual de pedidos',agent=ag)","name='Manual de pedidos',agent=ag,sensitivity='Interna')")
BASE="""
import chamada,conversa,pessoal
C='IA · Conexões'
def pergunta(who,texto='Oi',klass='Interna',F=None,parada=None,**r):
    try:return chamada.chamar(F or globals()['F'],P[who],'ponte',conversa.Pedido('Claude Code','Seja breve',[dict(papel='pessoa',texto=texto)]),r,klass,parada=parada)
    except (chamada.Recusa,chamada.Ocupado,chamada.Cancelado,conversa.Falha) as e:return type(e).__name__+' '+getattr(e,'tipo','')+' '+str(e)
ponte=lambda who:area(who,C)['ponte']
"""
q,codigo=abre()
try:
    out=t.python(src+BASE+f"CODIGO={codigo!r}\n"+r"""
v=ponte('Autoria');assert v['aberta'] and not v['ligada'] and v['versao']=='9.9.9 (falso)' and v['termos']['pagina'].startswith('https://code.claude.com')
assert 'não está ligada' in area('Autoria',C,'ponte_desligar',409)['detail'];assert 'leu os termos' in area('Autoria',C,'ponte_ligar',409,codigo=CODIGO,aceite=False,trabalhos=False)['detail'];assert 'Código errado' in area('Autoria',C,'ponte_ligar',409,codigo='AAAA-AAAA',aceite=True,trabalhos=False)['detail']
assert 'só atende a pessoa' in pergunta('Autoria',origem='tela')
area('Autoria',C,'ponte_ligar',codigo=CODIGO.lower(),aceite=True,trabalhos=True);assert ponte('Autoria')['ligada'] and ponte('Produto')['de_outra'] and not ponte('Produto')['ligada'] and 'já está ligada' in area('Produto',C,'ponte_ligar',409,codigo=CODIGO,aceite=True,trabalhos=True)['detail'];ok('Ligada com código de uso único e aceite dos termos; código errado, repetido e sem aceite recusados')
a=pergunta('Autoria',origem='tela');assert a['texto']=='Bom dia da ponte' and a['custo']=='assinatura pessoal, sem valor informado' and a['valor'] is None and a['consumo']['entrada']==45 and a['consumo']['medido'],a
for w,r in (('Produto',dict(origem='tela')),('Autoria',{}),('Autoria',dict(origem='agenda'))):x=pergunta(w,**r);assert isinstance(x,str) and x.startswith('Recusa'),(w,r,x)
for k in ('Pessoal','Sensível'):assert 'não passa pela ponte' in pergunta('Autoria',klass=k,origem='tela')
x=0
try:chamada.chamar(F,P['Autoria'],'ponte',conversa.Pedido('Claude Code','',[dict(papel='pessoa',texto='Oi')],ferramentas=[dict(nome='f',descricao='d',esquema=dict(type='object'))]),dict(origem='tela'))
except conversa.Falha as e:x='só leva texto' in str(e)
assert x;assert 'passa do limite' in pergunta('Autoria','a'*200001,origem='tela');assert 'formato' in pergunta('Autoria','QUEBRA',origem='tela');ok('Recusados: outra pessoa, sem marca da tela, agenda, dado Pessoal ou Sensível, ferramenta e texto grande')
import threading
par=chamada.Parada();R=[];h=threading.Thread(target=lambda:R.append(pergunta('Autoria','DEMORA',origem='tela',parada=par)));h.start();time.sleep(2);assert 'um pedido por vez' in pergunta('Autoria',origem='tela');par();h.join(8);assert R and R[0].startswith('Cancelado'),R;time.sleep(1.5);assert isinstance(pergunta('Autoria',origem='tela'),dict);ok('Um pedido por vez; Parar encerra o programa e libera a vez')
demand('Autoria','Cadastrar',0,content=T);v=job('Autoria');assert 'Claude Code' in v['engines']['Analista']['name'],v['engines'];job('Autoria','solicitar',specialty='Analista');print('FAB',F,P['Autoria'])
with connect() as db:
    pass
""",prazo=170);print('\n'.join(l for l in out.splitlines() if l.startswith('·') and ('Ligada' in l or 'Recusados' in l or 'Um pedido' in l)));_,F,W=re.search(r'FAB (\S+) (\S+)',out)[0].split()
    see=lambda:json.loads(t.sql(f"select row_to_json(j) from (select id,state,attempts,audit,result from jobs where project='{F}' order by id desc limit 1) j"))
    def ate(ok,s=60):
        end=time.time()+s
        while time.time()<end:
            j=see()
            if ok(j):return j
            time.sleep(.4)
        raise AssertionError((j['state'],j['audit'][-3:]))
    j=ate(lambda j:j['state'] in ('concluído','falhas'));s=j['result']['saida'];assert j['state']=='concluído' and s['metricas']['conexao']=='Claude Code · ponte pessoal' and s['metricas']['custo']=='assinatura pessoal, sem valor informado',s;ok('Trabalho pedido na tela atendido pela ponte, com fonte, tokens e custo sem valor')
    L=vistos();assert all(x['pasta']==[] and 'ponte-ia-' in x['cwd'] and 'ANTHROPIC_API_KEY' not in x['env'] and x['argv'][x['argv'].index('--tools')+1]=='' and '--strict-mcp-config' in x['argv'] and '--no-session-persistence' in x['argv'] for x in L) and not any(Path(x['cwd']).exists() for x in L);assert not any('Oi' in ' '.join(x['argv']) for x in L);ok(f'{len(L)} chamadas: pasta vazia e apagada, sem ferramenta, sem chave de API no ambiente, texto fora da linha de comando')
    # Limite da assinatura: espera. Depois, outro trabalho com a marca de agenda não usa a ponte.
    limite.touch();novo="insert into jobs(project,code,version,specialty,emergency,priority,requested_by,payload,audit) select project,code,version,'{e}',false,1,requested_by,jsonb_set(payload,'{{especialidade}}','\"{e}\"'),'{a}'::jsonb from jobs where id=%s"%j['id']
    t.sql(f"update jobs set state='cancelado' where false");n=len(vistos());t.sql(novo.format(e='Arquiteto',a='[{"origem":"tela"}]'));k=ate(lambda j:j['state'] not in ('fila','executando'));assert k['state']=='aguardando' and k['attempts']==0 and 'limite da sua assinatura' in k['audit'][-1]['motivo'],k['audit'];ok('Limite da assinatura: '+k['audit'][-1]['motivo'])
    fecha(q);q=None;t.sql(f"update jobs set available=now() where id={k['id']}");time.sleep(13);k=see();assert k['state']=='aguardando';assert len(vistos())>n;n=len(vistos())
    t.sql(novo.format(e='QA',a='[]'));z=ate(lambda j:j['state'] not in ('fila','executando'));assert len(vistos())==n and 'ponte' not in json.dumps(z['audit']+[z['result'] and z['result']['saida']]).lower(),z;ok('Ponte fechada: o trabalho continua esperando, sem passar para outra conexão; trabalho sem a marca da tela não usa a ponte')
    assert t.docker('exec',t.project+'-api-1','sh','-c','ls /tmp/ponte-ia.sock 2>/dev/null; true').strip()=='';limite.unlink();q,codigo=abre();time.sleep(1);code=f"import pessoal;assert pessoal.fala(dict(op='ligar',project={F!r},person={W!r},nome='Íris',codigo={codigo!r},trabalhos=True))['ok']";t.python(code);t.sql(f"update jobs set available=now() where id={k['id']}")
    end=time.time()+60
    while (st:=t.sql(f"select state from jobs where id={k['id']}"))!='concluído' and time.time()<end:time.sleep(.5)
    assert st=='concluído',(st,t.sql(f"select audit->-1 from jobs where id={k['id']}"));ok('Ponte aberta de novo: o trabalho termina nela')
    two=subprocess.run([sys.executable,'-B','-c',f'import ponte_ia;ponte_ia.servir({t.project!r},{str(fake)!r})'],cwd=ROOT,capture_output=True,text=True,timeout=30);assert two.returncode and 'Já existe uma ponte' in two.stderr,two
    dump=t.sql("select string_agg(info::text,' ') from admin_log where action like '%ponte pessoal%'");assert codigo not in dump and 'Bom dia' not in dump and 'DEMORA' not in dump;ok('Segunda ponte recusada; registro sem código nem conteúdo');print('ponte153 OK')
finally:
    if q:fecha(q)
