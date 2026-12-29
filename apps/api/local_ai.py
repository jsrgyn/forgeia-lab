"""Modelos que rodam neste Mac: o que o servidor informa, se cabem na memória, o que sabem fazer e como instalar.
O cadastro é a conexão, como a de qualquer provedor. Aqui não há destino, chave nem envio fora do caminho único. Nada é baixado nem instalado."""
import json,os,threading
from pathlib import Path
import access,cofre,destinos,evo,fichas

AREA='IA · Local'
GB=1e9
SUGESTOES=json.loads(Path(__file__).with_name('modelos_locais.json').read_text())
CAPAZ={'ferramentas':'ferramentas','imagem':'imagem','embedding':'busca por significado','esquema':'resposta em formato fixo'}


# ---------- Memória ----------
def memoria():
    """Memória do Mac em bytes, informada por `sh lab32 up`. De dentro da máquina virtual não há como medir."""
    v=os.getenv('FORGEIA_MAC_MEMORIA','');return int(v) if v.isdecimal() and int(v)>0 else None
def gb(n):return f'{n/GB:.1f} GB'.replace('.',',')
def cabe(tamanho,total=None):
    """Regra da casa, e não do fabricante: o modelo aberto pede cerca de 20% além do arquivo. Até metade da memória, cabe. Até 70%, aperta."""
    total=total or memoria()
    if not tamanho or not total:return dict(situacao='sem medida',texto='O servidor não informou o tamanho: compare com a memória do Mac.' if not tamanho else 'A memória do Mac não foi informada. Use sh lab32 up para informar.')
    need=tamanho*1.2;part=need/total;t=f'pede cerca de {gb(need)}, e o Mac tem {round(total/2**30)} GB'
    return dict(situacao='cabe',texto='Cabe: '+t+'.') if part<=.5 else dict(situacao='aperta',texto='Cabe apertado: '+t+'. O Mac pode ficar lento.') if part<=.7 else dict(situacao='não cabe',texto='Não cabe com folga: '+t+'. O Mac pode travar ou o modelo pode não abrir.')


# ---------- Descoberta ----------
def pede(project,actor,r,path,body=None,segundos=15):
    """Um pedido curto de situação, sem conteúdo, pela mesma porta de saída."""
    import connections,sec97
    e=evo.within(project,actor,sec97.AREA,lambda x:sec97.egress(x,connections.HERE,'modelo','Pública','',envio=dict(destino=r['destino'],caminho=path,item=r['id'],segundos=segundos,ferramenta=connections.AREA,**(dict(corpo=json.dumps(body)) if body is not None else dict(metodo='GET'))),interno=True))
    if not e['ok']:raise cofre.Refused(e['motivo'])
    a=cofre.send(e['envio']);raw=a.read(4*2**20);return a.status,raw
def descobrir(project,actor,r,found):
    """Completa a lista com o que o servidor conta de cada modelo. Falha aqui não derruba a conferência: o que faltar fica como não informado."""
    import connections
    f=connections.ficha(r);d=f.get('descoberta') or {};P=r['caminhos'];versao=''
    def ask(path,body=None):
        try:s,raw=pede(project,actor,r,path,body);v=json.loads(raw) if s==200 else {};return v if isinstance(v,dict) else {}
        except (cofre.Refused,ValueError):return {}
    if d.get('versao') and P.get('versao'):
        v=ask(P['versao']);versao=str(fichas._at(v,d['versao']) or '')[:60]
        for m in found:
            if isinstance(n:=fichas._at(v,d.get('contexto') or ''),int):m['contexto']=n
            for k,p in d.get('capacidades',{}).items():
                if isinstance(b:=fichas._at(v,p),bool):m['capacidades'][k]=b
    if (t:=d.get('detalhe')) and P.get('detalhe'):
        for m in found[:30]:
            v=ask(P['detalhe'],dict(model=m['id']));L=fichas._at(v,t['capacidades'])
            if isinstance(L,list):m['capacidades'].update({ours:theirs in L for theirs,ours in t['nomes'].items()})
            if isinstance(n:=fichas._at(v,t['contexto']),int):m['contexto']=n
            m['licenca']=next((l.strip()[:80] for l in str(fichas._at(v,t['licenca']) or '').splitlines() if l.strip()),'')
    return versao
def no_ar(project,actor,r):
    """O servidor atende agora? Pede só a lista."""
    try:return pede(project,actor,r,r['caminhos']['modelos'],segundos=8)[0]==200
    except cofre.Refused:return False


