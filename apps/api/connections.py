"""Conexões com provedores: o único cadastro de onde um modelo responde, com chave, teto por mês, alcance e modelos liberados.
O que muda de um provedor para outro está na ficha dele. A chave fica cifrada no cofre e o pedido sai pelo serviço de saída. Na simulação só existe o tipo Simulador."""
from datetime import date,timedelta
from typing import Literal
from uuid import uuid4,uuid5,UUID
import json,time
from pydantic import BaseModel,Field
import access
from catalog import digest,require
import ambiente,cofre,destinos,ensaio,evo,fichas,geradores
from fichas import SIMULADOR

AREA='IA · Conexões'
HERE='Servidor de modelos deste Mac'
AVISOS=[50,80,100]
TRABALHOS=['Análise','Raciocínio complexo','Programação','Revisão','QA','Embeddings']
MIDIA={n:k for k,n in geradores.FAZ.items()}   # trabalho de mídia → capacidade na ficha
# Produtos com login próprio não são conexão com chave.
PESSOAIS={'Codex com ChatGPT':'Usa o seu login no programa oficial. Para trabalho de agente, cadastre a OpenAI com chave.','Claude Code':'Usa o seu login no programa oficial. Para trabalho de agente, cadastre a Anthropic com chave.'}
SITUACOES={'Não verificada':'Use Conferir chave.','Verificada':'','Recusada':'Confira a chave no painel do provedor e cadastre outra.','Sem saldo':'Ponha crédito ou aumente o limite no painel do provedor.','Limite atingido':'Espere alguns minutos e confira de novo.','Fora do ar':'Tente mais tarde. Se continuar, confira a página de situação do provedor.','Vencida':'Cadastre outra conexão com validade nova.','Revogada':'Cadastre outra conexão.'}


class Config(BaseModel,extra='forbid'):
    provider:str
    account:str=Field(pattern=r'^[A-Za-zÀ-ÿ0-9][A-Za-zÀ-ÿ0-9 ._-]{0,39}$')
    expires:date
    teto:float|None=Field(default=None,gt=0,le=10**6)
    moeda:Literal['BRL','USD']='BRL'
    classe:Literal['Pública','Interna','Pessoal']='Interna'
    alcance:list[str]=Field(default=[],max_length=60)
    tempo:int|None=None
    saida:int|None=None
    simultaneos:int|None=None


# ---------- Registro ----------
def now(r):
    """Registro de antes do cadastro único: os campos novos nascem vazios, e sem teto ele não é usado por agente."""
    r=dict(dict(teto=None,moeda='BRL',alcance=[],ajustes={},conferida=None,last=None,ensaio='',criada=None),**r)
    if 'situacao' not in r:r['situacao']='Não verificada'
    if 'caminhos' not in r and r.get('destino'):
        p=r['destino']['caminhos'];r['caminhos']=dict(modelos=p[0],conversa=p[1] if len(p)>1 else '')
    return r
def records(c):
    return {r['info']['item']['id']:now(r['info']['item']) for r in c.execute("SELECT info FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq",(AREA,))}
def catalogs(c,one=None):
    """Última lista de modelos que cada provedor informou."""
    return {r['info']['catalogo']['id']:r['info']['catalogo'] for r in c.execute("SELECT DISTINCT ON (info->'catalogo'->>'id') info FROM admin_log WHERE area=%s AND info ? 'catalogo' AND (%s::text IS NULL OR info->'catalogo'->>'id'=%s) ORDER BY info->'catalogo'->>'id',seq DESC",(AREA,one,one))}
def get(c,ident):r=records(c).get(str(ident));require(r,404,'Conexão indisponível');return r
def known():return [*([SIMULADOR] if ambiente.trial() else fichas.FICHAS)]
def ficha(r):return SIM_FICHA if r['provider']==SIMULADOR else fichas.FICHAS[r['provider']]
SIM_FICHA=dict(fichas.FICHAS['Compatível'],nome=SIMULADOR,midia=geradores.SIMULADO)
def limite(r,k):return r['ajustes'].get(k) or ficha(r)['limites'].get(k,1)
def local(r):return bool(r.get('destino')) and r['destino']['nome']==destinos.MAC
def vendor(r):
    """Nome do fornecedor que precisa estar aprovado em Segurança e privacidade."""
    return SIMULADOR if r['provider']==SIMULADOR else HERE if local(r) else r['destino']['nome'] if ficha(r).get('informado') and r.get('destino') else r['provider']
def free(r):return local(r)   # roda no próprio computador: sem cobrança e sem teto
def situation(r):return 'Revogada' if r['status']=='Revogado' else 'Vencida' if date.fromisoformat(r['expires'])<date.today() else r['situacao']


