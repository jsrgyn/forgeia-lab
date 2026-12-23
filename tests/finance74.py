import base64,zipfile,io
from xml.etree import ElementTree as ET
refused(lambda:soc('Lia','close',unit=0),422)
refused(lambda:soc('Lia','close',cost=1.001),422)
refused(lambda:soc('Carla','close'),403)
for tone in ['Cordial','Direto']:
    result=soc('Lia','close',tone=tone)
    r=result['report']
    s=r['financial-statements']
    assert s['lucro']==400000 and s['ativo']==s['patrimonio']==900000
    assert s['fluxo']==200000 and s['caixa']==700000
    assert r['variance-analysis']['desvio']==-100000
    assert r['cash-flow-snapshot']=={'30':950000,'60':1000000,'90':1050000}
    assert r['reconciliation']['delta']==196000
    assert [d['id'] for d in r['reconciliation']['differences']]==['CUSTO','DESP','TARIFA']
    assert r['invoice-chase']['tone']==tone and all(not q['sent'] for q in r['invoice-chase']['steps'])
    assert [x['price'] for x in r['pricing']['plans']]==[8750,50000,116667]
    doc=soc('Lia','files',id=result['id'])
    xml=zipfile.ZipFile(io.BytesIO(base64.b64decode(doc['content']))).read('xl/worksheets/sheet1.xml')
    assert len(ET.fromstring(xml).findall('.//{*}f'))==result['checked']==12
    assert doc['checks']['cents']==[400000,700000,900000,900000,-100000,200000,950000,1000000,1050000,8750,50000,116667]
    refused(lambda:call(A,'Bia','files',project='Boreal',id=result['id']),404)
    print('Fechamento OK',tone,result['checked'])
