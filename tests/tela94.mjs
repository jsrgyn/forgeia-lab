// Etapas 93 a 95 · projeto, pipeline por YAML e diagrama, commit, detalhes e pedido de ambiente pela tela.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start(),C='Integração e entrega contínuas',P='Pipelines',E='Ambientes temporários',tag='Loja '+Date.now().toString(36)
const result=page.getByRole('status',{name:'Resultado'})
try{
 await open('Rui',C);await use('Projetos','Cadastrar projeto',[['Nome',tag]]);await (await box('Projetos')).getByRole('article',{name:tag}).waitFor()
 await open('Rui',P);await use('Novo pipeline','Criar a partir de Integração por commit e PR',[['Projeto',{label:tag}]])
 const card=page.getByRole('article',{name:new RegExp(tag)});await card.getByRole('button',{name:'aprovacao: aprovacao'}).waitFor()
 await card.getByRole('button',{name:'qualidade: qualidade'}).press('Enter');await card.getByRole('textbox',{name:'Nome',exact:true}).fill('analise');await card.getByRole('button',{name:'Salvar rascunho'}).click();await card.locator('pre',{hasText:'id: analise'}).waitFor()
 await use(card,'Editar YAML',[['YAML','versao: 1\nnome: curto\netapas:\n  - id: base\n    tipo: compilar\n']]);await page.getByRole('alert').getByText(/Falta etapa de aprovação/).waitFor()
 await card.scrollIntoViewIfNeeded();await sizes('pipeline94')
 await open('Carla',P);await card.getByRole('button',{name:/^Publicar/}).click();await card.getByText('Publicado').waitFor()
 await open('Rui',C);await use('Projetos','Simular commit ou PR',[['Projeto',{label:tag}],['Evento','pr'],['Ramificação','feature/tela']]);const run=page.getByRole('article',{name:new RegExp(tag+' · pr em feature/tela')});await run.getByText('Aguardando aprovação').waitFor()
 await run.getByRole('button',{name:/Ver detalhes/}).click();await result.getByText(/test_longe/).first().waitFor();await sizes('ci93')
 await open('Carla',C);await use(run,'Decidir promoção',[['Decisão','aprovar'],['Motivo','Evidência completa']]);await run.getByText('Pacote aprovado').waitFor()
 await open('Rui',E);const o=page.getByRole('form',{name:'Solicitar ambiente'}).getByLabel('Revisão');if(!await o.isVisible())await page.locator('summary').getByText('Solicitar ambiente',{exact:true}).click();await use('Solicitar','Solicitar ambiente',[['Revisão',await o.locator('option').filter({hasText:tag}).first().getAttribute('value')]])
 const env=page.getByRole('article',{name:/feature-tela-/}).first();await env.getByText('Solicitado').waitFor();await env.getByRole('button',{name:/^Encerrar/}).click();await env.getByText('Cancelado').waitFor();await sizes('env95')
 await done('tela94')
}finally{await browser.close()}
