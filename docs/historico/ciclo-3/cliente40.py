"""Consulta somente leitura no simulador, sem persistir o acesso."""
from getpass import getpass
from pathlib import Path
import json
from urllib.request import Request, build_opener, HTTPRedirectHandler

class Local(HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None

headers={'Authorization':'Bearer '+getpass('Acesso temporário: '),'Content-Type':'application/json'}
for item in json.loads(Path(__file__).with_name('colecao40.json').read_text()):
    body=json.dumps(item['body']).encode() if 'body' in item else None
    request=Request('http://127.0.0.1:4232/api/v1/Aurora/'+item['path'],body,headers)
    with build_opener(Local()).open(request,timeout=8) as result:
        print(json.load(result))
