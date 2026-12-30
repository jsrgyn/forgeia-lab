import os
import hashlib
import json
import secrets
from typing import Literal
from fastapi import APIRouter, HTTPException, Request, Response
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from pydantic import BaseModel, Field
from db import connect
import ambiente

router = APIRouter(prefix="/api")
port,cookie_name={"12":(4174,"lab12"),"ciclo":(4175,"labciclo")}.get(os.getenv("FORGEIA_ENSAIO"),(4173,"lab"))
if "FORGEIA_ENV" in os.environ:
    port = int(os.environ["FORGEIA_PORT"])
    # O navegador não separa cookies por porta: a instância descartável precisa de nome próprio.
    cookie_name = "forgeia_" + os.environ["FORGEIA_ENV"] + ("_" + os.environ["FORGEIA_INSTANCIA"] if os.getenv("FORGEIA_INSTANCIA") else "")
secure = os.getenv("FORGEIA_ENV") in ("staging","production")
origin=("https" if secure else "http")+f"://127.0.0.1:{port}"


class Action(BaseModel, extra="forbid"):
    op: Literal["state","approve","refuse","draft","open","search","export","get","start","lista","ver"]
    pedido: dict = Field(default={})
    parte: Literal["regras","atividades","historico"] = "regras"
    text: str = Field(default="", max_length=160)
    first: str = Field(default="", max_length=20)
    lines: str = Field(default="", max_length=2000)
    id: int = Field(default=0, ge=0, le=2**63-1)
    key: Literal["global","sistema","modulo"] = "modulo"
    rule: Literal["limite","formato"] = "limite"
    level: Literal["obrigatória","preferência"] = "obrigatória"
    critical: bool = False


PADRAO={403:'Acesso negado',404:'Registro não encontrado',409:'Os dados mudaram. Atualize a tela e repita.',413:'O conteúdo passa do tamanho aceito',422:'Confira os campos preenchidos',429:'Muitos pedidos. Espere um pouco e repita.'}
def require(ok, status=403, message=None):
    if not ok:
        raise HTTPException(status, message or PADRAO.get(status,'Acesso negado'))


def guard(request):
    require(request.headers.get("origin")==origin and request.headers.get("x-lab")=="1")


@router.post("/session/{person}")
def login(person: str, request: Request, response: Response, body:dict|None=None):
    """Situação da entrada (`mode`) e seletor de pessoas de exemplo, que só existe na simulação."""
    import access
    guard(request)
    simulation=os.getenv("FORGEIA_SIMULATION")=="local"
    if person=="mode":
        if simulation:
            found=access.people.everywhere().values()
            return dict(simulation=True,first=False,
                        profiles=[dict(person=r['person'],name=r['name'],project=f.project,factory=f.name,job=r['responsibility'] or 'Sem função')
                                  for f in found for r in f.rows if r['active']])
        import convite
        with connect() as db:return dict(simulation=False,profiles=[],first=not convite.owned(db.cursor(row_factory=dict_row)))
    require(simulation)
    return begin(request,response,access.entrance(person,(body or {}).get('project')))


def put_cookie(response,name,value,seconds):
    response.set_cookie(name,value,max_age=seconds,secure=secure,httponly=True,samesite="strict",path="/api")


def described(who,sid):
    """O que a tela recebe da sessão. O identificador fica só no cookie."""
    import access,sessao
    return dict(who,csrf=sessao.csrf(sid),extras=bool(who['project']) and access.extras(who['project']),trial=ambiente.trial())


def begin(request,response,who,must=False,entry=True):
    """Abre a sessão de quem já provou quem é. O identificador é sempre novo."""
    import sessao
    generation=who.pop('generation')
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        sid=sessao.start(c,who['person'],who['project'],generation,request.headers.get('x-agent'),request.cookies.get(cookie_name),must=must,entry=entry)
        hours=sessao.rules(c)['total']
    put_cookie(response,cookie_name,sid,hours*3600)
    return dict(described(who,sid),must=must)


def scope(c,project,person):
    import people
    people.enter(c,project,person)
    member=c.execute("SELECT role FROM members WHERE project=%s AND person=%s",(project,person)).fetchone()
    require(member)
    return member["role"]


