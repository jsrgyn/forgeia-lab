"""Ensaio da fase 3 pela tela, em instância descartável: conexão conferida e liberada, trabalho de agente, imagem e custo. Servidor de contrato, sem serviço real e sem gasto.
Uso: . ./engine.sh; python3 -B tests/ensaio156.py <instância>"""
import json,os,subprocess
from pathlib import Path
# Mesma fábrica e mesmas funções de apoio da prova do motor.
exec(Path('tests/motor154.py').read_text().split("casos=['ok'")[0])
png=ROOT/'.local/tmp/ensaio156.png';png.write_bytes(subprocess.run(['docker','exec',t.project+'-montagem-1','python','-c','import subprocess,sys,imageio_ffmpeg as f;subprocess.run([f.get_ffmpeg_exe(),"-v","error","-y","-f","lavfi","-i","testsrc=size=1024x1024:rate=1","-frames:v","1","/tmp/e.png"],check=True);sys.stdout.buffer.write(open("/tmp/e.png","rb").read())'],capture_output=True,check=True).stdout)
with Rede(t,['ok','midia'],extra=[('.local/tmp/ensaio156.png','img.png')]) as r:
    out=executa(r"""
demand('Autoria','Cadastrar',0,code='D01',content=T)
i=nova('OpenAI','ok',F,who=P['Operações']);m=nova('Gemini Developer','midia',F,who=P['Operações']);aprova(m,F,OWNER)
print('DADOS',json.dumps(dict(F=F,ok=item(i,F)['account'],midia=item(m,F)['account'])))""")
    d=json.loads(out.split('DADOS ')[1]);code=subprocess.run(['node','tests/ensaio156.mjs',t.name,json.dumps(d)],cwd=ROOT,env=dict(os.environ),timeout=300).returncode
    if not code:
        corpo=json.dumps([x['corpo'] for x in r.seen()]);assert all(k not in corpo for k in r.keys.values())
        n=t.sql(f"select count(*) from (select distinct on(registro) info from admin_log where area='Custos e orçamento' and tipo='reserva' order by registro,seq desc) x where info->>'project'='{d['F']}' and info->>'state'<>'Conciliada'");assert n=='0',n;print('· Todo pedido que saiu está acertado no razão\nensaio156 OK')
raise SystemExit(code)
