"""Etapa 155 · produção de mídia na simulação: peças, regras, cadeia inteira e montagem. Sem rede e sem gasto.
Uso: . ./engine.sh; sh tests/suite.sh midia155_sim"""
import json,time,uuid
from fastapi import HTTPException
import access,admin,arquivos,connections,evo,fin112,midia,montagem,people
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True);A='Aurora'
def tx(fn,p=A,w=None):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if p:people.enter(c,p,w or DONA)
        return fn(c)
DONA='Ana'
with connect() as db:people.system(db.cursor(row_factory=dict_row))
def op(o,area=midia.AREA,who=None,**a):who=who or DONA;return evo.finish(tx(lambda c:admin.manage(c,A,who,admin.Operation(area=area,op=o,args=a,expected=access.version(c))),A,who))
def no(code,part,fn):
    try:r=fn()
    except HTTPException as e:assert e.status_code==code and part in str(e.detail),(e.status_code,e.detail);return str(e.detail)
    raise AssertionError('não recusou: '+part+' '+str(r)[:200])
peca=lambda i:evo.within(A,DONA,midia.AREA,lambda x:x.get('peca',i))
def ate(i,fim,s=90):
    end=time.time()+s
    while time.time()<end:
        p=peca(i)
        if p['estado'] in fim:return p
        time.sleep(.5)
    raise AssertionError((p['estado'],p['motivo']))
