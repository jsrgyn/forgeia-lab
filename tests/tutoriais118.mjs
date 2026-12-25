// Etapa 118 · percorre os tutoriais 7 a 17 pela tela, com os mesmos menus, campos e botões do texto.
// Uso: node tests/tutoriais118.mjs [7 8 ...]   (portal da simulação aberto em 127.0.0.1:4232)
import {start} from './ui.mjs'
import {readFileSync} from 'node:fs'
const {browser,page,open,box,use,done,assert}=await start(),n=Date.now().toString(36).slice(-5),pick=process.argv.slice(2)
const card=t=>page.locator('section.evo article').filter({hasText:t}).first(),result=page.getByRole('status',{name:'Resultado'})
const idle=()=>page.locator('fieldset[disabled]').first().waitFor({state:'detached'}),shut=()=>page.getByRole('button',{name:'Fechar resultado'}).click({timeout:800}).catch(()=>{})
const press=async(where,name)=>{await where.getByRole('button',{name:new RegExp('^'+name)}).first().click();await idle()}
const file=async f=>{const w=page.waitForEvent('download');await f();return readFileSync(await(await w).path())}
const T={
 async 7(){
  const A='Produto e planejamento',p='Primeiro projeto '+n
  await open('Lia',A)
  await use('Novo plano','Criar plano',[['Nome',p],['Início','2027-02-01'],['Limite em andamento','1']])
  await page.getByText(new RegExp('^'+p+' · mova')).waitFor()
  await use('Backlog e roadmap','Salvar item',[['Número','0'],['Tipo','Requisito'],['Título','Avisar entrega'],['Critérios','Aviso em até um minuto']])
  await use('Backlog e roadmap','Dividir requisito em tarefas',[['Número do requisito','1'],['Uma tarefa','Criar aviso | 3 | Rui\nTestar aviso | 2 | Carla | 1\nPublicar guia | 1 | Lia | 1']])
  const kb=page.getByRole('region',{name:'Quadro Kanban'})
  await kb.getByRole('button',{name:'Mover 2 · Criar aviso para Em andamento'}).click();await idle()
  await kb.getByRole('button',{name:'Mover 3 · Testar aviso para Em andamento'}).click();await page.getByRole('alert').getByText(/Limite de 1/).waitFor()
  await use('Linha de base','Gravar linha de base',[['Motivo','Início do projeto']])
  const x=await file(()=>use('Linha de base','Exportar plano',[['Formato','XML']]));assert.ok(x.toString().includes('Avisar entrega'))
 },
 async 8(){
  const C='Integração e entrega contínuas',P='Pipelines',E='Ambientes temporários',p='Frete '+n
  await open('Rui',C);await use('Projetos','Cadastrar projeto',[['Nome',p]])
  await open('Rui',P);await use('Novo pipeline','Criar a partir de Integração por commit e PR',[['Projeto',{label:p}]]);await card(p).getByText('Rascunho').first().waitFor()
  await open('Carla',P);await press(card(p),'Publicar');await card(p).getByText('Publicado').waitFor()
  await open('Rui',C);await use('Projetos','Simular commit ou PR',[['Projeto',{label:p}],['Evento','pr'],['Ramificação','feature/frete']])
  const run=page.getByRole('article',{name:new RegExp(p+' · pr em feature/frete')});await run.getByText('Aguardando aprovação').waitFor();await press(run,'Ver detalhes e logs');await result.getByText(/test_/).first().waitFor()
  await open('Carla',C);await use(run,'Decidir promoção',[['Decisão','aprovar'],['Motivo','Testes e cobertura conferidos']]);await run.getByText('Pacote aprovado').waitFor()
  await open('Rui',E);await box('Solicitar');const f=page.getByRole('form',{name:'Solicitar ambiente'}),o=f.getByLabel('Revisão');if(!await o.isVisible())await page.locator('summary').getByText('Solicitar ambiente',{exact:true}).click()
  await use('Solicitar','Solicitar ambiente',[['Revisão',await o.locator('option').filter({hasText:p}).first().getAttribute('value')]])
  const env=page.getByRole('article',{name:/feature-frete-/}).first();await env.getByText('Solicitado').waitFor();await press(env,'Encerrar');await env.getByText('Cancelado').waitFor()
 },
 async 9(){
  const A='Incidentes e problemas',k='GLPI ensaio '+n,s='Impressão travada '+n
  await open('Davi',A);await use('Conexões GLPI','Nova conexão',[['Nome',k],['Endereço','contrato local'],['consultar',true],['acompanhar',true],['comentar',true]])
  await press(card(k),'Testar sem escrita');await card(k).getByText('Testada',{exact:false}).waitFor()
  for(const [t,a,b] of [['entidade','Matriz','Aurora'],['usuário','lia.ficticia','Lia']])await use(card(k),'Mapear '+t,[['No GLPI',{label:a}],['No ForgeIA',b]])
  await press(card(k),'Ativar');await use('Ensaio do GLPI','Executar no servidor de contrato',[['Ação','novo chamado'],['Texto',s]]);await shut()
  await press(card(k),'Sincronizar');await result.getByText('novos').waitFor();await shut()
  await open('Davi','Central de atendimento');await box('Chamados');await use(card(s),'Registrar diagnóstico',[['O que foi conferido','Fila de impressão parada']])
  await use(card(s),'Resolver',[['Solução','Fila reiniciada pelo atendente']]);await card(s).getByText('Resolvido').first().waitFor()
  await open('Davi',A);const f=page.getByRole('form',{name:'Comentar',exact:true});await box('Ferramentas do chamado');await page.locator('summary').getByText('Comentar',{exact:true}).click()
  const v=async(l,t)=>f.getByLabel(l).selectOption(await f.getByLabel(l).locator('option').filter({hasText:t}).first().getAttribute('value'));await v('Conexão',k);await v('Chamado',s);await f.getByLabel('Visibilidade').selectOption('Pública');await f.getByLabel('Texto').fill('Pode imprimir novamente');await f.locator('button').last().click();await idle()
  await shut();await box('Conexões GLPI');await press(card(k),'Enviar pendentes');await shut();await press(card(k),'Desativar');await card(k).getByText(/Inativa/).waitFor()
  await open('Lia','Portal do solicitante');await box('Minhas solicitações');const mine=page.locator('section.evo article').filter({hasText:s}).last();await mine.getByText(/Fila reiniciada pelo atendente/).first().waitFor();await mine.getByText(/Pode imprimir novamente/).first().waitFor();assert.ok(!/Fila de impressão parada/.test(await mine.innerText()))
 },
 async 10(){
  const A='Engenharia de prompts',p='Recepção '+n;await open('Lia',A)
  const s=await page.locator('section.evo select[name=suite] option').last().getAttribute('value')
  await use('Prompts','Criar prompt',[['Nome',p],['Finalidade','Responder dúvidas da recepção'],['Suíte de avaliação',s]]);await use(card(p),'Nova versão');await card(p).getByRole('cell',{name:'Em revisão'}).waitFor()
  await open('Rui',A);await use(card(p),'Revisar versão',[['Versão',{index:1}],['Decisão','aprovar'],['Comentário','Texto claro']])
  await use(card(p),'Avaliar com a suíte',[['Versão',{index:1}]]);await result.getByText(/^aprovado$/).first().waitFor();await shut()
  await use(card(p),'Promover',[['Versão',{index:1}],['Ambiente','laboratório']]);await shut()
  await open('Lia',A);await use(card(p),'Nova versão',[['Texto','Responda sempre, de forma objetiva. Cite a fonte. Aponte divergência.']]);await card(p).getByRole('cell',{name:'Em revisão'}).waitFor()
  await open('Rui',A);await use(card(p),'Revisar versão',[['Versão',{index:1}],['Decisão','aprovar'],['Comentário','Parece bom']]);const last=async()=>{const e=card(p).getByRole('form',{name:'Avaliar com a suíte'}).getByLabel('Versão').locator('option');const L=await e.allTextContents(),V=await e.evaluateAll(a=>a.map(x=>x.value));const i=L.findIndex(t=>/^v?\s*2\b|vers[ãa]o 2/i.test(t.trim()));if(i<0)throw Error('opções: '+L.join('|'));return V[i]}
  const v2=await last();await use(card(p),'Avaliar com a suíte',[['Versão',v2]]);await result.getByText(/^reprovado$/).first().waitFor();await shut()
  await use(card(p),'Promover',[['Versão',v2],['Ambiente','laboratório']]);await page.getByRole('alert').getByText(/Reprovado/i).first().waitFor()
  await use(card(p),'Ver por que está bloqueada',[['Versão',v2]]);await result.getByText('Situacao').waitFor()
 },
 async 16(){
  const A='Relatórios e painéis',r='Chamados '+n,c=()=>page.locator('section.evo article').filter({has:page.locator('h4',{hasText:r})}).first()
  await open('Lia',A);const s=await box('Construtor');await s.getByLabel('Título do relatório').fill(r);await s.getByLabel('Fonte').selectOption({label:'Chamados'});await s.getByRole('button',{name:'Incluir grupo'}).click();await s.getByLabel('Grupo 1').selectOption('prioridade')
  await s.getByRole('button',{name:'Ver prévia'}).click();await result.getByText('Quantidade').first().waitFor();await s.getByRole('button',{name:'Gravar relatório'}).click();await box('Relatórios');await c().waitFor();await idle();await press(c(),'Enviar para revisão');await c().getByText('Em revisão').waitFor()
  await open('Carla',A);await box('Relatórios');await use(c(),'Revisar',[['Decisão','aprovar'],['Motivo','Totais conferidos']]);await c().getByText('Aprovada').waitFor()
  await open('Ana',A);await box('Relatórios');await press(c(),'Publicar');await c().getByText('Publicada:').waitFor();const pdf=await file(()=>use(c(),'Exportar',[['Formato','PDF']]));assert.equal(pdf.subarray(0,5).toString(),'%PDF-');await shut()
  const m=await box('Novo painel');await m.getByLabel('Nome do painel').fill('Painel '+n);await m.getByLabel(new RegExp(r)).first().check();await m.getByRole('button',{name:'Criar painel'}).click();await page.locator('.painel h3',{hasText:n}).waitFor();await idle()
  await page.locator('.painel').getByRole('button',{name:'Modo TV'}).click();await page.locator('.painel[data-tv]').waitFor();await page.keyboard.press('Escape');await page.locator('.painel[data-tv]').waitFor({state:'detached'})
 },
 async 11(){ // depois de: sh tests/suite.sh fluxoA117 fluxoD117
  const P='Publicações',A='Engenharia de prompts',O='Observabilidade de IA'
  await open('Rui',A);const c=page.locator('section.evo article').filter({hasText:'Clínica '}).first();await use(c,'Ver por que está bloqueada',[['Versão',{index:1}]]);await result.getByText('Situacao').waitFor();await shut()
  await open('Davi',P);const s=await box('Mudanças de IA'),r=s.getByRole('article',{name:/^clinica-/}).last();await r.getByText(/efeito\(s\) recusado/).waitFor();await r.getByText('revertido').waitFor()
  await page.locator('section.evo article').filter({hasText:'Retorno:'}).filter({hasText:/1\.1\.0/}).first().waitFor({state:'attached'})
  await open('Rui',O);await press(page.locator('section.evo article').filter({has:page.locator('.cascata')}).first(),'Ver detalhes');const id=(await result.innerText()).match(/\b[a-f0-9]{32}\b/)[0];await shut();await use('Seguir uma história','Seguir',[['Identificador',id]]);await result.waitFor()
 },
 async 12(){
  const A='Observabilidade de IA';await open('Davi',A);await use('Conectores e política','Coletor de ensaio',[['Modo','disponível']]);await shut()
  for(const [t,k] of [['OTLP','OTel'],['Langfuse','Langfuse'],['Arize Phoenix','Phoenix'],['LangSmith','LangSmith']]){
   const d=k+' '+n;await use('Conectores e política','Cadastrar destino',[['Nome',d],['Tipo',t],['Endereço','coletor local'],['Região','local'],['ensaio',true]]);await shut();await press(card(d),'Testar com dado sintético');await idle();await shut();await press(card(d),'Ativar');await card(d).getByText('Ativo',{exact:true}).waitFor()
  }
  await open('Rui',A);await use('Traces','Fazer pergunta de ensaio',[['Pergunta','Qual o prazo de troca?']]);await shut()
  await open('Davi',A);await use('Conectores e política','Coletor de ensaio',[['Modo','indisponível']]);await shut();await use('Traces','Fazer pergunta de ensaio',[['Pergunta','Qual o prazo de troca?']]);await result.getByText('200').first().waitFor();await shut();await use('Conectores e política','Coletor de ensaio',[['Modo','disponível']]);await shut();for(const k of ['OTel','Langfuse','Phoenix','LangSmith']){await press(card(k+' '+n),'Desativar');await card(k+' '+n).getByText('Desativado').waitFor()}
 },
 async 13(){
  const A='Avaliações de IA';await open('Carla',A);await use('Execuções','Executar suíte',[['Suíte',{index:1}]]);await result.getByText(/^(aprovado|reprovado)$/).first().waitFor();await shut()
  const r=JSON.parse((await file(()=>page.getByRole('button',{name:/^Exportar para Ragas/}).first().click())).toString());console.log('  ragas:',Object.keys(Array.isArray(r)?r[0]:r).join(','));await shut()
  await box('Casos de ouro');const p=(await file(()=>page.getByRole('button',{name:/^Exportar para Promptfoo/}).first().click())).toString();console.log('  promptfoo:',p.slice(0,90).replace(/\s+/g,' '))
 },
 async 14(){
  const A='Custos e orçamento',O='Observabilidade de IA',a='Recepção '+n;await open('Davi',A);await use('Limites','Definir limite',[['Alcance','Agente'],['Nome',a],['Período','total'],['Chamadas','2']]);await shut();await card(a).waitFor()
  await open('Lia',O);for(let i=0;i<3;i++){await use('Traces','Fazer pergunta de ensaio',[['Pergunta','Qual o prazo de troca?'],['Agente',a]]);if(i===2)await result.getByText('402').first().waitFor();await shut()}
  await open('Davi',A);await box('Limites');await press(card(a),'Encerrar limite')
  await use('Cache de respostas','Definir cache',[['Ligado',true],['Validade','60']]);await shut();await card('acerto(s)').getByText('Ligado').waitFor();await use('Cache de respostas','Definir cache',[['Ligado',false]]);await shut();await use('Cache de respostas','Expurgar cache');await shut()
 },
 async 17(){
  const A='Infraestrutura';await open('Rui',A);await use('Escolha de hospedagem','Recomendar',[['Classe dos dados','Interna']]);await result.getByText(/Docker Compose/).first().waitFor()
 },
 async 15(){
  const A='Segurança e privacidade',M='Memória e provas',v='Tradutor fictício '+n,g='clínica '+n
  await open('Lia',A);const f='Fornecedores e saída de dados';await use(f,'Testar uma saída',[['Destino',v],['Finalidade','integração'],['Classe','Pública'],['Conteúdo','Texto de ensaio']]);await page.getByText(/não aprovado|sem aprovação|bloquead/i).first().waitFor();await shut()
  await use(f,'Propor fornecedor',[['Nome do destino',v],['integração',true],['Classe máxima','Pública'],['Termos','Termo fictício 1.0'],['Uso para treinamento','não usa'],['Retenção','nenhuma'],['Suboperadores','nenhum'],['Região','Brasil'],['Salvaguardas','Cifra em trânsito'],['Validade','2027-12-31'],['Responsável','Ana'],['Evidência','Checklist fictício']]);await shut()
  await open('Ana',A);await box(f);await use(card(v),'Decidir',[['Decisão','aprovar'],['Motivo','Termos lidos']]);await shut();await use(card(v),'Decidir',[['Decisão','revogar'],['Motivo','Fim do ensaio']]);await shut()
  await open('Davi',M);await use('Resposta com prova','Definir regime',[['Assunto regulado',g],['Guardar o trecho citado',true]]);await shut()
  await open('Lia',M);await use('Resposta com prova','Perguntar',[['Assunto regulado',g],['Pergunta','Qual o ramal do almoxarifado '+n+'?']]);await result.waitFor();console.log('  prova:',(await result.innerText()).slice(0,200).replace(/\s+/g,' '));assert.match(await result.innerText(),/Bloqueada/);await shut()
  await open('Rui',M);await use('Manuais e revisões','Nova revisão',[['Código','radio-'+n],['Título','Radiografias '+n],['Texto','# Guarda\nA radiografia '+n+' é guardada por dez anos.']]);await shut()
  await open('Carla',M);await box('Manuais e revisões');await use(card('Radiografias '+n),'Revisar',[['Decisão','aprovar']]);await shut()
  await open('Lia',M);await use('Resposta com prova','Perguntar',[['Assunto regulado',g],['Pergunta','Por quantos anos a radiografia '+n+' é guardada?']]);await result.getByText(/dez anos/).first().waitFor();await shut()
  await use(page.getByRole('article',{name:/^Prova /}).filter({hasText:'radio-'+n}).first(),'Reabrir prova');await result.waitFor();console.log('  reaberta:',(await result.innerText()).slice(0,160).replace(/\s+/g,' '));await shut()
  await open('Davi',M);await use('Resposta com prova','Definir regime',[['Assunto regulado',g],['Ativo',false]])
 },
}
for(const k of pick.length?pick:Object.keys(T))try{await T[k]();await shut();console.log('tutorial '+k+' OK')}catch(e){console.log('tutorial '+k+' FALHA',await page.getByRole('alert').allTextContents(),String(e).slice(0,600),(e.stack||'').match(/tutoriais118.mjs:\d+/)?.[0]);await page.screenshot({path:`.local/tmp/tutorial${k}.png`,fullPage:true});process.exitCode=1}
try{if(!process.exitCode)await done('tutoriais118')}finally{await browser.close()}
