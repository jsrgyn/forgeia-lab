async def demo78():
    run=portal('Lia')
    live=[]
    receiver=Receiver()
    def issue(mcp=False):
        g=run('issue',name='cliente-local',receiver='demo78',ttl=120,aud='forgeia-mcp' if mcp else 'forgeia-v1',
              scopes=['read','kit-run'] if mcp else ['kit-run'])
        receiver.keys[g["client"]]=bytes.fromhex(g["callback"])
        live.append(g['client'])
        return g
    try:
        g=issue()
        key=uuid.uuid4().hex
        text='Confira o calendário de plantio.'
        a=task(g,key,text)
        assert a==task(g,key,text) and a['accepted']
        task(g,key,'Outro texto',status=409)
        task(g,key,text,project='Boreal',status=403)
        b=graph_task(g,uuid.uuid4().hex,'Não, prefiro pagar mais caro')
        assert not b['accepted']
        m=await mcp_task(issue(True),uuid.uuid4().hex,text)
        assert len({r['event'] for r in (a,b,m)})==3 and all(r['receipt']==202 and r['trace'] for r in (a,b,m))
        for r in (a,b,m):
            event=receiver.events[r["event"]]
            assert event["correlation"]==r["trace"] and event["data"]["accepted"]==r["accepted"]
        rotated=issue()
        run('revoke',client=g['client'])
        live.remove(g['client'])
        receiver.keys.pop(g["client"])
        task(g,key,text,status=401)
        assert task(rotated,uuid.uuid4().hex,text)['accepted']
        print('REST, GraphQL, MCP, 3 entregas assinadas 202, isolamento, idempotência, rotação e revogação OK')
    finally:
        receiver.close()
        for ident in live:run('revoke',client=ident)

asyncio.run(demo78())