con=op('create',connections.AREA,provider='Simulador',account='midia '+S,teto=50,expires='2099-01-01')['id']
op('liberar',connections.AREA,id=con,modelo='ensaio-imagem',trabalhos=['Imagem','Edição de imagem']);op('liberar',connections.AREA,id=con,modelo='ensaio-video',trabalhos=['Vídeo']);op('liberar',connections.AREA,id=con,modelo='ensaio-voz',trabalhos=['Fala']);op('liberar',connections.AREA,id=con,modelo='ensaio-voz',trabalhos=['Transcrição']);op('liberar',connections.AREA,id=con,modelo='ensaio-completo',trabalhos=['Análise','Revisão']);op('conferir',connections.AREA,id=con)
no(422,'Modelo de mídia só faz trabalho de mídia',lambda:op('liberar',connections.AREA,id=con,modelo='ensaio-imagem',trabalhos=['Análise']));no(409,'não faz vídeo',lambda:op('liberar',connections.AREA,id=con,modelo='ensaio-imagem',trabalhos=['Vídeo']));ok('Modelo de mídia só é liberado para o que faz')
v=op('list');assert {f['title'] for s in v['sections'] for f in s['forms']}>={'Gerar imagem','Editar imagem','Gerar vídeo','Gerar fala','Transcrever áudio'},v['sections'][0]
# Regras de conteúdo
base=dict(faz='imagem',titulo='Feira '+S,texto='Barraca de frutas numa praça, manhã de sol')
no(409,'menos de 18 anos',lambda:op('pedir',**dict(base,texto='Uma criança brincando na praça')));no(409,'menos de 18 anos',lambda:op('pedir',**dict(base,pessoa='menor')));no(422,'autorizacao',lambda:op('pedir',**dict(base,pessoa='sim')));no(409,'não é clonada',lambda:op('pedir',faz='fala',titulo='Voz x',texto='Bom dia a todos'));ok('Menor de idade, pessoa real sem autorização e voz clonada são recusados')
r=op('pedir',**base,quantidade=2,proporcao='1:1');assert len(r['identificadores'])==2 and 'BRL 0.02' in r['texto'],r;P=[ate(i,(midia.PRONTA,midia.FALHOU)) for i in r['identificadores']];assert all(p['estado']==midia.PRONTA and p['valor']=={'BRL':.01} for p in P),P
f=tx(lambda c:arquivos.ver(arquivos.olhar(c,A,DONA),P[0]['resultado']['arquivo']));assert f['ia']['selo']=='Peça simulada' and f['situacao']=='Aguardando decisão' and f['tipo']=='Imagem' and f['decisoes']==[] ,f;ok('Duas imagens, cada uma com custo próprio, em Arquivos produzidos e esperando outra pessoa decidir')
img=P[0]['resultado']['arquivo'];no(409,'direito de usar',lambda:op('pedir',faz='edicao',titulo='Editar x',texto='Mais sol',referencia=img));e=ate(op('pedir',faz='edicao',titulo='Editar '+S,texto='Mais sol',referencia=img,direitos=True)['identificadores'][0],(midia.PRONTA,midia.FALHOU));assert e['estado']==midia.PRONTA and e['entradas'][0]['hash']==P[0]['resultado']['hash'],e
fala=ate(op('pedir',faz='fala',titulo='Aviso '+S,texto='Feira aberta no sabado',voz_propria=True)['identificadores'][0],(midia.PRONTA,midia.FALHOU));assert fala['estado']==midia.PRONTA,fala
t=ate(op('pedir',faz='transcricao',titulo='Transcrever '+S,referencia=fala['resultado']['arquivo'],direitos=True)['identificadores'][0],(midia.PRONTA,midia.FALHOU));assert t['estado']==midia.PRONTA,t;assert tx(lambda c:arquivos.conteudo(c,arquivos.acha(arquivos.olhar(c,A,DONA),t['resultado']['arquivo']))).decode()=='Feira aberta no sabado';ok('Edição com referência presa por versão e hash; fala e transcrição de volta ao mesmo texto')
i=op('pedir',faz='video',titulo='Video '+S,texto='Câmera passa pelas frutas',segundos=4,referencia=img,direitos=True)['identificadores'][0];assert peca(i)['estado']==midia.ESPERA;time.sleep(4);assert peca(i)['estado']==midia.ESPERA;op('confirmar',id=i);q=ate(i,(midia.PRONTA,midia.FALHOU));assert q['estado']==midia.PRONTA and q['valor']=={'BRL':.04},q;ok('Vídeo espera confirmação e cobra por segundo')
i=op('pedir',faz='video',titulo='Video b'+S,texto='Outra cena',segundos=4)['identificadores'][0];op('cancelar',id=i);assert peca(i)['estado']==midia.CANCELADA
no(422,'3 a 15 segundos',lambda:op('pedir',faz='video',titulo='Longo x',texto='Outra cena',segundos=30))
# Cadeia inteira: roteiro escrito pelo modelo, imagens, narração, uma cena em movimento, montagem e revisão
cad=lambda i:evo.within(A,DONA,midia.AREA,lambda x:(x.get('cadeia',i),sorted(((k,p['estado'],p['motivo']) for k,p in midia.partes(x,x.get('cadeia',i)).items()))))
no(409,'não é clonada',lambda:op('produzir',titulo='Filme x',objetivo='Divulgar a feira'));i=op('produzir',titulo='Filme '+S,objetivo='Divulgar a feira de orgânicos do bairro',cenas=2,anima='primeira',segundos=3,voz_propria=True,proporcao='9:16',marca='Tom alegre')['id'];assert cad(i)[0]['estado']==midia.ESPERA;op('confirmar',cadeia=i);end=time.time()+170
while time.time()<end and (c:=cad(i))[0]['estado']=='Em produção' and not any(p[1] in midia.REFAZ for p in c[1]):time.sleep(1)
assert c[0]['estado']=='Aguardando decisão',c;assert [p[0] for p in c[1]]==[('fala',0),('imagem',0),('imagem',1),('marca',0),('montagem',0),('roteiro',0),('video',0)],c
fin=c[0]['final'];f=tx(lambda k:arquivos.ver(arquivos.olhar(k,A,DONA),fin['arquivo']));raw=tx(lambda k:arquivos.conteudo(k,arquivos.acha(arquivos.olhar(k,A,DONA),fin['arquivo'])));info,_=montagem.pede('conferir',[raw],tipo='vídeo');assert f['tipo']=='Vídeo' and f['legenda'] and (info['largura'],info['altura'])==(720,1280) and len(f['ia']['entradas'])==3 and 'IA simulada'.encode() in raw,(f,info)
open('/tmp/final155.mp4','wb').write(raw)
out=next(p for p in access.jobs(A) if p!=DONA and 'aprovar' in [d['id'] for d in tx(lambda k:arquivos.ver(arquivos.olhar(k,A,p),fin['arquivo']),A,p)['decisoes']]);print('FINAL',fin['nome'],info,'decide:',out)
s=next(s for s in op('list')['sections'] if s['title']=='Produções');k=next(k for k in s['cards'] if k['key']==i);assert len(k['table']['rows'])==7 and k['badge']=='Aguardando decisão',k;ok('Cadeia completa na simulação, com a trilha de 7 partes e o vídeo final esperando decisão')
# Montagem recusa o que não abre
for raw_,tipo,frase in ((b'\x89PNG\r\n\x1a\n'+b'x'*50,'imagem','corrompida'),(raw[:len(raw)//2],'vídeo','corrompido'),(raw,'imagem','tipo trocado'),(b'{"erro":1}','áudio','não abre')):
    try:montagem.pede('conferir',[raw_],tipo=tipo);raise SystemExit('aceitou '+frase)
    except montagem.Recusa as e:assert frase in str(e),(frase,str(e))
ok('Arquivo corrompido, cortado ou de tipo trocado é recusado')
print('midia155_sim OK')
