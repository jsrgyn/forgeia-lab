"""Núcleo das etapas 85 a 118: entidades em eventos acrescentados, revisão independente e tela descrita pelo servidor.
Cada módulo declara AREA, view(x) e OPS. Consultas não gravam; mudanças exigem a versão vista pelo cliente."""
import csv,importlib,io,os,re,time,uuid,zipfile
from datetime import datetime,timezone
from xml.sax.saxutils import escape
import access,backlog
from psycopg.types.json import Jsonb
from catalog import connect,dict_row,digest,require
import ambiente

ENV=os.getenv('FORGEIA_ENV','simulation')
# área → módulo. Ponto único de registro usado por admin.py, API, MCP e pelo modo de emergência.
MODULES={'Biblioteca SQL':'sql85','Transferência de conhecimento':'transfer86',
    'Biblioteca de personas':'personas88','Central de atendimento':'support89','Segurança e operação':'ops90','Engenharia e tecnologias':'eng91','Produto e planejamento':'plan92','Integração e entrega contínuas':'ci93','Pipelines':'pipe94','Ambientes temporários':'env95','Central de qualidade':'qual96','Segurança e privacidade':'sec97','Proteções dos agentes':'protecao','Artefatos e versões':'art98','Infraestrutura':'iac99','Publicações':'dep100','Incidentes e problemas':'glpi101','Prazos, serviços e mudanças':'sla102','Observabilidade de IA':'obs103','Avaliações de IA':'aval105','Engenharia de prompts':'prompt104','Comparação e roteamento':'comp106','Memória e provas':'mem107','Grafo de conhecimento':'graph108','Impacto no ERP':'impact109','Conversas':'chat110','Agentes externos (A2A)':'a2a111','Custos e orçamento':'fin112','Métricas e capacidade':'metr113','Relatórios e painéis':'bi113','Portal do solicitante':'portal114','Catálogo de recursos':'cat115','Governança e emergência':'gov116','Trilha de registros':'trilha125','Produção de mídia':'midia','Equipes de agentes':'equipes','Fluxos':'fluxos','Trabalho dos setores':'trabalhos','Sistemas externos':'sistemas','Kits de trabalho':'pacotes','Ferramentas dos agentes':'caixa'}
SECRET=re.compile(r'(?i)(-----BEGIN|\b(?:sk|ghp|xox[abp]|AKIA)[-_A-Za-z0-9]{12,}|(?:password|senha|token|secret)\s*[:=]\s*[^\s*]{6,})')


def novos(items):
    """Do mais novo ao mais antigo pela criação: o que a pessoa acabou de gravar aparece primeiro."""
    return sorted(items,key=lambda i:i.get('created') or '',reverse=True)
def now():return time.strftime('%Y-%m-%dT%H:%M:%S%z')
def new():return uuid.uuid4().hex[:12]
def hora(v):
    """Marca de hora do sistema em texto de tela, no fuso da fábrica. Texto sem hora volta como veio."""
    try:d=datetime.fromisoformat(re.sub(r'([+-]\d\d)(\d\d)$',r'\1:\2',str(v)))
    except ValueError:return str(v)[:16]
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).astimezone(access.people.tz()).strftime('%d/%m/%Y %H:%M') if len(str(v))>10 else str(v)


