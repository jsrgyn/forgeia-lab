"""Offline, signed configuration transfer for a disconnected rehearsal. No activation."""
import base64, fcntl, json, os, re, sys, tempfile, subprocess
from pathlib import Path
from hashlib import sha256
import promotion, portable
from db import target


def transfer(root,request):
    scope=request['project']
    if not re.fullmatch('[A-Za-z]{2,40}',str(scope)) or not target:
        raise ValueError()
    folder=root/scope
    folder.mkdir(exist_ok=True)
    with (folder/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        revisions=sorted(folder.glob('*.json'))
        n=len(revisions)
        current=json.loads(revisions[-1].read_bytes())['objects'] if n else {}
        if request['op']=='export':
            if not current:raise ValueError()
            out={k:{**x,'data':{a:v for a,v in x['data'].items() if a!='localBinding'}} for k,x in current.items()}
            return {'zip':base64.b64encode(portable.package(out,scope,list(out))).decode()}
        payload=base64.b64decode(request['zip'],validate=True)
        items,m=promotion.archive(payload)
        if {m['origin']['environment'],os.environ['FORGEIA_ENV']}!={'staging','production'}:
            raise ValueError()
        result,actions,missing=promotion.plan(items,current,request['choices'],request['bindings'])
        plan=dict(package=sha256(payload).hexdigest(),destination=target,project=scope,
                  revision=n,actions=actions,configuration=portable.digest(result))
        if request['op']=='preview':
            return dict(plan=plan,missing=missing)
        if request['op']!='apply' or missing:raise ValueError()
        with tempfile.NamedTemporaryFile() as signature:
            signature.write(base64.b64decode(request['approval'],validate=True))
            signature.flush()
            subprocess.run(['openssl','dgst','-sha256','-verify','/run/secrets/approver',
                '-signature',signature.name],input=portable.encode(plan),check=True,capture_output=True,timeout=5)
        if result!=current:
            with tempfile.NamedTemporaryFile(dir=folder,delete=False) as output:
                output.write(portable.encode(dict(plan=plan,objects=result,approval=request['approval'])))
                output.flush()
                os.fsync(output.fileno())
            os.replace(output.name,folder/f'{n+1:09}.json')
        return dict(count=len(result),revision=n+int(result!=current))


if __name__=='__main__':
    try:
        print(json.dumps(transfer(Path('/transfer'),json.load(sys.stdin)),ensure_ascii=False))
    except Exception:
        sys.exit('Transferência recusada. Confira o destino, a assinatura e a revisão.')
