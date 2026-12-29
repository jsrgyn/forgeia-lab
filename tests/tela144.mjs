// Configuração efetiva na fábrica, no setor, no orquestrador e no agente; setor de origem e compartilhamento pedido por uma pessoa e aprovado por outra. Em instância descartável vazia.
// Uso: . ./engine.sh; node tests/tela144.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {acessivel,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(a,input)=>execFileSync('docker',a,{encoding:'utf8',timeout:90000,input}).trim(),sql=q=>docker(['exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q])
assert.equal(docker(['inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}']),name,'não é instância descartável');assert.equal(sql('select count(*) from people'),'0','a instância precisa estar vazia')
const token=JSON.parse(docker(['exec',box+'-api-1','python','-B','convite.py'])).convite,PASS='Barco azul no cais'
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[]
const nova=async()=>{const ctx=await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}}),p=await ctx.newPage();p.setDefaultTimeout(12000);p.on('pageerror',e=>errors.push(e.message));p.on('dialog',d=>{errors.push('diálogo do navegador');d.dismiss()});p.on('response',r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url())});return p}
const kit=page=>{const o={page,title:(t,level=2)=>page.getByRole('heading',{level,name:t,exact:true}).waitFor(),press:(n,w=page)=>w.getByRole('button',{name:n,exact:true}).click(),fill:(l,v,w=page)=>w.getByLabel(l,{exact:true}).fill(v),pick:(l,v,w=page)=>w.getByLabel(l,{exact:true}).selectOption({label:v}),janela:()=>page.getByRole('dialog'),aba:n=>page.getByRole('tab',{name:n,exact:true}).click(),par:k=>page.locator(`[data-param="${k}"]`),ve:t=>page.getByText(t,{exact:false}).first().waitFor(),
 async vai(t,id,aba){await page.goto(origin+t+'/'+id);await page.locator('.registro').waitFor();if(aba)await o.aba(aba)}};return o}