class Ctx:
    def __init__(x,c,org,project,actor,area,args,version,log):
        x.c,x.org,x.project,x.actor,x.area,x.args,x.version,x.log=c,org,project,actor,area,args,version,log
        x.job=access.jobs(project)[actor]
        x.after=[]
        x._cache={}
    def of(x,area,args=None):
        """Mesmo ator e transação em outra área (integração entre módulos)."""
        y=Ctx(x.c,x.org,x.project,x.actor,area,args or {},x.version,x.log);y.after,y._cache=x.after,x._cache
        return y
    def items(x,kind,area=None):
        k=(area or x.area,kind)
        if k not in x._cache:
            # Só a última versão de cada registro do tipo pedido, na ordem em que nasceram: o histórico cresce sem limite e não precisa sair do banco. As versões antigas nem são abertas: `registro` e `tipo` são colunas.
            x._cache[k]={(i:=r['info'])['id']:i for r in x.c.execute("""SELECT a.info FROM (SELECT registro,min(seq) primeiro,max(seq) ultimo FROM admin_log WHERE area=%s AND tipo=%s AND registro IS NOT NULL GROUP BY 1) v
                JOIN admin_log a ON a.seq=v.ultimo AND a.area=%s AND a.info@>%s ORDER BY primeiro""",(k[0],kind,k[0],Jsonb(dict(evo=1,project=x.project,env=ENV))))}
        return x._cache[k]
    def leves(x,kind,campos,area=None):
        """Como `items`, só com os campos pedidos e cada texto repetido guardado uma vez: para contas sobre registros que não param de crescer. Campo ausente vem None."""
        k=(area or x.area,kind)
        if k in x._cache:return x._cache[k]
        if (*k,campos) not in x._cache:
            um={};junta=lambda v:um.setdefault(v,v) if isinstance(v,str) else {um.setdefault(a,a):junta(b) for a,b in v.items()} if isinstance(v,dict) else [junta(b) for b in v] if isinstance(v,list) else v
            x._cache[*k,campos]={r['v'][0]:dict(zip(campos,map(junta,r['v'][1:]))) for r in x.c.execute("""SELECT jsonb_build_array(a.registro"""+",a.info->%s"*len(campos)+""") v FROM (SELECT registro,min(seq) primeiro,max(seq) ultimo FROM admin_log WHERE area=%s AND tipo=%s AND registro IS NOT NULL GROUP BY 1) v
                JOIN admin_log a ON a.seq=v.ultimo AND a.area=%s AND a.info@>%s ORDER BY primeiro""",(*campos,k[0],kind,k[0],Jsonb(dict(evo=1,project=x.project,env=ENV))))}
        return x._cache[*k,campos]
    def ultimos(x,kind,quantos,area=None):
        """Registros que só nascem e não param de crescer: a tela trabalha com os mais novos. Vale para o resto desta leitura."""
        k=(area or x.area,kind)
        if k not in x._cache:
            rows=x.c.execute('''SELECT info FROM (SELECT DISTINCT ON (info->>'id') info,seq FROM (SELECT info,seq FROM admin_log WHERE area=%s AND tipo=%s AND registro IS NOT NULL AND info@>%s ORDER BY seq DESC LIMIT %s) a ORDER BY info->>'id',seq DESC) b ORDER BY seq''',(k[0],kind,Jsonb(dict(evo=1,project=x.project,env=ENV)),quantos)).fetchall()
            x._cache[k]={r['info']['id']:r['info'] for r in rows}
        return x._cache[k]
    def alguns(x,kind,ids,area=None):
        """Só os registros pedidos, sem trazer o resto do histórico."""
        k=(area or x.area,kind)
        if k in x._cache:return {i:x._cache[k][i] for i in ids if i in x._cache[k]}
        return {r['id']:r['info'] for r in x.c.execute("""SELECT DISTINCT ON (info->>'id') info->>'id' id,info FROM admin_log WHERE area=%s AND registro=ANY(%s) AND info->>'kind'=%s AND info->>'project'=%s AND info->>'env'=%s ORDER BY info->>'id',seq DESC""",(k[0],[str(i) for i in ids],kind,x.project,ENV))}
    def get(x,kind,ident,area=None):
        item=x.alguns(kind,[str(ident)],area).get(str(ident))
        require(item,404,f'{kind} indisponível neste projeto')
        return item
    def save(x,kind,item,action='registrar',area=None,livre=()):
        """`livre`: campos com código-fonte, já conferidos por regra própria. Ali, `senha: string` é tipo, não segredo."""
        area=area or x.area
        # Campos do núcleo não podem ser reaproveitados com outro sentido: o valor seria trocado em silêncio.
        assert item.get('env',ENV)==ENV and item.get('kind',kind)==kind and item.get('project',x.project)==x.project,'campo reservado em '+kind
        item={**item,'id':item.get('id') or new(),'kind':kind,'evo':1,'project':x.project,'env':ENV,'at':now()}
        item.setdefault('author',x.actor);item.setdefault('created',item['at'])
        safe({k:v for k,v in item.items() if k not in livre})
        x.log(x.c,x.org,x.actor,area,action,item)
        # Sem leitura anterior não há o que atualizar: a próxima consulta já traz esta gravação.
        for k,v in x._cache.items():
            if k[:2]==(area,kind):v[item['id']]=item if len(k)==2 else {f:item.get(f) for f in k[2]}
        return item
    def check(x,action):access.check(x.c,x.project,x.actor,action)
    def can(x,action):
        try:x.check(action);return True
        except Exception:return False
    def independent(x,item,message='A decisão exige pessoa diferente da autoria'):
        require(x.actor!=item['author'],403,message)
    def role(x,*jobs):require(x.job in jobs,403,'Função exigida: '+', '.join(jobs))
    def text(x,name,limit=200,minimum=1):
        v=x.args.get(name,'')
        require(isinstance(v,str) and minimum<=len(v.strip()) and len(v)<=limit,422,f'Campo {name}: {minimum} a {limit} caracteres')
        return v.strip()
    def num(x,name,low,high,default=None,kind=int):
        v=x.args.get(name,default)
        require(type(v) in (int,float) and (kind is float or type(v) is int) and low<=v<=high,422,f'Campo {name}: de {low} a {high}')
        return v
    def pick(x,name,options,default=None):
        v=x.args.get(name,default)
        require(v in options,422,f'Campo {name} inválido')
        return v
    def many(x,name,options=None,limit=20):
        v=x.args.get(name,[])
        if isinstance(v,str):v=[k.strip() for k in v.split(',') if k.strip()]
        require(isinstance(v,list) and len(v)<=limit and all(isinstance(k,str) and len(k)<=120 for k in v) and (options is None or set(v)<=set(options)),422,f'Campo {name} inválido')
        return v