def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def resolve(docs):
    rules={}
    for key in ('global','sistema','modulo'):
        body=docs[key]['body']
        for field in ('formato','limite'):
            if field not in body:
                continue
            level=body.get('prioridades',{}).get(field,body['nivel'])
            previous=rules.get(field)
            if previous and previous['level']=='obrigatória':
                if level=='obrigatória' and previous['value']!=body[field]:
                    return None,field
                continue
            rules[field]=dict(value=body[field],level=level,source=key)
    return rules,None


# ---------- Tela ----------
NOMES={'global':'Regras globais','sistema':'Regras do sistema','modulo':'Regras do módulo','metamodelo':'Modelo de dados','fisico':'Relações do banco','codigo':'Regras de código'}
FATOS={'document':'Versão escrita','approval':'Versão aprovada','refusal':'Versão recusada','activity':'Atividade aberta','alert':'Alerta de mudança crítica','search':'Busca nas regras','conflict':'Conflito entre regras'}
ORDENS=dict(regras=dict(nome='nome',versao='versao',situacao='situacao',criado='criado'),atividades=dict(nome='nome',criado='criado'),historico=dict(criado='criado',nome='nome'))
def aberta(d):return not d['approval'] and not d['refusal']
def tela(c,project,person,a,role,rows,docs,current,activities):
    """Lista e ficha de regras, atividades e histórico, com o nome das pessoas."""
    import listas,people
    who=lambda p:people.label(project,p);newest={}
    for d in docs:
        if d['approval']:newest[d['key']]=d['id']
    state=lambda d:'Recusada' if d['refusal'] else 'Espera aprovação' if not d['approval'] else 'Em vigor' if newest[d['key']]==d['id'] else 'Substituída'
    if a.op=='lista':
        if a.parte=='regras':items=[dict(id=str(d['id']),nome=NOMES.get(d['key'],d['key']),versao=d['version'],situacao=state(d),autor=who(d['author']),critica=d['critical'],criado=d['created']) for d in docs]
        elif a.parte=='atividades':items=[dict(id=str(x['id']),nome=x['data']['title'],autor=who(x['actor']),criado=x['created'].isoformat(),regras=', '.join(f"{k}: {v['value']}" for k,v in x['data']['rules'].items())) for x in activities]
        else:items=[dict(id=str(x['id']),nome=FATOS.get(x['kind'],x['kind']),autor=who(x['actor']),criado=x['created'].isoformat(),sobre=NOMES.get(x['data'].get('key'),'') or x['data'].get('title') or x['data'].get('message') or x['data'].get('reason') or x['data'].get('term') or '') for x in rows]
        orders=ORDENS[a.parte];p=listas.Pedido(a.pedido,orders,dict(situacao=('Em vigor','Espera aprovação','Recusada','Substituída')) if a.parte=='regras' else {},'-criado' if a.parte!='regras' else 'nome')
        from jobs import CONTEXT
        known={d['key'] for d in docs if not d['refusal']}
        return dict(listas.recorte(p,items,'id',orders,('nome','autor','sobre'),dict(situacao=lambda x,v:x['situacao']==v)),funcao=role,faltam=[dict(id=k,nome=NOMES[k]) for k in CONTEXT if k not in known],
            vigentes=[dict(id=k,nome=NOMES[k]) for k in ('global','sistema','modulo') if k in current and not any(d['key']==k and aberta(d) for d in docs)],opcoes=dict(situacao=['Em vigor','Espera aprovação','Recusada','Substituída']),
            alertas=[dict(id=x['id'],texto=x['data']['message'],atividade=str(x['data']['activity']),documento=str(x['data']['document'])) for x in rows[-1000:] if x['kind']=='alert' and x['data']['owner']==person][-20:])
    d=next((d for d in docs if d['id']==a.id),None)
    if d:
        why=next((x for x in rows if x['kind'] in ('approval','refusal') and x['data']['document']==d['id']),None);old=next((x for x in reversed(docs) if x['key']==d['key'] and not x['refusal'] and x['version']<d['version']),None)
        return dict(id=str(d['id']),tipo='regra',nome=NOMES.get(d['key'],d['key']),chave=d['key'],versao=d['version'],situacao=state(d),autor=who(d['author']),criado=d['created'],critica=d['critical'],conteudo=d['body'],anterior=old and old['body'],impressao=d['hash'],
            aprovacao=dict(quem=who(why['actor']),quando=why['created'].isoformat(),motivo=why['data'].get('reason','')) if why else None,pode_aprovar=role=='revisor' and aberta(d) and d['author']!=person)
    x=next((x for x in activities if x['id']==a.id),None);require(x,404,'Registro indisponível')
    return dict(id=str(x['id']),tipo='atividade',nome=x['data']['title'],autor=who(x['actor']),criado=x['created'].isoformat(),regras=x['data']['rules'],contexto=[dict(id=str(v['id']),nome=NOMES.get(k,k),versao=v['version'],conteudo=v['body'],impressao=v['hash']) for k,v in x['data']['context'].items()])