const page=await nova(),d=kit(page),{title,press,fill,pick,janela,aba,par,ve,vai}=d
const vale=(k,v)=>par(k).locator('.valor').getByText(v,{exact:true}).waitFor()
async function sizes(tag,p=page){for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){await p.setViewportSize({width,height});await p.waitForTimeout(60);assert.ok(await sobra(p)<=0,`${tag}: rolagem em ${width}`);await p.screenshot({path:`.local/tmp/tela144-${tag}-${width}x${height}.png`})}assert.deepEqual(await acessivel(p),[],tag)}
let outra;try{
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 await title('Primeiro acesso',1);for(const [l,v] of [['Convite',token],['Nome completo','Marta Reis'],['E-mail','marta@example.invalid'],['Login','marta'],['Senha',PASS],['Repita a senha',PASS]])await fill(l,v)
 await page.getByLabel('Repita a senha',{exact:true}).press('Enter');await title('Boas-vindas, Marta',1);await fill('Nome da fábrica','Fábrica Pomar');await page.getByLabel('Sua função no processo').selectOption('Produto');await press('Criar a primeira fábrica');await title('Início',1)
 // Cadastros de apoio, com roteiro próprio em outros testes: pessoas, setores, orquestrador, agentes e uma memória da colheita.
 const X=JSON.parse(docker(['exec','-i',box+'-api-1','python','-B','-'],`
import json,access,admin,people,perfis,sessao
from catalog import connect,dict_row
with connect() as db:
    c=db.cursor(row_factory=dict_row);F=next(iter(people.system(c)));O=c.execute('SELECT person p FROM people WHERE owner').fetchone()['p'];people.enter(c,F,O);P={}
    for n,f in (('Íris Paz','Autoria'),('Noé Lima','Engenharia')):k=people.add_person(c,F,n,n.split()[0].lower().replace('í','i').replace('é','e'),n.split()[0][0].lower()+'@example.invalid');people.link(c,F,k,f,lead=True,roles=['operador','curador']);P[n[0]]=k
def op(o,area,who=O,**a):
    with connect() as db:c=db.cursor(row_factory=dict_row);people.enter(c,F,who);return admin.manage(c,F,who,admin.Operation(area=area,op=o,args=a,expected=access.version(c)))
E,A,M='Estrutura','Pessoas e agentes','Memória e provas'
u=op('create',E,kind='Unidade',name='Sede',owner=O)['id'];s1=op('create',E,kind='Setor',name='Colheita',parent=u,owner=P['Í'])['id'];s2=op('create',E,kind='Setor',name='Vendas',parent=u,owner=P['N'])['id']
o=op('create',A,name='Olívia',function='Líder técnico',level='Orquestrador',human=P['N'],node=s1,ativar=True)['id'];g={n:op('create',A,name=n,function='Analista',human=P['Í'],superior=o,node=s,ativar=True)['id'] for n,s in (('Ana',s1),('Bia',s2))}
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.enter(c,F,O);perfis.assign(c,c.execute('SELECT org_id o FROM lab_orgs').fetchone()['o'],F,P['Í'],['resp-setor','curador','operador'],{'resp-setor':[s1]})
with connect() as db:c=db.cursor(row_factory=dict_row);people.system(c);sid=sessao.start(c,P['Í'],F,0,'teste')
print(json.dumps(dict(F=F,s1=s1,s2=s2,o=o,ana=g['Ana'],bia=g['Bia'],sid=sid,noe=P['N'])))`).split('\n').pop())
 // 1 · Fábrica: padrão, mudança com erro no campo, valor fixado e nível da instância.
 await page.goto(origin+'/cadastros/estrutura/'+X.F+'?aba=fabricas');await title('Fábrica Pomar');await aba('Configuração efetiva');await vale('temperatura','0,2');await par('temperatura').getByText('Vem de: Padrão da plataforma',{exact:true}).waitFor();assert.equal(await page.locator('[data-param]').count(),11);await sizes('fabrica')
 await press('Mudar temperatura');await fill('Temperatura','9');await press('Salvar');await ve('Use um valor de 0 a 2');await sizes('mudar');await fill('Temperatura','0,7');await press('Salvar');await ve('Configuração salva.');await vale('temperatura','0,7')
 await press('Mudar idioma');await pick('Idioma','Inglês');await page.getByLabel('Fixar para os níveis abaixo').check();await press('Salvar');await par('idioma').getByText('Fixado em Fábrica Fábrica Pomar por Marta Reis',{exact:false}).waitFor();await press('Mudar limite de voltas');await fill('Limite de voltas','5');await press('Salvar');await vale('voltas','5')
 await press('Mudar teto de gasto por mês');await fill('Teto de gasto por mês','1250,5');await press('Salvar');await vale('teto','1.250,50 BRL');await press('Toda a instância');await vale('temperatura','0,2');console.log('Fábrica e instância: OK')
 // 2 · Setor: herda, não muda o que foi fixado, só restringe o que é limite, e volta a herdar.
 await vai('/cadastros/estrutura',X.s1,'Configuração efetiva');await par('temperatura').getByText('Vem de: Fábrica Fábrica Pomar',{exact:false}).waitFor();assert.equal(await page.getByRole('button',{name:'Mudar idioma'}).count(),0);await par('idioma').getByText('Fixado em Fábrica',{exact:false}).first().waitFor()
 await press('Mudar limite de voltas');await fill('Limite de voltas','8');await press('Salvar');await ve('O nível acima permite até: 5');await fill('Limite de voltas','3');await press('Salvar');await par('voltas').getByText('Vem de: Setor Colheita',{exact:false}).waitFor();await par('voltas').getByText('Níveis e uso').click();await par('voltas').getByRole('listitem').first().waitFor();assert.equal(await par('voltas').getByRole('listitem').count(),2);await sizes('setor')
 // 3 · Agente e orquestrador: a mesma visão, com atalho para quem definiu.
 await vai('/cadastros/agentes',X.ana,'Configuração efetiva');await par('voltas').getByRole('link',{name:'Setor Colheita'}).waitFor();await par('autonomia').getByText('Cadastro do agente',{exact:false}).first().waitFor();await sizes('agente');await par('voltas').getByRole('link',{name:'Setor Colheita'}).click();await title('Colheita')
 await vai('/cadastros/agentes',X.o,'Configuração efetiva');await press('Todos os que ele orquestra');await press('Mudar modo verboso');await page.getByLabel('Modo verboso',{exact:true}).check();await press('Salvar');await vale('verboso','Ligado');await vai('/cadastros/agentes',X.ana,'Configuração efetiva');await par('verboso').getByRole('link',{name:'Orquestrador Olívia'}).waitFor()
 await vai('/cadastros/estrutura',X.s1,'Configuração efetiva');await press('Voltar a herdar limite de voltas');await press('Voltar a herdar',janela());await par('voltas').getByText('Vem de: Fábrica',{exact:false}).waitFor();console.log('Setor, orquestrador e agente: OK')
 // 4 · Memória do setor, pela tela, conferida por outra pessoa.
 await page.goto(origin+'/conhecimento/memoria/novo');await title('Propor memória');await fill('Assunto','Colheita das uvas');await page.getByRole('textbox',{name:/O que se aprendeu/}).first().fill('Colher antes do sol forte.').catch(async()=>{await press('Markdown');await fill('O que se aprendeu','Colher antes do sol forte.')});await fill('De onde veio','Reunião');await pick('Quem confere','Íris Paz · Autoria').catch(()=>page.getByLabel('Quem confere',{exact:true}).selectOption({index:1}));await pick('Setor de origem','Colheita');await sizes('memoria');await press('Enviar para conferência');await ve('Proposta enviada.')
 outra=await nova();await outra.context().addCookies([{name:'forgeia_staging_'+name,value:X.sid,domain:'127.0.0.1',path:'/api',secure:true,httpOnly:true,sameSite:'Strict'}]);const i=kit(outra);await outra.goto(page.url().replace(/\?.*/,''));await outra.locator('.registro').waitFor();await i.press('Decidir');await i.pick('Decisão','Aprovar: passa a valer',i.janela());await i.fill('Motivo','Conferi',i.janela());await i.press('Registrar decisão',i.janela());await i.ve('Memória em vigor.')
 // 5 · Ana lê, Bia não. Pedido por Marta, decidido por Íris, encerrado; cada mudança aparece na leitura seguinte.
 const alcanca=async(id,sim)=>{await vai('/cadastros/agentes',id,'O que alcança');await ve('Este agente é do setor');assert.equal(await page.locator('.ligados li').filter({hasText:'Colheita das uvas'}).count(),sim?1:0)}
 await alcanca(X.ana,true);await alcanca(X.bia,false);await ve('memória: 1');await sizes('alcance');await vai('/cadastros/estrutura',X.s1,'Compartilhamento');await press('Compartilhar com outro setor');await press('Pedir compartilhamento');await ve('Escolha uma opção');await pick('Item','Memória · Colheita das uvas');await pick('Setor que vai usar','Vendas');await fill('Motivo','Vendas responde sobre a colheita');await fill('Por quantos dias','15');await sizes('pedir');await press('Pedir compartilhamento');await ve('Quem decide: Íris Paz');assert.equal(await page.getByRole('button',{name:'Aprovar compartilhamento'}).count(),0);await alcanca(X.bia,false)
 await outra.goto(origin+'/cadastros/estrutura/'+X.s1);await outra.locator('.registro').waitFor();await i.aba('Compartilhamento');await i.press('Aprovar compartilhamento');await i.press('Aprovar',i.janela());await i.ve('Compartilhamento em vigor.');await sizes('compartilhamento',outra)
 await alcanca(X.bia,true);await ve('compartilhado');await vai('/cadastros/estrutura',X.s2,'Compartilhamento');await ve('de Colheita');await press('Encerrar compartilhamento').catch(()=>{});if(!await janela().count()){await vai('/cadastros/estrutura',X.s1,'Compartilhamento');await press('Encerrar compartilhamento')}await press('Encerrar',janela());await ve('Compartilhamento encerrado.');await alcanca(X.bia,false);console.log('Compartilhamento entre setores: OK')
 // 6 · Soltar para a fábrica inteira é de quem responde pelo setor.
 await outra.goto(origin+'/cadastros/estrutura/'+X.s1);await outra.locator('.registro').waitFor();await i.aba('Compartilhamento');await i.press('Soltar Colheita das uvas');await i.press('Soltar',i.janela());await i.ve('O item vale para a fábrica inteira.');await alcanca(X.bia,true)
 assert.equal(sql("select count(*) from admin_log where area='Configuração por escopo' and action='definir'"),'6');assert.deepEqual(errors,[]);console.log('tela144 OK')
}catch(e){await page.screenshot({path:'.local/tmp/tela144-falha.png'}).catch(()=>{});await outra?.screenshot({path:'.local/tmp/tela144-outra.png'}).catch(()=>{});console.log(page.url(),errors);throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
