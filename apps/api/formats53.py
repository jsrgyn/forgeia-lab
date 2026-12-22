"""Safe format checks. Standard library only; runs inside the isolated runner or for small API uploads.

  python formats53.py XML|TXT|CSV|JSON|YAML [encoding] < file
"""
import csv,io,json,re,sys
import xml.etree.ElementTree as ET

FORMULA=('=','+','-','@','\t','\r')


def xml(raw):
    text=raw.decode('utf-8')
    if re.search(r'<!(DOCTYPE|ENTITY)',text,re.I):raise ValueError('DTD ou entidade recusada')
    root=ET.fromstring(text)
    return dict(root=root.tag,elements=sum(1 for _ in root.iter()))


def txt(raw,encoding='utf-8'):
    if encoding not in ('utf-8','latin-1','utf-16'):raise ValueError('Codificação não permitida')
    text=raw.decode(encoding,errors='strict')
    return dict(encoding=encoding,lines=text.count('\n')+bool(text and not text.endswith('\n')),chars=len(text))


def cell(value):
    value='' if value is None else str(value)
    return "'"+value if value.startswith(FORMULA) else value


def csv_export(rows):
    out=io.StringIO()
    w=csv.writer(out,quoting=csv.QUOTE_MINIMAL,lineterminator='\r\n')
    for r in rows:w.writerow([cell(v) for v in r])
    return out.getvalue()


def csv_check(raw):
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8'),newline='')))
    if not rows or len({len(r) for r in rows})!=1:raise ValueError('Colunas inconsistentes')
    risky=sum(1 for r in rows for v in r if v.startswith(FORMULA))
    exported=csv_export(rows)
    if any(v.startswith(FORMULA) for r in csv.reader(io.StringIO(exported)) for v in r):raise ValueError('Fórmula exportada')
    return dict(rows=len(rows),columns=len(rows[0]),neutralized=risky)


def json_check(raw):
    def pairs(items):
        keys=[k for k,_ in items]
        if len(keys)!=len(set(keys)):raise ValueError('Chave duplicada')
        return dict(items)
    def constant(name):raise ValueError('Constante não permitida: '+name)
    data=json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,parse_constant=constant)
    return dict(type=type(data).__name__)


def scalar(text):
    text=text.strip()
    if text.startswith(('!','&','*','|','>')) or re.search(r'\s[&*!]\S',text):raise ValueError('Tag, âncora, alias ou bloco não permitido')
    if len(text)>=2 and text[0]==text[-1] and text[0] in '"\'':return text[1:-1]
    if text in ('true','false'):return text=='true'
    if text in ('null','~',''):return None
    if re.fullmatch(r'-?\d+',text):return int(text)
    if re.fullmatch(r'-?\d+\.\d+',text):return float(text)
    if text.startswith(('{','[')):raise ValueError('Fluxo em linha não suportado')
    return text


def yaml(raw):
    """Safe YAML subset: indentation mappings, '- ' lists and plain scalars."""
    lines=[]
    for n,line in enumerate(raw.decode('utf-8').splitlines(),1):
        if '\t' in line[:len(line)-len(line.lstrip())]:raise ValueError(f'Tabulação na indentação, linha {n}')
        stripped=line.split(' #')[0].rstrip()
        if not stripped.strip() or stripped.lstrip().startswith('#'):continue
        if stripped.strip() in ('---','...') :
            if lines:raise ValueError('Múltiplos documentos não permitidos')
            continue
        if stripped.lstrip().startswith(('%','!','&','*','?')):raise ValueError(f'Diretiva ou nó complexo, linha {n}')
        lines.append((len(stripped)-len(stripped.lstrip()),stripped.strip(),n))
    if len(lines)>2000:raise ValueError('Documento grande demais')
    def block(i,indent):
        if lines[i][1].startswith('- '):
            out=[]
            while i<len(lines) and lines[i][0]==indent and lines[i][1].startswith('- '):
                item=lines[i][1][2:]
                if ':' in item and not item.startswith(('"',"'")):raise ValueError(f'Mapa em lista não suportado, linha {lines[i][2]}')
                out.append(scalar(item));i+=1
            return out,i
        out={}
        while i<len(lines) and lines[i][0]==indent:
            text,n=lines[i][1],lines[i][2]
            if ':' not in text:raise ValueError(f'Esperado chave: valor, linha {n}')
            key,_,value=text.partition(':')
            key=key.strip()
            if not re.fullmatch(r'[A-Za-z0-9_.-]{1,64}',key):raise ValueError(f'Chave inválida, linha {n}')
            if key in out:raise ValueError(f'Chave duplicada, linha {n}')
            i+=1
            if value.strip():out[key]=scalar(value)
            elif i<len(lines) and lines[i][0]>indent:out[key],i=block(i,lines[i][0])
            else:out[key]=None
        return out,i
    if not lines:return dict(type='vazio')
    data,i=block(0,lines[0][0])
    if i!=len(lines):raise ValueError(f'Indentação inconsistente, linha {lines[i][2]}')
    return dict(type=type(data).__name__,keys=len(data) if type(data) is dict else len(data))


CHECKS={'XML':xml,'TXT':txt,'CSV':csv_check,'JSON':json_check,'YAML':yaml}


def check(kind,raw,encoding='utf-8'):
    if len(raw)>65536:return dict(ok=False,detail='Arquivo acima de 64 KiB')
    try:
        detail=txt(raw,encoding) if kind=='TXT' else CHECKS[kind](raw)
        return dict(ok=True,detail=detail)
    except (ValueError,ET.ParseError,UnicodeDecodeError,json.JSONDecodeError,csv.Error) as e:
        return dict(ok=False,detail=type(e).__name__+': '+str(e)[:200])


if __name__=='__main__':
    result=check(sys.argv[1],sys.stdin.buffer.read(),*sys.argv[2:3])
    print(json.dumps(result,ensure_ascii=False))
    sys.exit(0 if result['ok'] else 1)
