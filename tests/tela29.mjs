import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {randomUUID} from 'node:crypto'
const base='http://127.0.0.1:4175/'
const launch=()=>chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
const browsers=await Promise.all([launch(),launch()])
const errors=[]
try{
 const [p,q]=await Promise.all(browsers.map(async(b,i)=>{
  const page=await b.newPage({viewport:i?{width:390,height:844}:{width:1360,height:980},reducedMotion:i?'reduce':'no-preference'})
  page.on('pageerror',e=>errors.push(e.message))
  page.setDefaultTimeout(9000)
  await page.goto(base)
  await page.getByLabel(/PERFIL LOCAL/).selectOption('Ana')
  await page.getByRole('button',{name:'Operação',exact:true}).click()
  await page.getByRole('button',{name:'Fábrica ao vivo'}).click()
  await page.getByText(/Sincronizado/).waitFor()
  return page
 }))
 const button=(page,name)=>page.getByRole('button',{name,exact:true})
 const sessions={}
 async function call(person,path,body){
  if(!sessions[person]){
   const ctx=await browsers[0].newContext()
   const headers={Origin:base.slice(0,-1),'X-Lab':'1'}
   const login=await ctx.request.post(base+'api/session/'+person,{headers,data:{}})
   headers['X-CSRF']=(await login.json()).csrf
   sessions[person]={ctx,headers}
  }
  const {ctx,headers}=sessions[person]
  const resp=await ctx.request.post(base+'api/'+path+'/Aurora',{data:body,headers})
  const data=await resp.json()
  assert(resp.ok(),JSON.stringify([resp.status(),body.action||body.op,data.detail]))
  return data
 }
 async function admin(area,op='list',args={}){
  const expected=op==='list'?0:(await admin(area)).version
  return call('Ana','admin',{area,op,args,expected})
 }
 const people='Pessoas e agentes'
 assert(!(await admin(people)).records.some(x=>x.name==='João'))
 await button(p,people).click()
 await p.getByText('Cadastrar agente',{exact:true}).click()
 const f=p.locator('form').filter({hasText:'Cadastrar'}).first()
 for(const [k,v] of Object.entries({name:'João',skills:'Python',limits:'Fixture',documents:'DNA',priority:'10'}))await f.locator('[name='+k+']').fill(v)
 for(const [k,v] of Object.entries({function:'Programador',level:'Executor',human:'Ana',repo:'fixtures/clientes'}))await f.locator('[name='+k+']').selectOption(v)
 await f.getByRole('button',{name:'Cadastrar',exact:true}).click()
 const john=p.locator('details').filter({has:p.locator('summary').filter({hasText:'João · Programador'})}).last()
 await john.locator('summary').first().click()
 p.on('dialog',d=>d.accept())
 await john.getByRole('button',{name:'Revalidar permissões'}).click()
 await p.waitForResponse(r=>r.url().endsWith('admin/Aurora')&&r.request().postDataJSON()?.op==='list')
 const start=performance.now()
 await john.getByRole('button',{name:'Ativar',exact:true}).click()
 await button(q,'João · Livre').waitFor()
 console.log('Entrada em outro navegador ms',Math.round(performance.now()-start))
 await button(p,people).click()
 let v=2
 const step=async(person,action,content=null)=>{
  const r=await call(person,'backlog',{action,code:'D01',key:randomUUID(),reason:'Ensaio visual',evidence:'Evidência local',expected:v,content})
  v=r.version
  return r
 }
 const plan=async()=>{
  await step('Ana','Aprovar');await step('Lia','Planejar');await step('Rui','Aprovar')
  await call('Lia','jobs',{action:'solicitar',code:'D01',version:v,specialty:'Programador'})
  await button(q,'João · Programando').waitFor()
 }
 await plan()
 await q.locator('.office').screenshot({path:'.local/ciclo/office29-mobile.png'})
 await step('Lia','Programar');await step('Rui','Aprovar');await step('Lia','Integrar')
 await q.getByText(/D01 · QA ·/).waitFor()
 const back=await step('Carla','Devolver')
 await q.getByText(/D01 · Devolvida ·/).waitFor()
 await step('Lia','Editar',{...back.content,objetivo:'Filtrar clientes e conferir retorno'})
 await step('Lia','Especificar')
 await plan()
 await button(p,'João · Programando').click()
 await p.locator('.sheet select').selectOption({label:'Rosa'})
 await p.locator('.sheet button').filter({hasText:'Inativar'}).click()
 await button(q,'Rosa · Programando').waitFor()
 assert.equal(await q.locator('.desk').filter({hasText:'João'}).count(),0)
 const after=await admin(people)
 const rosa=after.records.find(x=>x.name==='Rosa')
 assert(after.jobs.some(j=>j.agent===rosa.id&&j.code==='D01'))
 console.log('D01, QA, devolução, transferência conferida na fila')
 await button(q,'Desconectar').click()
 await q.getByText(/quadro congelado/).waitFor()
 await button(q,'Reconectar').click()
 await q.getByText(/Sincronizado/).waitFor()
 await p.locator('.office').screenshot({path:'.local/ciclo/office29-desktop.png'})
 const t=performance.now()
 await p.getByLabel('Exibição').selectOption('Demonstração')
 await p.getByText(/100 agentes/).waitFor()
 assert.equal(await p.locator('.desk').count(),12)
 await button(p,'Próxima').click()
 await p.getByText('Exemplo 13',{exact:true}).waitFor()
 console.log('100 sintéticos, 12 renderizados, troca de página ms',Math.round(performance.now()-t))
 await p.locator('.office').screenshot({path:'.local/ciclo/office29-100.png'})
 await admin('Pessoas e acesso','profiles',{subject:'Lia',profiles:['leitor-anterior'],scopes:{}})
 await q.getByLabel(/PERFIL LOCAL/).selectOption('Lia')
 await button(q,'Operação').click()
 await button(q,'Fábrica ao vivo').click()
 await button(q,'Maria · Livre').click()
 assert.equal(await q.getByRole('button',{name:'Inativar'}).count(),0)
 assert.deepEqual(errors,[])
 console.log('Leitor, reconexão, dois navegadores OK')
}finally{await Promise.all(browsers.map(b=>b.close()))}