def run(c,project,person,a):
    role=scope(c,project,person)
    import people
    module=people.module(project)
    # Serializa a publicação e a captura de contexto dentro do projeto.
    c.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",(project,))
    def add(kind,data):
        return c.execute("""INSERT INTO ledger(project,module,actor,kind,data)
            VALUES (%s,%s,%s,%s,%s) RETURNING id""",
            (project,module,person,kind,Jsonb(data))).fetchone()['id']

    if a.op in ('get','export'):
        row=c.execute("SELECT * FROM ledger WHERE project=%s AND id=%s AND kind='activity'",(project,a.id)).fetchone()
        require(row,404,"Atividade indisponível")
        return row
    rows=c.execute("SELECT * FROM ledger WHERE project=%s AND module=%s ORDER BY id",(project,module)).fetchall()
    approved={r['data']['document']:r['id'] for r in rows if r['kind']=='approval'}
    refused={r['data']['document'] for r in rows if r['kind']=='refusal'}
    docs=[dict(**r['data'],id=r['id'],refusal=r['id'] in refused,author=r['actor'],created=r['created'].isoformat(),hash=digest(r['data']),approval=approved.get(r['id']))
          for r in rows if r['kind']=='document']
    current={d['key']:d for d in docs if d['approval']}
    nova=lambda k:1+max([d['version'] for d in docs if d['key']==k] or [0])
    activities=[r for r in rows if r['kind']=='activity']
    if a.op in ('lista','ver'):return tela(c,project,person,a,role,rows,docs,current,activities)
    if a.op=='state':
        from jobs import CONTEXT
        known={d['key'] for d in docs if not d['refusal']}
        return dict(role=role,documents=docs[-100:],activities=activities[-100:],missing=[dict(id=k,name=v) for k,v in CONTEXT.items() if k not in known],
                    events=[r for r in rows if r['kind'] not in ('document','activity')][-100:])
    if a.op in ('approve','refuse'):
        require(role=='revisor')
        doc=next((d for d in docs if d['id']==a.id),None)
        require(doc,404)
        require(doc['author']!=person)
        require(aberta(doc) and a.text.strip(),409,"Versão já decidida ou motivo ausente")
        # Recusar não apaga: a versão fica no histórico com o motivo, e quem escreve pode mandar outra.
        if a.op=='refuse':return dict(id=add('refusal',dict(document=a.id,reason=a.text.strip())))
        event=add('approval',dict(document=a.id,reason=a.text))
        if doc['critical']:
            for item in activities:
                add('alert',dict(owner=item['actor'],activity=item['id'],document=a.id,
                                 message='Atualização crítica. Avalie o contexto fixado.'))
        return dict(id=event)
    if a.op=='search':
        term=a.text.strip().casefold()
        require(term,422,"Informe um termo")
        # Apenas documentos autorizados, atuais e aprovados entram na pontuação.
        matches=[]
        for d in current.values():
            score=json.dumps(d['body'],ensure_ascii=False).casefold().count(term)
            if score:
                matches.append(dict(**d,score=score))
        matches.sort(key=lambda d:-d['score'])
        gaps=[] if matches else [term]
        add('search',dict(term=term,sources=[d['id'] for d in matches],gaps=gaps))
        return dict(matches=matches,gaps=gaps)
    if a.op=='start':
        import dependencias
        dependencias.exige(c,project,'regras')
    require(role=='autor')
    if a.op=='start':
        # Primeira versão de cada documento de uma fábrica nova. Outra pessoa aprova; depois disso a alteração é por proposta.
        from jobs import CONTEXT
        require(a.first in CONTEXT,422,'Documento desconhecido')
        require(not any(d['key']==a.first and not d['refusal'] for d in docs),409,'Este documento já foi cadastrado')
        lines=[x.strip() for x in a.lines.splitlines() if x.strip()]
        require(lines,422,'Escreva ao menos uma linha')
        body={'metamodelo':dict(entidades=[dict(nome=x,atributos=[]) for x in lines]),'fisico':dict(relacoes=lines),'codigo':dict(regras=lines)}.get(a.first,dict(nivel='obrigatória',regras=lines))
        return dict(id=add('document',dict(key=a.first,body=body,version=nova(a.first),critical=False)))
    require(a.text.strip(),422,"Preencha o campo")
    if a.op=='draft':
        require(a.key in current,409,'Cadastre e aprove as regras desta fábrica antes de propor alteração')
        base=current[a.key]
        require(not any(d['key']==a.key and aberta(d) for d in docs),409,"Há uma versão em revisão")
        body={**base['body']}
        body['prioridades']={**body.get('prioridades',{}),a.rule:a.level}
        if a.rule=='limite':
            require(a.text.isascii() and a.text.isdigit() and 0<int(a.text)<=10000,422,"Limite de 1 a 10000")
            body['limite']=int(a.text)
        else:
            body['formato']=a.text.strip()
        return dict(id=add('document',dict(key=a.key,body=body,version=nova(a.key),critical=a.critical)))
    missing=[k for k in ('global','sistema','modulo') if k not in current]
    require(not missing,409,'Faltam regras aprovadas nesta fábrica: '+', '.join(missing))
    rules,conflict=resolve(current)
    if conflict:
        message=f"Conflito obrigatório em {conflict}. Decisão necessária antes de abrir a atividade."
        add('conflict',dict(message=message))
        return dict(blocked=message)
    import editor47
    return dict(id=add('activity',dict(title=a.text,context=current,rules=rules,editorial=editor47.pins(c,project,person))))


