import base64,struct,zlib,json
from fastapi import HTTPException
import design49 as d
from admin import manage,Operation
from catalog import connect,dict_row

def denied(status,fn):
    try:fn()
    except HTTPException as e:assert e.status_code==status,(e.status_code,status,e.detail)
    else:raise AssertionError('esperava '+str(status))

def png(w=2,h=2):
    def chunk(k,v):return struct.pack('>I',len(v))+k+v+struct.pack('>I',zlib.crc32(k+v))
    raw=b''.join(b'\0'+b'\xff'*w*3 for _ in range(h))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')

b64=lambda x:base64.b64encode(x).decode()
EVIL=b'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 10 10" onload="alert(1)"><script>alert(2)</script><rect width="10" height="10" fill="url(https://example.invalid/x)"/><image xlink:href="https://example.invalid/a.png"/><circle cx="5" cy="5" r="4" fill="#0b5"/></svg>'
TOKENS={'color':{'text':{'$type':'color','$value':'#777777'},'background':{'$type':'color','$value':'#ffffff'},
        'focus':{'$type':'color','$value':'#1a4fd6'}},'size':{'target':{'$type':'dimension','$value':'24px'}}}

clean,removed=d.svg(EVIL)
assert 'script' not in clean and 'onload' not in clean and 'example.invalid' not in clean and '<circle' in clean and removed==4,(clean,removed)
denied(422,lambda:d.svg(b'<!DOCTYPE svg [<!ENTITY a "x">]><svg xmlns="http://www.w3.org/2000/svg">&a;</svg>'))
assert d.png(png(3,4))==(3,4)
denied(422,lambda:d.png(b'GIF89a'+b'\0'*30))
denied(422,lambda:d.tokens({'color':{'x':{'$type':'color','$value':'red'}}}))
assert d.tokens({'s':{'$type':'dimension','$value':{'value':2,'unit':'rem'}}})['s']['value']=='2rem'
assert d.contrast('#000000','#ffffff')==21.0 and d.contrast('#777777','#ffffff')<4.5
f=d.figma(d.fixture('Figma'))
assert [x['name'] for x in f['frames']]==['principal','vazio','erro'] and f['version']=='2'
k=d.canva(d.fixture('Canva'))
assert k[0]['export']['path']=='/rest/v1/exports' and k[0]['export']['method']=='POST'
print('SVG sanitizado com',removed,'remoções, DTD recusado, PNG, tokens W3C, contraste e projeções Figma/Canva OK')

