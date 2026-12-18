from local_ai import *
from unittest.mock import patch
from fastapi import HTTPException
print(diagnostics())
for name in SERVERS:
    r=dict(server=name,model='local',memory=100,context=512,concurrency=1,timeout=1)
    def off(*args):
        raise ConnectionRefusedError()
    def empty(*args):
        return dict(models=[],data=[])
    def mock(r,path,body=None):
        if body is None:
            return dict(models=[dict(name='local')],data=[dict(id='local')])
        if name=='Ollama':
            assert path=='/api/generate' and not body['stream']
            return dict(done=True,response='OK',eval_count=1)
        assert path=='/v1/chat/completions'
        return dict(choices=[dict(message=dict(content='OK'))],usage=dict(completion_tokens=1))
    assert probe(r,dict(free=1),True,off)['status']=='Memória insuficiente'
    assert probe(r,dict(free=500),True,off)['status'].startswith('Servidor desligado')
    assert probe(r,dict(free=500),True,empty)['status']=='Modelo ausente'
    assert probe(r,dict(free=500),True,mock)['tokens']==1
    with patch('local_ai.HTTPConnection') as http:
        http.return_value.getresponse.return_value.status=302
        try:
            local_request(r,'/api/tags')
        except HTTPException as e:
            assert e.status_code==503
        else:
            raise AssertionError('Redirect')
        http.assert_called_once_with(*SERVERS[name],timeout=1)
    print(name,'memória, desligado, ausente, simulação e redirect OK')