@router.post("/catalog/{project}")
def catalog(project: str, a: Action, request: Request,response: Response):
    person=identity(request,project)
    if a.op=='export':
        response.headers['Content-Disposition']='attachment; filename="contexto.json"'
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        authorize(c,request,project,person,{'state':'Ler','get':'Ler','search':'Ler','lista':'Ler','ver':'Ler','export':'Exportar'}.get(a.op,'Editar'),'conhecimento')
        return run(c,project,person,a)


def authorize(c,request,project,person,action,resource=None):
    """Confere a sessão e, com o recurso, abre a porta dele: perfil, alcance nas consultas e gravação."""
    import access,matriz
    if resource and access.ACTIVE:
        matriz._now.set(resource)
        access.gate(c,project,person,resource,action not in matriz.READ,False,request.state.generation)
    access.check(c,project,person,action,request.state.generation)


def session(request):
    """Sessão válida deste cookie, com CSRF conferido. Sem ela, 401."""
    import sessao
    guard(request);sid=request.cookies.get(cookie_name)
    # A tela avisa quando a chamada é automática e ninguém mexeu: isso não conta como uso.
    active=request.headers.get('x-idle')!='1'
    with connect() as db:row=sessao.find(db.cursor(row_factory=dict_row),sid,active)
    require(row,401,"Sua sessão terminou. Entre de novo")
    require(secrets.compare_digest(request.headers.get('x-csrf','').encode(),sessao.csrf(sid).encode()))
    return row


def identity(request,project):
    row=session(request)
    require(not row['must_change'],403,'Troque a senha provisória antes de continuar')
    require(row['project']==project,403,'Esta tela está em outra fábrica. Atualize a página')
    request.state.generation=row['generation']
    return row['person']
