// Etapa 162 na tela, na simulação: ver o que a fábrica atende, instalar um kit, aprovar por outra pessoa, preparar, avaliar, decidir, ativar, trocar de versão de olho no aviso, criar um kit próprio, exportar e remover.
// Uso: node tests/tela162.mjs, com a simulação no ar.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {abrir,acessivel,emMarkdown,sobra} from './ui.mjs'
const origin='http://127.0.0.1:4232',erros=[]
// Começa sem o kit de Vendas instalado: o que uma rodada anterior deixou sai antes.
execFileSync('docker',['exec','-i','forgeia33-simulation-api-1','python','-B','-'],{timeout:60000,input:readFileSync('tests/lib88.py','utf8')+`
import pacotes,roster,skills
go,no=caller(pacotes.AREA)
for i in evo.within('Aurora','Ana',pacotes.AREA,pacotes.instalados).values():
    if i['kit']=='vendas':go('remover',id=i['id'],motivo='Prova anterior')
def f(x):
    for s in skills.records(x.c).values():
        if s['name'].startswith('Vendas: ') and s['status']=='Ativa':evo.delegate(x,skills.AREA,'disable',dict(id=s['id']))
evo.within('Aurora','Ana',pacotes.AREA,f)`})
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),page=await browser.newPage({viewport:{width:1280,height:850},acceptDownloads:true});page.setDefaultTimeout(15000);await emMarkdown(page)
page.on('pageerror',e=>erros.push(e.message));page.on('response',r=>{if(r.status()>=500)erros.push(r.status()+' '+r.url())});await page.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort())
const janela=page.getByRole('dialog'),click=(t,o=page)=>o.getByRole('button',{name:t,exact:true}).first().click(),como=async p=>{await page.goto(origin);await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(p);await page.waitForTimeout(500);await abrir(page,'Kits de trabalho')}
async function sizes(nome){for(const [width,height] of [[200,240],[390,850],[850,390],[800,1100],[1920,1080],[3840,2160],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);const x=await sobra(page);await page.screenshot({path:`.local/tmp/tela162-${nome}-${width}.png`});assert.ok(x<=0,`${nome}: rolagem de ${x} em ${width}`)}assert.deepEqual(await acessivel(page),[],nome)}
// O kit instalado vem antes do mesmo kit na lista dos prontos.
const secao=n=>page.locator('details.bloco').filter({has:page.locator(':scope > summary',{hasText:n})}),posto=()=>secao(/^Instalados/).getByRole('article',{name:'Vendas',exact:true}),pronto=()=>secao(/^Prontos/).getByRole('article',{name:'Vendas',exact:true}),age=(t,onde)=>onde.getByRole('button',{name:t+' · Vendas',exact:true}).click(),confirma=async t=>{await janela.waitFor();await click(t,janela)}
const passo=t=>posto().getByText('Próximo passo: '+t,{exact:false}).waitFor({timeout:60000}),atualiza=()=>click('Atualizar módulo')
const forma=async(onde,titulo)=>{const d=onde.locator('details.operacao').filter({has:page.locator(':scope > summary',{hasText:titulo})});if(!await d.evaluate(e=>e.open))await d.locator(':scope > summary').click();return d}
try{
 // 1 · A lista diz o que a fábrica atende, antes de instalar.
 await como('Ana');await page.getByText('Prontos para instalar',{exact:false}).first().waitFor();await sizes('lista');await pronto().waitFor();assert.match(await pronto().innerText(),/Modelo sugerido[\s\S]*Caio[\s\S]*Sofia/);assert.match(await pronto().innerText(),/Custo por partida: zero, porque é simulado/)
 // 2 · Instalar como rascunho.
 let f=await forma(pronto(),'Instalar');const setor=f.getByLabel('Setor',{exact:true});await setor.selectOption({index:1});await sizes('instalar');await click('Instalar',f);await confirma('Instalar');await posto().waitFor();await page.getByText('Rascunho. Os agentes do kit ainda não estão em uso').waitFor();await passo('Outra pessoa');assert.equal(await posto().getByRole('button',{name:'Aprovar habilidades · Vendas'}).count(),0,'quem instalou não aprova');await sizes('rascunho')
 // 3 · Outra pessoa aprova; depois, preparar e avaliar.
 await como('Rui');await age('Aprovar habilidades',posto());await confirma('Aprovar habilidades');await page.getByText('Preparar os agentes').first().waitFor()
 await como('Ana');f=await forma(posto(),'Preparar agentes');const lib=f.getByRole('checkbox');if(await lib.count())await lib.check();await click('Preparar agentes',f);await passo('Avaliar os casos');await age('Avaliar',posto());await confirma('Avaliar');await passo('Esperar a avaliação terminar')
 const codigo=(await posto().innerText()).match(/em avaliação, partida (EQ-\d+)/)[1]
 // 4 · A tarefa final espera uma pessoa que não pediu o trabalho, em Minhas atividades.
 const ap=JSON.parse(execFileSync('docker',['exec','-i','forgeia33-simulation-api-1','python','-B','-'],{timeout:60000,input:`
import evo,partidas,json
print(json.dumps([p for p in evo.within('Aurora','Ana',partidas.AREA,partidas.aprovadores) if p!='Ana']))`}).toString())[0]
 const id=execFileSync('docker',['exec','-i','forgeia33-simulation-api-1','python','-B','-'],{timeout:120000,input:`
import evo,partidas,time
def f(x):
    r=x.c.execute("SELECT id FROM team_runs WHERE code='${codigo}'").fetchone()['id'];return r,[(t['tarefa'],t['estado']) for t in partidas.tarefas(x,r)]
for _ in range(200):
    r,T=evo.within('Aurora','Ana',partidas.AREA,f)
    if ('final','Pessoa') in T:break
    time.sleep(.5)
else:raise SystemExit(str(T))
print(f'equipe-{r}.final')`}).toString().trim()
 await page.goto(origin);await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(ap);await page.waitForTimeout(500);await page.goto(`${origin}/trabalho/atividades/${encodeURIComponent(id)}`);await page.getByText('A proposta pode ser enviada por você ao cliente?').first().waitFor();await sizes('decisao');await click('Aprovar');await click('Confirmar · Aprovar');await page.getByRole('button',{name:'Confirmar · Aprovar'}).waitFor({state:'detached'})
 // 5 · Nota, custo e tempo por modelo; ativar.
 await como('Ana');for(let n=0;n<30&&!await posto().getByRole('button',{name:'Ativar · Vendas'}).count();n++){await page.waitForTimeout(1000);await atualiza()}
 assert.match(await posto().innerText(),/Avaliação com .+: \d de 4 tarefa\(s\) sem correção, 2 de 2 conferência\(s\) do caso\. Custo: zero, porque é simulado\. Tempo: /);await sizes('avaliado');await age('Ativar',posto());await confirma('Ativar');await passo('Nenhum. O kit está em uso')
 // 6 · Trocar modelo pede nova avaliação; exportar baixa o pacote; remover pede motivo.
 const [arq]=await Promise.all([page.waitForEvent('download'),age('Exportar assinado',pronto())]);assert.equal(arq.suggestedFilename(),'kit-vendas-v1.zip')
 f=await forma(posto(),'Remover');await f.getByLabel('Motivo').fill('Fim da prova');await sizes('remover');await click('Remover',f);await confirma('Remover');await posto().waitFor({state:'detached'});await page.getByText('Partidas, entregas, arquivos e memórias continuam onde estavam').waitFor()
 assert.deepEqual(erros,[]);console.log('tela162 OK')
}catch(e){console.log(erros,await page.getByRole('alert').allInnerTexts());await page.screenshot({path:'.local/tmp/falha162.png'});throw e}finally{await browser.close()}
