"""Ensaio isolado do ZIP com par efêmero de teste, sem segredos do laboratório."""
import ast, hashlib, io, json, os, re, stat, subprocess, tempfile, unicodedata, zipfile
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

def require(ok,status,*args):
    if not ok:raise ValueError(status,*args)

def selected(name,names):
    source=Path('apps/api',name+'.py').read_text()
    tree=ast.parse(source)
    tree.body=[s for s in tree.body if
        (isinstance(s,ast.FunctionDef) and s.name in names) or
        (isinstance(s,ast.Assign) and getattr(s.targets[0],'id',None) in names)]
    ns=globals().copy()
    exec(compile(tree,name,'exec'),ns)
    return SimpleNamespace(**{key:ns[key] for key in names})

tempfile.tempdir=str(Path('.local/tmp').resolve())
os.environ['FORGEIA_ENV']='simulation'
with tempfile.NamedTemporaryFile() as private,tempfile.NamedTemporaryFile() as public:
    subprocess.run(['openssl','genrsa','-out',private.name,'2048'],check=True,capture_output=True)
    subprocess.run(['openssl','rsa','-in',private.name,'-pubout','-out',public.name],check=True,capture_output=True)
    def run(args,**kwargs):
        return subprocess.run([private.name if x=='/run/secrets/export_key' else x for x in args],**kwargs)
    realpath=Path
    def Path(*args):
        if args==('/run/secrets/trust_simulation',):return realpath(public.name)
        return realpath(*args)
    portable=selected('portable','TYPES SUSPECT SCHEMA safe encode inspect_data close package'.split())
    portable.package.__globals__['subprocess']=SimpleNamespace(run=run)
    promotion=selected('promotion','PATTERN check unique parse schema archive'.split())
    kits57=selected('kits57',['FIELDS'])
    def digest(value):return sha256(portable.encode(value)).hexdigest()
    interop=selected('interop78','TYPES VERSION catalog bundle validate_objects'.split())
    items={k:{k:dict(id=k,name=k,version=1,status='Ativo',area='Marketing')} for k in interop.TYPES}
    items['kit']['kit'].update(skills=['skill'],tools=['tool'])
    state=dict(items=items,bindings={'a':dict(type='kit',active=True,kit='kit',persona='persona',mode='conceder',scope='organização')})
    raw=interop.bundle(state,'Aurora',dict(kit='kit',persona='persona'))
    objects,manifest=promotion.archive(raw)
    interop.validate_objects(objects,manifest['roots'][0])
    assert len(objects)==4 and manifest['origin']==dict(project='Aurora',environment='simulation')
    for target in ['signature.bin','manifest.json']:
        out=io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(raw)) as src,zipfile.ZipFile(out,'w') as dst:
            for name in src.namelist():
                data=src.read(name)
                dst.writestr(name,bytes([data[0]^1])+data[1:] if name==target else data)
        try:promotion.archive(out.getvalue())
        except ValueError as e:assert e.args[0]==422
        else:raise AssertionError(target)
print('ZIP assinado com 4 objetos aceito, assinatura e manifesto alterados recusados')