def target(r,d):
    """Destino liberado para esta conexão, montado aqui: a pessoa só informa endereço quando o provedor não é conhecido."""
    f=ficha(r);names=f['destino']['caminhos']
    if f.get('local'):
        require(not {'onde','nome','porta','base','servidor'}&set(d),422,'O destino deste servidor é fixo');out=dict(fichas.destino(f),cabecalho='bearer' if d.get('valor') else '')
    elif not f.get('informado'):
        require(not {'onde','nome','porta','base','servidor'}&set(d),422,'O destino deste provedor é fixo');out=fichas.destino(f)
    else:
        mac=d.get('onde')=='mac';port=str(d.get('servidor') or '') if mac else str(d.get('porta') or 443)
        if mac:require(port.isdecimal() and int(port) in destinos.MAC_PORTS,422,'Escolha o servidor de modelos deste Mac')
        require(port.isdecimal() and len(port)<6,422,'Porta inválida');base='/v1' if mac else str(d.get('base') or '/v1').rstrip('/');names={k:base+p.removeprefix('/v1') for k,p in names.items() if p}
        out=dict(esquema='http' if mac else 'https',nome=destinos.MAC if mac else str(d.get('nome') or '').strip().lower(),porta=int(port),caminhos=list(names.values()),cabecalho='' if mac and not d.get('valor') else 'bearer')
    why=destinos.wrong(out);require(not why,422,why)
    # Com outro nome, a parada e o teto do fornecedor não alcançariam a conexão.
    owner=next((k for k,x in fichas.FICHAS.items() if x['destino']['nome']==out['nome']),None);require(not f.get('informado') or not owner or out['nome']==destinos.MAC,422,f'Este endereço é do provedor {owner}. Cadastre a conexão com ele');return out,names


# ---------- Alcance ----------
def reach(c,org,project,values):
    """`Fábrica`, ou lugares e agentes pela mesma cadeia da configuração por escopo."""
    import escopos,roster
    nodes=pool=None;out=[]
    for v in dict.fromkeys(values):
        level,_,key=v.partition(':');require(level in ('Lugar','Agente','Orquestrador'),422,'Alcance inválido')
        if level=='Lugar':nodes=nodes or escopos.tree(c);require(key in nodes and not nodes[key]['archived'],422,'Lugar indisponível');out.append(dict(nivel=level,alvo=key,nome=nodes[key]['name']))
        else:pool=pool or roster.roster(c,org,project);require(key in pool and (level=='Agente' or pool[key]['level']=='Orquestrador'),422,'Agente indisponível');out.append(dict(nivel=level,alvo=key,nome=pool[key]['label']+(' e a equipe' if level=='Orquestrador' else '')))
    return out
def reaches(x,r,agent):
    import escopos
    # Conexão que nasceu em outro setor não atende o agente, mesmo que quem pediu a veja.
    if agent and not escopos.seen(x.c,agent,'conexao',r['id']):return False
    if not r['alcance']:return True
    if not agent:return False
    steps=access.aberta(x.c,lambda:escopos.chain(x.c,x.org,x.project,'agente',agent));have={(s['nivel'],s['alvo']) for s in steps}|{('Orquestrador',agent)};return any((a['nivel'],a['alvo']) in have for a in r['alcance'])
def places(c,org,project):
    import escopos,roster
    N=escopos.tree(c);P=roster.roster(c,org,project)
    return [dict(id='Lugar:'+k,name=n['name'] if n['name'].casefold().startswith((k_:=escopos.NAMES.get(n['kind'],n['kind'])).casefold()) else f"{k_} {n['name']}") for k,n in N.items() if not n['archived']]+[dict(id='Orquestrador:'+k,name=f"Equipe de {a['label']}") for k,a in P.items() if a['level']=='Orquestrador']+[dict(id='Agente:'+k,name=a['label']) for k,a in P.items()]


# ---------- Uso ----------
def blocked(x,r,agent=None,provando=False):
    """Motivo de a conexão não poder ser usada agora, ou vazio. `provando`: conferência feita pela pessoa, antes de liberar para agentes."""
    import sec97
    if r['provider'] not in fichas.FICHAS and r['provider']!=SIMULADOR:return 'Este produto usa o login de uma pessoa e não atende agentes'
    if r['provider']==SIMULADOR and not ambiente.trial():return 'O Simulador só existe na simulação'
    s=situation(r)
    if s in ('Revogada','Vencida'):return f'Conexão {s.lower()}. '+SITUACOES[s]
    if ambiente.trial() and r['provider']!=SIMULADOR:return 'Na simulação só o Simulador responde'
    if r.get('fila') and not r['fila']['enabled']:return 'Conexão desativada'
    if not free(r) and not r['teto']:return 'Defina o teto por mês desta conexão'
    if r['provider']!=SIMULADOR:
        if not r.get('destino'):return 'Cadastre o destino e a chave desta conexão'
        if r['destino']['cabecalho'] and (state:=cofre.situation(cofre.row(x.c,r['id']),cofre.master()))!='Credencial guardada':return state
        if not local(r) and (why:=sec97.standing(x.of(sec97.AREA),vendor(r),'modelo','Pública')):return why
    if not provando:
        if s in ('Não verificada','Recusada','Sem saldo'):return {'Não verificada':'Conexão ainda não verificada. ','Recusada':'O provedor recusou a chave. ','Sem saldo':'A conta do provedor está sem saldo. '}[s]+SITUACOES[s]
        if agent is not None and not reaches(x,r,agent):return 'Conexão fora do alcance deste agente'
    return ''