def safe(value):
    import json
    require(not SECRET.search(json.dumps(value,ensure_ascii=False,default=str)),422,'Conteúdo com padrão de segredo recusado: use uma referência do cofre')


def manage(c,org,project,actor,cmd,version,log):
    mod=importlib.import_module(MODULES[cmd.area])
    x=Ctx(c,org,project,actor,cmd.area,cmd.args,version,log)
    if cmd.op=='list':
        view=ambiente.clean(cmd.area,mod.view(x))
        import gov116
        halt=cmd.area!=gov116.AREA and gov116.blocked(c,project,actor,tool=cmd.area)
        if halt:view['intro']=halt.rstrip('.')+'. Só consulta. '+str(view.get('intro',''))
        audit=c.execute("SELECT seq,actor,action,created FROM admin_log WHERE area=%s AND info->>'project'=%s ORDER BY seq DESC LIMIT 30",(cmd.area,project)).fetchall()
        return dict(view=True,version=version,audit=audit,person=actor,job=x.job,project=project,**view)
    fn=mod.OPS.get(cmd.op)
    require(fn,422,'Operação inválida')
    reads=getattr(mod,'READS',())
    vista=getattr(mod,'vista',None)
    require(cmd.op in reads or cmd.expected==version or vista and vista(x),409,'Dados alterados por outra pessoa. Atualize e repita.')
    result=fn(x) or {}
    if x.after:result=dict(result,_after=x.after)
    return result


def finish(result):
    """Efeitos assíncronos só depois da confirmação da transação."""
    if isinstance(result,dict):
        for fn in result.pop('_after',[]):
            r=fn()
            if isinstance(r,dict) and '_mostrar' in r:result.update(r['_mostrar'])   # o que só se sabe depois de confirmar
    return result


def call(project,actor,area,op='list',args=None):
    """Chamada interna transacional (testes, API de serviço, MCP)."""
    import admin
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        backlog.context(c,project,actor)
        c.execute("SELECT pg_advisory_xact_lock(hashtext(org_id::text)) FROM lab_orgs")
        view=access.version(c)
        r=admin.manage(c,project,actor,admin.Operation(area=area,op=op,args=args or {},expected=view))
    return finish(r)


def within(project,actor,area,fn):
    """Transação interna para trabalhos já autorizados (executor, relógio). Não é acessível como operação da API."""
    import admin
    with connect() as db:
        c=db.cursor(row_factory=dict_row);backlog.context(c,project,actor)
        c.execute("SELECT pg_advisory_xact_lock(hashtext(org_id::text)) FROM lab_orgs")
        org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];version=access.version(c)
        x=Ctx(c,org,project,actor,area,{},version,admin.log);r=fn(x)
    for f in x.after:f()
    return r
def mask(text):return SECRET.sub('[oculto]',str(text))
def scrub(v):
    """Mascara cada texto de uma estrutura sem quebrar o formato."""
    return mask(v) if isinstance(v,str) else {k:scrub(i) for k,i in v.items()} if isinstance(v,dict) else [scrub(i) for i in v] if isinstance(v,list) else v