with connect() as db,db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    def send(who,op='list',project='Aurora',**args):
        view=manage(c,project,who,Operation(area=d.AREA))
        if op=='list':return view
        return manage(c,project,who,Operation(area=d.AREA,op=op,args=args,expected=view['version']))
    view=send('Ana','list')
    for n,fn in (('Lara','Designer'),('Otto','Pesquisa UX'),('Iris UI','UI'),('Alba','Acessibilidade')):
        roster_view=manage(c,'Aurora','Ana',Operation(area='Pessoas e agentes'))
        manage(c,'Aurora','Ana',Operation(area='Pessoas e agentes',op='create',args=dict(name=n,function=fn,human='Ana'),expected=roster_view['version']))
    assert {x['function'] for x in send('Ana')['team']}=={'Designer','Pesquisa UX','UI','Acessibilidade'}
    denied(403,lambda:send('Ana','create',title='x',goal='x',audience='x',constraints='x'))
    denied(422,lambda:send('Lia','create',title='Cadastro',goal='x',audience='x',constraints='x',demand='D999999'))
    i=send('Lia','create',title='Cadastro de clientes',goal='Reduzir erros',audience='Atendimento',constraints='Sem dados reais')['id']
    denied(409,lambda:send('Lia','wireframe',id=i,screens=[]))
    send('Lia','journey',id=i,steps=['Abrir cadastro','Preencher','Confirmar'])
    denied(422,lambda:send('Lia','wireframe',id=i,screens=[dict(state='principal',title='Clientes',message='')]))
    send('Lia','wireframe',id=i,screens=[dict(state='principal',title='Clientes',message=''),
        dict(state='vazio',title='Sem clientes',message='Nenhum cliente cadastrado.'),
        dict(state='erro',title='Falha',message='Não foi possível salvar. Revise os campos.')])
    send('Lia','tokens',id=i,tokens=TOKENS)
    denied(422,lambda:send('Lia','asset',id=i,name='logo.svg',adapter='Figma',license='Pirata',origin='x',data=b64(EVIL)))
    send('Lia','asset',id=i,name='logo.svg',adapter='Figma',license='Própria',origin='figma:arquivo-ficticio',alt='Logotipo fictício',data=b64(EVIL))
    send('Lia','asset',id=i,name='foto.png',adapter='Mockups',license='Licenciada',origin='mockup local',alt='Foto ilustrativa',data=b64(png()))
    denied(409,lambda:send('Lia','asset',id=i,name='foto.png',adapter='Mockups',license='Licenciada',origin='mockup local',alt='Foto',data=b64(png())))
    denied(409,lambda:send('Lia','prototype',id=i))
    denied(422,lambda:send('Lia','responsive',id=i,breakpoints=[333],layout='x'))
    send('Lia','responsive',id=i,breakpoints=[320,390,1280],layout='Coluna única até 768 px')
    send('Lia','prototype',id=i)
    denied(403,lambda:send('Rui','prototype',id=i))
    r=send('Lia','review',id=i)
    assert not r['passed'] and not r['checks']['1.4.3']['ok'] and r['kind']=='Revisão automática'
    denied(409,lambda:send('Carla','usability',id=i,participants=3,tasks='t',findings='f',consent=True))
    TOKENS['color']['text']['$value']='#1f2937'
    send('Lia','tokens',id=i,tokens=TOKENS)
    r=send('Lia','review',id=i)
    assert r['passed'] and r['ratio']>=4.5,r
    denied(403,lambda:send('Lia','usability',id=i,participants=3,tasks='t',findings='f',consent=True))
    denied(409,lambda:send('Ana','approve',id=i,reason='ok'))
    send('Carla','usability',id=i,participants=3,tasks='Cadastrar e corrigir erro',findings='Mensagem de erro compreendida',consent=True)
    denied(403,lambda:send('Lia','approve',id=i,reason='ok'))
    send('Ana','approve',id=i,reason='Critérios atendidos')
    item=next(x for x in send('Ana')['records'] if x['id']==i)
    v1=item['version']
    send('Lia','asset',id=i,name='foto.png',adapter='Mockups',license='Licenciada',origin='mockup local v2',alt='Foto ilustrativa',data=b64(png(4,4)))
    item=next(x for x in send('Ana')['records'] if x['id']==i)
    assert item['approval'] is None and item['stage']=='Protótipo' and item['version']==v1+1 and len(item['assets']['foto.png'])==2
    denied(409,lambda:send('Rui','deliver',id=i))
    send('Lia','review',id=i)
    send('Carla','usability',id=i,participants=2,tasks='Repetir cadastro',findings='Sem bloqueios',consent=True)
    send('Ana','approve',id=i,reason='Versão 2 aprovada')
    denied(403,lambda:send('Carla','deliver',id=i))
    send('Rui','deliver',id=i)
    item=next(x for x in send('Rui')['records'] if x['id']==i)
    p=item['handoff']['package']
    assert item['stage']=='Entrega para desenvolvimento' and p['version']==item['version'] and p['publication']=='Nenhuma publicação externa'
    assert p['usability']['kind']=='Teste com pessoas' and all(v['ok'] for v in p['criteria'].values())
    assert send('Lia','contract',adapter='Figma')['status']=='Integração externa não verificada'
    assert not send('Eva',project='Boreal')['records']
    print('Briefing a entrega v'+str(item['version'])+', reprovação automática, teste com pessoas, aprovação invalidada por nova versão, separação de papéis e isolamento Boreal OK')
