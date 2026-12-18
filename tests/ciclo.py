from http.client import HTTPConnection
import json
from uuid import uuid4
from time import time


class Client:
    def __init__(self,person,area="Estrutura"):
        self.area=area
        self.headers={"X-Lab":"1","Origin":"http://127.0.0.1:4175","Content-Type":"application/json"}
        s=self.post("session/"+person,{})
        self.project=s["project"]
        self.headers["X-CSRF"]=s["csrf"]

    def post(self,path,body,status=200):
        c=HTTPConnection("127.0.0.1",4175,timeout=15)
        c.request("POST","/api/"+path,json.dumps(body),self.headers)
        r=c.getresponse()
        raw=r.read()
        assert r.status==status,(path,r.status,status,raw[:150])
        if r.getheader("Set-Cookie"):
            self.headers["Cookie"]=r.getheader("Set-Cookie").split(";")[0]
        return json.loads(raw) if raw else None

    def read(self,status=200):
        return self.post("admin/"+self.project,dict(area=self.area),status)

    def do(self,op,status=200,**args):
        return self.post("admin/"+self.project,dict(area=self.area,op=op,args=args,expected=self.read()["version"]),status)


def tag():
    return uuid4().hex[:8]
