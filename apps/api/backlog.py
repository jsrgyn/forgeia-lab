from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Literal
from fastapi import HTTPException, Request
from pydantic import BaseModel, Field, ConfigDict
from psycopg.types.json import Jsonb
from psycopg.rows import dict_row
from psycopg import errors
import selection,people
from catalog import router, connect, digest, require, identity

A='Análise'
S='Especificação em revisão'
V='Viabilidade'
P='Plano em revisão'
D='Desenvolvimento'
R='Revisão de código'
I='Integração'
Q='QA'
T='Documentação'
E='Elegível'
F='Versão congelada'
L='Validação final'
U='Autorização de implantação'
Z='Publicada em laboratório'
MATRIX={}
def edge(src,action,role,dst,proof):
    MATRIX[src,action]=(role,dst,proof)

edge('Início','Cadastrar','Autoria',A,'Ficha da demanda')
edge(A,'Especificar','Autoria',S,'Requisitos e critérios de aceite')
edge(S,'Aprovar','Produto',V,'Aceite da especificação')
edge(V,'Planejar','Autoria',P,'Parecer de viabilidade e plano técnico')
edge(P,'Aprovar','Engenharia',D,'Parecer sobre o plano')
edge(D,'Programar','Autoria',R,'Referência da implementação e testes')
edge(R,'Aprovar','Engenharia',I,'Resultado da revisão independente')
edge(I,'Integrar','Autoria',Q,'Resultado da integração')
edge(Q,'Aprovar','QA',T,'Cenários e resultados de QA')
edge(T,'Documentar','Autoria',E,'Referência do manual')
edge(E,'Congelar','Operações',F,'Identificador da versão')
edge(F,'Validar','QA',L,'Relatório da versão congelada')
edge(L,'Aprovar','QA',U,'Aceite final')
edge(U,'Aprovar','Operações',Z,'Confirmação humana da janela semanal simulada')
for (src,action),(role,dst,proof) in list(MATRIX.items()):
    if action=='Aprovar':
        edge(src,'Devolver',role,'Devolvida','Pendência e correção solicitada')
        edge(src,'Rejeitar',role,'Rejeitada','Justificativa da rejeição')
for state in (A,S,V,P,D,R,I,Q,T,E,F,L,U,'Devolvida','Bloqueada','Falha'):
    edge(state,'Cancelar','Produto','Cancelada','Decisão de cancelamento')
    edge(state,'Editar','Autoria',A,'Alteração material')
    if state not in ('Devolvida','Bloqueada','Falha'):
        edge(state,'Bloquear','Autoria','Bloqueada','Impedimento')
        edge(state,'Falhar','Operações','Falha','Registro de falha')
    else:
        edge(state,'Retomar','Autoria',A,'Resolução ou evidência de correção')

class Ticket(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True,str_max_length=350)
    problema:str
    objetivo:str
    perfis:str
    fluxo:str
    regras:str
    referencias:str
    prioridade:Literal['Alta','Média','Baixa']
    responsavel:str
    dependencias:list[str]=Field(default_factory=list,max_length=20)

class Command(BaseModel,extra='forbid'):
    action:str
    code:str=Field(default='',pattern=r'^(D[0-9]{2,6})?$')
    expected:int=Field(default=0,ge=0)
    key:str=Field(default='',max_length=100)
    reason:str=Field(default='',max_length=350)
    evidence:str=Field(default='',max_length=500)
    content:Ticket|None=None

def context(c,project,user):
    return people.enter(c,project,user)

RECENTES=500
class History(Mapping):
    """Código → eventos em ordem. Pedir um código lê só ele; percorrer tudo lê a fábrica inteira, uma vez."""
    def __init__(self,c):self.c,self.part,self.whole=c,{},False
    def _one(self,code):
        if code not in self.part and not self.whole:
            self.part[code]=[r['event'] for r in self.c.execute('SELECT event FROM demand_events WHERE code=%s ORDER BY version',(str(code),))]
        return self.part.get(code) or None
    def _all(self):
        if not self.whole:
            self.part={}
            for row in self.c.execute('SELECT event FROM demand_events ORDER BY code,version'):
                self.part.setdefault(row['event']['code'],[]).append(row['event'])
            self.whole=True
        return self.part
    def __getitem__(self,code):
        found=self._one(code)
        if found is None:raise KeyError(code)
        return found
    def __contains__(self,code):return self._one(code) is not None
    def __iter__(self):return iter(self._all())
    def __len__(self):return len(self._all())


def history(c):return History(c)

