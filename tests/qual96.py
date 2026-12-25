"""Etapa 96 · falha → defeito → correção → novo SHA → reteste → decisão; evidência antiga não libera pacote novo; fila obedece ao portão."""
import copy,json,uuid
import evo,ci93,backlog,qual96 as M
from catalog import connect,dict_row
go,no=caller(M.AREA);C=ci93.AREA;tag=uuid.uuid4().hex[:4].upper();code='D9'+str(uuid.uuid4().int)[:4]
# API real dentro do contêiner isolado: servidor HTTP da revisão, chamado pelo teste.
API='''import json
from http.server import BaseHTTPRequestHandler


def total(itens):
    if not itens:
        raise ValueError("vazio")
    return sum(i["qtd"] * i["preco"] for i in itens)


class Pedido(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        corpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        try:
            situacao, saida = 200, {"total": total(corpo["itens"])}
        except (KeyError, ValueError):
            situacao, saida = 422, {"erro": "Pedido inválido"}
        self.send_response(situacao)
        self.end_headers()
        self.wfile.write(json.dumps(saida).encode())
'''
TEST='''import json, threading, unittest, urllib.error, urllib.request
from http.server import HTTPServer
from pedido import Pedido, total


class T(unittest.TestCase):
    def setUp(self):
        self.s = HTTPServer(("127.0.0.1", 0), Pedido)
        threading.Thread(target=self.s.serve_forever, daemon=True).start()

    def tearDown(self):
        self.s.shutdown(); self.s.server_close()

    def envia(self, corpo):
        q = urllib.request.Request("http://127.0.0.1:%d/" % self.s.server_port, json.dumps(corpo).encode())
        try:
            with urllib.request.urlopen(q, timeout=2) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_api_total(self):
        self.assertEqual(self.envia({"itens": [{"qtd": 2, "preco": 5}]}), (200, {"total": 10}))

    def test_api_vazio(self):
        self.assertEqual(self.envia({"itens": []})[0], 422)

    def test_soma(self):
        self.assertEqual(total([{"qtd": 1, "preco": 3}]), 3)
'''
good={'pedido.py':API+'\n\nLOTE = "'+tag+'"\n','test_pedido.py':TEST};broken=dict(good,**{'pedido.py':(API+'\n\nLOTE = "'+tag+'"\n').replace('i["qtd"] * i["preco"]','i["qtd"] + i["preco"]')})
p=go('project','Rui',area_=C,name='Pedidos '+tag,files=good,test='test_pedido',coverage=60,changed=50)['id'];push=lambda f,b:go('push','Rui',area_=C,id=p,type='commit',branch=b,files=f)['execucao']
go('requirement','Ana',code=code,title='Total do pedido',criteria='Soma quantidade vezes preço\nRecusa pedido vazio\nTela mostra o total')
no(403,'','case','Rui',requirement=code,criterion='CA1',name='test_api_total',scenario='positivo',steps='abc',expected='abc');K=lambda c,n,s:go('case','Carla',requirement=code,criterion=c,name=n,scenario=s,steps='Enviar pedido fictício',expected='Conforme critério')
K('CA1','test_api_total','positivo');K('CA2','test_api_vazio','negativo')
r1=push(broken,'v1');e=go('from_ci','Carla',run=r1);print(e);assert e['resultado']['falhou']==2 and len(e['defeitos_abertos'])==1;D=e['defeitos_abertos'][0]
chk=lambda e:go('check','Carla',requirement=code,sha=e['sha'],digest=e['digest']);g=chk(e);assert g['situacao']=='Bloqueada' and 'CA3 sem caso obrigatório' in g['motivos'] and 'test_soma: falhou, sem caso registrado' in g['motivos'] and g['criterios_com_caso']=='2/3',g   # critério sem cobertura rastreado
K('CA3','Tela do total','exceção');go('triage','Carla',id=D,severity='Crítica',priority='Normal');no(409,'outra revisão','fix','Rui',id=D,run=r1)
r2=push(good,'v2');go('fix','Rui',id=D,run=r2);no(409,'Não há execução','retest','Carla',id=D);e2=go('from_ci','Carla',run=r2);assert e2['sha']!=e['sha'] and e2['digest']!=e['digest'];assert go('retest','Carla',id=D)['estado']=='Fechado'
g=chk(e2);assert g['motivos']==['Tela do total: sem teste'],g;no(409,'Evidência incompleta','decide','Carla',requirement=code,sha=e2['sha'],digest=e2['digest'],result='aprovar',note='cedo demais')
# Teste real de interface no navegador isolado.
page='<!doctype html><html lang="pt-BR"><head><title>Pedido</title></head><body><label>Quantidade <input id="q"></label><button onclick="document.querySelector(\'output\').textContent=q.value*5">Calcular</button><output></output></body></html>'

go('web','Carla',run=r2,name='Tela do total',html=page,steps=[dict(action='fill',label='Quantidade',value='2'),dict(action='click',name='Calcular'),dict(action='expectText',text='10')]);g=chk(e2);assert g['situacao']=='Completa',g
no(403,'','decide','Rui',requirement=code,sha=e2['sha'],digest=e2['digest'],result='aprovar',note='x x x')
# Fila: sem decisão da versão integrada, QA não aprova.
with connect() as db:
    c=db.cursor(row_factory=dict_row);v=0
    def q(who,action,**k):
        global v
        v=backlog.execute(c,'Aurora',who,backlog.Command(action=action,code=code,expected=v,key=uuid.uuid4().hex,reason='Etapa 96',evidence='Evidência fictícia',**k))['version']
    q('Lia','Cadastrar',content=backlog.Ticket(problema='Total errado',objetivo='Somar pedido',perfis='Autoria',fluxo='Enviar pedido',regras='Quantidade vezes preço',referencias='Fictícia',prioridade='Alta',responsavel='Lia',dependencias=[]))
    for w,a in (('Lia','Especificar'),('Ana','Aprovar'),('Lia','Planejar'),('Rui','Aprovar'),('Lia','Programar'),('Rui','Aprovar'),('Lia','Integrar')):q(w,a)
