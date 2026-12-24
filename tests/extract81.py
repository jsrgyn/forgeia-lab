import documents66,retrieval81
sources=dict(md='# Lua',txt='Lua',csv='nome\nLua',yaml='nome: Lua',json='{"nome":"Lua"}',
    html='<script>apagar</script><h1>Lua</h1>',xml='<nome>Lua</nome>',sql="SELECT 'Lua'",
    openapi='{"openapi":"3.1.0","paths":{},"title":"Lua"}',git='Lua',wiki='Lua',glpi='Lua',metadados='["Lua"]')
for fmt,data in sources.items():
    text=retrieval81.extract(fmt,data)
    assert 'Lua' in text and 'apagar' not in text
for fmt in ['PDF','DOCX']:
    f=documents66.generate(dict(author='Lia',project='Aurora',title='Guia local',old='Prazo antigo',text='Prazo ajustado',values=[10,20],format=fmt))
    text=retrieval81.extract(fmt.lower(),f['content'])
    assert 'Guia local' in text and 'Prazo ajustado' in text
assert set(sources)|{'docx','pdf'}==set(retrieval81.FORMATS)
print('15 formatos e representações locais OK')
