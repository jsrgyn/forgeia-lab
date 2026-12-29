// Registro de telas: cada módulo e página com um só destino, endereço antigo, busca por tarefa e natureza conferida contra o servidor.
// Uso: . ./engine.sh; node tests/telas129.mjs   (só lê; pede ao contêiner da simulação a lista de módulos e as leituras declaradas)
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {registerHooks} from 'node:module'
// O Vite aceita JSON sem anotação; o Node pede a anotação.
registerHooks({load:(u,c,n)=>u.endsWith('telas.json')?{format:'module',source:'export default '+readFileSync(new URL(u),'utf8'),shortCircuit:true}:n(u,c)})
const {telas,categorias,resolver,buscar,endereco,sem,visiveis}=await import('../apps/web/telas.js'),registro=JSON.parse(readFileSync('apps/web/telas.json','utf8'))
const api=JSON.parse(execFileSync('docker',['exec','-i','forgeia33-simulation-api-1','python','-'],{encoding:'utf8',input:`
import json,main,admin,ambiente,matriz,structure
print(json.dumps(dict(modulos=sorted(a for a in ambiente.MODULES),areas=sorted(matriz.AREA),leituras={a:admin.reads(a) for a in ambiente.MODULES})))`}).trim().split('\n').pop())
const partes=telas.filter(t=>!t.simulacao).flatMap(t=>t.partes.map(p=>({t,p,n:p.modulo||p.pagina}))),dono={session:{admin:true,editorial:'autor',trial:false,extras:true},rights:{paginas:null,modulos:null}}
// 1 · Um destino por módulo e por página, e nenhum módulo sem lugar.
const vezes={};for(const x of partes)vezes[x.n]=(vezes[x.n]||0)+1;assert.deepEqual(Object.entries(vezes).filter(([,n])=>n>1),[])
const noMenu=new Set(partes.filter(x=>x.p.modulo).map(x=>x.n)),FORA={'IA · Modelos e perfis':'dentro de Conexões','Avaliação de skills':'ação dentro de Habilidades','Configuração por escopo':'aba de Fábricas, Estrutura e Agentes'}
assert.deepEqual(api.areas.filter(a=>!noMenu.has(a)&&!vezes[a]&&!(a in FORA)),[],'módulo sem destino');assert.deepEqual([...noMenu].filter(a=>!api.areas.includes(a)),[],'destino sem módulo')
for(const n of ['Visão geral','Demandas','Minha fila','Agentes','Versões','Suporte','Operação','Fábrica ao vivo','Regras','Usuários','Perfis'])assert.equal(vezes[n],1,n)
// O que era uma parte da tela de provas virou a tela da memória.
const ASSUNTO={'Memória e provas':'Memória','IA · Modelos e perfis':'IA · Conexões'}
// 2 · Todo endereço antigo leva ao mesmo assunto, com o registro junto.
const antes=JSON.parse(execFileSync('git',['show','5c79813:apps/web/telas.json'],{encoding:'utf8'}));let mudou=0
for(const t of antes.telas){const p=t.partes[0],n=p.modulo||p.pagina;let r=resolver(`/${t.categoria}/${t.chave}/R1`),fim='';if(r?.ir)mudou++;while(r?.ir){fim=r.ir;const u=new URL(r.ir,'http://x');r=resolver(u.pathname,Object.fromEntries(u.searchParams))}assert.equal(r?.parte.modulo||r?.parte.pagina,ASSUNTO[n]||n,t.chave);
 // A tela de vínculos abria um agente; a de ligações abre uma ligação. O agente do endereço antigo vira filtro.
 if(n==='Conhecimento e RAG')assert.ok(fim.endsWith('&agente=R1'),fim);else assert.equal(r.registro,'R1')}