def approve():
    with connect() as db:return backlog.execute(db.cursor(row_factory=dict_row),'Aurora','Carla',backlog.Command(action='Aprovar',code=code,expected=v,key=uuid.uuid4().hex,reason='Evidência conferida',evidence='Decisão da central'))['state']
def refused(text):
    try:approve()
    except HTTPException as x:assert x.status_code==409 and text in x.detail,x.detail
    else:raise AssertionError('fila aprovou sem '+text)
refused('Sem decisão');go('decide','Carla',requirement=code,sha=e2['sha'],digest=e2['digest'],result='aprovar',note='Matriz completa')
# Pacote novo não herda a decisão; falha posterior no mesmo SHA vira instável e derruba a decisão.
r3=push(dict(good,**{'pedido.py':API+'\n\nLOTE = "'+tag+'"\nVERSAO = 3\n'}),'v3');e3=go('from_ci','Carla',run=r3);assert chk(e3)['motivos']==['Tela do total: sem teste'];ok=lambda e:evo.within('Aurora','Carla',M.AREA,lambda x:M.cleared(x,code,e['sha'],e['digest']));assert ok(e2)[0] and ok(e3)==(False,'Sem decisão de qualidade para este pacote')
J='<testsuite name="x"><testcase name="test_api_total"><failure message="oscilou"/></testcase></testsuite>';z=go('report','Carla',format='junit',sha=e2['sha'],digest=e2['digest'],environment='externo',content=J);refused('instável');assert z['defeitos_abertos']
# Correção definitiva: r3 recebe tudo e a fila anda.
d=z['defeitos_abertos'][0];go('fix','Rui',id=d,run=r3);go('retest','Carla',id=d);go('web','Carla',run=r3,name='Tela do total',html=page,steps=[dict(action='fill',label='Quantidade',value='2'),dict(action='click',name='Calcular'),dict(action='expectText',text='10')]);go('decide','Carla',requirement=code,sha=e3['sha'],digest=e3['digest'],result='aprovar',note='Reteste concluído');assert approve()=='Documentação'
# Carga limitada no servidor descartável.
s=ci93.SAMPLE;f=go('project','Rui',area_=C,name='Carga '+tag)['id'];r=go('push','Rui',area_=C,id=f,type='commit',branch='main')['execucao'];go('load','Carla',run=r,call='frete.frete(2, 10)',requests=60);l=evo.within('Aurora','Carla',M.AREA,lambda x:list(x.items('execucao').values())[-1]['results'][0]);print(l['detail']);assert l['status']=='passou' and '60 pedidos' in l['detail'];no(422,'200','load','Carla',run=r,call='frete.frete(2, 10)',requests=5000);no(422,'modulo','load','Carla',run=r,call='__import__("os")')
# Formatos importados: pulado, instável, sem teste e falhou nunca se misturam.
S=dict(junit='<testsuite><testcase name="a"/><testcase name="b"><skipped/></testcase></testsuite>',robot='<robot><suite><test name="a"><status status="PASS"/></test><test name="b"><status status="FAIL">x</status></test></suite></robot>',jacoco='<report name="r"><counter type="LINE" missed="2" covered="8"/></report>',lcov='SF:a\nDA:1,1\nDA:2,0\nend_of_record',locust='Type,Name,Request Count,Failure Count\nGET,/a,10,0\nGET,/b,10,1\n,Aggregated,20,1',
 jest=json.dumps({'testResults':[{'assertionResults':[{'fullName':'a','status':'passed'},{'fullName':'b','status':'todo'}]}]}),playwright=json.dumps({'suites':[{'specs':[{'title':'a','tests':[{'status':'flaky'}]}],'suites':[{'specs':[{'title':'b','tests':[{'status':'expected'}]}]}]}]}),cucumber=json.dumps([{'elements':[{'name':'a','type':'scenario','steps':[{'result':{'status':'passed'}},{'result':{'status':'undefined'}}]}]}]),allure=json.dumps([{'name':'a','status':'broken'},{'name':'b','status':'unknown'}]),
 pact=json.dumps({'testResults':[{'interactionDescription':'a','success':True}]}),gatling=json.dumps({'assertions':[{'path':'Global','target':'p95','result':False}]}),sonarqube=json.dumps({'projectStatus':{'conditions':[{'metricKey':'cov','status':'ERROR','actualValue':'50','errorThreshold':'80'}]}}))
out={k:([i['status'] for i in M.parse(k,v)[0]] or M.parse(k,v)[1]) for k,v in S.items()};print(out);assert out['playwright']==['instável','passou'] and out['cucumber']==['sem teste'] and out['allure']==['falhou','indisponível'] and out['jacoco']['total']==10 and out['locust']==['passou','falhou'] and out['jest']==['passou','sem teste'] and out['junit']==['passou','pulado']
no(422,'formato esperado','report','Carla',format='jest',sha='a'*40,digest='sha256:'+'b'*64,environment='ext',content='{}');no(422,'XML','report','Carla',format='robot',sha='a'*40,digest='sha256:'+'b'*64,environment='ext',content='<!DOCTYPE a><robot/>')
no(404,'','case','Ivo','Boreal',requirement=code,criterion='CA1',name='abc',scenario='positivo',steps='abc',expected='abc');no(404,'','from_ci','Ivo','Boreal',run=r2);print('qual96 OK')