# ---------- Tela descrita pelo servidor ----------
def field(name,label,type='text',options=None,value='',optional=False,**k):
    return dict(name=name,label=label,type=type,options=options,value=value,optional=optional,**k)
def form(op,title,*fields,extra=None,confirm=False):
    return dict(op=op,title=title,fields=list(fields),extra=extra or {},confirm=confirm)
def action(op,title,confirm=False,**extra):return dict(op=op,title=title,extra=extra,confirm=confirm)
def table(columns,rows,caption=''):return dict(columns=columns,rows=rows,caption=caption)
def card(title,*lines,actions=(),forms=(),table=None,**k):
    return dict(title=title,lines=[str(l) for l in lines if l not in (None,'',False,0,[],{},())],actions=list(actions),forms=list(forms),table=table,**k)
def section(title,text='',cards=None,forms=None,table=None,**k):
    # Lista prevista e sem itens: a tela avisa, salvo se o texto da seção já diz.
    empty=cards is not None and not cards and not table and not re.search(r'\b(nenhum|sem|ainda)',text or '',re.I)
    return dict(dict(title=title,text=text,cards=cards or [],forms=forms or [],table=table,empty=empty),**k)


# ---------- Exportação sem fórmulas ----------
def cell(v):
    v='' if v is None else v
    return "'"+v if isinstance(v,str) and v[:1] in ('=','+','-','@','\t','\r') else v
def to_csv(columns,rows):
    s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow([cell(k) for k in columns]);w.writerows([[cell(v) for v in r] for r in rows])
    return s.getvalue()
def to_xlsx(sheets):
    """Planilha mínima: textos como inlineStr (nunca fórmula) e números nativos."""
    def col(n):
        s=''
        while n>=0:s=chr(65+n%26)+s;n=n//26-1
        return s
    def xml(rows):
        out=[]
        for i,r in enumerate(rows,1):
            cells=[]
            for j,v in enumerate(r):
                ref=f'{col(j)}{i}'
                if v is None:continue
                if type(v) in (int,float):cells.append(f'<c r="{ref}"><v>{v}</v></c>')
                else:cells.append(f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{escape(re.sub(chr(91)+"\x00-\x08\x0b\x0c\x0e-\x1f"+chr(93),"",str(v)))}</t></is></c>')
            out.append(f'<row r="{i}">{"".join(cells)}</row>')
        return '<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+''.join(out)+'</sheetData></worksheet>'
    b=io.BytesIO();names=list(sheets)
    with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'+''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1,len(names)+1))+'</Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr('xl/workbook.xml','<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'+''.join(f'<sheet name="{escape(re.sub(r"[^0-9A-Za-zÀ-ÿ _-]","",n)[:31])}" sheetId="{i}" r:id="r{i}"/>' for i,n in enumerate(names,1))+'</sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="r{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1,len(names)+1))+'</Relationships>')
        for i,n in enumerate(names,1):z.writestr(f'xl/worksheets/sheet{i}.xml',xml(sheets[n]))
    return b.getvalue()


# ---------- Pacotes assinados (chave de exportação do perfil; confiança por ambiente) ----------
def encode(v):
    import json
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),default=str).encode()
def sign(raw):
    import base64
    from pathlib import Path
    from cryptography.hazmat.primitives import hashes,serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    p=Path('/run/secrets/export_key');require(p.is_file(),409,'Assinatura indisponível neste perfil')
    return base64.b64encode(serialization.load_pem_private_key(p.read_bytes(),None).sign(raw,ec.ECDSA(hashes.SHA256()))).decode()
def verify(raw,signature,env):
    import base64
    from pathlib import Path
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import hashes,serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    require(env in ambiente.ALL,422)
    p=Path('/run/secrets/trust_'+env);require(p.is_file(),409,'Origem sem chave de confiança')
    try:serialization.load_pem_public_key(p.read_bytes()).verify(base64.b64decode(signature,validate=True),raw,ec.ECDSA(hashes.SHA256()));return True
    except (InvalidSignature,ValueError,TypeError):return False


def delegate(x,area,op,args):
    """Executa operação de outro módulo na mesma transação, com as permissões de quem pediu."""
    import admin
    n=access.version(x.c)
    r=admin.manage(x.c,x.project,x.actor,admin.Operation(area=area,op=op,args=args,expected=n))
    x._cache.clear()
    if isinstance(r,dict):x.after+=r.pop('_after',[])
    return r