def verdict(project,actor,ident,before,kind='',ok=False,text='',items=None,**extra):
    """Grava o resultado de uma conferência em transação própria. Quem trocou a chave no meio não herda o resultado da anterior."""
    import conversa
    def write(x):
        r=records(x.c).get(ident)
        if not r or r['status']=='Revogado' or age(x.c,ident)!=before:return
        s='Verificada' if ok else conversa.ERROS[kind][0] or r['situacao'] if kind else r['situacao'];r.update(situacao=s,last=text,conferida=evo.now() if ok else r['conferida']);x.log(x.c,x.org,x.actor,AREA,'conferir',dict(item=r))
        if items is not None:x.log(x.c,x.org,x.actor,AREA,'catalogo',dict(catalogo=dict(id=ident,em=evo.now(),modelos=items,**extra)))
    evo.within(project,actor,AREA,write)
    if ok:
        # Uma pessoa conferiu e o provedor respondeu: a pausa por falhas seguidas acaba.
        import falhas
        r=evo.within(project,actor,AREA,lambda x:records(x.c).get(ident))
        if r:falhas.anota(project,actor,r)
def age(c,ident):r=cofre.row(c,ident) if not ambiente.trial() else None;return (r['version'],r['state']) if r else None


def check(x,r):
    """Primeiro nível: a chave vale e quais modelos ela alcança. Pede só a lista, sem conteúdo. O envio acontece depois de confirmar a transação."""
    import conversa,sec97
    f=ficha(r)
    if r['provider']==SIMULADOR:
        case=r['ensaio'];ok=not case;text='Simulado: a conexão respondeu.' if ok else 'Simulado: '+conversa.ERROS[case][1]
        out=dict(ok=ok,texto=text);out['_after']=[lambda:verdict(x.project,x.actor,r['id'],None,case,ok,text,ensaio.MODELOS if ok else None)];return out
    # Sem destino, vencida ou sem credencial não há o que conferir.
    require(r.get('destino'),409,'Cadastre o destino e a chave desta conexão');require(situation(r)!='Vencida',409,'A validade da conexão passou')
    P=r['caminhos'];steps=[p for p in (P.get('chave'),P.get('modelos')) if p]
    if not steps:return dict(ok=False,texto='Este provedor não oferece conferência sem custo. Libere um modelo e use Conferir resposta.')
    before=age(x.c,r['id']);pairs=[]
    for p in steps:
        e=sec97.egress(x.of(sec97.AREA),vendor(r),'modelo','Pública','',envio=dict(destino=r['destino'],caminho=p,metodo='GET',item=r['id'],cabecalhos=f['destino']['fixos'] or None,segundos=12,ferramenta=AREA),interno=local(r))
        if not e['ok']:
            # A decisão da porta de saída fica registrada: por isso a recusa volta como resultado, e não como erro que desfaz a gravação.
            text='Pedido não enviado. '+e['motivo'];x.log(x.c,x.org,x.actor,AREA,'conferir',dict(item=dict(r,last=text)));return dict(ok=False,texto=text,fornecedor=vendor(r))
        pairs.append(e['envio'])
    out={}
    def run():
        kind='';text='';found=None;status=0;extra={}
        try:
            for path,pair in zip(steps,pairs):
                a=cofre.send(pair);status=a.status;raw=a.read(8*2**20)
                if status!=200:raise conversa.failure(f,status,a.headers,raw)
                if path==P.get('modelos'):found=fichas.models(f,json.loads(raw))
            if found and f.get('local'):import local_ai;extra['versao']=local_ai.descobrir(x.project,x.actor,r,found)
        except cofre.Refused as e:kind='tempo' if 'tempo' in str(e) else 'indisponivel';text=str(e)
        except conversa.Falha as e:kind=e.tipo;text=e.texto+(f' Ele pede {int(e.espera)} segundos.' if e.espera else '')
        except (ValueError,TypeError,AttributeError):kind='formato';text='O destino respondeu, mas não com uma lista de modelos.'
        ok=not kind
        if ok:text='O provedor aceitou a chave'+(f' e informou {len(found)} modelo(s).' if found is not None else '.') if r['destino']['cabecalho'] else f'O servidor respondeu e informou {len(found)} modelo(s).'
        verdict(x.project,x.actor,r['id'],before,kind,ok,text,found,**extra);out.update(ok=ok,texto=text,codigo=status,fazer='' if ok else conversa.ERROS[kind][2])
    out['_after']=[run];return out
