"""Etapa 155 · mídia contra o servidor de contrato, em instância descartável de homologação. Sem serviço real e sem gasto.
Uso: . ./engine.sh; python3 -B tests/midia155.py <instância>"""
import json,subprocess,sys,time
from pathlib import Path
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
from rede150 import Rede
t=Instance(sys.argv[1]);assert t.env=='staging';ok=lambda s:print('·',s,flush=True);W=t.project+'-worker-1';M=t.project+'-montagem-1'
if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
D=ROOT/'.local/tmp/midia155';D.mkdir(parents=True,exist_ok=True)
def faz(nome,*a):
    raw=subprocess.run(['docker','exec',M,'python','-c','import subprocess,sys,imageio_ffmpeg as f;n="/tmp/"+sys.argv[1];subprocess.run([f.get_ffmpeg_exe(),"-v","error","-y",*sys.argv[2:],n],check=True);sys.stdout.buffer.write(open(n,"rb").read())',nome,*a],capture_output=True,check=True).stdout;(D/nome).write_bytes(raw);return f'.local/tmp/midia155/{nome}',nome
extra=[faz('img.png','-f','lavfi','-i','testsrc=size=1024x1024:rate=1','-frames:v','1'),faz('vid.mp4','-f','lavfi','-i','testsrc2=size=1280x720:rate=24:duration=5','-c:v','libx264','-b:v','9M','-minrate','9M','-maxrate','9M','-bufsize','9M','-pix_fmt','yuv420p','-movflags','+faststart'),faz('voz.mp3','-f','lavfi','-i','sine=frequency=300:duration=6'),faz('voz.wav','-f','lavfi','-i','sine=frequency=300:sample_rate=24000:duration=6')]
F=g=RUI=''
base=(ROOT/'tests/provedores150_base.py').read_text()+r"""
import arquivos,midia,roster
MID=midia.AREA
def liga(prov,modelos,**k):
    i=nova(prov,'midia',F,who=OWNER,**k);aprova(i,F);r=op('conferir',F=F,id=i);assert r['ok'],r
    for m,w,p in modelos:op('liberar',F=F,id=i,modelo=m,trabalhos=w,fonte='Tarifa de ensaio',**(dict(preco_peca=p) if w[0] in connections.MIDIA else dict(preco_entrada=1,preco_saida=2,contexto=32000,saida=2000)))
    return i
peca=lambda i:evo.within(F,OWNER,MID,lambda x:x.get('peca',i))
def pede(**a):r=op('pedir',MID,F,**{**dict(titulo='Peça de ensaio',texto='Barraca de frutas'),**a});return r['identificadores'][0]
def ate(i,fim=(midia.PRONTA,*midia.REFAZ),s=100):
    end=time.time()+s
    while time.time()<end:
        p=peca(i)
        if p['estado'] in fim:return p
        time.sleep(.4)
    raise AssertionError((p['estado'],p['motivo'],p['consultas']))
def reserva(p):return evo.within(F,OWNER,MID,lambda x:x.get('reserva',p['reserva'],fin112.AREA))
def video(texto,**k):i=pede(faz='video',texto=texto,segundos=5,**k);assert peca(i)['estado']==midia.ESPERA;op('confirmar',MID,F,id=i);return i
"""
def dentro(code,prazo=170,novo=False):
    b=base if novo else base.replace("A,RUI=crew('Fábrica Farol')",'')+f'F=A={F!r};RUI={RUI!r}\n';return t.python(b+code,O='Pdonoinstancia',K=json.dumps(r.keys),prazo=prazo)
