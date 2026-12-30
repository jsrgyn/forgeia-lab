import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra} from './ui.mjs'
const b=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const p=await b.newPage({viewport:{width:390,height:844}})
 p.setDefaultTimeout(6000)
 const button=name=>p.getByRole('button',{name,exact:true})
 await p.goto('http://127.0.0.1:4232/')
 await p.getByLabel(/PERFIL LOCAL/).selectOption('Ana')
 await abrir(p,'Portabilidade')
 p.on('response',async r=>{if(r.status()>=400)console.log(r.status(),(await r.text().catch(()=>'')).slice(0,120))})
 for(const mode of ['fluxo','fabrica']){
    if(mode==='fluxo'){
      await p.getByLabel('Tipo de configuração').selectOption('Fluxos')
      // O filtro vem do servidor: sem esperar, a caixa marcada seria a do primeiro item de qualquer tipo.
      const fluxo=p.locator('article').filter({has:p.getByText('Fluxos',{exact:true})}).filter({has:p.getByRole('checkbox')}).first()
      await fluxo.getByRole('checkbox').check();await p.getByText('1 selecionada(s)').waitFor()
    }else{
      await button('Atualizar módulo').click()
      await button('Selecionar tudo').click()
    }
    await button('Conferir dependências').click()
    await button('Exportar ZIP assinado').waitFor()
    assert.ok(await sobra(p)<=0)
    const out=p.waitForEvent('download')
    await button('Exportar ZIP assinado').click()
    const path='.local/ciclo/'+mode+'-'+Date.now()+'.zip'
    await (await out).saveAs(path)
    console.log(path)
 }
}finally{await b.close()}
