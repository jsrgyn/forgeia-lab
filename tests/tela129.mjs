// Menu por categoria na simulação: cabe na tela, abas, endereço antigo, busca por tarefa, lista por natureza e prévia do perfil.
import {abrir,acessivel,start,sobra,vai} from './ui.mjs'
const {browser,page,open,sizes,done,assert}=await start()
const caminho=()=>new URL(page.url()).pathname+new URL(page.url()).search,titulo=t=>page.getByRole('heading',{level:1,name:t,exact:true}).waitFor()
try{
 await open('Ana','Estrutura').catch(()=>{});await titulo('Fábrica, escritórios e setores');assert.equal(caminho(),'/cadastros/estrutura')
 // 1 · Recolhido, o menu inteiro do administrador cabe em 1280×850.
 await page.getByRole('link',{name:'Início',exact:true}).first().click();await titulo('Início');const menu=page.getByRole('navigation',{name:'Menu principal'})
 const folga=await menu.evaluate(e=>[e.scrollHeight-e.clientHeight,e.querySelectorAll('ul').length]);assert.deepEqual(folga,[0,0])
 // 2 · Categoria, tela e aba: no máximo três cliques, contando com o teclado também.
 for(const [cat,tela,aba,url] of [['Conhecimento','Bases de conhecimento','Ligar a agentes','/conhecimento/bases?aba=ligar-a-agentes'],['Cadastros da fábrica','Usuários','','/cadastros/usuarios'],['Produção por área','Kits','Marketing','/producao/kits?aba=marketing'],['Engenharia','Integração e entrega','Publicações','/engenharia/entrega?aba=publicacoes']]){
  await vai(page,'/');await titulo('Início');const c=menu.getByRole('button',{name:cat,exact:true});await c.focus();await page.keyboard.press('Enter');await menu.getByRole('link',{name:tela,exact:true}).click();await titulo(tela);if(aba)await page.getByRole('navigation',{name:'Partes de '+tela}).getByRole('link',{name:aba,exact:true}).click()
  await page.waitForFunction(u=>location.pathname+location.search===u,url);await page.reload();await titulo(tela);if(aba)await page.getByRole('navigation',{name:'Partes de '+tela}).locator('[aria-current=page]',{hasText:aba}).waitFor();await c.waitFor();await c.click()
 }
 // 3 · Endereço de antes leva ao mesmo assunto; o nome de antes continua na busca.
 for(const [de,para,nome] of [['/conhecimento/conhecimento-e-rag','/conhecimento/bases?aba=ligar-a-agentes','Conhecimento e RAG'],['/cadastros/pessoas-e-agentes','/cadastros/agentes','Pessoas e agentes'],['/trabalho/minha-fila','/trabalho/atividades','Minha fila']]){
  await page.goto(new URL(page.url()).origin+de);await page.waitForFunction(u=>location.pathname+location.search===u,para);await vai(page,'/');await abrir(page,nome);assert.equal(caminho(),para)}
 await page.getByRole('combobox',{name:'Buscar telas'}).fill('ligar um manual a um agente');await page.getByRole('option').first().waitFor();await page.keyboard.press('Enter');await page.waitForFunction(()=>location.pathname==='/conhecimento/bases')
 // 4 · Todas as telas, por natureza.
 await vai(page,'/sistema/padroes?aba=todas-as-telas');await page.locator('.tabela tbody tr').first().waitFor();await sizes('tela129-telas');assert.deepEqual(await acessivel(page),[])
 await page.getByLabel('Natureza',{exact:true}).selectOption('Somente leitura');await page.waitForFunction(()=>{const l=[...document.querySelectorAll('td[data-nome=Natureza]')];return l.length&&l.every(e=>e.textContent==='Somente leitura')});await page.getByLabel('Buscar por nome ou assunto').fill('auditoria');await page.getByText('1–1 de 1 tela').waitFor();await page.getByRole('link',{name:'Trilha de registros',exact:true}).last().click();await titulo('Trilha de registros')
 await vai(page,'/sistema/padroes');await page.getByText('Perfis prontos ·',{exact:false}).waitFor();await page.getByText('Etapas de uma demanda ·',{exact:false}).click();await page.getByText('Aprovar: Produto, vai para Viabilidade',{exact:false}).waitFor();await sizes('tela129-padroes');assert.deepEqual(await acessivel(page),[])
 // 5 · Prévia do perfil com os nomes do menu.
 await vai(page,'/cadastros/perfis');await titulo('Perfis e permissões');await page.getByRole('button',{name:/^Auditor/}).first().click();await page.getByRole('button',{name:'Ver como este perfil'}).click();await page.getByText('Nenhuma tela com gravação').waitFor();await page.getByText('Trilha de registros',{exact:false}).first().waitFor();await sizes('tela129-previa')
 // 6 · Quem não administra não vê cadastro da instância.
 await open('Davi','Execução durável');await page.getByRole('combobox',{name:'Buscar telas'}).fill('padrões da plataforma');assert.equal(await page.locator('[data-nome="Padrões"]').count(),0);assert.ok(await sobra(page)<=0)
 await done('tela129')
}catch(e){await page.screenshot({path:'.local/tmp/tela129-erro.png'});throw e}finally{await browser.close()}