def prove(x,r,model):
    """Segundo nível: um pedido mínimo, com custo. Usa o mesmo caminho dos agentes."""
    import chamada,conversa
    m=next((m for m in models(x.c,r['id']) if m['model']==model),None);require(m,404,'Libere o modelo antes de conferir a resposta');require(ficha(r)['capacidades']['texto'],409,'Este provedor não conversa por texto. Confira na criação de áudio.')
    why=blocked(x,r,provando=True);require(not why,409,why);out={};before=age(x.c,r['id'])
    if local(r):
        # Abrir o modelo na memória pode levar minutos: o resultado aparece na conexão.
        import local_ai
        text=f'Conferindo {model}. Pode levar alguns minutos: o servidor abre o modelo na memória. O resultado aparece aqui.';x.log(x.c,x.org,x.actor,AREA,'conferir',dict(item=dict(r,last=text)));return dict(ok=True,texto=text,_after=[lambda:local_ai.comeca(x.project,x.actor,r,model,before)])
    def run():
        p=conversa.Pedido(model,'Responda em uma palavra.',[dict(papel='pessoa',texto='Diga OK')],teto=min(PROVA,limite(r,'saida')))
        if m['embeddings']:p=conversa.Pedido(model,vetores=['Diga OK'])
        try:a=chamada.chamar(x.project,x.actor,r['id'],p,{},'Pública','conferência',True)
        except chamada.Recusa as e:out.update(ok=False,texto=str(e));return
        except conversa.Falha as e:verdict(x.project,x.actor,r['id'],before,e.tipo,False,e.texto);out.update(ok=False,texto=e.texto,fazer=e.fazer);return
        u=a['consumo']
        if m['embeddings']:text=f"{'Simulado: ' if a['simulado'] else ''}{model} transformou um texto em {len(a['vetores'][0])} números em {tempo(a['segundos'])}.";verdict(x.project,x.actor,r['id'],before,'',True,text);out.update(ok=True,texto=text);return
        good=bool(a['texto'].strip()) or a['parada']=='teto';text=f"{'Simulado: ' if a['simulado'] else ''}{model} respondeu em {tempo(a['segundos'])}, com {u['entrada']} tokens de entrada e {u['saida']} de saída." if good else 'O modelo respondeu sem texto.'
        verdict(x.project,x.actor,r['id'],before,'' if good else 'formato',good,text);out.update(ok=good,texto=text,resposta=a['texto'][:200])
    out['_after']=[run];return out
def tempo(s):return f'{s:.1f} s'.replace('.',',') if s>=.1 else 'menos de 0,1 s'
PROVA=64   # teto de saída da conferência


# ---------- Modelos ----------
def models(c,ident):
    import model_profiles
    return [m for m in model_profiles.records(c).values() if m['connection']==ident]
def release(x,r,d):
    """Libera um modelo para tipos de trabalho, com contexto e tarifa. Sem tarifa o custo é desconhecido, e o teto não deixa chamar."""
    import model_profiles,obs103
    require(set(d)<={'id','modelo','trabalhos','contexto','saida','preco_entrada','preco_saida','preco_cache','fonte','imagem','origem','licenca','lido','risco','preco_peca'},422,'Verifique os campos do modelo');name=str(d.get('modelo') or '').strip();require(1<=len(name)<=120 and name.isprintable(),422,'Informe o modelo como o provedor escreve')
    cat=catalogs(x.c,r['id']).get(r['id']);seen=next((m for m in cat['modelos'] if m['id']==name),None) if cat else None;require(not cat or seen,422,'Este modelo não está na lista do provedor. Confira o nome ou use Conferir chave para atualizar a lista')
    end=geradores.desliga(ficha(r),name,(seen or {}).get('desliga') or '');require(not end or end>date.today().isoformat(),409,'O provedor já desligou este modelo');jobs=d.get('trabalhos') or [];jobs=[jobs] if isinstance(jobs,str) else jobs;require(jobs and set(jobs)<={*TRABALHOS,*MIDIA},422,'Escolha ao menos um tipo de trabalho');know=geradores.sabe(ficha(r),name);require(set(jobs)<=set(MIDIA) or not set(jobs)&set(MIDIA) and not know,422,'Modelo de mídia só faz trabalho de mídia. Libere os outros trabalhos com outro modelo');require('Embeddings' not in jobs or len(jobs)==1,422,'Modelo de busca por significado não faz outro trabalho')
    require('Embeddings' not in jobs or r['provider']==SIMULADOR or r['caminhos'].get('vetores'),409,'Este provedor não faz busca por significado aqui' if not ficha(r)['destino']['caminhos'].get('vetores') else 'Esta conexão é de antes da busca por significado. Use Trocar a chave e cadastre a chave de novo para liberar o caminho novo')
    def num(k,top,kind=int):
        v=d.get(k)
        if v in (None,''):return None
        try:v=kind(str(v).replace(',','.') if kind is float else v)
        except (TypeError,ValueError):require(False,422,f'Campo {k}: use um número')
        require(0<=v<=top,422,f'Campo {k}: de 0 a {top}');return v
    if set(jobs)<=set(MIDIA):return release_media(x,r,name,jobs,end,num('preco_peca',10**4,float),str(d.get('fonte') or '').strip())
    ctx=num('contexto',10**7) or (seen or {}).get('contexto') or 8000;out=num('saida',10**6) or min((seen or {}).get('saida') or limite(r,'saida'),ctx);require(0<out<=ctx,422,'A saída não pode ser maior que o contexto')
    C={k:dict(tem=v,como='informado pelo servidor') for k,v in ((seen or {}).get('capacidades') or {}).items()};proof={}
    if local(r):
        import local_ai
        proof={k:str(d.get(k) or '').strip()[:200] for k in ('origem','licenca')};require(all(len(v)>=2 for v in proof.values()) and d.get('lido') is True,409,'Confira a origem e a licença do modelo antes de liberar');fit=local_ai.cabe((seen or {}).get('tamanho'));require(fit['situacao']!='não cabe' or d.get('risco') is True,409,fit['texto']+' Marque que aceita o risco ou escolha um modelo menor')
        proof.update(conferido_por=x.actor,tamanho=(seen or {}).get('tamanho'),cabe=fit);require(not C.get('embedding',{}).get('tem') or jobs==['Embeddings'],422,'Este modelo só faz busca por significado')
    pin,pout,pc=num('preco_entrada',10**5,float),num('preco_saida',10**5,float),num('preco_cache',10**5,float);offer=(seen or {}).get('preco');src=str(d.get('fonte') or '').strip()
    if free(r):pin=pout=pc=0.;src='Roda no seu Mac, sem cobrança'
    elif r['provider']==SIMULADOR and pin is None:pin,pout,pc,src=1.,2.,0.,'Tarifa de ensaio'
    elif pin is None and offer and offer['moeda']==r['moeda']:pin,pout,pc,src=offer['entrada'],offer['saida'],offer['entrada'],'Lista do provedor'
    require((pin is None)==(pout is None),422,'Informe o preço de entrada e o de saída');require(pin is None or len(src)>=3,422,'Informe de onde veio o preço')
    if pin is not None:x.of(obs103.AREA).save('tarifa',dict(provider=vendor(r),model=name,input=pin,output=pout,cached=pin if pc is None else pc,currency=r['moeda'],since=time.time(),source=src[:200]),'cadastrar tarifa')
    for j in jobs:
        i=str(uuid5(UUID(r['id']),j+'|'+name));old=model_profiles.records(x.c,True).get(i,{})
        x.log(x.c,x.org,x.actor,model_profiles.AREA,'liberar',dict(item=dict(old,id=i,name=f'{j} · {name}',profile=j,connection=r['id'],model=name,revision=(seen or {}).get('nome') or name,parameters='',context=ctx,output=out,tools=C.get('ferramentas',{}).get('tem',ficha(r)['capacidades']['ferramentas']),capacidades=C,**proof,structured=bool(ficha(r)['capacidades']['esquema']),imagem=C.get('imagem',{}).get('tem',d.get('imagem') is True),embeddings=j=='Embeddings',
            unit=r['moeda']+' por milhão de tokens',price=pin,price_out=pout,pricing=date.today().isoformat(),fonte=src,policy='Somente local' if free(r) else 'Conforme o fornecedor',variant='A',desliga=end,verified=[],status='Liberado',by=x.actor)))
    return dict(ok=True,texto=f"{name} liberado para {', '.join(jobs)}."+('' if pin is not None else ' Sem tarifa, o custo é desconhecido e o teto não deixa agentes usarem. Informe o preço.'))