import telemetry
@telemetry.span("backlog")
def execute(c,project,user,cmd):
    role=context(c,project,user)
    c.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",('fila:'+project,))
    items=history(c)
    if cmd.action in ('Ativar seleção','Desativar seleção'):
        require(role=='Operações')
        return selection.toggle(c,items,project,user,cmd)
    if cmd.action=='Consultar':
        # As telas usam `filas`. Aqui sai no máximo o que mudou por último, com o total.
        items=dict(items);view=selection.read(c,items);total=len(items)
        if total>RECENTES:items={k:items[k] for k in sorted(items,key=lambda k:items[k][-1]['utc'])[-RECENTES:]}
        options={}
        for code,events in items.items():
            last=events[-1]
            options[code]={act:proof for (src,act),(who,_,proof) in MATRIX.items()
                           if src==last['state'] and who==role and not (act=='Aprovar' and user==last['author'])}
        if view and view['enabled']:
            for code,actions in options.items():
                if code not in view['codes']:
                    actions.pop('Congelar',None)
        targets={src:{a:dst for (state,a),(_,dst,_) in MATRIX.items() if state==src}
                 for src in {stage for stage,_ in MATRIX}}
        jobs=c.execute("""SELECT code,id,version,state,specialty,attempts,emergency,
            COALESCE(result->'duracao_ms',audit->-1->'duracao_ms') AS duration,
            octet_length((result->'saida')::text) AS output_bytes,
            ARRAY(SELECT entry->>'erro' FROM jsonb_array_elements(audit) entry
                  WHERE entry->>'erro' IS NOT NULL) AS errors
            FROM jobs WHERE project=%s ORDER BY id DESC LIMIT %s""",(project,RECENTES)).fetchall()
        defects=c.execute("""SELECT code,version,actor,symptom,utc FROM defects
            WHERE project=%s ORDER BY utc DESC LIMIT %s""",(project,RECENTES)).fetchall()
        return dict(items=items,total=total,options=options,role=role,targets=targets,jobs=jobs,defects=defects,selection=view)
    if cmd.action not in ('Cancelar','Bloquear'):
        import gov116
        gov116.stop(c,project,user)
    require(cmd.key.strip() and cmd.code and cmd.reason.strip() and cmd.evidence.strip(),422,'Informe motivo e evidência')
    signature=digest(cmd.model_dump())
    prior=c.execute('SELECT event,fingerprint FROM demand_events WHERE actor=%s AND request_id=%s',
                    (user,cmd.key)).fetchone()
    if prior:
        require(prior['fingerprint']==signature,409,'Chave reutilizada com dados diferentes')
        return prior['event']
    events=items.get(cmd.code,[])
    require(cmd.expected==len(events),409,'Versão desatualizada. Atualize a fila.')
    last=events[-1] if events else {}
    src=last.get('state','Início')
    transition=MATRIX.get((src,cmd.action))
    require(transition,409,'Transição não permitida')
    who,dst,_=transition
    require(role==who,403,f'Esta etapa é decidida pela função {who}')
    if cmd.action=='Congelar':
        # Conferir a fábrica inteira só faz sentido com a seleção ligada.
        flag=c.execute('SELECT enabled FROM selection_flags ORDER BY revision DESC LIMIT 1').fetchone()
        if flag and flag['enabled'] and (view:=selection.read(c,items)):
            require(cmd.code in view['codes'],409,'Versão sem evidências válidas')
    author=last.get('author',user)
    if cmd.action in ('Aprovar','Rejeitar','Devolver','Validar'):
        require(user not in (author,*last.get('editors',[])),403,f'A decisão exige outra pessoa com a função {who}. Quem escreveu não decide')
    changed=cmd.action in ('Cadastrar','Editar')
    require(changed==(cmd.content is not None),422,'Ficha permitida apenas no cadastro e na edição')
    content=cmd.content.model_dump() if changed else last['content']
    if changed:
        if user!=author:
            import ausencias
            require(author in ausencias.replaced(c,user),403,'Só quem escreveu muda a ficha, ou quem substitui essa pessoa no afastamento')
        require(all(value for k,value in content.items() if k not in ('regras','dependencias')),422,'Ficha incompleta')
        require(content!=last.get('content'),409,'Sem alteração material')
        def check(dep,path):
            require(dep in items and dep not in path,409,'Dependência inexistente ou circular')
            for child in items[dep][-1]['content']['dependencias']:
                check(child,path|{dep})
        for dep in content['dependencias']:
            check(dep,{cmd.code})
    missing=[d for d in content['dependencias'] if items[d][-1]['state']!=Z]
    if cmd.action in ('Especificar','Retomar','Aprovar','Planejar','Programar'):
        require(not missing and content['regras'],409,'Regra ausente ou dependência ainda não publicada')
    if changed and (missing or not content['regras']):
        dst='Bloqueada'
    reset=changed or cmd.action in ('Retomar','Devolver','Rejeitar','Cancelar','Bloquear','Falhar')
    decisions={} if reset else dict(last['decisions'])
    if cmd.action=='Programar':
        require(P in decisions and S in decisions,409,'Falta aprovação do plano')
    if cmd.action=='Aprovar' and src==Q:
        # Etapa 96: a palavra de QA não basta; é preciso decisão registrada para a versão integrada.
        import qual96
        qual96.queue(c,project,user,cmd.code,len(events))
    if cmd.action=='Aprovar':
        decisions[src]=len(events)+1
    # O hash aprovado identifica a ficha e todas as evidências até a versão examinada.
    event=dict(project=project,module=people.module(project),code=cmd.code,version=len(events)+1,
               actor=user,role=role,author=author,utc=datetime.now(timezone.utc).isoformat(),
               action=cmd.action,source=src,state=dst,reason=cmd.reason,evidence=cmd.evidence,
               content=content,reviewedVersion=len(events),reviewedHash=last.get('hash'),
               decisions=decisions,invalidated=last.get('decisions',{}) if reset else {},
               pending=missing)
    # Quem mudou a ficha no lugar de quem escreveu também fica impedido de decidir sobre ela.
    editors=sorted({*last.get('editors',[]),*([user] if changed and user!=author else [])})
    if editors:event['editors']=editors
    event['hash']=digest(event)
    c.execute('INSERT INTO demand_events VALUES (%s,%s,%s,%s,%s,%s,%s)',
              (project,cmd.code,event['version'],user,cmd.key,signature,Jsonb(event)))
    import webhooks41
    webhooks41.enqueue(c,event)
    import notify45
    notify45.enqueue(c,event)
    return event

