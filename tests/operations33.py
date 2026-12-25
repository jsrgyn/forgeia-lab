"""In-container checks using the simulation image without changing real sessions."""
from types import SimpleNamespace
from time import monotonic
from fastapi import HTTPException
from catalog import identity, sessions, cookie_name, origin
from operations33 import allowed
from collections import deque

request=SimpleNamespace(headers={'origin':origin,'x-lab':'1','x-csrf':'unit'},
                        cookies={cookie_name:'unit'},state=SimpleNamespace())
for seconds,project,expected in [(-1,'Aurora',401),(10,'Boreal',403),(10,'Aurora',200)]:
    sessions['unit']=('Ana','unit',monotonic()+seconds,0,'Aurora')
    try:
        assert identity(request,project)=='Ana' and expected==200
    except HTTPException as exc:
        assert exc.status_code==expected
q=deque()
assert all(allowed(q,30) for _ in range(30)) and not allowed(q,30)
print('Expiração, projeto, sessão válida e limite OK')
