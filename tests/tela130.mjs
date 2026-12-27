// Do primeiro convite à primeira demanda usando só os atalhos do roteiro, em instância descartável vazia. Depois, o que volta a pendente e a prontidão.
// Uso: . ./engine.sh; node tests/tela130.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abrir,acessivel,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim(),sql=q=>docker('exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q)
assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
assert.equal(sql('select count(*) from people'),'0','a instância precisa estar vazia')
// O convite fica só na memória deste processo.
const token=JSON.parse(docker('exec',box+'-api-1','python','-B','convite.py')).convite,PASS='Barco azul no cais'
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[]
async function nova(){
 const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage();page.setDefaultTimeout(12000)
 page.on('pageerror',e=>errors.push(e.message));page.on('dialog',d=>{errors.push('diálogo do navegador');d.dismiss()});page.on('response',r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url())})
 const title=(t,level=1)=>page.getByRole('heading',{level,name:t,exact:true}).waitFor(),press=(n,o=page)=>o.getByRole('button',{name:n,exact:true}).click(),fill=(l,v)=>page.getByLabel(l,{exact:true}).fill(v),pick=(l,v)=>page.getByLabel(l,{exact:true}).selectOption({label:v})
 async function sizes(tag){for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(60);assert.ok(await sobra(page)<=0,`${tag}: rolagem em ${width}`);await page.screenshot({path:`.local/tmp/tela130-${tag}-${width}x${height}.png`})}assert.deepEqual(await acessivel(page),[],tag)}
 const passo=k=>page.locator(`.roteiro > [data-passo=${k}]`),estado=async(k,s)=>{await page.locator(`.roteiro > [data-passo=${k}][data-situacao=${s}]`).waitFor()}
 const login=async(who,pass)=>{for(let i=0;;i++)try{await page.goto(origin+'/entrar');break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)};await fill('Login ou e-mail',who);await fill('Senha',pass);await page.getByLabel('Senha',{exact:true}).press('Enter')}
 return {page,title,press,fill,pick,sizes,passo,estado,login}
}
try{
 const A=await nova(),{page,title,press,fill,pick,sizes,passo,estado}=A
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 // 1 · Convite, conta e fábrica. O início já mostra o próximo passo.
 await title('Primeiro acesso');for(const [l,v] of [['Convite',token],['Nome completo','Marta Reis'],['E-mail','marta@example.invalid'],['Login','marta'],['Senha',PASS],['Repita a senha',PASS]])await fill(l,v)
 await page.getByLabel('Repita a senha',{exact:true}).press('Enter');await title('Boas-vindas, Marta');await fill('Nome da fábrica','Fábrica Água Viva');await page.getByLabel('Sua função no processo').selectOption('Produto');await press('Criar a primeira fábrica')
 await title('Início');await page.getByText('Próximo passo: Cadastrar usuários e responsáveis',{exact:false}).waitFor();await sizes('inicio');await page.getByRole('link',{name:'Ver o roteiro'}).click();await title('Roteiro de implantação')
 await estado('fabrica','feito');for(const k of ['agentes','processo','demanda'])await estado(k,'aguarda');await estado('orquestrador','pendente');await estado('motor','feito')
 for(const k of ['agentes','processo','demanda'])assert.equal(await passo(k).getByRole('button').count(),0,'passo que espera outro não tem botão')
 await sizes('roteiro-vazio')
 const volta=async()=>{await title('Roteiro de implantação');await page.locator('.andamento').waitFor()}
 // 2 · A fábrica nasce com um escritório e um setor. Outro setor, em outro escritório criado no meio do caminho.
 await estado('estrutura','feito');await passo('estrutura').getByRole('button',{name:'Criar setor'}).click();await page.getByText('Você veio de',{exact:false}).waitFor();await title('Novo setor',2);await fill('Nome','Atendimento');await pick('Responsável','Marta Reis')
 await press('Criar outro escritório');await title('Novo escritório',2);await press('Voltar sem criar');await title('Novo setor',2);assert.equal(await page.getByLabel('Nome',{exact:true}).inputValue(),'Atendimento');assert.equal(await page.getByLabel('Responsável',{exact:true}).evaluate(e=>e.selectedOptions[0].textContent),'Marta Reis')
 await press('Criar outro escritório');await title('Novo escritório',2);await fill('Nome','Escritório Norte');await pick('Responsável','Marta Reis');await sizes('escritorio');await press('Criar')
 await page.getByText('Escritório Norte já está escolhido.',{exact:false}).waitFor();await title('Novo setor',2);await page.waitForFunction(()=>[...document.querySelectorAll('select')].some(e=>/^Escritório Norte/.test(e.selectedOptions[0]?.textContent||'')));assert.equal(await page.getByLabel('Nome',{exact:true}).inputValue(),'Atendimento')
 await press('Criar');await volta()
 // 3 · Pessoas: uma para cada função que falta.
 const senhas={}
 for(const [nome,funcao] of [['Íris Paz','Autoria'],['Noé Lima','Engenharia'],['Nair Luz','QA'],['Gil Costa','Operações']]){
  await passo('usuarios').getByText(funcao,{exact:false}).first().waitFor();await passo('usuarios').getByRole('button',{name:'Criar usuário'}).click();await title('Novo usuário',2);const l=nome.split(' ')[0].normalize('NFD').replace(/[^\w]/g,'').toLowerCase()
  await fill('Nome completo',nome);await fill('E-mail',l+'@example.invalid');await fill('Login',l);await page.getByLabel('Função no processo').selectOption(funcao);await page.getByLabel(funcao==='Autoria'?'Operador':'Curador de conhecimento',{exact:true}).check().catch(async()=>{console.log(await page.locator('.escolha label').allInnerTexts());throw Error('perfil')})
  await press('Criar usuário');senhas[l]=await page.locator('.segredo code').textContent();if(l==='iris')await sizes('senha');await press('Voltar para Roteiro de implantação');await volta()
 }
 await estado('usuarios','feito')
 // 4 · Regras: uma pessoa escreve, outra aprova.
 for(let i=0;i<6;i++){await passo('regras').getByRole('button',{name:'Escrever regras'}).click();await title('Primeira versão de uma regra',2);if(!i)await sizes('regra');const v=await page.getByLabel('Regra',{exact:true}).inputValue();await fill('Conteúdo',{metamodelo:'pedido',fisico:'item.id → pedido.id'}[v]||'Responder em português');await press('Enviar para aprovação');await page.getByRole('heading',{level:2,name:/ · versão 1$/}).waitFor();await page.getByText('Espera outra pessoa com a função Engenharia ou QA.').waitFor();assert.equal(await page.getByRole('button',{name:'Aprovar',exact:true}).count(),0,'quem escreveu não aprova');await abrir(page,'Roteiro');await volta()}
 await passo('regras').getByText('Espera aprovação de outra pessoa',{exact:false}).waitFor()
 const N=await nova();await N.login('noe',senhas.noe);await N.page.locator('#campo-confirma').waitFor();await N.page.locator('#campo-senha').fill(PASS+' dois');await N.page.locator('#campo-confirma').fill(PASS+' dois');await N.page.locator('#campo-confirma').press('Enter');await abrir(N.page,'Regras')
 for(let i=0;i<6;i++){await N.page.getByLabel('Situação',{exact:true}).selectOption('Espera aprovação');const linha=N.page.locator('.tabela tbody tr').first();await linha.getByRole('link').click();await N.press('Aprovar');const d=N.page.getByRole('dialog');await d.getByLabel('Motivo da aprovação').fill('Conferido');await N.press('Aprovar',d);await N.page.getByText('Versão aprovada e em vigor.').waitFor();await N.press('Fechar registro');await N.page.locator('.registro').waitFor({state:'detached'})}
 await press('Conferir de novo');await estado('regras','feito')
 // 5 · Orquestrador, agente e processo. O cadastro do agente vai passo a passo até a conferência.
 const escolhe=async(l,t)=>{const c=page.locator('form.formulario').getByLabel(l,{exact:true});await c.locator('option:not([value=""])').filter({hasText:t}).first().waitFor({state:'attached'});await c.selectOption({label:(await c.locator('option:not([value=""])').allTextContents()).find(x=>x.startsWith(t))})}
 const resto=async()=>{for(const t of ['O que sabe','O que usa','Como age']){await press('Salvar e continuar');await title(t,2)}await fill('O que não pode fazer','Não envia nada para fora');await press('Salvar e continuar');await press('Fazer o exercício');await page.getByText('Pronto para ativar.').waitFor();await press('Ativar')}
 await passo('orquestrador').getByRole('button',{name:'Criar orquestrador'}).click();await title('Novo orquestrador',2);await fill('Nome','Orquestrador do atendimento');await sizes('orquestrador');await press('Salvar e continuar');await escolhe('Setor','Atendimento');await press('Salvar e continuar');await escolhe('Responsável','');await resto();await volta();await estado('orquestrador','feito')
 await passo('agentes').getByRole('button',{name:'Criar agente'}).click();await title('Novo agente',2);await fill('Nome','Analista de pedidos');await fill('Profissão','analista de requisitos');await page.getByRole('option',{name:/^Analista de requisitos/}).click();await press('Salvar e continuar');await escolhe('Setor','');await fill('Turno','Manhã')
 // Cria outro setor no meio do caminho: volta com tudo o que tinha e com o setor novo escolhido.
 await press('Criar outro setor');await title('Novo setor',2);await fill('Nome','Expedição');await page.getByLabel('Fica em',{exact:true}).selectOption({index:1});await pick('Responsável','Marta Reis');await press('Criar');await page.getByText('Expedição já está escolhido.',{exact:false}).waitFor();await title('Analista de pedidos',2)
 assert.equal(await page.getByLabel('Turno',{exact:true}).inputValue(),'Manhã');assert.match(await page.getByLabel('Setor',{exact:true}).evaluate(e=>e.selectedOptions[0].textContent),/^Expedição/);await sizes('retomado')
 await press('Salvar e continuar');await escolhe('Orquestrador ou líder','');await escolhe('Responsável','');await resto();await volta();await estado('agentes','feito')
 await passo('processo').getByRole('button',{name:'Montar processo'}).click();await title('Novo processo',2);await fill('Nome do processo','Atender pedido');await page.getByLabel('Nome da etapa').fill('Triagem do pedido');await page.getByLabel('Quem decide').selectOption({index:1});await press('Incluir etapa')
 const dois=page.getByRole('group',{name:/^Etapa 2/}).first();await dois.getByLabel('Tipo').selectOption({index:1});await dois.getByLabel('Quem decide').selectOption({index:1});await sizes('processo');await press('Salvar rascunho')
 for(const n of ['Conferir','Publicar','Ativar']){await press(n);await press(n,page.getByRole('dialog'));await page.getByRole('dialog').waitFor({state:'detached'})}
 await abrir(page,'Roteiro').catch(()=>{});await volta();await estado('processo','feito');await sizes('roteiro-quase')
 // 6 · Primeira demanda, por quem tem a função Autoria.
 const I=await nova();await I.login('iris',senhas.iris);await I.page.locator('#campo-confirma').waitFor();await I.page.locator('#campo-senha').fill(PASS+' tres');await I.page.locator('#campo-confirma').fill(PASS+' tres');await I.page.locator('#campo-confirma').press('Enter');await abrir(I.page,'Demandas');await I.press('Nova demanda');await I.title('Nova demanda',2)
 for(const [l,v] of [['Problema','Pedido parado'],['Objetivo','Confirmar no prazo'],['Quem usa','Atendimento'],['Passo a passo','Abrir pedidos'],['Regras','Confirmar em dois dias úteis'],['Referências','P-01'],['Motivo','Primeiro pedido'],['Evidência','Conversa com o atendimento']])await I.fill(l,v)
 await I.page.locator('.registro').getByLabel('Responsável',{exact:true}).fill('íris');await I.page.locator('.achados [role=option]').first().click();await I.press('Criar demanda');await I.page.getByText('Demanda D',{exact:false}).first().waitFor()
 await press('Conferir de novo');await estado('demanda','feito');await page.getByText('A fábrica está implantada.',{exact:false}).waitFor();await sizes('roteiro-completo')
 console.log('Do convite à primeira demanda: OK')
 // 7 · Inativar os setores devolve os passos a pendente e lista os afetados.
 sql("update nodes set archived=true where kind='Setor' and name not in ('Atendimento','Expedição')");await abrir(page,'Estrutura');for(const [nome,ultimo] of [['Expedição',false],['Atendimento',true]]){
  await page.getByRole('link',{name:nome,exact:true}).click();await press('Inativar');const d=page.getByRole('dialog');await d.getByText(/Agentes que trabalham aqui · [12]$/).waitFor()
  if(ultimo){for(const t of ['Criar escritórios e setores','Cadastrar o orquestrador do setor','Cadastrar agentes','Montar o processo','Abrir a primeira demanda'])await d.getByText(t,{exact:true}).waitFor();await sizes('afetados')}
  const destino=d.getByLabel('Para onde vai o que está aqui');if(await destino.count())await destino.selectOption({index:1}).catch(()=>{});await press('Inativar',d);await d.waitFor({state:'detached'});await press('Fechar registro')}
 await abrir(page,'Roteiro');await estado('estrutura','pendente');for(const k of ['orquestrador','agentes','processo','demanda'])await estado(k,'aguarda')
 // Existe, mas inativo: a frase é outra.
 await abrir(page,'Pessoas e agentes');await press('Novo agente');await page.getByText('Existe um setor inativo: reative-o ou crie outro.',{exact:false}).waitFor()
 await abrir(page,'Prontidão');await page.locator('[data-problema=sem-setor]').waitFor();await sizes('prontidao')
 await abrir(page,'Modelos prontos');await page.getByRole('button',{name:'Ver o que será criado'}).first().click();await page.getByRole('heading',{name:'Fábrica de software: o que será criado'}).waitFor();await sizes('modelos')
 await press('Criar rascunhos');await press('Criar rascunhos',page.getByRole('dialog'));await page.getByText(/Criados: 5 setor\(es\), 5 agente\(s\) e 1 processo/).waitFor()
 assert.equal(sql("select count(*) from people"),'5','modelo nunca cria pessoa')
 assert.deepEqual(errors,[]);console.log('tela130 OK')
}catch(e){console.log(errors);let n=0;for(const x of browser.contexts())for(const p of x.pages())await p.screenshot({path:`.local/tmp/tela130-erro${n++}.png`,fullPage:true}).catch(()=>{});throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
