// Roteiros de tela do ensaio completo, usados por tests/tela141.mjs. Cada passo é o que uma pessoa faria pela tela; o banco só confere.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {acaoDaTela,acessivel,sobra,vai} from './ui.mjs'
const PASS='Barco azul no cais',DEM='demanda-D01',HOJE=/\/([0-9a-f-]{36})/
const senha=l=>PASS+' '+l
export const GENTE=[['Íris Paz','iris','Autoria',['Operador','Curador de conhecimento']],['Noé Lima','noe','Engenharia',['Operador','Curador de conhecimento']],['Nair Luz','nair','QA',['Operador','Curador de conhecimento']],['Gil Costa','gil','Operações',['Operador']],['Ada Reis','ada','Produto',['Responsável por setor']],['Mila Sol','mila','Nenhuma',['Monitor da fábrica']]]
const ok=t=>console.log(t+': OK')
const situacao=I=>I.sql("select event->>'state' from demand_events where code='D01' order by version desc limit 1")
async function lugar(M,tipo,nome,pai){await M.vai('/cadastros/estrutura/novo?tipo='+tipo);await M.title(tipo==='Unidade'?'Novo escritório':'Novo setor');if(pai)await M.pick('Fica em',pai+' · Escritório');await M.fill('Nome',nome);await M.pick('Responsável','Marta Reis');await M.press('Criar');await M.title(nome)}
async function decide(W,id,nome,texto){await W.vai('/trabalho/atividades/'+id);await W.ficha.locator('h2').first().waitFor();await W.press(nome,W.ficha);const f=W.ficha.locator('form');await f.waitFor();await f.locator('textarea').first().fill(texto);await W.press('Confirmar · '+nome,f);await f.waitFor({state:'detached'})}
export async function abrePessoa(M,nome){await M.vai('/cadastros/usuarios');await M.fill('Buscar por nome, login ou e-mail',nome);await M.page.getByRole('link',{name:nome,exact:true}).click();await M.title(nome)}
// Formulário dos módulos: abre a operação pelo título, preenche e confere a resposta.
async function modulo(W,onde,nome,campos,arquivo){
 const caixa=onde.locator('details').filter({has:W.page.locator(':scope>summary',{hasText:nome})}).last();if(!await caixa.evaluate(e=>e.open))await caixa.locator(':scope>summary').click();const f=caixa.getByRole('form',{name:nome})
 for(const [l,v] of campos){const c=f.getByLabel(l,{exact:true});(await c.evaluate(e=>e.tagName))==='SELECT'?await c.selectOption({label:v}).catch(()=>c.selectOption(v)):await c.fill(v)}
 if(arquivo)await f.locator('input[type=file]').setInputFiles(arquivo)
 const [r]=await Promise.all([W.page.waitForResponse(r=>/\/api\/(admin|evo)\//.test(r.url())&&JSON.parse(r.request().postData()||'{}').op!=='modules'),f.getByRole('button',{name:nome,exact:true}).click()]);assert.equal(r.status(),200,nome+': '+await r.text());await W.page.waitForTimeout(500)
}
async function regras(W,N){
 for(let i=0;i<6;i++){await W.vai('/inicio/roteiro');await W.page.locator('.andamento').waitFor();await W.page.locator('.roteiro > [data-passo=regras]').getByRole('button',{name:'Escrever regras'}).click();await W.title('Primeira versão de uma regra');const v=await W.page.getByLabel('Regra',{exact:true}).inputValue();await W.fill('Conteúdo',{metamodelo:'pedido',fisico:'item.id → pedido.id'}[v]||'Responder em português');await W.press('Enviar para aprovação');await W.page.getByText('Espera outra pessoa com a função Engenharia ou QA.').waitFor()}
 await N.vai('/conhecimento/regras')
 for(let i=0;i<6;i++){await N.page.getByLabel('Situação',{exact:true}).selectOption('Espera aprovação');await N.page.getByText(new RegExp(`de ${6-i} regras?$`)).first().waitFor();await N.page.locator('.tabela tbody tr').first().getByRole('link').click();await N.press('Aprovar');await N.fill('Motivo da aprovação','Conferido',N.dlg);await N.press('Aprovar',N.dlg);await N.page.getByText('Versão aprovada e em vigor.').waitFor();await N.press('Fechar registro');await N.ficha.waitFor({state:'detached'})}
}
async function base(O){
 await O.vai('/conhecimento/bases');await O.press('Nova base');await O.fill('Nome','manual-das-mudas');await O.fill('O que esta base contém','Prazos das mudas.');await O.press('Criar base');await O.title('manual-das-mudas');await O.aba('Conteúdo');await O.press('Incluir arquivo ou texto');await O.fill('Título','Prazo das mudas');await O.fill('Ou cole o texto','O prazo de revisão das mudas é de quarenta dias.');await O.page.getByLabel('Tenho autorização para usar este material').check();await O.press('Incluir e indexar');await O.ficha.locator('.registro-topo .selo').getByText('Ativa',{exact:true}).waitFor({timeout:60000})
}
async function agente(M,nome,prof,{setor,resp,orq,base,doc,ferr}){
 const p=M.page,vai=async t=>{await M.press('Salvar e continuar',M.ficha);await M.title(t)}
 await M.vai('/cadastros/agentes/novo');await M.ficha.locator('h2').first().waitFor()
 if(!prof){await M.press('Criar orquestrador');await M.title('Novo orquestrador')}
 await M.fill('Nome',nome,M.ficha);if(prof){await M.fill('Profissão',prof[0],M.ficha);await p.getByRole('option',{name:prof[1]}).first().click()}
 await vai('Onde trabalha');await M.marca('Setor',setor);await vai('A quem responde');if(orq)await M.marca('Orquestrador ou líder',orq);await M.marca('Responsável',resp)
 await vai('O que sabe');for(const x of [base,doc].filter(Boolean))await M.ficha.getByLabel(new RegExp(x)).first().check();await vai('O que usa');if(ferr)await M.ficha.getByLabel(new RegExp(ferr)).first().check()
 await vai('Como age');await M.fill('O que não pode fazer','Não envia nada para fora');await M.press('Salvar e continuar',M.ficha);await M.press('Fazer o exercício');await p.getByText('Pronto para ativar.').waitFor();await M.press('Ativar')
 if(prof)await M.selo('Ativo');else await p.getByText(nome+' já está escolhido.').waitFor()
}

// Volta às pessoas de um ensaio já feito, para repetir só uma parte. A senha pode ser a primeira ou a trocada.
export async function volta(I,B,S){
 await Promise.all([['marta',PASS,'Farol aceso na ilha'],...GENTE.map(g=>[g[1],senha(g[1]),'Vento leve na varanda'])].map(async([l,...ps])=>{const W=S[l]=await B.janela(l);for(const p of ps){await W.entra(l,p);if(await Promise.race([W.page.locator('#rolagem').waitFor().then(()=>true),W.page.getByText('Login ou senha não conferem.').waitFor().then(()=>false)]))break}}))
 S.arquivo='/trabalho/arquivos/'+I.sql("select id from files order by criado limit 1");S.agente=I.sql("select info->'item'->>'id' from admin_log where info->'item'->>'name'='Analista da horta' limit 1")
}

// 1 · Do convite à entrega aprovada, baixada e inspecionada.
export async function entrega(I,B,S){
 assert.equal(I.sql('select count(*) from people'),'0','a instância precisa estar vazia')
 const M=S.marta=await B.janela('marta'),prov={};await M.vai('/')
 await M.title('Primeiro acesso',1);for(const [l,v] of [['Convite',I.convite()],['Nome completo','Marta Reis'],['E-mail','marta@example.invalid'],['Login','marta'],['Senha',PASS],['Repita a senha',PASS]])await M.fill(l,v)
 await M.page.getByLabel('Repita a senha',{exact:true}).press('Enter');await M.title('Boas-vindas, Marta',1);await M.fill('Nome da fábrica','Fábrica Horta Clara');await M.page.getByLabel('Sua função no processo').selectOption('Produto');await M.press('Criar a primeira fábrica');await M.title('Início',1);ok('Convite, dono e fábrica')
 for(const x of [['Unidade','Centro'],['Unidade','Remoto'],['Setor','Mudas','Centro'],['Setor','Compras','Centro'],['Setor','Entregas','Remoto']])await lugar(M,...x);ok('Dois escritórios e três setores')
 for(const [nome,login,funcao,perfis] of GENTE){
  await M.vai('/cadastros/usuarios');await M.press('Novo usuário');await M.title('Novo usuário');await M.fill('Nome completo',nome);await M.fill('E-mail',login+'@example.invalid');await M.fill('Login',login);await M.pick('Função no processo',funcao)
  for(const p of perfis)await M.page.getByLabel(p,{exact:true}).check();if(login==='ada')await M.page.getByLabel('Mudas',{exact:true}).check()
  await M.press('Criar usuário');prov[login]=await M.page.locator('.segredo code').textContent();await M.press('Já entreguei')
 }
 await Promise.all(GENTE.map(async([,l])=>{S[l]=await B.janela(l);await S[l].estreia(l,prov[l],senha(l))}));ok('Seis usuários com senha provisória trocada')
 const {iris,noe,nair,gil,ada}=S
 await Promise.all([regras(iris,nair),base(noe)]);ok('Seis regras aprovadas e base ativa')
 // Ferramenta: quem cadastra não revisa, e quem não é de Engenharia vê o motivo antes de tentar.
 await iris.vai('/cadastros/ferramentas');await iris.press('Nova ferramenta');await iris.marca('O que ela executa','Consultar catálogo');await iris.fill('Nome','Consultar catálogo da horta');await iris.fill('O que faz, em suas palavras','Procura itens publicados pelo começo do nome.');await iris.press('Salvar rascunho');await iris.selo('Rascunho');await iris.faz('Conferir');await iris.selo('Validado')
 const ferr=new URL(iris.page.url()).pathname;await nair.vai(ferr);await nair.ficha.getByText('a revisão é de quem tem a função Engenharia nesta fábrica.',{exact:false}).waitFor();assert.ok(await nair.ficha.getByRole('button',{name:'Aprovar revisão'}).isDisabled())
 await noe.vai(ferr);await noe.faz('Aprovar revisão');await noe.selo('Revisado');await iris.page.reload();await iris.faz('Publicar');await iris.selo('Publicado')
 await iris.vai('/conhecimento/documentos');await iris.page.getByLabel('Identificador').fill('guia-da-horta');await iris.page.getByLabel('Título editorial').fill('Guia da horta');await iris.page.locator('.cm-content:visible').fill('# Guia da horta\n\nA rega é feita pela manhã.');await iris.press('Enviar para revisão');await iris.page.getByRole('button',{name:/^Guia da horta/}).first().waitFor()
 await nair.vai('/conhecimento/documentos');await nair.page.getByRole('button',{name:/^Guia da horta/}).first().click();await nair.press('Aprovar e publicar');await nair.page.getByRole('button',{name:'Arquivar',exact:true}).first().waitFor();ok('Ferramenta e documento publicados')
 await agente(M,'Orquestrador da horta',null,{setor:'Mudas',resp:'Noé Lima'})
 const orq='Orquestrador da horta';await agente(M,'Analista da horta',['analista de req',/^Analista de requisitos/],{setor:'Mudas',resp:'Íris Paz',orq,base:'manual-das-mudas',doc:'Guia da horta',ferr:'Consultar'})
 await agente(M,'Redatora da horta',['redator',/^Redator técnico/],{setor:'Compras',resp:'Noé Lima',orq});await agente(M,'Testador da horta',['testador',/^Testador de software/],{setor:'Entregas',resp:'Nair Luz',orq});assert.equal(I.sql('select count(*) from agent_nodes'),'4');ok('Orquestrador e três agentes ativos')
 // A base só chega ao agente quando quem cuida dela pede e outra pessoa aprova.
 await noe.vai('/conhecimento/bases/manual-das-mudas?ver=usa');await noe.press('Ligar a quem vai usar',noe.ficha);const lig=noe.ficha.getByRole('form').first();await noe.marca('Qual','Analista da horta',lig);await noe.fill('Motivo','Responder o prazo das mudas',lig);await noe.press('Pedir ligação',lig);await noe.page.locator('.soltos li').getByText('Espera aprovação').waitFor()
 await nair.vai('/conhecimento/bases?aba=quem-usa');await nair.page.locator('.tabela tbody tr').first().getByRole('link').first().click();await nair.faz('Aprovar ligação');await nair.selo('Em vigor')
 const p=M.page;await M.vai('/processos/modelos?aba=processos');await M.press('Novo processo');await M.title('Novo processo');await M.fill('Nome do processo','Atender pedido');await p.getByLabel('Nome da etapa').fill('Triagem do pedido');await p.getByLabel('Quem decide').selectOption({index:1});await M.press('Incluir etapa');const dois=p.getByRole('group',{name:/^Etapa 2/}).first();await dois.getByLabel('Tipo').selectOption({index:1});await dois.getByLabel('Quem decide').selectOption({index:1});await M.press('Salvar rascunho');for(const n of ['Conferir','Publicar','Ativar'])await M.faz(n,p);ok('Base ligada e processo ativo')
 // Demanda sem regra: o agente pergunta, a pessoa responde e ele refaz.
 await iris.vai('/trabalho/demandas');await iris.press('Nova demanda');await iris.title('Nova demanda');for(const [l,v] of [['Problema','Prazo de revisão das mudas é desconhecido'],['Objetivo','Informar o prazo de revisão das mudas'],['Quem usa','Atendimento'],['Passo a passo','Abrir a lista de mudas'],['Referências','M-01'],['Motivo','Primeiro pedido'],['Evidência','Conversa com o atendimento']])await iris.fill(l,v,iris.ficha)
 await iris.fill('Responsável','íris',iris.ficha);await iris.page.locator('.achados [role=option]').first().click();assert.equal(await iris.ficha.getByLabel('Código',{exact:true}).inputValue(),'D01');await iris.press('Criar demanda',iris.ficha);await iris.selo('Bloqueada')
 await iris.aba('Trabalhos dos agentes');await iris.press('Solicitar · Analista',iris.ficha);await iris.ficha.getByText('O agente pergunta:').waitFor({timeout:30000});await decide(iris,'execucao-1','Responder dúvida','Informar quarenta dias corridos. Exemplo de aceite: a lista mostra 40 dias.')
 await iris.vai('/trabalho/demandas/D01?ver=trabalhos');await iris.ficha.locator('.execucao').first().waitFor();for(let i=0;i<20&&!await iris.ficha.getByText('Fontes usadas').count();i++){await iris.press('Atualizar trabalhos',iris.ficha);await iris.page.waitForTimeout(700)}
 const feito=await iris.ficha.locator('.execucao').first().innerText();for(const x of ['Analista da horta','Orquestrador da horta','Prazo das mudas','quarenta dias'])assert.ok(feito.includes(x),'falta no resultado: '+x);assert.match(feito,/Responsável\s+\p{Lu}\p{L}+ \p{Lu}\p{L}+/u,'responsável sem nome');assert.doesNotMatch(feito,/\bP[a-z]{8,}\b|prompt|sha256|[0-9a-f]{32}/i,'dado técnico no resultado');ok('Dúvida respondida e entrega do agente com fontes')
 // Quem responde por um setor só vê a demanda depois que ela é alocada ao setor.
 await ada.vai('/trabalho/atividades/'+DEM);await ada.page.getByText('Atividade não encontrada',{exact:false}).first().waitFor();await M.vai('/cadastros/estrutura');await acaoDaTela(M.page,'Alocar demanda');await M.fill('Código da demanda','D01',M.dlg);await M.marca('Lugar','Setor · Mudas',M.dlg);await M.press('Alocar',M.dlg);await M.dlg.waitFor({state:'detached'});ok('Demanda alocada ao setor')
 const passo=async(w,n,t,s)=>{await decide(w,DEM,n,t);assert.equal(situacao(I),s,n)}
 for(const x of [[iris,'Especificar','Prazo de quarenta dias corridos na lista','Especificação em revisão'],[ada,'Devolver para revisão','Falta dizer o que mostrar na lista','Devolvida'],[iris,'Retomar','Ajusto agora','Análise'],[iris,'Especificar','A lista mostra 40 dias','Especificação em revisão'],[ada,'Aprovar','Confere com a regra','Viabilidade'],[iris,'Planejar','Trocar o texto da lista','Plano em revisão'],[noe,'Aprovar','Plano aceito','Desenvolvimento'],[iris,'Programar','Texto trocado na lista','Revisão de código'],[noe,'Aprovar','Revisado','Integração'],[iris,'Integrar','Junto ao lançamento','QA']])await passo(...x);ok('Devolvida, corrigida e aprovada até a qualidade')
 // Sem prova, a aprovação de QA é recusada e a frase diz onde registrar.
 await nair.vai('/trabalho/atividades/'+DEM);await nair.press('Aprovar',nair.ficha);const qa=nair.ficha.locator('form');await qa.locator('textarea').first().fill('Testado');await nair.press('Confirmar · Aprovar',qa);await nair.ficha.getByText('Qualidade › Qualidade e evidências',{exact:false}).waitFor()
 const n=nair.page;await nair.vai('/qualidade/evidencias?aba=central-de-qualidade');await n.locator('details.bloco').first().waitFor();const tudo=n.locator('#rolagem'),cartao=n.locator('article[aria-label^="D01"]')
 await modulo(nair,tudo,'Registrar requisito',[['Código da demanda ou requisito','D01'],['Título','Prazo na lista de mudas'],['Critérios, um por linha','A lista mostra 40 dias']])
 for(const [nome,c] of [['Lista mostra 40 dias','positivo'],['Prazo vazio é recusado','negativo']])await modulo(nair,cartao,'Incluir caso',[['Critério','CA1'],['Nome igual ao do relatório',nome],['Cenário',c],['Passos','Abrir a lista'],['Resultado esperado','Como descrito']])
 const exec=n.locator('details.bloco').filter({has:n.locator(':scope>summary',{hasText:/^Execuções/})});if(!await exec.evaluate(e=>e.open))await exec.locator(':scope>summary').click()
 await modulo(nair,exec,'Importar relatório',[['Formato','junit'],['SHA','a'.repeat(40)],['Digest','sha256:'+'b'.repeat(64)],['Ambiente','Ensaio da horta']],{name:'horta.xml',mimeType:'text/xml',buffer:Buffer.from('<testsuite name="horta" tests="2"><testcase name="Lista mostra 40 dias"/><testcase name="Prazo vazio é recusado"/></testsuite>')})
 await modulo(nair,cartao,'Decidir qualidade',[['Decisão','aprovar'],['Motivo','Dois cenários conferidos']])
 for(const x of [[nair,'Aprovar','Testado','Documentação'],[iris,'Documentar','Guia atualizado','Elegível'],[gil,'Congelar','Versão fechada','Versão congelada'],[nair,'Validar','Conferido','Validação final'],[nair,'Aprovar','Validado','Autorização de implantação'],[gil,'Aprovar','Pode publicar','Publicada em laboratório']])await passo(...x);ok('Prova de qualidade, aprovação e publicação')
 // A entrega vira arquivo, é aprovada e baixada; o agente é inspecionado.
 await iris.vai('/trabalho/atividades/'+DEM+'?ver=resultado');await iris.ficha.getByRole('button',{name:/^Guardar entrega/}).first().click();const elo=iris.ficha.getByRole('link',{name:'entrega-D01-analista.md'});await elo.waitFor();S.arquivo=await elo.getAttribute('href');await elo.click();await iris.selo('Aguardando decisão');await iris.press('Aprovar',iris.ficha);const f=iris.ficha.locator('form');await f.waitFor();if(await f.locator('textarea').count())await f.locator('textarea').first().fill('Conferido');await iris.press('Confirmar · Aprovar',f);await iris.selo('Aprovado')
 const [d]=await Promise.all([iris.page.waitForEvent('download'),iris.press('Baixar',iris.ficha)]);const texto=readFileSync(await d.path(),'utf8');assert.ok(texto.includes('quarenta dias')&&texto.includes('Critério sugerido'));assert.doesNotMatch(texto,/sha256|prompt|[0-9a-f]{32}/i);ok('Arquivo aprovado e baixado')
 await M.vai('/acompanhar/agentes');await p.getByRole('link',{name:/Analista da horta/}).first().click();await M.ficha.getByText('Analista da horta').first().waitFor();S.agente=p.url().match(HOJE)?.[1];await p.waitForTimeout(500);assert.ok((await M.ficha.innerText()).length>200);await M.vai('/acompanhar/fabrica?aba=escritorio');await p.getByRole('button',{name:/Analista da horta/}).first().waitFor();ok('Agente inspecionado no monitor e no escritório')
 // O roteiro é da fábrica: quem cuida de um setor lê o mesmo andamento de quem vê tudo.
 const F=I.sql('select project from projects');for(const w of [M,ada])await w.vai('/inicio/roteiro');await ada.page.locator('.andamento').waitFor();const anda=await Promise.all([M,ada].map(async w=>(await w.api('roteiro/'+F,{op:'ver'})).corpo));assert.ok(anda[0].feitos>=8,JSON.stringify(anda[0].passos?.map(x=>[x.chave,x.situacao])||anda[0]));assert.equal(anda[1].feitos,anda[0].feitos,'o alcance mudou o andamento');ok('Roteiro de implantação com o mesmo andamento para todos')
 for(const [w,u,t] of [[M,'/','inicio'],[iris,'/trabalho/atividades/'+DEM+'?ver=resultado','resultado'],[iris,'/trabalho/demandas/D01?ver=trabalhos','trabalhos']]){await w.vai(u);await w.page.waitForTimeout(700);await w.sizes(t)}
}

// 2 · Acesso: o que cada perfil abre, o que é recusado na tela e no servidor, e a vida da senha e da sessão.
export async function acesso(I,B,S){
 const {marta:M,iris,gil,ada,mila}=S,F=I.sql('select project from projects order by 1 limit 1'),sem=async(W,u)=>{await W.vai(u);await W.page.getByRole('heading',{name:'Você não tem acesso a esta tela'}).waitFor()}
 const nega=async(W,rota,corpo,s=[403])=>{const r=await W.api(rota,corpo);assert.ok(s.includes(r.status),`${W.quem} ${rota}: ${r.status} ${JSON.stringify(r.corpo).slice(0,200)}`)}
 for(const W of [mila,gil,ada,iris]){await W.vai('/');await W.page.getByRole('heading',{level:1}).first().waitFor();await sem(W,'/cadastros/usuarios');await sem(W,'/cadastros/perfis');await nega(W,'users/lista',{});await nega(W,'users/criar',{});await nega(W,'fabricas/lista',{})}
 await mila.vai('/trabalho/nada');await mila.title('Este endereço não existe',1);await mila.vai('/');await mila.page.locator('#rolagem').waitFor()
 for(const W of [mila,gil])await nega(W,'admin/'+F,{area:'Estrutura',op:'create',args:{kind:'Unidade',name:'Invadida',owner:'Marta Reis'},expected:0})
 await mila.vai('/trabalho/atividades/'+DEM);await mila.ficha.locator('h2').first().waitFor();assert.deepEqual((await mila.botoes()).filter(x=>!['Abrir na origem'].includes(x)),[],'monitor não decide')
 await nega(mila,'jobs/'+F,{action:'solicitar',code:'D01',version:1,specialty:'Analista'});await nega(mila,'admin/'+F,{area:'Pessoas e agentes',op:'create',args:{},expected:0})
 // Alcance: Ada cuida só de Mudas. O agente de Compras não aparece nem pelo endereço, e o arquivo de Mudas aparece.
 await ada.vai('/cadastros/agentes');await ada.page.getByRole('link',{name:/Analista da horta/}).first().waitFor();assert.equal(await ada.page.getByRole('link',{name:/Redatora da horta/}).count(),0);await ada.vai(S.arquivo);await ada.selo('Aprovado')
 await mila.vai('/cadastros/agentes');await mila.page.getByRole('link',{name:/Redatora da horta/}).first().waitFor();assert.equal(await mila.page.getByRole('button',{name:'Novo agente',exact:true}).count(),0);ok('Cada perfil abre o seu e é recusado no resto, na tela e no servidor')
 // Suspender derruba a sessão na hora; reativar devolve a entrada.
 await abrePessoa(M,'Mila Sol');await M.press('Suspender');await M.fill('Motivo','Férias',M.dlg);await M.press('Suspender acesso',M.dlg);await M.page.getByText(/Acesso suspenso/).waitFor();const caiu=await mila.api('atividades/'+F);assert.equal(caiu.status,401,JSON.stringify(caiu));await mila.entra('mila',senha('mila'));await mila.page.getByRole('alert').first().waitFor();assert.equal(await mila.page.locator('#rolagem').count(),0)
 await M.press('Reativar',M.ficha);await M.press('Reativar',M.dlg);await M.page.getByText('Usuário reativado.',{exact:false}).waitFor();await mila.entra('mila',senha('mila'));await mila.page.locator('#rolagem').waitFor();ok('Suspensão derruba a sessão e reativação devolve o acesso')
 // Trocar a senha encerra as outras sessões e invalida a antiga.
 const outra=await B.janela('iris2');await outra.entra('iris',senha('iris'));await outra.page.locator('#rolagem').waitFor();await iris.vai('/minha-conta');await iris.fill('Senha atual',senha('iris'));await iris.fill('Nova senha','Vento leve na varanda');await iris.fill('Repita a nova senha','Vento leve na varanda');await iris.press('Trocar senha');await iris.page.getByText('Senha trocada.',{exact:false}).waitFor()
 assert.equal((await outra.api('atividades/'+F,{})).status,401);await outra.entra('iris',senha('iris'));await outra.page.getByText('Login ou senha não conferem.').waitFor();await outra.ctx.close();B.abertas.splice(B.abertas.indexOf(outra),1);ok('Troca de senha')
 // Sessão vencida com texto na tela: entra de novo por cima e o texto continua.
 await iris.vai('/trabalho/demandas');await iris.press('Nova demanda');await iris.fill('Problema','Texto que não pode sumir',iris.ficha);I.sql("update sessions set until=now() where person=(select person from people where login='iris')");await iris.page.getByLabel('Buscar por código ou texto').fill('mandar');await iris.dlg.getByText('Sua sessão terminou').waitFor();await iris.fill('Login ou e-mail','iris',iris.dlg);await iris.fill('Senha','Vento leve na varanda',iris.dlg);await iris.dlg.getByLabel('Senha',{exact:true}).press('Enter');await iris.dlg.waitFor({state:'detached'});assert.equal(await iris.ficha.getByLabel('Problema',{exact:true}).inputValue(),'Texto que não pode sumir');await iris.press('Cancelar',iris.ficha);await iris.press('Sair sem salvar',iris.dlg);await iris.ficha.waitFor({state:'detached'});ok('Sessão vencida sem perder texto')
 // Recuperação do dono: código do terminal, uma vez só.
 const codigo=JSON.parse(I.docker(['exec',I.box+'-api-1','python','-B','conta.py'])).codigo,R=await B.janela('recupera'),nova='Farol aceso na ilha';const usa=async c=>{await R.vai('/recuperar');await R.fill('Código de recuperação',c);await R.fill('Nova senha',nova);await R.fill('Repita a nova senha',nova);await R.press('Definir senha e entrar')}
 await usa(codigo);await R.page.locator('#rolagem').waitFor();assert.equal((await M.api('atividades/'+F,{})).status,401,'a sessão antiga do dono continua');const X=await B.janela('repete');await X.vai('/recuperar');await X.fill('Código de recuperação',codigo);await X.fill('Nova senha',nova+' dois');await X.fill('Repita a nova senha',nova+' dois');await X.press('Definir senha e entrar');await X.page.getByRole('alert').first().waitFor();for(const w of [R,X]){await w.ctx.close();B.abertas.splice(B.abertas.indexOf(w),1)}
 await M.entra('marta',PASS);await M.page.getByText('Login ou senha não conferem.').waitFor();await M.entra('marta',nova);await M.page.locator('#rolagem').waitFor();ok('Recuperação do dono')
 const logs=['api','web','worker'].map(s=>I.docker(['logs',I.box+`-${s}-1`])).join('\n');for(const s of [PASS,nova,codigo,'Vento leve na varanda',...GENTE.map(g=>senha(g[1]))])assert.ok(!logs.includes(s),'segredo no log');assert.ok(!I.sql("select coalesce(string_agg(info::text,' '),'') from admin_log").includes(codigo));ok('Nenhuma senha ou código em log ou trilha')
}

// 3 · Duas fábricas na mesma instância, com pessoas em comum.
export async function fabricas(I,B,S){
 const {marta:M,noe,iris,ada}=S,p=M.page,A=I.sql('select project from projects order by 1 limit 1')
 await M.vai('/cadastros/estrutura?aba=fabricas');await M.press('Nova fábrica');await M.fill('Nome','Fábrica Pomar Novo');await M.fill('Ramo','Frutas');await M.press('Criar fábrica');await p.getByText('Fábrica Pomar Novo',{exact:false}).first().waitFor();const N=I.sql(`select project from projects where project<>'${A}'`);assert.match(N,/^\w+$/)
 await p.waitForFunction(()=>document.querySelector('[aria-label="Fábrica"]')?.selectedOptions[0].textContent==='Fábrica Pomar Novo');await lugar(M,'Unidade','Sede');await lugar(M,'Setor','Colheita','Sede')
 // Noé passa a trabalhar nas duas; Íris e Ada continuam só na primeira.
 await abrePessoa(M,'Noé Lima');await M.aba('Acesso');await M.press('Mudar acesso');await M.pick('Incluir em outra fábrica','Fábrica Pomar Novo');await M.press('Incluir',M.ficha);const caixa=p.getByRole('group',{name:'Fábrica Pomar Novo'});await M.pick('Função no processo','Engenharia',caixa);await caixa.getByLabel('Operador',{exact:true}).check();await M.press('Salvar acesso');await M.ficha.getByRole('heading',{name:'Fábrica Pomar Novo'}).waitFor()
 await noe.vai('/');await noe.page.getByLabel('Fábrica',{exact:true}).selectOption({label:'Fábrica Pomar Novo'});await noe.page.locator('#rolagem').getByText('Fábrica Pomar Novo').first().waitFor()
 // Nada da primeira aparece na segunda: listas, endereços copiados e servidor.
 for(const [u,t] of [['/trabalho/demandas','D01'],['/cadastros/agentes','Analista da horta'],['/conhecimento/bases','manual-das-mudas'],['/cadastros/ferramentas','Consultar catálogo da horta'],['/trabalho/arquivos','entrega-D01-analista.md'],['/trabalho/atividades','Prazo de revisão das mudas'],['/cadastros/estrutura','Mudas'],['/processos/modelos','Atender pedido']]){await noe.vai(u);await noe.page.waitForTimeout(500);await noe.page.locator('.estado[data-tipo=carregando]').waitFor({state:'detached'});assert.equal(await noe.page.locator('#rolagem .tabela,#rolagem .registro').getByText(t,{exact:false}).count(),0,u+' mostra '+t)}
 for(const u of [S.arquivo,'/cadastros/agentes/'+S.agente,'/trabalho/atividades/'+DEM,'/conhecimento/bases/manual-das-mudas']){await noe.vai(u);await noe.page.waitForTimeout(600);const t=await noe.page.locator('#rolagem').innerText();assert.ok(!/quarenta dias|AG-[A-Z]{6}|Prazo das mudas|aguardando decisão/i.test(t),u+' abriu na outra fábrica: '+t.slice(0,300))}
 const a=await noe.api('atividades/'+N);assert.equal(a.status,200);assert.ok(!JSON.stringify(a.corpo).includes('D01'))
 for(const W of [iris,ada]){await W.vai('/');await W.page.getByRole('heading',{level:1}).first().waitFor();for(const r of ['atividades/','arquivos/','monitor/','admin/','jobs/','backlog/']){const x=await W.api(r+N,r==='admin/'?{area:'Estrutura',op:'arvore'}:{op:'lista'});assert.ok([403,404,422].includes(x.status)&&!JSON.stringify(x.corpo).includes('Colheita'),W.quem+' '+r+': '+x.status)}}
 await Promise.all([noe.page.waitForResponse(r=>r.url().endsWith('/account/trocar')&&r.ok(),{timeout:30000}),noe.page.getByLabel('Fábrica',{exact:true}).selectOption({label:'Fábrica Horta Clara'})]);await noe.page.waitForTimeout(500);await noe.vai('/cadastros/agentes');await noe.page.getByRole('link',{name:/Analista da horta/}).first().waitFor();ok('Duas fábricas, pessoa em comum e nenhum dado cruzado')
}

// 10 · Toda tela que o menu oferece, em dois temas e nas cinco larguras; depois, só com o teclado e com movimento reduzido.
export async function telas(I,B,S){
 const M=S.marta,p=M.page,SIZES=[[390,850],[850,390],[800,850],[1280,850],[1920,1080]],ruins=[]
 await M.vai('/');await p.locator('#rolagem').waitFor()
 const registro=JSON.parse(readFileSync('apps/web/telas.json','utf8')).telas.flatMap(t=>t.partes.map(x=>'/'+t.categoria+'/'+t.chave+(x===t.partes[0]?'':'?aba='+x.chave)))
 // Uma categoria fica aberta por vez: abre cada uma e junta as telas que ela oferece.
 const cats=p.locator('nav button[aria-expanded]'),menu=new Set();for(let i=0;i<await cats.count();i++){const c=cats.nth(i);if(await c.getAttribute('aria-expanded')==='false')await c.click();for(const u of await p.locator('nav a[href]').evaluateAll(l=>l.map(a=>new URL(a.href).pathname)))menu.add(u)}
 const lista=registro.filter(u=>menu.has(u.split('?')[0]));assert.ok(lista.length>=20,lista.length+' telas no menu')
 for(const tema of ['light','dark']){
  await p.emulateMedia({colorScheme:tema,reducedMotion:'reduce'});await p.evaluate(m=>{document.documentElement.dataset.modo=m},tema==='dark'?'escuro':'claro')
  for(const u of lista){
   await vai(p,u);await p.locator('#rolagem h1,#rolagem h2').first().waitFor();await p.waitForFunction(()=>!document.querySelector('#rolagem [data-tipo=carregando],#rolagem .modulo:not([data-pronto=true])'),null,{timeout:9000}).catch(()=>ruins.push([u,'não terminou de carregar']))
   for(const [width,height] of SIZES){await p.setViewportSize({width,height});const x=await sobra(p);if(x>0)ruins.push([u,tema,width,'rolagem '+x]);if(width===390||width===1280){const a=await acessivel(p);if(a.length)ruins.push([u,tema,width,...a.slice(0,3)])}}
   const anda=await p.evaluate(()=>document.getAnimations().filter(a=>a.playState==='running'&&a.effect.getComputedTiming().activeDuration>50).length);if(anda)ruins.push([u,'movimento ligado: '+anda])
  }
 }
 assert.deepEqual(ruins,[],JSON.stringify(ruins,null,1).slice(0,3000));ok(`${lista.length} telas em dois temas e cinco larguras: contraste, nomes, sem rolagem lateral e sem movimento`)
 // Teclado: atalho para o conteúdo, foco sempre visível, sem armadilha, diálogo que prende e devolve o foco.
 await p.emulateMedia({colorScheme:'light',reducedMotion:'reduce'});await p.setViewportSize({width:1280,height:850});await M.vai('/cadastros/estrutura');await p.locator('.tabela tbody tr').first().waitFor()
 const foco=()=>p.evaluate(()=>{const e=document.activeElement,s=getComputedStyle(e),r=e.getBoundingClientRect();return {texto:(e.getAttribute('aria-label')||e.labels?.[0]?.textContent||e.textContent||'').trim().slice(0,60),tag:e.tagName,ve:r.width>0&&r.height>0,marca:s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>=2||s.boxShadow!=='none',dentro:!!e.closest('main'),dialogo:!!e.closest('dialog[open]')}})
 await p.keyboard.press('Tab');assert.equal((await foco()).texto,'Ir para o conteúdo');await p.keyboard.press('Enter');await p.keyboard.press('Tab');assert.ok((await foco()).dentro,'o atalho não levou ao conteúdo')
 const vistos=new Set();for(let i=0;i<40;i++){const f=await foco();if(f.tag==='BODY')break;assert.ok(f.ve&&f.marca,'foco sem marca: '+JSON.stringify(f));vistos.add(f.tag+f.texto);await p.keyboard.press('Tab')}assert.ok(vistos.size>=12,'poucos destinos: '+[...vistos])
 await p.locator('.tabela tbody a').first().focus();await p.keyboard.press('Enter');const b=M.ficha.getByRole('button',{name:'Inativar',exact:true});await b.waitFor();await b.focus();await p.keyboard.press('Enter');await M.dlg.waitFor();for(let i=0;i<8;i++){await p.keyboard.press('Tab');const f=await foco();assert.ok(f.dialogo||f.tag==='BODY','o foco saiu do diálogo: '+JSON.stringify(f))}
 await p.keyboard.press('Escape');await M.dlg.waitFor({state:'detached'});assert.equal((await foco()).texto,'Inativar','o foco não voltou ao botão')
 // Leitor de tela: uma região principal, navegação com nome e mudança de tela anunciada pelo título.
 const arvore=await p.evaluate(()=>({main:document.querySelectorAll('main').length,navs:[...document.querySelectorAll('nav')].filter(n=>!n.getAttribute('aria-label')&&!n.getAttribute('aria-labelledby')).length,lang:document.documentElement.lang,titulo:document.title,vivo:document.querySelectorAll('[aria-live],[role=status],[role=alert]').length}))
 assert.ok(arvore.main===1&&arvore.navs===0&&arvore.lang==='pt-BR'&&arvore.titulo&&arvore.vivo>=1,JSON.stringify(arvore));await vai(p,'/cadastros/usuarios');await p.waitForFunction(t=>document.title!==t,arvore.titulo);ok('Teclado, foco visível, diálogo, regiões e título para leitor de tela')
}