def release_media(x,r,name,jobs,end,price,src):
    """Modelo de imagem, vídeo, fala ou transcrição. O preço é por peça, segundo, mil letras ou minuto, como o provedor cobra."""
    import model_profiles
    f=ficha(r);C=[]
    for j in jobs:
        k=MIDIA[j];why=geradores.impede(f,k,name);require(not why,409,why);C.append(f['midia']['faz'][k]['cobra'])
        require(r['provider']==SIMULADOR or all(r['caminhos'].get(p) for p in geradores.rotas(f,k)),409,'Esta conexão é de antes dos trabalhos de mídia. Use Trocar a chave e cadastre a chave de novo para liberar os caminhos novos')
    require(len(set(C))==1,422,'Estes trabalhos têm cobranças diferentes. Libere um de cada vez')
    if r['provider']==SIMULADOR and price is None:price,src=.01,'Tarifa de ensaio'
    require(price is None or len(src)>=3,422,'Informe de onde veio o preço')
    for j in jobs:
        i=str(uuid5(UUID(r['id']),j+'|'+name));old=model_profiles.records(x.c,True).get(i,{})
        x.log(x.c,x.org,x.actor,model_profiles.AREA,'liberar',dict(item=dict(old,id=i,name=f'{j} · {name}',profile=j,connection=r['id'],model=name,revision=name,parameters='',context=0,output=0,tools=False,capacidades={},structured=False,imagem=False,embeddings=False,midia=MIDIA[j],cobra=C[0],
            unit=f"{r['moeda']} {geradores.COBRA[C[0]]}",price=price,price_out=0 if price is not None else None,pricing=date.today().isoformat(),fonte=src,policy='Conforme o fornecedor',variant='A',desliga=end,verified=[],status='Liberado',by=x.actor)))
    return dict(ok=True,texto=f"{name} liberado para {', '.join(jobs)}."+('' if price is not None else ' Sem preço, o custo é desconhecido e a peça não é gerada. Informe o preço.'))
def withdraw(x,r,d):
    import model_profiles
    m=next((m for m in models(x.c,r['id']) if m['id']==d.get('perfil')),None);require(m,404,'Modelo indisponível');x.log(x.c,x.org,x.actor,model_profiles.AREA,'retirar',dict(item=dict(m,status='Retirado')));return dict(ok=True,texto=f"{m['model']} deixou de atender {m['profile']}.")


