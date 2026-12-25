"""Inventários do ciclo 7: acoplamento e telas. Só lê arquivos e, com --volume, contagens da simulação.
Uso: python3 -B tests/inventario119.py acoplamento|telas [--volume]   (saída em Markdown)"""
import ast,re,subprocess,sys
from collections import Counter,defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
API=ROOT/'apps/api';WEB=ROOT/'apps/web'
PEOPLE='Ana|Lia|Rui|Carla|Davi|Eva|Bruno|Bia|Ivo|Teo'
PATTERNS={
    'fábrica fixa':re.compile(r'\b(Aurora|Boreal)\b'),
    'pessoa fixa':re.compile(rf"(?<![\wÀ-ÿ])({PEOPLE})(?![\wÀ-ÿ])"),
    'ROLES':re.compile(r'\bROLES\b'),
    'profiles':re.compile(r'\bprofiles\b'),
    'ambiente':re.compile(r"FORGEIA_(?:ENV|SIMULATION|ENSAIO)\b|\bENV\b *(?:==|!=|not in|in )|['\"]simulation['\"]|\benv\b *(?:==|!=)"),
}
# Homônimos: `ROLES` do Designer é regra de etapa; `profiles` de modelo de IA e de personalidade não são pessoas.
OTHER_PROFILES={'model_profiles.py','routing.py','gateway61.py','video64.py','design49.py','sql85.py','profiles83.py','delegation.py','memories.py','portable.py','transfer86.py','cat115.py','bi113.py','obs103.py'}
SEEDS={'fixtures.py','backfill.py'}


def files():
    for base in ('apps/api','apps/worker','apps/web'):
        for p in sorted((ROOT/base).rglob('*')):
            if p.suffix in ('.py','.js','.jsx','.mjs','.txt','.json') and '__pycache__' not in p.parts \
               and p.name not in ('package-lock.json','package.json'):yield p


def classify(path,kind,line):
    name=path.name;code=line.strip()
    if name in SEEDS or 'sementes' in path.parts or 'migrations' in path.parts and kind!='ambiente':return 'semente de exemplo'
    if path.parent.name in ('personas','kit69','kit70','kit71'):return 'semente de exemplo' if kind=='fábrica fixa' else 'valor padrão'
    if kind=='ROLES' and name=='designer.py' and ('ROLES={' in code or 'in ROLES' in code):return 'homônimo'
    if kind=='profiles' and name in OTHER_PROFILES:return 'homônimo'
    if kind=='ambiente':
        return 'configuração de partida' if 'getenv' in code or 'environ' in code or name in ('environment32.py','db.py') or 'process.env' in code else 'regra de negócio'
    if kind in ('fábrica fixa','pessoa fixa'):
        if code.startswith(('#','"""','//')) or re.search(r"marca|corpo|título|titulo|<p>|Horta|Clínica|INSERT INTO|printf|nomes=",line):return 'valor padrão'
        if re.search(r"human=|owner=|operator|name=|PERSONA|CATALOG|KIT=|AGENT|defaultValue|ensure_agent|label=",line) and 'require' not in line:return 'valor padrão'
    return 'regra de negócio'