# ---------- Prova do que o servidor não informou ----------
FERRAMENTA=dict(nome='hora',descricao='Informa a hora atual em uma cidade',parametros=dict(type='object',properties=dict(cidade=dict(type='string')),required=['cidade']))
ESQUEMA=dict(type='object',properties=dict(cor=dict(type='string')),required=['cor'],additionalProperties=False)
def provar(project,actor,r,modelo,before):
    """Corre à parte: abrir um modelo na memória pode levar minutos. Cada resposta diz como a capacidade foi conhecida."""
    import chamada,connections,conversa,model_profiles
    know=evo.within(project,actor,connections.AREA,lambda x:next((m.get('capacidades') or {} for m in connections.models(x.c,r['id']) if m['model']==modelo),{}))
    say=lambda M,**k:chamada.chamar(project,actor,r['id'],conversa.Pedido(modelo,mensagens=M,**k),{},'Pública','conferência',True)
    new={};text='';kind=''
    def prova(k,fn):
        try:new[k]=dict(tem=bool(fn()),como='testado agora')
        except conversa.Falha as e:
            if e.tipo not in ('formato','modelo'):raise
            new[k]=dict(tem=False,como='testado agora')
    try:
        if know.get('embedding',{}).get('tem'):
            a=chamada.chamar(project,actor,r['id'],conversa.Pedido(modelo,vetores=['ensaio']),{},'Pública','conferência',True);text=f"{modelo} devolveu um vetor de {len(a['vetores'][0])} números em {connections.tempo(a['segundos'])}."
        else:
            a=say([dict(papel='pessoa',texto='Diga OK')],teto=64);u=a['consumo'];text=f"{modelo} respondeu em {connections.tempo(a['segundos'])}, com {u['entrada']} tokens de entrada e {u['saida']} de saída."
            if not know.get('ferramentas',{}).get('como','').startswith('informado'):prova('ferramentas',lambda:say([dict(papel='pessoa',texto='Que horas são em Recife? Use a ferramenta.')],ferramentas=[FERRAMENTA],teto=300)['pedidos'])
            prova('esquema',lambda:say([dict(papel='pessoa',texto='Escolha uma cor.')],esquema=ESQUEMA,teto=300)['estruturado'])
    except (chamada.Recusa,chamada.Ocupado) as e:text=str(e);kind='tempo'
    except conversa.Falha as e:text=e.texto+' '+e.fazer;kind=e.tipo
    except Exception:text='A plataforma não conseguiu concluir a conferência. Tente de novo.';kind='formato';raise
    finally:
        def write(x):
            for m in connections.models(x.c,r['id']):
                if m['model']==modelo and new:x.log(x.c,x.org,x.actor,model_profiles.AREA,'conferir capacidade',dict(item=dict(m,capacidades={**(m.get('capacidades') or {}),**new},tools=new.get('ferramentas',{}).get('tem',m['tools']))))
        evo.within(project,actor,connections.AREA,write);connections.verdict(project,actor,r['id'],before,kind,not kind,text)
def comeca(*a):threading.Thread(target=provar,args=a,daemon=True).start()


# ---------- Tela ----------
def antigos(c):
    """Cadastros de antes da conexão única: só leitura."""
    return list({x['info']['item']['id']:x['info']['item'] for x in c.execute("SELECT info FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq",(AREA,))}.values())
def manage(c,org,project,actor,cmd,version,log):
    import ambiente,connections
    from catalog import require
    require(cmd.op=='list',403,'O cadastro é feito em Conexões')
    rows=[r for r in connections.records(c).values() if connections.local(r) and connections.situation(r)!='Revogada'];cats=connections.catalogs(c);total=memoria();out=[]
    for r in rows:
        cat=cats.get(r['id']) or {};mine={m['model'] for m in connections.models(c,r['id'])}
        out.append(dict(id=r['id'],titulo=f"{r['provider']} · {r['account']}",situacao=connections.situation(r),onde=destinos.address(r['destino']),versao=cat.get('versao') or 'não informada',em=cat.get('em') and evo.hora(cat['em']),
            modelos=[dict(id=m['id'],tamanho=gb(m['tamanho']) if m.get('tamanho') else 'tamanho não informado',contexto=m.get('contexto'),capacidades=[n for k,n in CAPAZ.items() if (m.get('capacidades') or {}).get(k)],licenca=m.get('licenca') or 'não informada',cabe=cabe(m.get('tamanho')),liberado=m['id'] in mine) for m in cat.get('modelos',[])[:50]]))
    return dict(version=version,trial=ambiente.trial(),memoria=f'{round(total/2**30)} GB' if total else '',servidores=out,sugestoes=dict(SUGESTOES,modelos=[dict(m,cabe=cabe(m['tamanho']*GB,SUGESTOES['memoria']*GB if not total else None)) for m in SUGESTOES['modelos']]),
        guias=[dict(id=f['id'],nome=f['nome'],porta=f['destino']['porta'],paginas=f['conferido']['paginas'],em=f['conferido']['em'],**f['guia']) for f in fichas.FICHAS.values() if f.get('local')],antigos=[dict(id=r['id'],modelo=r['model'],servidor=r['server'],licenca=r['license'],origem=r['source']) for r in antigos(c)],
        audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