# ---------- Teto e fornecedor ----------
def cap(x,r):
    """O teto vira limite de custos, no mesmo lugar dos outros. Avisa em 50%, 80% e 100%."""
    import fin112
    if free(r) or not r['teto']:return
    x.of(fin112.AREA).save('limite',dict(id=digest(['conexao',r['id']])[:16],scope_='Conexão',key=r['id'],nome=f"{r['provider']} · {r['account']}",period='mês',currency=r['moeda'],money=r['teto'],tokens=None,calls=None,seconds=None,alert=AVISOS[0],avisos=AVISOS,strict=True,active=r['status']!='Revogado'),'definir teto da conexão')
def supplier(x,r,klass):
    """O fornecedor nasce em revisão no mesmo cadastro. Já existindo, vale a revisão dele."""
    import sec97
    if r['provider']==SIMULADOR or local(r):return
    name=vendor(r);y=x.of(sec97.AREA)
    if any(v['name'].casefold()==name.casefold() for v in y.items('fornecedor').values()):return
    f=ficha(r);C=f.get('conferido') or {};a=dict(name=name,purposes=['modelo'],max_class=klass,terms=f['termos'] or 'Endereço dos termos não confirmado: leia antes de aprovar',training='não usa' if f['dados']['treina']=='não' else 'usa',retention=f['dados']['guarda'][:120],suboperators='Não informados na ficha',region='Não informada na ficha',safeguards='Chave no cofre. Saída só pelo serviço de saída, com teto por mês. '+f['dados']['treino'],valid_until=r['expires'],owner=access.people.label(x.project,x.actor)[:60],evidence=('Páginas lidas em '+C['em']+': '+', '.join(C['paginas']))[:400] if C else 'Provedor informado pela pessoa: sem página conferida')
    sec97.vendor(x.of(sec97.AREA,a))


# ---------- Tela ----------
def shown(x,r,keys,cats,rows,vendors):
    import fin112,sec97
    f=ficha(r) if r['provider'] in fichas.FICHAS or r['provider']==SIMULADOR else None
    if not f:return dict(id=r['id'],titulo=f"{r['provider']} · {r['account']}",provider=r['provider'],account=r['account'],situacao='Fora de uso',fazer='Este produto usa o login de uma pessoa e não atende agentes.',pessoal=True,impede='',modelos=[],passos=[],status=r['status'])
    s=situation(r);name=vendor(r);v=vendors.get(name.casefold());cat=cats.get(r['id']);M=models_view(r,x.models.get(r['id'],[]));limit=dict(scope_='Conexão',key=r['id'],period='mês',currency=r['moeda']);u=fin112.used(limit,rows,{'Conexão':r['id']}) if rows is not None else dict(money=0,calls=0)
    import falhas
    why=blocked(x,r) or falhas.suspensa(x,r);outside=r['provider']!=SIMULADOR and not local(r);ready=s=='Verificada'
    steps=[dict(nome='Destino e chave',feito=r['provider']==SIMULADOR or bool(r.get('destino')) and (not r['destino']['cabecalho'] or (keys.get(r['id']) or {}).get('situacao')=='Credencial guardada')),*([dict(nome='Termos do fornecedor aprovados',feito=not sec97.standing(x.of(sec97.AREA),name,'modelo','Pública'))] if outside else []),dict(nome='Chave conferida' if outside else 'Conexão conferida',feito=ready or bool(r['conferida'])),dict(nome='Modelo liberado',feito=bool(M)),*([dict(nome='Teto por mês',feito=bool(r['teto']))] if not free(r) else [])]
    return dict(id=r['id'],titulo=f"{r['provider']} · {r['account']}",provider=r['provider'],account=r['account'],status=r['status'],tempo=limite(r,'tempo'),versao=(cat or {}).get('versao',''),situacao=s,conferida=r['conferida'] and evo.hora(r['conferida']),fazer=SITUACOES[s],last=r['last'],expires=r['expires'],simulado=r['provider']==SIMULADOR,ensaio=r['ensaio'],local=local(r),destino=r.get('destino'),onde=destinos.address(r['destino']) if r.get('destino') else None,credencial=keys.get(r['id']),
        teto=r['teto'],moeda=r['moeda'],gasto=round(u['money'],4),chamadas=u['calls'],alcance=r['alcance'],alcance_texto=', '.join(a['nome'] for a in r['alcance']) or 'toda a fábrica',ajustes={k:limite(r,k) for k in fichas.AJUSTES},impede=why,passos=steps,modelos=M,
        catalogo=dict(total=len(cat['modelos']),em=evo.hora(cat['em'])) if cat else None,fila=r.get('fila') and {k:r['fila'][k] for k in ('budget','quota','enabled')},fornecedor=dict(id=v['id'],nome=name,estado=v['state'],classe=v['max_class'],treina=v['training'],guarda=v['retention'],termos=v['terms'],validade=v['valid_until'],evidencia=v['evidence'],decide=v['state']=='Em revisão' and sec97.judge(x,v)[0],excecao=sec97.judge(x,v)[1]) if v and outside else None,criada=r['criada'])
