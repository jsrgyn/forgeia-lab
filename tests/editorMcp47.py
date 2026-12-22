
async def editorial_demo():
    from admin import Operation,manage
    from catalog import connect,dict_row
    from editor47 import AREA
    def edit(actor,op,**args):
        with connect() as db:
            c=db.cursor(row_factory=dict_row)
            version=manage(c,'Aurora',actor,Operation(area=AREA))['version']
            return manage(c,'Aurora',actor,Operation(area=AREA,op=op,expected=version,args=args))
    slug='guia-'+uuid.uuid4().hex[:9]
    doc=edit('Ana','draft',document=dict(slug=slug,folder='MCP',title='Procedimento',kind='Procedimento',
        priority=1,markdown='# Ação local'))
    edit('Carla','approve',id=doc['id'])
    ana=portal()
    grant=ana('issue',name='docs-local',ttl=120,aud='forgeia-mcp',scopes=['read'])
    try:
        async with client(grant) as s:
            path='forgeia://editorial/'+slug
            assert 'Ação local' in (await s.read_resource(path)).contents[0].text
            edit('Carla','revoke',id=doc['id'],critical=True)
            try:await s.read_resource(path)
            except MCPError:pass
            else:raise AssertionError
            print('MCP editorial autorizado e revogação imediata OK')
    finally:ana('revoke',client=grant['client'])

asyncio.run(editorial_demo())
