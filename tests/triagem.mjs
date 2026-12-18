import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {readdirSync} from 'node:fs'
import assert from 'node:assert/strict'
const id=readdirSync('.local/triagem09').filter(n=>/^\d+$/.test(n)).sort().at(-1)
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const p=await browser.newPage({viewport:{width:1250,height:850}})
 await p.goto('file://'+process.cwd()+'/.local/triagem09/'+id+'/comparacao.html')
 assert.equal(await p.locator('article').count(),10)
 assert.equal(await p.locator('article div').filter({hasText:'Não executado'}).count(),10)
 assert.match(await p.locator('aside').last().innerText(),/Revisão necessária/)
 await p.screenshot({path:'.local/triagem09/'+id+'/tela.png'})
 await p.setViewportSize({width:390,height:844})
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 console.log("Comparação dez linhas, desktop e celular OK")
}finally{await browser.close()}