pico=lambda c:round(float(subprocess.run(['docker','exec',c,'cat','/sys/fs/cgroup/memory.peak'],capture_output=True,text=True).stdout or 0)/2**20,1)
with Rede(t,['midia'],extra) as r:
    try:
        # A fábrica nasce aqui; o resto do ensaio usa a mesma.
        out=dentro(r"""
F=A
g=liga('Gemini Developer',[('gemini-3.1-flash-image',['Imagem','Edição de imagem'],.04),('gemini-omni-1.2-flash',['Vídeo'],.1),('gemini-3.8-flash-tts',['Fala'],.02),('contrato-1',['Análise','Revisão'],0)])
print('F='+F+'|'+g+'|'+RUI)""",novo=True);F,g,RUI=out.split('F=')[1].strip().split('|')
        print(dentro(r"""
o=nova('OpenAI','midia',F,who=OWNER);aprova(o,F);op('conferir',F=F,id=o);L={m['id']:m for m in op('modelos',F=F,id=o)['itens']};assert 'sora-2' not in L and L['gpt-image-2']['desliga']=='2027-02-10' and L['gpt-image-2.6-flare']['faz']==['Imagem','Edição de imagem'],L
assert not any(m['id'].startswith('veo') for m in op('modelos',F=F,id='"""+g+r"""')['itens'])
no(409,'já desligou',lambda:op('liberar',F=F,id=o,modelo='sora-2',trabalhos=['Vídeo'],preco_peca=1,fonte='Ensaio'));no(409,'desligou a API de vídeo em 24/09/2026',lambda:op('liberar',F=F,id=o,modelo='gpt-image-2.6-flare',trabalhos=['Vídeo'],preco_peca=1,fonte='Ensaio'));no(409,'06/01/2027',lambda:op('liberar',F=F,id=o,modelo='tts-1',trabalhos=['Fala'],preco_peca=1,fonte='Ensaio'))
op('liberar',F=F,id=o,modelo='gpt-image-2',trabalhos=['Imagem'],preco_peca=.03,fonte='Tarifa de ensaio');m=next(m for m in item(o,F)['modelos']);assert '10/02/2027' in m['aviso'] and m['preco']=='USD 0.03 por imagem',m
v=op('list',MID,F);tab=next(s for s in v['sections'] if s['title']=='O que cada modelo faz')['table']['rows'];assert any(l[1]=='gpt-image-2' and l[4]=='10/02/2027' for l in tab),tab
ok('Desligados não aparecem para escolha; gpt-image-2 mostra 10/02/2027; vídeo e fala da OpenAI são recusados com a explicação')
# Agente de vídeo numa fábrica que só tem OpenAI
F2,R2=crew('Só OpenAI');c2=op('create',F=F2,provider='OpenAI',account='midia',expires='2030-01-01',teto=50,moeda='USD',valor=K['midia'])['id']
def falta(c):
    r=dict(id=str(uuid.uuid4()),function='Designer',profession='diretor-video',superior='',human='',duties='x');return [i['texto'] for i in roster.lacks(c,c.execute("select current_setting('lab.project') p").fetchone()['p'],r,'',{},{}) if 'Diretor' in i['texto']]
w=tx(falta,F2,OWNER);assert w and 'desligou a API de vídeo' in w[0],w;assert tx(falta,F,OWNER)==[],tx(falta,F,OWNER);ok('Diretor de vídeo só com OpenAI não ativa: '+w[0])
"""));
        print(dentro(r"""
import base64
# Resposta imediata, por provedor
i=ate(pede(faz='imagem'));assert i['estado']==midia.PRONTA and i['modelo']=='gpt-image-2' and i['valor']=={'USD':.03} and reserva(i)['state']=='Conciliada',i;ref=i['resultado']['arquivo'];ok('Imagem na resposta imediata; modelo mais barato entre os liberados; custo lançado')
e=ate(pede(faz='edicao',texto='Mais luz',referencia=ref,direitos=True));assert e['estado']==midia.PRONTA and e['modelo']=='gemini-3.1-flash-image' and e['entradas'][0]['versao']==1,e
f=ate(pede(faz='fala',texto='Bom dia',voz='Kore',voz_propria=True));assert f['estado']==midia.PRONTA and f['resultado']['nome'].endswith('.wav'),f
vi=ate(video('Praça CASO-imediato'));assert vi['estado']==midia.PRONTA and vi['consultas']==0,vi;vl=ate(video('Praça cheia',referencia=ref,direitos=True));assert vl['estado']==midia.PRONTA and vl['consultas']>=3 and vl['valor']=={'USD':.5} and vl['resultado']['tamanho']>5_000_000,vl;ok(f"Vídeo imediato e vídeo demorado: {vl['consultas']} consultas, {vl['resultado']['tamanho']/1e6:.1f} MB, USD 0,50")
for faz,caso in (('imagem','recusa'),('video','falhou')):
    p=ate(video('Praça CASO-'+caso) if faz=='video' else pede(faz=faz,texto='Barraca CASO-'+caso));assert p['estado']==(midia.RECUSADA if caso=='recusa' else midia.FALHOU) and not p['resultado'] and 'texto do provedor' not in p['motivo'],p;print('  ',faz,caso,p['estado'],p['motivo'],reserva(p)['state'])
ok('Recusa de conteúdo aparece com o motivo, sem nova tentativa')
for faz,caso,frase in (('imagem','corrompido','corrompida'),('imagem','trocado','tipo trocado'),('video','corrompido','corrompido'),('video','trocado','tipo trocado')):
    p=ate(video('Praça CASO-'+caso) if faz=='video' else pede(faz=faz,texto='Barraca CASO-'+caso));assert p['estado']==midia.FALHOU and frase in p['motivo'] and not p['resultado'] and reserva(p)['state']=='Conciliada',p
ok('Arquivo corrompido e tipo trocado, em imagem e vídeo: nada entra em Arquivos produzidos e o custo fica lançado')
p=ate(video('Praça CASO-vencido'));assert p['estado']==midia.PRONTA and p['trocas']==1,p;p=ate(video('Praça CASO-vencesempre'));assert p['estado']==midia.FALHOU and 'venceu' in p['motivo'],p;ok('Endereço vencido: pede outro ao provedor, sem gerar de novo. Se não houver, para com o motivo')
p=ate(pede(faz='imagem',texto='Barraca CASO-queda'));assert p['estado']==midia.SEM and reserva(p)['state']=='Sem resposta',(p,reserva(p));q=op('repetir',MID,F,id=p['id'],texto='Barraca simples');q=ate(q['id']);assert q['estado']==midia.PRONTA and q['tentativa']==2 and q['reserva']!=p['reserva'];ok('Queda no meio: não repete sozinha, mantém a reserva, e a pessoa pede de novo com outro custo')
i=video('Praça CASO-demora');ate(i,(midia.GERANDO,));op('cancelar',MID,F,id=i);p=ate(i);assert p['estado']==midia.CANCELADA and 'Cancelada no provedor' in p['motivo'],p;ok('Cancelamento chega ao provedor')
""",300))
        S=r.seen();V=lambda c,m='POST':[x for x in S if x.get('pedido')==c and x['metodo']==m and x['caminho'].endswith('/interactions')];assert not [x for x in S if x.get('recusa')],[x['recusa'] for x in S if x.get('recusa')];assert len(V('recusa'))+sum(x.get('pedido')=='recusa' for x in S)<=2 and len(V('vencido'))==1 and any(x['caminho'].endswith('/cancel') for x in S)
        assert all(r.keys['midia'] not in json.dumps(x) for x in S) and r.keys['midia'] not in r.logs()
        # Reinício no meio de um vídeo e queda com o pedido no ar
        i=dentro("i=video('Praça CASO-reinicio');ate(i,(midia.GERANDO,));print('ID',i)").split('ID ')[1].strip();subprocess.run(['docker','restart','-t','2',W],check=True,capture_output=True)
        print(dentro(f"p=ate({i!r},s=150);assert p['estado']==midia.PRONTA,p;n=sum(1 for r in evo.within(F,OWNER,MID,lambda x:list(x.items('reserva',fin112.AREA).values())) if r['id']==p['reserva']);assert n==1;ok('Worker reiniciado durante o vídeo: terminou o mesmo pedido, uma reserva, USD '+str(p['valor']['USD']))"))
        assert len([x for x in r.seen() if x.get('pedido')=='reinicio' and x['caminho'].endswith('/interactions') and x['metodo']=='POST'])==1
        i=dentro("i=video('Praça CASO-lento');ate(i,(midia.ENVIO,));time.sleep(2);print('ID',i)").split('ID ')[1].strip();subprocess.run(['docker','kill',W],check=True,capture_output=True);subprocess.run(['docker','start',W],check=True,capture_output=True)
        print(dentro(f"p=ate({i!r});assert p['estado']==midia.SEM and 'não repete sozinha' in p['motivo'] and reserva(p)['state']=='Sem resposta',p;time.sleep(8);assert peca(p['id'])['estado']==midia.SEM;ok('Worker morto com o pedido no ar: não gera outro, guarda a reserva e pede decisão')"));assert len([x for x in r.seen() if x.get('pedido')=='lento'])==1
        # Fala e transcrição nos outros provedores
        print(dentro(r"""
o=next(k for k,v in tx(connections.records,F,OWNER).items() if v['provider']=='OpenAI');e=liga('ElevenLabs',[('eleven_v4',['Fala'],.01),('scribe_v3',['Transcrição'],.001)])
f=ate(pede(faz='fala',texto='Bom dia',voz='VozDoCatalogo01',voz_propria=True));assert f['estado']==midia.PRONTA and f['onde'].startswith('ElevenLabs') and f['resultado']['nome'].endswith('.mp3'),f
t=ate(pede(faz='transcricao',referencia=f['resultado']['arquivo'],direitos=True));assert t['estado']==midia.PRONTA and t['onde'].startswith('ElevenLabs'),t
op('liberar',F=F,id=o,modelo='gpt-transcribe',trabalhos=['Transcrição'],preco_peca=.0001,fonte='Tarifa de ensaio');t=ate(pede(faz='transcricao',referencia=f['resultado']['arquivo'],direitos=True));assert t['estado']==midia.PRONTA and t['modelo']=='gpt-transcribe',t
op('liberar',F=F,id=o,modelo='gpt-image-2.6-flare',trabalhos=['Edição de imagem'],preco_peca=.001,fonte='Tarifa de ensaio');im=ate(pede(faz='imagem'));d=ate(pede(faz='edicao',texto='Mais luz',referencia=im['resultado']['arquivo'],direitos=True));assert d['estado']==midia.PRONTA and d['modelo']=='gpt-image-2.6-flare',d
ok('Fala e transcrição na ElevenLabs, transcrição e edição com arquivo na OpenAI')
i=op('produzir',MID,F,titulo='Feira do bairro',objetivo='Divulgar a feira de orgânicos',voz='VozDoCatalogo01',voz_propria=True,anima='todas',segundos=5,roteiro='Barraca de frutas | Tem fruta fresca\nPraça cheia | Venha no sábado')['id'];op('confirmar',MID,F,cadeia=i);end=time.time()+240
L=lambda:evo.within(F,OWNER,MID,lambda x:(x.get('cadeia',i),midia.partes(x,x.get('cadeia',i))))
while time.time()<end and (c:=L())[0]['estado']=='Em produção' and not any(p['estado'] in midia.REFAZ for p in c[1].values()):time.sleep(1)
assert c[0]['estado']=='Aguardando decisão',[(k,p['estado'],p['motivo']) for k,p in c[1].items()];A_=tx(lambda k:arquivos.ver(arquivos.olhar(k,F,OWNER),c[0]['final']['arquivo']),F,OWNER);raw=tx(lambda k:arquivos.conteudo(k,arquivos.acha(arquivos.olhar(k,F,OWNER),c[0]['final']['arquivo'])),F,OWNER);assert A_['ia']['selo']=='Gerado por IA' and A_['tipo']=='Vídeo' and 'Gerado por IA'.encode() in raw and all(p['resultado']['hash'] for p in c[1].values());by={p['id']:p for p in c[1].values()}
v0,m0=c[1]['video',0],c[1]['montagem',0];assert v0['entradas'][0]['hash']==c[1]['imagem',0]['resultado']['hash'] and [e['hash'] for e in m0['entradas']]==[c[1]['video',0]['resultado']['hash'],c[1]['video',1]['resultado']['hash'],c[1]['fala',0]['resultado']['hash']];ok(f"Cadeia completa contra o contrato: {len(c[1])} partes, cada uma com arquivo, versão e impressão; final de {len(raw)/1e6:.1f} MB esperando decisão");print('CADEIA',i)
""",300))
        print('memória, pico em MiB: montagem',pico(M),'· worker',pico(W),'· api',pico(t.project+'-api-1'))
        assert not [x for x in r.seen() if x.get('recusa')],[x['recusa'] for x in r.seen() if x.get('recusa')]
        print('midia155 OK',F)
    except AssertionError as e:
        print(str(e)[-3500:]);print(subprocess.run(['docker','logs','--tail','15',W],capture_output=True,text=True).stdout);print([(x['caminho'],x.get('pedido'),x['recusa']) for x in r.seen() if x.get('recusa')][-4:]);raise SystemExit(1)
