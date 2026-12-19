import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {existsSync,readFileSync} from 'node:fs'
import {X509Certificate,createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const pins=['staging','production'].map(name=>{
  let dir='.local/share/33/'+name+'/'
  if(existsSync(dir+'certificate'))dir+=readFileSync(dir+'certificate','utf8')+'/'
  const cert=new X509Certificate(readFileSync(dir+'tls_cert'))
  return createHash('sha256').update(cert.publicKey.export({type:'spki',format:'der'})).digest('base64')
})
const browser=await chromium.launch({args:['--ignore-certificate-errors-spki-list='+pins.join(',')],executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  for (const [index,label] of ['Simulação','Homologação','Produção · ensaio isolado'].entries()){
    const url=(index?'https':'http')+'://127.0.0.1:'+(4232+index)
    const page=await browser.newPage({viewport:{width:390,height:844}})
    await page.goto(url)
    await page.getByText('Tudo operacional').waitFor({timeout:12000})
    const banner=page.locator('body > aside')
    assert.equal(await banner.textContent(),label+' · '+url)
    await page.evaluate(()=>scrollTo(0,document.body.scrollHeight))
    assert.equal((await banner.boundingBox()).y,0)
    if(index===2){
      await page.getByText(/Acesso suspenso/).waitFor({timeout:4000})
      assert.equal(await page.locator('input[name=token]').count(),0)
    }
    console.log(label,'OK')
    await page.close()
  }
} finally {await browser.close()}
