// Etapas 101 e 102 · conexão, recebimento, problema, item e mudança pela tela.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
const s='Tela '+Date.now().toString(36).slice(-6)
const card=t=>page.locator('section.evo article').filter({hasText:t}).first()
const idle=()=>page.locator('fieldset[disabled]').waitFor({state:'detached'})
try{
 await open('Davi','Incidentes e problemas')
 await use('Conexões GLPI','Nova conexão',[['Nome',s],['Endereço','contrato local']])
 const k=card(s);await k.getByRole('button',{name:'Testar sem escrita'}).click();await k.getByText('Testada',{exact:false}).waitFor()
 for(const [t,a,b] of [['entidade','Matriz','Aurora'],['usuário','lia.ficticia','Lia']])await use(k,'Mapear '+t,[['No GLPI',{label:a}],['No ForgeIA',b]])
 await k.getByRole('button',{name:'Ativar'}).click();await k.getByRole('button',{name:'Sincronizar'}).waitFor()
 await use('Ensaio do GLPI','Executar no servidor de contrato',[['Ação','novo chamado'],['Texto','Pedido travado '+s]])
 await k.getByRole('button',{name:'Sincronizar'}).click();await page.getByRole('status').getByText('novos').waitFor()
 await page.screenshot({path:'.local/tmp/tela101a.png',fullPage:true})
 await sizes('tela101')
 await open('Davi','Prazos, serviços e mudanças');await box('Mudanças')
 await page.screenshot({path:'.local/tmp/tela102a.png'});await sizes('tela102')
 await box('Acordos e calendários');await sizes('tela102b')
 await done('tela101')
}finally{await browser.close()}