def short(project,person,items):
    """Função que falta para a próxima etapa andar: ninguém nela, ou só quem escreveu, quando a decisão exige outra pessoa."""
    out={}
    jobs=people.jobs(project)
    for code,events in items.items():
        last=events[-1];who={(role,act in ('Aprovar','Validar')) for (src,act),(role,_,_) in MATRIX.items() if src==last['state'] and act in ('Especificar','Aprovar','Planejar','Programar','Integrar','Documentar','Congelar','Validar','Retomar')}
        for role,other in sorted(who):
            if not any(job==role and not (other and p==last['author']) for p,job in jobs.items()):out[code]=role
    return out

@router.post('/backlog/{project}')
def backlog(project:str,cmd:Command,request:Request):
    person=identity(request,project)
    with connect() as db:
        from catalog import authorize
        import access
        c=db.cursor(row_factory=dict_row);access.reading(cmd.action=='Consultar')
        authorize(c,request,project,person,'Ler' if cmd.action=='Consultar' else 'Editar','demandas')
        if cmd.action=='Aprovar' and people.job(project,person)=='Operações':
            authorize(c,request,project,person,'Aprovar entrega','demandas')
        if cmd.action=='Cadastrar':
            import dependencias
            dependencias.exige(c,project,'demanda')
        try:result=execute(c,project,person,cmd)
        except errors.UniqueViolation:raise HTTPException(409,'Este código já está em uso em outra parte da fábrica')
        if cmd.action=='Consultar':
            import access
            r=access.row(c,project,person);can='Editar' in access.effective(c,r,resource='demandas')
            # Botões saem da mesma conta que a API confere.
            result.update(can=dict(criar=can and result['role']=='Autoria',defeito='Editar' in access.effective(c,r,resource='atendimento')),missing=short(project,person,result['items']) if can else {})
            if not can:result['options']={k:{} for k in result['options']}
        return result


class Report(BaseModel,extra='forbid'):
    code:str
    version:int
    key:str=Field(min_length=1,max_length=100)
    symptom:str=Field(min_length=1,max_length=500)


@router.post('/defects/{project}')
def report(project:str,cmd:Report,request:Request):
    person=identity(request,project)
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        from catalog import authorize
        authorize(c,request,project,person,'Editar','atendimento')
        return register_defect(c,project,person,cmd)


def register_defect(c,project,person,cmd):
    context(c,project,person)
    item=history(c).get(cmd.code,[{}])[-1]
    require(item.get('state')==Z and item['version']==cmd.version,409,'Confira a publicação')
    require(cmd.symptom.strip(),422,'Informe o defeito')
    c.execute('''INSERT INTO defects(project,code,version,actor,request_id,symptom)
                 VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING''',
              (project,cmd.code,cmd.version,person,cmd.key,cmd.symptom.strip()))
    require(c.rowcount,409,'Registro já recebido. Atualize a lista.')
    return dict(code=cmd.code,version=cmd.version,state='Defeito registrado')