def models_view(r,rows):
    soon=(date.today()+timedelta(90)).isoformat()
    return [dict(id=m['id'],modelo=m['model'],trabalho=m['profile'],contexto=m['context'],saida=m['output'],preco=f"{r['moeda']} {m['price']:g} {geradores.COBRA[m['cobra']]}" if m.get('cobra') and m.get('price') is not None else f"{r['moeda']} {m['price']:g} de entrada e {m['price_out']:g} de saída por milhão de tokens" if m.get('price') is not None and m.get('price_out') is not None else 'Custo desconhecido: informe o preço',tarifa=[m['price'],m['price_out']] if m.get('price') is not None and m.get('price_out') is not None else None,fonte=m.get('fonte',''),desde=m['pricing'],aviso=f"O provedor desliga este modelo em {'/'.join(reversed(m['desliga'].split('-')))}. Escolha o substituto: a plataforma não troca sozinha." if m.get('desliga') and m['desliga']<=soon else '',situacao=m['status'],capacidades=capacities(m),origem=m.get('origem',''),licenca=m.get('licenca',''),cabe=(m.get('cabe') or {}).get('texto','')) for m in rows]
def capacities(m):
    import local_ai
    return [f"{n}: {'sim' if c['tem'] else 'não'}, {c['como']}" if (c:=(m.get('capacidades') or {}).get(k)) else f'{n}: não informado' for k,n in local_ai.CAPAZ.items()] if m.get('licenca') else []