def coupling():
    total=defaultdict(Counter);where=defaultdict(lambda:defaultdict(list))
    for p in files():
        for n,line in enumerate(p.read_text(errors='ignore').splitlines(),1):
            for kind,rx in PATTERNS.items():
                if rx.search(line):
                    c=classify(p,kind,line);total[kind][c]+=1;where[str(p.relative_to(ROOT))][kind].append((n,c))
    tests=Counter()
    for p in sorted((ROOT/'tests').iterdir()):
        if p.suffix in ('.py','.mjs','.sh') and p.name!=Path(__file__).name:
            text=p.read_text(errors='ignore')
            for kind,rx in PATTERNS.items():tests[kind]+=bool(rx.search(text))
    classes=['semente de exemplo','regra de negócio','valor padrão','configuração de partida','homônimo']
    print('# Acoplamento a pessoa, fábrica e ambiente\n\nGerado por `python3 -B tests/inventario119.py acoplamento`. Conta linhas em `apps`. A classe vem de regras no próprio script; `homônimo` é o mesmo nome com outro sentido.\n')
    print('| Dependência | Linhas | '+' | '.join(classes)+' | Arquivos de teste |\n|---|'+'---|'*(len(classes)+2))
    for k in PATTERNS:print(f'| {k} | {sum(total[k].values())} | '+' | '.join(str(total[k][c]) for c in classes)+f' | {tests[k]} |')
    print('\n## Por arquivo\n\nCada número é uma linha. Letras: S semente, R regra, P padrão, C configuração, H homônimo.\n\n| Arquivo | '+' | '.join(PATTERNS)+' |\n|---|'+'---|'*len(PATTERNS))
    letter={'semente de exemplo':'S','regra de negócio':'R','valor padrão':'P','configuração de partida':'C','homônimo':'H'}
    for f in sorted(where):
        print(f'| `{f}` | '+' | '.join(' '.join(f'{n}{letter[c]}' for n,c in where[f][k][:12])+(f' +{len(where[f][k])-12}' if len(where[f][k])>12 else '') or '—' for k in PATTERNS)+' |')


VERBS={'cria':r'^(create|draft|new|add|ask|request|register|save|prompt|suite|case|requirement|project|install|setup|wizard|ingest|upload|import|report|open|submit|compose|propose|invite|agents|plan|connection|kit|persona|tool|skill|source|resource|prepare|stack|link|calendar|agreement|objective|policy|limit|tariff|vendor|term|post|publish_document|briefing|profile|level|load_file|collect|grant)',
       'altera':r'^(edit|update|move|change|role|rotate|version|review|approve|decide|publish|validate|activate|resume|promote|rollback|restore|mapping|set_|clone|transfer|accept|qa|sign|dimension|provider|configure|bind|assign|answer|unblock|rename|reindex|.*_decide|.*_review)',
       'inativa':r'^(archive|block|disable|revoke|suspend|deprecate|pause|cancel|remove|delete|forget|end|expire|close|unlink|retire|undo|drain|purge|erase|withdraw|unsched|unlimit|leave)'}


def ops(tree):
    found=set()
    for n in ast.walk(tree):
        if isinstance(n,ast.Compare) and isinstance(n.left,(ast.Name,ast.Attribute)) and (getattr(n.left,'id',None) or getattr(n.left,'attr',None)) in ('op','action'):
            for c in n.comparators:
                found.update(v.value for v in ast.walk(c) if isinstance(v,ast.Constant) and isinstance(v.value,str))
        if isinstance(n,ast.Assign) and any(getattr(t,'id','')=='OPS' for t in n.targets):
            if isinstance(n.value,ast.Dict):found.update(k.value for k in n.value.keys if isinstance(k,ast.Constant))
            for d in ast.walk(n.value):
                if isinstance(d,ast.DictComp):found.update(v.value for v in ast.walk(d.generators[0].iter) if isinstance(v,ast.Constant))
                if isinstance(d,ast.Call):found.update(k.arg for k in d.keywords if k.arg)
        if isinstance(n,ast.Assign) and any(getattr(t,'id','')=='STEPS' for t in n.targets) and isinstance(n.value,ast.Dict):
            found.update(k.value for k in n.value.keys if isinstance(k,ast.Constant) and isinstance(k.value,str) and k.value.islower())
    return {o for o in found if o and re.fullmatch(r'[a-z][a-z0-9_-]{1,24}',o)}


def profiles_of(text):
    """Bloqueio na entrada do módulo. Recusa só em operação de ensaio não tira o módulo dos outros perfis."""
    trial=re.search(r"ENV ?== ?'simulation'",text)
    if re.search(r"require\((?:\w+\.)?ENV in \('simulation', ?'staging'\)|require\(env in ROUTES\)|require\(ENV in PORTAL\)",text):return 'simulação, homologação'
    if re.search(r"^OPS ?=|ENV in \('simulation', ?'staging', ?'production'\)",text,re.M):return 'todos, ensaio só na simulação' if trial else 'todos'
    if trial or 'area_kit.' in text or 'rag81.ENV' in text:return 'simulação'
    return 'todos'


