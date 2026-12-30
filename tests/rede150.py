"""Rede de contrato em instância descartável: autoridade de teste, servidor dos provedores e uma cópia do serviço de saída que confia nela.
Os nomes dos provedores apontam para o servidor de contrato só dentro desta rede. Nenhum pedido chega a um serviço real."""
import hashlib,json,secrets,shutil,subprocess,time
from pathlib import Path
from apoio123 import ROOT
import contrato150_nomes as nomes


class Rede:
    def __init__(r,t,casos,extra=(),outros={}):
        r.t=t;r.keys={c:'chave-DE-TESTE-'+secrets.token_hex(12) for c in casos};r.box=lambda s:f'{t.project}-{s}-1';r.TEST=t.project+'-saida-teste';r.DESK=t.project+'-contrato-1';r.NET=t.project+'_contrato';r.mark=['--label','forgeia.instancia='+t.name];r.folder=ROOT/'.local/share/33/instancias'/t.name/'contrato';r.extra=extra;r.outros=outros
    def ssl(r,*a):subprocess.run(['openssl',*a],check=True,capture_output=True,cwd=r.folder)
    def __enter__(r):
        t=r.t;r.close();r.folder.mkdir(parents=True,exist_ok=True);r.folder.chmod(0o755);S=json.loads(t.docker('inspect',r.box('saida')))[0]
        try:
            r.ssl('req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-noenc','-days','2','-subj','/CN=autoridade de teste','-keyout','ca.key','-out','ca.pem');r.ssl('req','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-noenc','-subj','/CN=contrato','-keyout','bom.key','-out','bom.csr');(r.folder/'ext').write_text('subjectAltName='+','.join('DNS:'+n for n in nomes.NOMES));r.ssl('x509','-req','-in','bom.csr','-CA','ca.pem','-CAkey','ca.key','-days','2','-extfile','ext','-out','bom.pem')
            for a,b in (('tests/contrato150.py','servidor.py'),('apps/api/ensaio.py','ensaio.py'),*r.extra):shutil.copy(ROOT/a,r.folder/b)
            for f in r.folder.iterdir():f.chmod(0o444)
            image=S['Image'];vol=next(m['Name'] for m in S['Mounts'] if m['Destination']=='/saida');sec=lambda k:next(m['Source'] for m in S['Mounts'] if m['Destination']=='/run/secrets/'+k)
            t.docker('network','create',*r.mark,'--subnet','44.190.200.0/28',r.NET)
            t.docker('run','-d','--pull','never','--name',r.DESK,*r.mark,'--network',r.NET,'--ip','44.190.200.10','--read-only','--cap-drop','ALL','--sysctl','net.ipv4.ip_unprivileged_port_start=0','--user','10001:10001','--memory','200m','-v',f'{r.folder}:/contrato:ro','-e','CASOS='+json.dumps({hashlib.sha256(k.encode()).hexdigest():c for c,k in r.keys.items()}),image,'python','-B','/contrato/servidor.py')
            t.docker('stop','-t','3',r.box('saida'))
            t.docker('run','-d','--pull','never','--name',r.TEST,*r.mark,'--network',r.NET,'--read-only','--tmpfs','/tmp:rw,noexec,nosuid,size=16m','--cap-drop','ALL','--security-opt','no-new-privileges:true','--pids-limit','64','--memory','160m','--cpus','0.75','--user','10001:10001',*[x for n in nomes.NOMES for x in ('--add-host',n+':'+r.outros.get(n,'44.190.200.10'))],'-e','FORGEIA_ENV=staging','-e','FORGEIA_NETWORK=saida','-e','SSL_CERT_FILE=/contrato/ca.pem','-v',f'{r.folder}:/contrato:ro','-v',vol+':/saida','-v',vol.removesuffix('_saida')+'_passagem:/passagem','-v',sec('saida_master')+':/run/secrets/saida_master:ro','-v',sec('saida_recibo')+':/run/secrets/saida_recibo:ro',image,'python','-B','saida.py')
            for _ in range(20):
                if all('no ar' in subprocess.run(['docker','logs',c],capture_output=True,text=True).stdout for c in (r.DESK,r.TEST)):break
                time.sleep(.5)
            else:raise AssertionError([subprocess.run(['docker','logs',c],capture_output=True,text=True) for c in (r.DESK,r.TEST)])
        except BaseException:r.close();raise
        return r
    def seen(r):return json.loads(r.t.docker('exec',r.DESK,'python','-c',"import ssl,urllib.request as u;c=ssl._create_unverified_context();print(u.urlopen('https://127.0.0.1/vistos',context=c).read().decode())"))
    def logs(r):return ''.join((lambda p:p.stdout+p.stderr)(subprocess.run(['docker','logs',c],capture_output=True,text=True)) for c in (r.TEST,r.DESK))
    def close(r):
        for c in (r.TEST,r.DESK):r.t.docker('rm','-f',c,check=False)
        r.t.docker('network','rm',r.NET,check=False);r.t.docker('start',r.box('saida'),check=False)
        if r.folder.is_dir():shutil.rmtree(r.folder)
    def __exit__(r,*a):r.close()