// 3 · Nomes: sem repetição e sem dois parecidos na mesma categoria.
const nomes=telas.map(t=>sem(t.nome));assert.equal(new Set(nomes).size,nomes.length);const raiz=s=>new Set(sem(s).split(/[^a-z]+/).filter(w=>w.length>3).map(w=>w.slice(0,6)))
for(const c of categorias){const l=telas.filter(t=>t.categoria===c.chave&&!t.simulacao);assert.ok(l.length&&l.length<=8,c.nome+' '+l.length);for(const a of l)for(const b of l)if(a!==b)assert.deepEqual([...raiz(a.nome)].filter(x=>raiz(b.nome).has(x)&&!raiz(c.nome).has(x)),[],a.nome+' / '+b.nome)}
for(const t of telas){assert.ok(t.sobre&&t.sobre.length<=90,t.nome);assert.ok(['Cadastro','Operação','Somente leitura','Padrão da plataforma'].includes(t.natureza));if(t.partes.length>1)for(const p of t.partes)assert.ok(p.sobre||t.chave==='kits',t.nome+' › '+p.nome)}
// 4 · Quem diz que só mostra não tem operação de gravar. A tela do módulo é lida para achar o que ela envia.
const carga=readFileSync('apps/web/carga.js','utf8'),consulta=new Set(['Visão geral','Agentes','Padrões','Telas'])
for(const {t,p,n} of partes.filter(x=>['Somente leitura','Padrão da plataforma'].includes(x.t.natureza))){
 if(!p.modulo){assert.ok(consulta.has(n),t.nome+' grava');continue}
 const arquivo=carga.match(new RegExp(`'${n}':\\(\\)=>import\\('\\./(\\w+)\\.jsx'`))?.[1]
 const ops=arquivo?[...readFileSync(`apps/web/${arquivo}.jsx`,'utf8').matchAll(/send\('([\w-]+)'|op="([\w-]+)"/g)].map(m=>m[1]||m[2]):JSON.parse(execFileSync('docker',['exec','-i','forgeia33-simulation-api-1','python','-'],{encoding:'utf8',input:`
import json,importlib,re,evo
s=open(importlib.import_module(evo.MODULES[${JSON.stringify(n)}]).__file__).read()
print(json.dumps(sorted(set(re.findall(r"^\\s*def do_(\\w+)|(?:FORM|form|action)\\('([\\w-]+)'",s,re.M)))))`}).trim()).flat().filter(Boolean)
 console.log('  confere',t.nome,ops.join(' ')||'sem envio');assert.deepEqual(ops.filter(o=>!api.leituras[n].includes(o)&&!['list','export'].includes(o)),[],t.nome+' grava')
}
// 5 · Tarefas em linguagem comum. A tela certa vem entre as três primeiras.
const TAREFAS=[['suspender uma pessoa','Usuários'],['ligar um manual a um agente','Conhecimento e RAG'],['criar um setor','Estrutura'],['parar tudo','Governança e emergência'],['quanto custa a ia','Custos e orçamento'],['aprovar uma demanda','Minha fila'],['abrir um chamado','Central de atendimento'],['mudar permissão de um perfil','Perfis'],['cadastrar um agente','Pessoas e agentes'],['enviar um documento para a base','Conhecimento · RAG'],['desenhar um processo','Designer'],['conectar um modelo de ia','IA · Conexões'],['ver a última cópia','Recuperação'],['fazer um pedido','Portal do solicitante'],['consultar o banco de dados','Biblioteca SQL'],['publicar uma versão','Publicações'],['desligar aviso por e-mail','Notificações'],['quem mudou este cadastro','Trilha de registros'],['avaliar as respostas de um agente','Avaliações de IA'],['montar um relatório','Relatórios e painéis'],['levar a configuração para outro ambiente','Portabilidade'],['escrever as regras da fábrica','Regras'],['gerar uma imagem','Estúdio de imagem'],['caso de teste','QA e evidências']]
const ruins=[];for(const [q,n] of TAREFAS){const r=buscar(q,dono.rights,dono.session).map(x=>x.parte.modulo||x.parte.pagina),i=r.indexOf(n);if(i<0||i>2)ruins.push([q,n,i,r.slice(0,4).join(' · ')])}
assert.deepEqual(ruins,[]);for(const {n} of partes){const r=buscar(n,dono.rights,dono.session);assert.ok(r.slice(0,3).some(x=>(x.parte.modulo||x.parte.pagina)===n),'nome antigo '+n)}
console.log(`telas129 OK · ${partes.length} partes em ${telas.filter(t=>!t.simulacao).length} telas, ${mudou} endereços antigos, ${TAREFAS.length} tarefas`)