def volumes():
    if '--volume' not in sys.argv:return {}
    out=subprocess.run(['docker','exec','forgeia33-simulation-db-1','psql','-XAtq','-U','postgres','-d','lab','-c','select area,count(*) from admin_log group by 1'],capture_output=True,text=True,check=True).stdout
    return dict(r.rsplit('|',1) for r in out.splitlines())


def screens():
    admin=(WEB/'Admin.jsx').read_text();evo=(WEB/'Evo.jsx').read_text()
    menu=re.search(r'const modules=\{(.*?)\}\n',admin,re.S).group(1)
    names=re.findall(r"'([^']+)'",re.search(r'EVO_AREAS ?= ?\[(.*?)\]',evo,re.S).group(1))
    names+=[a for a in re.findall(r"'([^']+)':\w+",menu)]
    outside=['Skills','Memórias','Designer','Biblioteca editorial','Fábrica ao vivo'];names+=outside
    source={}
    for p in API.glob('*.py'):
        m=re.search(r"^AREA ?= ?['\"]([^'\"]+)",p.read_text(),re.M)
        if m:source[m.group(1)]=p
    source.update({'Estrutura':API/'structure.py','Recuperação':API/'admin.py'})
    tests=[(p.name,p.read_text(errors='ignore')) for p in sorted((ROOT/'tests').iterdir()) if p.suffix in ('.py','.mjs')]
    vol=volumes();seen=[]
    print('# Inventário das telas\n\nGerado por `python3 -B tests/inventario119.py telas --volume`. Operações e perfis são lidos do código do servidor. **Cria**, **altera** e **inativa** vêm do verbo da operação; confira o módulo antes de decidir o destino. "Volume" conta eventos da área na simulação. "Quem pode" lista permissões e funções exigidas em algum ponto do módulo.\n')
    print('| Módulo | Arquivo | Lista | Cria | Altera | Inativa | Outras | Quem pode | Perfis | Volume | Telas de teste |\n|---|---|---|---|---|---|---|---|---|---|---|')
    for name in dict.fromkeys(names):
        p=source.get(name);seen.append(name)
        if not p:print(f'| {name} | — | | | | | | | | | |');continue
        text=p.read_text();found=set() if name=='Recuperação' else ops(ast.parse(text));groups={k:sorted(o for o in found if re.match(v,o)) for k,v in VERBS.items()}
        first=set();
        for k in groups:groups[k]=[o for o in groups[k] if o not in first];first|=set(groups[k])
        rest=sorted(found-first-{'list'})
        who=sorted(set(re.findall(r"check\([^)]*?'([A-ZÀ-Ý][^']+)'\)",text))|{r for m in re.findall(r"x\.role\(([^)]*)\)",text) for r in re.findall(r"'([^']+)'",m)}|{r for m in re.findall(r"(?:role|job|get\(actor\)|\[actor\]) ?(?:==|in) ?(\([^)]*\)|'[^']+')",text) for r in re.findall(r"'(Produto|Autoria|Engenharia|QA|Operações)'",m)})
        cut=lambda v:', '.join(v[:9])+(f' +{len(v)-9}' if len(v)>9 else '') or '—'
        used=[n for n,t in tests if n.endswith('.mjs') and (f"'{name}'" in t or f'"{name}"' in t)]
        print(f"| {name}{' (fora do menu)' if name in outside else ''} | `{p.name}` | sim | "+' | '.join(cut(groups[k]) for k in VERBS)+f" | {cut(rest)} | {cut(who)} | {profiles_of(text)} | {vol.get(name,'0' if vol else '—')} | {cut(used)} |")
    print(f'\nMódulos no menu: {len(seen)-len(outside)}. Telas fora do menu: {len(outside)}.')


if __name__=='__main__':
    {'acoplamento':coupling,'telas':screens}[sys.argv[1]]()
