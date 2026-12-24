"""Cliente em contêiner distinto. Usa o receptor local padrão da API."""
async def worker_demo():
    run=portal('Lia')
    live=[]
    def issue(aud,scopes):
        g=run('issue',name='worker-local',ttl=120,aud=aud,scopes=scopes)
        live.append(g['client'])
        return g
    try:
        key=uuid.uuid4().hex
        text='Consulte o calendário de plantio.'
        task(issue('forgeia-v1',['read']),key,text,status=403)
        g=issue('forgeia-v1',['kit-run'])
        task(g,key,text,project='Boreal',status=403)
        a=task(g,key,text)
        m=await mcp_task(issue('forgeia-mcp',['read','kit-run']),uuid.uuid4().hex,text)
        assert a['event']!=m['event'] and all(x['accepted'] and x['receipt']==202 for x in (a,m))
        print('Cliente worker separado: REST e MCP aceitos, escopo insuficiente e Boreal recusados')
    finally:
        for ident in live:run('revoke',client=ident)

asyncio.run(worker_demo())
