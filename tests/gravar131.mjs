// Formulários das telas sem roteiro próprio: cada um é preenchido pela tela e a resposta do servidor precisa ser aceita.
// Uso: . ./engine.sh; node tests/gravar131.mjs [filtro]   (simulação; deixa registros de teste)
import {execFileSync} from 'node:child_process'
import {start,abrir} from './ui.mjs'
// Uma demanda em Análise, que aceita trabalho de analista.
const analise=execFileSync('docker',['exec','forgeia33-simulation-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',"select code from (select distinct on (code) code,event->>'state' s from demand_events where project='Aurora' order by code,version desc) x where s='Análise' limit 1"],{encoding:'utf8'}).trim()
const {browser,page,open,done,assert}=await start(),filtro=new RegExp(process.argv[2]||''),t=Date.now().toString(36).slice(-6),hex=Array.from({length:40},(_,i)=>((Date.now()>>i%20)+i&15).toString(16)).join('')
// pessoa, módulo, formulário (ou botão), campos. Campo sem valor aqui fica com o que a tela já traz; lista vazia recebe a primeira opção.
const CASOS=[
 ['Ana','Nova unidade','=Conferir prévia'],['Ana','Nova unidade','=Importar escritório'],['Ana','Nova unidade','=Reverter'],
 ['Ana','Biblioteca','Criar rascunho',{'Nome do item':'Item '+t}],
 ['Ana','Skills','Criar habilidade',{Nome:'Resumir '+t,Finalidade:'Resumir um pedido','Instruções':'Leia e resuma em três frases.',Exemplos:'Pedido curto',Fontes:'Manual interno',Contratos:'Texto entra, resumo sai',Testes:'Resumo tem três frases',Destino:'Aurora'}],
 ['Lia','Kit de Direção','Planejar trimestre',{'Orçamento em reais':'25000'}],['Lia','Kit Jurídico','Revisar contrato fictício'],['Lia','Kit de Operações','=Simular incidente na fila'],
 ['Lia','Kit de Finanças','Calcular fechamento'],['Lia','Kit de Vendas','Criar oportunidade',{Pessoas:'25','Valor em reais':'12000'}],
 ['Ana','IA · Local','Cadastrar no catálogo',{Modelo:'modelo-'+t,Origem:'Repositório de exemplo','Revisão':hex,'Licença':'MIT','Quantização':'Q4',Contexto:'4096','Memória em MiB':'512','Tamanho em MiB':'300','Pedidos ao mesmo tempo':'1','Tempo limite em segundos':'3'}],
 ['Ana','IA · Modelos e perfis','Cadastrar perfil',{'Nome do modelo':'modelo-'+t,'Revisão':'r1','Parâmetros':'1B',Contexto:'4096','Saída':'512','Unidade com moeda':'BRL por milhão de tokens','Data do preço':'2026-12-01'}],
 ['Ana','IA · Políticas de seleção','Salvar política',{Nome:'Política '+t}],['Ana','Coordenação','Enfileirar',{'Prazo em minutos':'60',Demanda:analise,'Competência':'Analista'}],
 ['Davi','Engenharia e tecnologias','Encaminhar projeto',{Nome:'Projeto '+t,'Lista de arquivos, um caminho por linha':'package.json\nsrc/app.js'}],
 ['Ana','Central de qualidade','Registrar requisito',{'Código da demanda ou requisito':'REQ-'+t.toUpperCase(),'Título':'Buscar só ativos','Critérios, um por linha':'Não mostra inativos'}],
 ['Davi','Segurança e operação','Registrar evento',{'O que foi observado':'A busca leva 8 segundos '+t}],
 ['Ana','Segurança e privacidade','Testar uma saída',{Destino:'Tradutor de exemplo','Conteúdo de teste fictício':'Texto inventado sem dado pessoal'}],
 ['Ana','Memórias','Salvar política']]
const falhas=[];let onde='',feitos=0
async function preenche(f,campos){
 for(const c of await f.locator('input:not([type=hidden]),select,textarea').all()){
  if(!await c.isVisible())continue;const r=(await c.evaluate(e=>[...(e.labels||[])].map(l=>l.textContent).join(' ')||e.getAttribute('aria-label')||'')).replace('obrigatório','').trim(),v=campos?.[r],tipo=await c.evaluate(e=>e.tagName+'/'+e.type)
  if(v!==undefined&&await c.getAttribute('role')==='combobox'){await c.fill(v);await f.locator('[role=option]',{hasText:v}).first().click()}else if(v!==undefined)await (tipo.startsWith('SELECT')?c.selectOption({label:v}):c.fill(v));else if(await c.getAttribute('role')==='combobox'&&await c.getAttribute('aria-required')){await c.click();await f.locator('[role=option]').first().click()}else if(tipo.startsWith('SELECT')&&await c.evaluate(e=>e.required&&!e.value))await c.selectOption({index:1})
 }
}
try{
 for(const [quem,modulo,oque,campos] of CASOS.filter(c=>filtro.test(c[1]))){
  try{
   if(onde!==quem+modulo){if(onde.startsWith(quem))await abrir(page,modulo);else await open(quem,modulo);onde=quem+modulo}
   const botao=oque[0]==='=',base=page.locator('.modulo'),alvo=botao?base.getByRole('button',{name:oque.slice(1),exact:true}).first():base.getByRole('form',{name:oque,exact:true}).first()
   await alvo.waitFor();if(!botao)await preenche(alvo,campos)
   // A leitura da tela também usa POST; vale a primeira resposta de uma operação que não seja a lista.
   const [r]=await Promise.all([page.waitForResponse(r=>{const b=r.request().postData()||'';return r.request().method()==='POST'&&/"op":"(?!list")/.test(b)},{timeout:8000}),botao?alvo.click():alvo.locator('button').last().click()])
   if(r.status()!==200)falhas.push(`${modulo} · ${oque}: ${r.status()} ${(await r.text()).slice(0,160)}`);else feitos++
   await page.locator('fieldset[disabled]').waitFor({state:'detached'})
  }catch(e){falhas.push(`${modulo} · ${oque}: ${e.message.split('\n')[0]} ${(await page.locator('.modulo [role=alert],.modulo .erro').allInnerTexts()).join(' | ').slice(0,200)}`);onde=''}
 }
 for(const f of falhas)console.log('  '+f)
 assert.equal(falhas.length,0);console.log(feitos+' operações aceitas pela tela');await done('gravar131')
}finally{await browser.close()}
