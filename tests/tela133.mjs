// Agente do zero ao ativo pela tela, em instância descartável vazia, sem abrir outro módulo a não ser pelos atalhos. Depois: homônimos, próxima versão, cópia, organograma, profissões e responsável suspenso.
// Uso: . ./engine.sh; node tests/tela133.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abrir,acessivel,emMarkdown,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim(),sql=q=>docker('exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q)
assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
assert.equal(sql('select count(*) from people'),'0','a instância precisa estar vazia')
// O convite fica só na memória deste processo.
const token=JSON.parse(docker('exec',box+'-api-1','python','-B','convite.py')).convite,PASS='Barco azul no cais'
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[]
const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage();page.setDefaultTimeout(12000);await emMarkdown(page)
const title=(t,level=2)=>page.getByRole('heading',{level,name:t,exact:true}).waitFor(),press=(n,o=page)=>o.getByRole('button',{name:n,exact:true}).click(),fill=(l,v)=>page.getByLabel(l,{exact:true}).fill(v),pick=(l,v)=>page.getByLabel(l,{exact:true}).selectOption({label:v}),janela=page.getByRole('dialog')
const passo=t=>page.locator('.passos [aria-current=step]').filter({hasText:t}).waitFor(),selo=t=>page.locator('.registro-topo .selo').getByText(t,{exact:true}).waitFor(),aba=t=>page.getByRole('tab',{name:t,exact:true}).click(),tela=t=>page.locator('main').getByRole('link',{name:t,exact:true}).first().click(),continua=()=>press('Salvar e continuar')
async function sizes(tag){for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);await page.screenshot({path:`.local/tmp/tela133-${tag}-${width}x${height}.png`});assert.ok(await sobra(page)<=0,`${tag}: rolagem em ${width}`)}assert.deepEqual(await acessivel(page),[],tag)}
// Escolhe pelo começo do texto, depois que a lista do passo carregou.
const marca=async(l,t)=>{const c=page.locator('form.formulario').getByLabel(l,{exact:true});await c.locator('option').filter({hasText:t}).first().waitFor({state:'attached'});await c.selectOption({label:(await c.locator('option').allTextContents()).find(x=>x.startsWith(t))})}
const codigo=()=>page.locator('.registro-topo p').first().innerText().then(t=>t.match(/AG-[0-9A-Z]{6}/)[0])
async function ativa(){await passo('Conferência');await press('Fazer o exercício');await page.getByText('Pronto para ativar.').waitFor();await press('Ativar')}
try{
 page.on('pageerror',e=>errors.push(e.message));page.on('dialog',d=>{errors.push('diálogo do navegador');d.dismiss()});page.on('response',r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url())})
 for(let i=0;;i++)try{await page.goto(origin);errors.length=0;break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 await title('Primeiro acesso',1);for(const [l,v] of [['Convite',token],['Nome completo','Marta Reis'],['E-mail','marta@example.invalid'],['Login','marta'],['Senha',PASS],['Repita a senha',PASS]])await fill(l,v)
 await page.getByLabel('Repita a senha',{exact:true}).press('Enter');await title('Boas-vindas, Marta',1);await fill('Nome da fábrica','Fábrica Água Viva');await page.getByLabel('Sua função no processo').selectOption('Produto');await press('Criar a primeira fábrica');await title('Início',1)
 // 1 · Orquestrador e agente, do zero ao ativo. Setor e pessoa responsável nascem pelos atalhos, sem perder o que estava escrito.
 await abrir(page,'Pessoas e agentes');await sizes('vazio');await press('Novo agente');await page.locator('.registro').waitFor();await sizes('novo')
 // Sem orquestrador ainda, o próprio cadastro oferece criar um e volta para onde estava.
 await press('Criar orquestrador');await title('Novo orquestrador');await fill('Nome','Orquestra do atendimento');assert.equal(await page.getByLabel('Profissão',{exact:true}).inputValue(),'Orquestrador de equipe')
 await continua();await passo('Onde trabalha');await sizes('onde');await press('Criar outro setor');await title('Novo setor');await fill('Nome','Atendimento');await page.getByLabel('Fica em',{exact:true}).selectOption({index:1});await pick('Responsável','Marta Reis');await press('Criar');await page.getByText('Atendimento já está escolhido.',{exact:false}).waitFor();await passo('Onde trabalha');await continua()
 await passo('A quem responde');await sizes('responde');await press('Criar outro usuário');await title('Novo usuário');await fill('Nome completo','Noé Lima');await fill('E-mail','noe@example.invalid');await fill('Login','noe');await page.getByLabel('Função no processo').selectOption('Engenharia');await page.getByLabel('Curador de conhecimento',{exact:true}).check();await press('Criar usuário');await page.locator('.segredo code').waitFor();await page.getByRole('button',{name:/^Voltar para/}).click()
 await passo('A quem responde');assert.match(await page.getByLabel('Responsável',{exact:true}).evaluate(e=>e.selectedOptions[0].textContent),/^Noé Lima/);await continua();await passo('O que sabe');await sizes('sabe');await continua();await passo('O que usa');await sizes('usa');await continua();await passo('Como age')
 await fill('Instruções','# Passos\n\n1. Leia o pedido.\n2. Divida o trabalho.');await fill('O que não pode fazer','Não envia nada para fora');await sizes('age');await continua();await passo('Conferência');await sizes('conferencia');await press('Fazer o exercício');await page.getByText('Pronto para ativar.').waitFor();await sizes('exercicio');await press('Ativar');await title('Novo agente');await page.getByLabel('Profissão',{exact:true}).waitFor()
 console.log('Do zero ao ativo: OK')
 // 2 · Dois agentes chamados João, em setores diferentes: o código separa os dois em toda lista.
 const cod={};for(const setor of ['Atendimento','Expedição']){
  if(setor!=='Atendimento')await press('Novo agente');await title('Novo agente');if(setor==='Atendimento'){await continua();await page.getByText('Preencha este campo').first().waitFor()}
  await fill('Nome','João');await fill('Profissão','testador');await page.getByRole('option',{name:'Testador de software'}).click();await page.getByText('Tipo de execução:',{exact:false}).waitFor();await continua();await passo('Onde trabalha')
  if(setor==='Expedição'){await press('Criar outro setor');await title('Novo setor');await fill('Nome',setor);await page.getByLabel('Fica em',{exact:true}).selectOption({index:1});await pick('Responsável','Marta Reis');await press('Criar');await page.getByText('Expedição já está escolhido.',{exact:false}).waitFor()}
  else await marca('Setor','Atendimento')
  // Pular passos é possível; a conferência diz o que ficou faltando e leva ao passo.
  await continua();await passo('A quem responde');if(setor==='Atendimento'){await page.locator('.passos').getByRole('button',{name:/^Conferência/}).click();await passo('Conferência');assert.ok(await page.getByRole('button',{name:'Fazer o exercício',exact:true}).isDisabled());assert.ok(await page.getByRole('button',{name:'Ativar',exact:true}).isDisabled());await sizes('falta');await page.getByRole('button',{name:'Resolver'}).first().click()}
  await passo('A quem responde');await marca('Orquestrador ou líder','Orquestra');await marca('Responsável',setor==='Atendimento'?'Noé':'Marta');for(const t of ['O que sabe','O que usa','Como age']){await continua();await passo(t)}
  await fill('O que não pode fazer','Não aprova o próprio trabalho');await continua();await ativa();await selo('Ativo');cod[setor]=await codigo()}
 await sizes('ficha')
 assert.notEqual(cod.Atendimento,cod['Expedição']);await press('Fechar registro');await page.getByLabel(/^Buscar por nome/).fill('João');await page.waitForFunction(()=>document.querySelectorAll('.tabela tbody tr').length===2)
 for(const c of Object.values(cod))await page.locator('.tabela tbody').getByText(c).waitFor();await sizes('homonimos');await page.getByLabel(/^Buscar por nome/).fill(cod['Expedição']);await page.waitForFunction(()=>document.querySelectorAll('.tabela tbody tr').length===1);console.log('Homônimos: OK')
 // 3 · Mudança em quem trabalha espera a próxima versão; a cópia nasce rascunho com outro código.
 await page.locator('.tabela tbody a').first().click();await title('João');await press('Mudar dados');await passo('Quem é');await page.locator('.passos').getByRole('button',{name:/^Como age/}).click();await passo('Como age');await page.getByRole('note').getByText('está em trabalho',{exact:false}).waitFor();await fill('Instruções','Confira duas vezes.');await continua();await passo('Conferência')
 await press('Deixar para depois');await page.getByRole('heading',{name:'A versão 2 espera'}).waitFor();await sizes('proxima');await press('Conferir mudança');await press('Fazer o exercício');await page.getByText('Pronto para ativar.').waitFor();await press('Pôr a versão 2 em uso');await page.locator('.registro-topo').getByText('versão 2',{exact:false}).waitFor()
 for(const t of ['Acesso','Exercício','Equipe e trabalhos','Histórico','Conhecimento','Dados']){await aba(t);await page.waitForTimeout(300);await sizes('aba-'+t.split(' ')[0].normalize('NFD').replace(/[^\w]/g,'').toLowerCase())}
 await press('Duplicar');await press('Duplicar',janela);await passo('Quem é');const copia=await codigo();assert.ok(!Object.values(cod).includes(copia));await press('Fechar cadastro');await selo('Rascunho');console.log('Versão e cópia: OK')
 // 4 · Organograma e profissões.
 await tela('Organograma');await page.locator('.arvore').getByText('Orquestra do atendimento').waitFor();for(const c of Object.values(cod))await page.locator('.arvore').getByText(c,{exact:false}).waitFor();await sizes('organograma')
 await tela('Profissões');await page.locator('.tabela tbody tr').first().waitFor();await sizes('profissoes');await press('Nova profissão');await title('Nova profissão');await sizes('profissao-nova');await fill('Nome','Conferente de notas');await fill('Tipo de execução','QA');await page.getByRole('option',{name:/^QA/}).first().click();await fill('O que faz','Confere notas fiscais de exemplo.');await press('Criar');await title('Conferente de notas');await sizes('profissao-ficha')
 await press('Editar');await fill('O que faz','Confere notas e recibos de exemplo.');await press('Salvar');await page.locator('.registro').getByText('Confere notas e recibos de exemplo.').first().waitFor();await press('Tirar de uso');await selo('Fora de uso');console.log('Organograma e profissões: OK')
 // 5 · Responsável suspenso: não ativa de novo, e o alerta aparece na prontidão.
 await tela('Agentes');await page.getByLabel(/^Buscar por nome/).fill(cod.Atendimento);await page.waitForFunction(()=>document.querySelectorAll('.tabela tbody tr').length===1);await page.locator('.tabela tbody a').first().click();await press('Pausar');await press('Pausar',janela);await selo('Pausado');const ficha=page.url()
 await abrir(page,'Usuários');await page.getByRole('link',{name:'Noé Lima',exact:true}).click();await press('Suspender');await janela.waitFor();const motivo=janela.getByLabel(/Motivo/);if(await motivo.count())await motivo.fill('Férias');await sizes('suspender');await janela.getByLabel('Deixar sem responsável').check();await press('Suspender acesso',janela);await janela.waitFor({state:'detached'})
 await page.goto(ficha);await selo('Pausado');await page.locator('.atencao').getByText('Noé Lima',{exact:false}).waitFor();await sizes('suspenso');await press('Voltar ao trabalho');await passo('A quem responde');await press('Fechar cadastro');await selo('Pausado')
 assert.equal(sql("select count(*) from admin_log where area='Pessoas e agentes' and action='activate'"),'4','a ativação recusada não fica registrada como feita')
 await abrir(page,'Prontidão');await page.locator('[data-problema=agente-sem-responsavel]').first().waitFor();await sizes('alerta');console.log('Responsável suspenso: OK')
 assert.deepEqual(errors,[]);console.log('tela133 OK')
}catch(e){console.log(errors,page.url(),await page.getByRole('alert').allInnerTexts());await page.screenshot({path:'.local/tmp/tela133-erro.png',fullPage:true}).catch(()=>{});throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