def listing(x,version):
    import fin112,model_profiles,motor,pessoal,sec97
    rows=records(x.c);keys=cofre.show(x.c,rows);cats={k:v for k,v in catalogs(x.c).items()};V={v['name'].casefold():v for v in x.of(sec97.AREA).items('fornecedor').values()};x.models={};spent=fin112.whole(x) if any(r['teto'] for r in rows.values()) else None
    for m in model_profiles.records(x.c).values():x.models.setdefault(m['connection'],[]).append(m)
    return dict(version=version,trial=ambiente.trial(),scope=x.project,saida='' if ambiente.trial() else cofre.absent(),engine=motor.geral(x.c),fichas=[SIM_CARD] if ambiente.trial() else [fichas.card(f) for f in fichas.FICHAS.values()],pessoais=[] if ambiente.trial() else [dict(nome=k,texto=t) for k,t in PESSOAIS.items()],ponte=pessoal.tela(x.project,x.actor),mac=[dict(id=str(p),name=f'{n}, porta {p}') for p,n in destinos.MAC_PORTS.items() if p not in {f['destino']['porta'] for f in fichas.FICHAS.values() if f.get('local')}],
        trabalhos=TRABALHOS,midia=[dict(id=n,cobra={v['nome']:geradores.COBRA[v['midia']['faz'][k]['cobra']] for v in [SIM_FICHA,*fichas.FICHAS.values()] if k in (v.get('midia') or {}).get('faz',{})}) for n,k in MIDIA.items()],classes=sec97.CLASSES[:-1],moedas=['BRL','USD'],casos=[dict(id=k or 'ok',name=n) for k,n in ensaio.CASOS.items()] if ambiente.trial() else [],alcances=places(x.c,x.org,x.project),records=[shown(x,r,keys,cats,spent,V) for r in rows.values()],
        audit=x.c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
SIM_CARD=dict(id=SIMULADOR,nome=SIMULADOR,destino='nenhum: responde aqui mesmo',informado=False,simulado=True,dados=dict(treino='Nada sai deste computador',guarda='Só o registro da plataforma'),termos='',regras=[],conferido=None,nao_confirmado=[],capacidades={},lista=True,ajustes=[],versao=1)


# ---------- Operações ----------
def adjust(r,d):
    f=ficha(r);out=dict(r['ajustes'])
    for k in fichas.AJUSTES:
        v=d.get(k)
        if v in (None,''):continue
        name,low,top=fichas.AJUSTES[k];require(k in f['ajustes'],422,f'{name}: este provedor não permite ajuste');v=int(v) if str(v).isdecimal() else 0;require(low<=v<=top,422,f'{name}: de {low} a {top}');out[k]=v
    return out
def put_key(x,r,d):
    """O valor chega uma vez, vai cifrado para o cofre e não entra no registro nem na resposta."""
    cofre.ready();r['destino'],r['caminhos']=target(r,d);value=d.get('valor') or ''
    if r['destino']['cabecalho']:cofre.store(x.c,x.org,x.actor,r['id'],value,r['destino'],'modelo',date.fromisoformat(r['expires']))
    else:cofre.revoke(x.c,r['id'],x.actor)
    r.update(situacao='Não verificada',conferida=None,last=None)
def manage(c,org,project,actor,cmd,version,log):
    x=evo.Ctx(c,org,project,actor,AREA,{},version,log);op,d=cmd.op,dict(cmd.args);cut=False
    if op=='list':return listing(x,version)
    if op=='modelos':
        # Lista do provedor, por busca: pode passar de mil.
        r=get(c,d.get('id'));q=str(d.get('busca') or '').casefold()[:80];cat=catalogs(c,r['id']).get(r['id']) or dict(modelos=[],em='');today=date.today().isoformat();f_=ficha(r);L=[dict(m,desliga=geradores.desliga(f_,m['id'],m['desliga']),faz=[geradores.FAZ[k] for k in (geradores.sabe(f_,m['id']) or {}).get('faz',[])]) for m in cat['modelos']];L=[m for m in L if q in (m['id']+' '+m['nome']).casefold() and not (m['desliga'] and m['desliga']<=today)];import local_ai;return dict(total=len(L),itens=[dict(m,cabe=local_ai.cabe(m.get('tamanho'))) if local(r) else m for m in L[:50]],lista=not ficha(r)['modelos'].get('manual'))
    require(cmd.expected==version,409,'Atualize conexões')
    access.check(c,project,actor,'Usar conexão' if op in ('conferir','provar','ponte_ligar','ponte_desligar') else 'Gerenciar modelo')
    if op in ('ponte_ligar','ponte_desligar'):
        import pessoal;require(not ambiente.trial(),409,'A simulação não oferece a ponte pessoal');require(set(d)<={'codigo','aceite','trabalhos'},422,'Verifique os campos');return pessoal.ligar(x,d) if op=='ponte_ligar' else pessoal.desligar(x)
    if op=='create':
        value=d.pop('valor',None);where={k:d.pop(k) for k in ('onde','nome','porta','base','servidor') if k in d};d={k:v for k,v in d.items() if v not in ('',None)}
        if isinstance(d.get('alcance'),str):d['alcance']=[d['alcance']]
        cfg=Config.model_validate(d);require(cfg.provider in known(),422,'Na simulação só existe o Simulador' if ambiente.trial() else 'Escolha um provedor da lista')
        r=now(dict(id=str(uuid4()),provider=cfg.provider,account=cfg.account,expires=cfg.expires.isoformat(),scope=project,owner=actor,teto=cfg.teto,moeda=cfg.moeda,alcance=reach(c,org,project,cfg.alcance),status='Configurado',criada=evo.now()));r['ajustes']=adjust(r,d)
        require(cfg.expires>date.today(),422,'A validade precisa ser futura');require(cfg.teto or ficha(r).get('local') or ficha(r).get('informado') and where.get('onde')=='mac',422,'Defina o teto por mês')
        if value or where.get('onde')=='mac' or ficha(r).get('local'):put_key(x,r,dict(where,valor=value))
        elif ficha(r).get('informado') and where.get('nome'):r['destino'],r['caminhos']=target(r,dict(where,valor='x'))
        elif cfg.provider!=SIMULADOR and not ficha(r).get('informado'):r['destino'],r['caminhos']=target(r,{})
        if r.get('destino') or not ficha(r).get('informado'):supplier(x,r,cfg.classe)
        cap(x,r)
    else:
        r=get(c,d.get('id'));require(r['status']!='Revogado',409,'Conexão revogada. Cadastre outra')
        if op=='revoke':cofre.revoke(c,r['id'],actor);cut=True;r.update(status='Revogado');cap(x,r)
        else:
            require(r['provider'] in fichas.FICHAS or r['provider']==SIMULADOR,403,'Este produto usa o seu próprio login: não guarde chave aqui')
            if op=='chave':
                require(set(d)<={'id','valor','onde','nome','porta','base','servidor'},422,'Verifique os campos da chave');require(r['provider']!=SIMULADOR,403,'O Simulador não usa chave');put_key(x,r,d);supplier(x,r,'Interna')
            elif op=='revogar_chave':require(cofre.revoke(c,r['id'],actor),409,'Não há chave ativa nesta conexão');cut=True;r.update(situacao='Não verificada',last=None)
            elif op=='ajustar':
                require(set(d)<={'id','teto','alcance','todos',*fichas.AJUSTES},422,'Verifique os campos do ajuste')
                if d.get('teto') not in (None,''):
                    try:r['teto']=float(str(d['teto']).replace(',','.'))
                    except ValueError:require(False,422,'Teto: use um número')
                    require(0<r['teto']<=10**6,422,'Teto: de 0,01 a 1.000.000')
                if 'alcance' in d:r['alcance']=reach(c,org,project,[d['alcance']] if isinstance(d['alcance'],str) else d['alcance'] or [])
                r['ajustes']=adjust(r,d);cap(x,r)
            elif op=='ensaio':ambiente.only_trial();case='' if d.get('caso') in ('ok','') else d.get('caso');require(r['provider']==SIMULADOR and case in ensaio.CASOS,422,'Caso de ensaio desconhecido');r['ensaio']=case
            elif op=='conferir':return check(x,r)
            elif op=='provar':return prove(x,r,str(d.get('modelo') or ''))
            elif op=='liberar':return release(x,r,d)
            elif op=='retirar':return withdraw(x,r,d)
            elif op=='termos':
                import sec97
                name=vendor(r);y=x.of(sec97.AREA);v=next((v for v in y.items('fornecedor').values() if v['name'].casefold()==name.casefold()),None);require(v,404,'Fornecedor sem cadastro');sec97.vendor_decide(x.of(sec97.AREA,dict(id=v['id'],result=d.get('result'),note=d.get('note') or '')));return dict(ok=True,texto='Decisão registrada em Segurança e privacidade.')
            else:require(False,403,'Operação desconhecida')
    log(c,org,actor,AREA,op,dict(item=r))
    # Revogar também encerra o que já estava saindo com esta chave.
    return dict(r,_after=[lambda:cofre.halt(org,'Conexão',r['id'])]) if cut and not ambiente.trial() else r
