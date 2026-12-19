import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  for (const [index,label] of ['Simulação','Homologação','Produção · ensaio isolado'].entries()){
    const url='http://127.0.0.1:'+(4232+index)
    const page=await browser.newPage({viewport:{width:390,height:844}})
    await page.goto(url)
    await page.getByText('Tudo operacional').waitFor({timeout:12000})
    const banner=page.locator('body > aside')
    assert.equal(await banner.textContent(),label+' · '+url)
    await page.evaluate(()=>scrollTo(0,document.body.scrollHeight))
    assert.equal((await banner.boundingBox()).y,0)
    console.log(label,'OK')
    await page.close()
  }
} finally {await browser.close()}
