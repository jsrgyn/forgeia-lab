// Etapa 68 · webapp-testing. Executado pelo serviço tools67, sem rede. Passos em JSON restrito, nunca código.
import {chromium} from '/opt/webtest/node_modules/playwright-core/index.mjs'
import {readFileSync} from 'node:fs'
const spec=JSON.parse(readFileSync(0,'utf8'))
const out={passed:false,steps:[],blocked:0}
const browser=await chromium.launch({executablePath:'/usr/bin/chromium',
  args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--disable-extensions']})
try{
  out.browser=browser.version()
  const page=await browser.newPage({viewport:{width:390,height:640}})
  page.setDefaultTimeout(5000)
  await page.route('**/*',r=>{out.blocked++;return r.abort()})
  await page.setContent(spec.html,{waitUntil:'load'})
  for(const s of spec.steps){
    const step={action:s.action,target:s.label||s.role||s.text||''}
    if(s.action==='fill')await page.getByLabel(s.label,{exact:true}).fill(String(s.value))
    else if(s.action==='click')await page.getByRole('button',{name:s.name,exact:true}).click()
    else if(s.action==='expectText'){await page.getByText(s.text,{exact:true}).waitFor()}
    else if(s.action==='screenshot'){out.screenshot=(await page.screenshot({fullPage:true})).toString('base64')}
    else throw new Error('Ação não permitida: '+s.action)
    step.ok=true;out.steps.push(step)
  }
  out.passed=true
}catch(e){out.error=String(e.message||e).split('\n')[0].slice(0,300)}
finally{await browser.close()}
process.stdout.write(JSON.stringify(out)+'\n')
