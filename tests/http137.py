"""Apoio dos testes que falam com a simulação por HTTP: a sessão de cada pessoa e o motor local."""
import json,subprocess
from urllib.request import Request,build_opener,HTTPCookieProcessor
from urllib.error import HTTPError
BASE='http://127.0.0.1:4232/api/';ORIGIN='http://127.0.0.1:4232'
def docker(*a,data=None):
    r=subprocess.run(['docker',*a],input=data,capture_output=True,text=True,timeout=90);assert not r.returncode,(a[:4],r.stderr[-800:]);return r.stdout.strip()
class Pessoa:
    def __init__(s,nome):
        s.nome,s.web,s.head=nome,build_opener(HTTPCookieProcessor()),{'Origin':ORIGIN,'X-Lab':'1','Content-Type':'application/json'};s.head['X-CSRF']=s.post('session/'+nome,{})[1]['csrf']
    def post(s,rota,corpo):
        try:r=s.web.open(Request(BASE+rota,json.dumps(corpo).encode(),s.head),timeout=40)
        except HTTPError as e:r=e
        return r.status,json.loads(r.read())
