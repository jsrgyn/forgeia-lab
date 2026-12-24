"""Ensaio de integração. Entrada JSON gerada exclusivamente pelo runner local."""
import sys,json,uuid,time,base64,hashlib,io,wave
from admin import Operation,manage
from catalog import connect,dict_row
import orch58, audio65, devkit68
assert orch58.ENV=='simulation'
scripts=json.load(sys.stdin)
tag=uuid.uuid4().hex[:10]
def call(area,actor,op='list',**args):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        view=manage(c,'Aurora',actor,Operation(area=area))
        if op=='list':return view
        return manage(c,'Aurora',actor,Operation(area=area,op=op,expected=view['version'],args=args))

def step(actor,op,**args):
    return call(orch58.AREA,actor,op,**args)

def audio_check():
    job=next(j for j in call(audio65.AREA,'Ana')['jobs'] if j['status']=='Aprovado')
    content=base64.b64decode(call(audio65.AREA,'Ana','download',id=job['id'])['content'])
    assert hashlib.sha256(content).hexdigest()==job['hash']
    with wave.open(io.BytesIO(content)) as wav: assert wav.getnframes()>0
    print('WAV já aprovado',job['id'],len(content))

def programming():
    def dev(actor,op,**args):return call(devkit68.AREA,actor,op,**args)
    key=dev('Lia','demand')['id']
    dev('Rui','approve_plan',id=key)
    assert dev('Lia','red',id=key)['stage']=='Teste vermelho'
    assert dev('Lia','implement',id=key,candidate='corrigida')['stage']=='Teste verde'
    dev('Rui','review',id=key,verdict='aprovar',note='Validação do código de cliente da campanha')
    assert dev('Carla','qa',id=key)['stage']=='Aprovado por QA'
    print('QA',key)

def deliver(area):
    start=time.monotonic()
    if area=='Programação':programming()
    else:
        if area=='Social & Conteúdo':audio_check()
        sys.argv=['campaign79','Kit de '+area]
        exec(compile(scripts[area],area,'exec'),{'__name__':'__main__'})
    print(tag,area,'OK',round(time.monotonic()-start,2),'s')

groups=[['Marketing','Programação','Design','Social & Conteúdo','Vendas'],
        ['Dados','Finanças','Jurídico','Operações','Direção']]
previous=''
for areas in groups:
    p=step('Lia','request',title='Campanha local '+tag,areas=areas,
           request='Campanha fictícia com página, anúncio, imagem, vídeo, áudio aprovado, e-mails, proposta, demonstrativo, contrato, incidente e painel. '+previous)
    key=p['id']
    print(tag,'plano',key)
    step('Rui','approve_plan',plan=key)
    p=step('Davi','tick',plan=key,interrupt=True)
    assert len(p['effects'])==1 and p['tasks'][0]['status']=='executando'
    for _ in range(10):
        p=step('Davi','tick',plan=key)
        ready=[t for t in p['tasks'] if t['status']=='revisão']
        assert ready,p['status']
        for t in ready:
            assert t['author']!=t['reviewer']
            if t['persona']:deliver(t['area'])
            p=step(t['reviewer_human'],'review',plan=key,task=t['id'],reviewer=t['reviewer'],decision='aprovar')
        if p['status']=='Aguardando aprovação final':break
    p=step('Davi','final',plan=key)
    assert len(p['effects'])==len(areas)+1 and p['status']=='Entregue'
    print(key,p['status'],p['used'])
    previous='Plano anterior concluído '+key
