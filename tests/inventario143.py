"""Inventário de recursos, gerado do código: telas, partes, operações por módulo, rotas, tabelas e comandos. Só lê arquivos.
Uso: python3 -B tests/inventario143.py               imprime em Markdown
     python3 -B tests/inventario143.py --confere ARQ  compara com o inventário guardado e falha se algum recurso sumiu"""
import ast,json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inventario119 import ROOT,API,WEB,ops

def modules():
    """Módulo → (arquivo, operações). O nome do módulo vem de AREA; quem não tem AREA e responde por rota própria aparece pelo arquivo."""
    out={}
    for p in sorted(API.glob('*.py')):
        text=p.read_text();tree=ast.parse(text)
        area=next((n.value.value for n in tree.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='AREA' and isinstance(n.value,ast.Constant)),None)
        found=ops(tree)
        # OPS montado por compreensão, com os nomes em uma tupla ou lista.
        for n in ast.walk(tree):
            if isinstance(n,ast.Assign) and any(getattr(t,'id','')=='OPS' for t in n.targets):
                for d in ast.walk(n.value):
                    if isinstance(d,ast.DictComp):found|={v.value for v in ast.walk(d.generators[0].iter) if isinstance(v,ast.Constant) and isinstance(v.value,str)}
        if area or 'OPS' in text or '@router.' in text:
            if found:out.setdefault(area or p.stem,[p.name,set()])[1].update(found)
    return out

def routes():
    out=set()
    for p in sorted(API.glob('*.py')):
        for n in ast.walk(ast.parse(p.read_text())):
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
                for d in n.decorator_list:
                    if isinstance(d,ast.Call) and isinstance(d.func,ast.Attribute) and d.func.attr in ('get','post','put','delete') and d.args and isinstance(d.args[0],ast.Constant):out.add((d.func.attr.upper(),d.args[0].value,p.name))
    out.add(('MONTADO','/mcp','assistant43.py'));return sorted(out)

def tables():
    found=set()
    for p in (API/'migrations/versions').glob('*.py'):found|=set(re.findall(r'CREATE TABLE (?:IF NOT EXISTS )?(\w+)',p.read_text()))
    return sorted(found)

def rows():
    """Uma linha por recurso: (grupo, recurso, onde)."""
    out=[]
    menu=json.loads((WEB/'telas.json').read_text())
    for t in menu['telas']:
        for p in t['partes']:out.append(('Tela',f"/{t['categoria']}/{t['chave']} · {p['chave']}",f"{t['nome']} → {p['nome']}"+(f" ({p['modulo']})" if p.get('modulo') else '')))
    for k,v in (menu.get('antigos') or {}).items():out.append(('Endereço antigo','/'+k,str(v)))
    for area,(file,names) in sorted(modules().items()):
        for o in sorted(names):out.append(('Operação',f'{area} · {o}',file))
    for m,path,file in routes():out.append(('Rota',f'{m} {path}',file))
    for t in tables():out.append(('Tabela',t,'migrações'))
    for f in ('instancia','recovery38'):
        for group in re.findall(r"action ?(?:==|in) ?('[^']+'|\([^)]*\))",(ROOT/(f+'.py')).read_text()):out+=[('Comando',f'sh {f} {a}',f+'.py') for a in re.findall(r"'([^']+)'",group)]
    for f in ('lab','lab32'):
        for a in sorted(set(re.findall(r'^\s+([a-z][\w-]*)\)',(ROOT/f).read_text(),re.M))):out.append(('Comando',f'sh {f} {a}',f))
    src=(ROOT/'profiles32.py').read_text();out+=[('Comando',f'sh lab32 {a}','profiles32.py') for a in ast.literal_eval(re.search(r'^ACTIONS = (\(.*?\))$',src,re.M)[1])]
    return sorted(set(out))

# Saiu de propósito, com o que ficou no lugar.
SAIU={('Operação','IA · Conexões · rotate'):'chave',('Operação','IA · Conexões · test'):'ensaio e provar',('Tela','/inteligencia/modelos · perfis-de-modelo'):'aba Conexões, com o endereço antigo redirecionado'}
def main():
    now=rows()
    if len(sys.argv)==3 and sys.argv[1]=='--confere':
        old=set(re.findall(r'^\| (.+?) \| `(.+?)` \|',Path(sys.argv[2]).read_text(),re.M));have={(g,r) for g,r,_ in now};gone=sorted(old-have-set(SAIU))
        for g,r in gone:print('sumiu:',g,r)
        print(f'{len(old)} recursos guardados, {len(have)} hoje, {len(have-old)} novos, {len(gone)} ausentes');sys.exit(bool(gone) or not old)
    if len(sys.argv)!=1:sys.exit(__doc__)
    count={}
    for g,_,_ in now:count[g]=count.get(g,0)+1
    print('# Inventário de recursos\n\nGerado do código por `python3 -B tests/inventario143.py`. Para saber se algo sumiu: `python3 -B tests/inventario143.py --confere docs/ciclo-8/inventario.md`.\n\nAs operações saem da leitura do código de cada módulo. Entram também palavras comparadas com a operação que não são botão de tela.\n')
    print('| Grupo | Quantidade |\n|---|---|');[print(f'| {g} | {n} |') for g,n in count.items()]
    for g in count:
        print(f'\n## {g}\n\n| Grupo | Recurso | Onde |\n|---|---|---|');[print(f'| {a} | `{r}` | {w} |') for a,r,w in now if a==g]

if __name__=='__main__':main()
