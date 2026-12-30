import {deQuem} from './rascunhos.js'
import './tokens.css'
import './estilo.css'
import React,{Suspense,lazy,useState,useEffect,useRef} from 'react'
import {Botao,Selecao} from './componentes/base.jsx'
import {createRoot} from 'react-dom/client'
import './tema.js'
import {post,onExpired} from './api.js'
import {usarFuso} from './metrics.mjs'
import {useRota,ir} from './rotas.js'
import {categorias,resolver,partes,podeParte,endereco,rotaDe} from './telas.js'
import {loadPortalTheme} from './theme69.js'
import {Card,Dentro,FirstAccess,Login,Recover,MustChange,Again,Welcome,Failure} from './Acesso.jsx'
import Casca from './Casca.jsx'
import Elo from './Elo.jsx'
import {Introducao} from './Pecas.jsx'
import {Avisador} from './Dialogo.jsx'

const Inicio=lazy(()=>import('./Inicio.jsx')),Status=lazy(()=>import('./Status.jsx'))
const Television=lazy(()=>import('./Television.jsx')),Account=lazy(()=>import('./Conta.jsx')),Modulo=lazy(()=>import('./Modulo.jsx'))
const Demandas=lazy(()=>import('./Demandas.jsx')),Painel=lazy(()=>import('./Painel.jsx')),Regras=lazy(()=>import('./Regras.jsx')),Live=lazy(()=>import('./Live.jsx'))
const padroes=n=>lazy(()=>import('./Padroes.jsx').then(m=>({default:m[n]})))
const guia=n=>lazy(()=>import('./Roteiro.jsx').then(m=>({default:m[n]})))
const bases=n=>lazy(()=>import('./Bases.jsx').then(m=>({default:m[n]})))
const agentes=n=>lazy(()=>import('./Agentes.jsx').then(m=>({default:m[n]})))
const PAGINAS={'Agentes':lazy(()=>import('./Monitor.jsx')),'Arquivos':lazy(()=>import('./Arquivos.jsx')),'Minha fila':lazy(()=>import('./Atividades.jsx')),'Organograma':agentes('Organograma'),'Profissões':agentes('Profissoes'),'Padrões':padroes('Padroes'),'Telas':padroes('Telas'),'Peças da interface':lazy(()=>import('./Demonstracao.jsx')),'Usuários':lazy(()=>import('./Usuarios.jsx')),'Perfis':lazy(()=>import('./Perfis.jsx')),'Fábricas':lazy(()=>import('./Fabricas.jsx')),'Afastamentos':lazy(()=>import('./Afastamentos.jsx')),'Regras':Regras,'Conteúdo das bases':bases('Conteudo'),'Testar conhecimento':bases('Testar'),'Memória':lazy(()=>import('./Memoria.jsx')),'Memória por agente':lazy(()=>import('./Memoria.jsx').then(m=>({default:m.PorAgente}))),'Roteiro':guia('default'),'Prontidão':guia('Prontidao'),'Modelos prontos':guia('Modelos'),'Operação':Live,'Fábrica ao vivo':lazy(()=>import('./Office.jsx'))}
// Módulos já no padrão de cadastro: falam com a API por página, sem carregar o módulo inteiro.
const NOVOS={'Estrutura':lazy(()=>import('./Estrutura.jsx')),'Pessoas e agentes':agentes('default'),'Designer':lazy(()=>import('./Processos.jsx')),'Conhecimento · RAG':bases('default'),'Conhecimento e RAG':bases('QuemUsa'),'Skills':lazy(()=>import('./Skills.jsx')),'Biblioteca':lazy(()=>import('./Library.jsx'))}
const FORA=['/primeiro-acesso','/entrar','/recuperar']
const ANTES={'/usuarios':()=>rotaDe('Usuários'),'/perfis':()=>rotaDe('Perfis')}
const conhecida=v=>{try{const u=new URL(v,location.origin);return u.origin===location.origin&&v.startsWith('/')&&(['/','/minha-conta'].includes(u.pathname)||u.pathname in ANTES||!!resolver(u.pathname))}catch{return false}}
// Só endereço da própria plataforma vale como destino depois de entrar. Qualquer outro volta ao início.
const volta=c=>c.volta&&conhecida(c.volta)?c.volta:'/'

// Um defeito em uma tela não derruba o menu. Arquivo que sumiu depois de uma atualização pede para recarregar.
class Queda extends React.Component{
  state={erro:null}
  static getDerivedStateFromError(erro){return {erro}}
  componentDidCatch(e){if(!/import|module|preload|fetch/i.test(e.message))setTimeout(()=>{throw e})}
  render(){return this.state.erro?<section role="alert" className="queda"><h2>Esta tela não abriu</h2><p>{/import|module|preload|fetch/i.test(this.state.erro.message)?'A plataforma foi atualizada ou a conexão caiu. Recarregue a página para continuar.':'Ocorreu um erro ao desenhar a tela. O que já foi salvo não se perdeu.'}</p><Botao type="button" onClick={()=>location.reload()}>Recarregar a página</Botao></section>:this.props.children}
}
// Troca da pessoa de exemplo. Só existe na simulação.
function Exemplo({perfis,session,enter}){
  const [projeto,setProjeto]=useState(''),[busy,wait]=useState(false),[erro,fail]=useState('')
  // A primeira fábrica da pessoa é a entrada padrão; nas demais a chave da fábrica acompanha o valor.
  const chave=p=>perfis.find(x=>x.person===p.person)===p?p.person:p.person+'@'+p.project
  const eu=session&&perfis.find(p=>p.person===session.person&&p.project===session.project)
  async function troca(v){
    wait(true);fail('')
    const [pessoa,fabrica]=v.split('@')
    try{enter(await post('session/'+pessoa,fabrica?{project:fabrica}:{}))}catch(e){fail(e.message)}finally{wait(false)}
  }
  return <div className="exemplo"><label>SIMULAÇÃO · PERFIL LOCAL<Selecao disabled={busy} value={eu?chave(eu):''} onChange={e=>troca(e.target.value)}><option disabled value="">Selecionar perfil</option>
      {perfis.filter(p=>!projeto||p.project===projeto||p===eu).map(p=><option key={chave(p)} value={chave(p)}>{[p.name,p.factory,p.job].join(' · ')}</option>)}</Selecao></label>
    <label>Projeto<Selecao disabled={busy} value={projeto} onChange={e=>setProjeto(e.target.value)}><option value="">Todos os projetos</option>{[...new Map(perfis.map(p=>[p.project,p.factory]))].map(([k,n])=><option key={k} value={k}>{n}</option>)}</Selecao></label>
    {erro&&<p role="alert">{erro}</p>}</div>
}
function SemAcesso({nome,rights,exige}){return <section className="recado-tela"><h2>Você não tem acesso a esta tela</h2><p>{exige?`${nome} pede ${exige}.`:`${nome} não faz parte do que o seu perfil abre nesta fábrica.`} Quem pode conceder: {rights.quem||'o administrador'}.</p><p><Elo para="/" className="botao">Ir para o início</Elo></p></section>}

function Plataforma({session,rota,simulacao,perfis,enter,sair,trocar,erro}){
  const [rights,setRights]=useState(null),[falha,fail]=useState(''),[fechados,setFechados]=useState({})
  const quem=session.person+'@'+session.project;deQuem(quem)
  // Relido a cada tela: a mudança feita pelo administrador vale na próxima navegação.
  const ler=()=>session.extras?post('profiles/meu',{},session.csrf).then(r=>{setRights(r);fail('')}).catch(e=>fail(e.message)):setRights({paginas:null,modulos:null})
  useEffect(()=>{ler()},[rota.caminho,session.csrf])
  useEffect(()=>{loadPortalTheme(post,session);post('admin/'+session.project,{area:'Estrutura',op:'modules',args:{},expected:0},session.csrf).then(r=>setFechados(r.modules)).catch(()=>{})},[quem])
  const achado=resolver(rota.caminho,rota.consulta)
  useEffect(()=>{
    if(rota.caminho in ANTES)ir(ANTES[rota.caminho](),{trocar:true})
    else if(achado?.ir)ir(achado.ir,{trocar:true})
  },[rota.texto])
  if(!rights)return <main className="acesso fora"><p role="status">{falha||'Abrindo…'}</p>{falha&&<Botao type="button" onClick={ler}>Tentar de novo</Botao>}</main>
  let titulo='Início',categoria,selo,abas,tela,aqui
  const tenho=achado?.tela?partes(achado.tela,rights,session):[]
  if(rota.caminho==='/minha-conta'){titulo='Minha conta';tela=<Dentro.Provider value={true}><Account {...{session,enter}} simulation={simulacao}/></Dentro.Provider>}
  else if(achado?.tela){
    const t=achado.tela
    // Sem ?aba= a tela abre a primeira parte que a pessoa pode ver.
    const p=rota.consulta.aba||!tenho.length?achado.parte:tenho[0]
    if(podeParte(p,rights,session))aqui=endereco(t,p)
    titulo=t.nome;selo=t.natureza;categoria=NOMES[t.categoria]
    // A aba aberta fica à vista mesmo quando a faixa rola para o lado.
    if(tenho.length>1)abas=<nav key={t.chave} ref={e=>{const x=e?.querySelector('[aria-current]');if(x&&(x.offsetLeft<e.scrollLeft||x.offsetLeft+x.offsetWidth>e.scrollLeft+e.clientWidth))e.scrollLeft=x.offsetLeft-e.offsetLeft-24}} aria-label={'Partes de '+t.nome} className="partes">{tenho.map(x=><Elo key={x.chave} para={endereco(t,x)} aria-current={x===p?'page':undefined}>{x.nome}</Elo>)}</nav>
    const Pagina=PAGINAS[p.pagina],props={session,rights,enter,registro:achado.registro,consulta:rota.consulta}
    const Novo=NOVOS[p.modulo],sobre=<Introducao key={p.modulo||p.pagina} chave={p.modulo||p.pagina} sobre={t.partes.length>1&&p.sobre||t.sobre} natureza={t.natureza} quieta={!!achado.registro} guia={t.categoria+'/'+t.chave}/>
    tela=!podeParte(p,rights,session)?<SemAcesso nome={t.nome} rights={rights} exige={rights.exige?.[p.modulo]}/>:<>{sobre}<Dentro.Provider value={true}>
      {Novo?<Novo key={p.modulo+quem} {...props}/>:p.modulo?<Modulo key={p.modulo+quem} area={p.modulo} {...props}/>:Pagina?<Pagina key={p.pagina+quem} {...props}/>:p.pagina==='Visão geral'?<Painel key={p.pagina+quem} {...props}/>:<Demandas key={p.pagina+quem} page={p.pagina} {...props}/>}</Dentro.Provider></>
  }else if(rota.caminho==='/')tela=<Inicio key={quem} {...{session,rights}}/>
  else{titulo='Tela não encontrada';tela=<section className="recado-tela"><p>Este endereço não existe na plataforma. Procure pelo menu ou pela busca.</p></section>}
  if(rights.paginas&&!rights.paginas.length&&rota.caminho!=='/minha-conta')tela=<section className="recado-tela"><h2>Seu acesso ainda não abre nenhuma página</h2><p>Falta um perfil nesta fábrica. Quem pode conceder: {rights.quem}.</p><Botao type="button" onClick={ler}>Conferir de novo</Botao></section>
  return <Casca {...{session,rights,fechados,trocar,sair,erro,titulo,categoria,selo,abas}} rota={{caminho:rota.caminho,tela:achado?.tela,registro:achado?.registro,aqui}} exemplo={simulacao&&<Exemplo {...{perfis,session,enter}}/>}>
    {session.open===false&&<p role="note" className="aviso-volta">Esta fábrica está inativa. O histórico continua aqui, mas trabalho novo não começa até um administrador reativá-la.</p>}{falha&&<p role="alert">{falha}</p>}<Queda key={rota.caminho.split('/').slice(0,3).join('/')+(rota.consulta.aba||'')+quem}><Suspense fallback={<p role="status">Carregando…</p>}>{tela}</Suspense></Queda></Casca>
}
const NOMES=Object.fromEntries(categorias.map(c=>[c.chave,c.nome]))

// Decide a tela: primeiro acesso, entrada, senha provisória, criação da fábrica, conta ou a plataforma.
function Porta(){
  const [mode,setMode]=useState(null)
  const [failed,fail]=useState('')
  const [error,setError]=useState('')
  const [session,setSession]=useState(null)
  const [gone,setGone]=useState(false)
  const rota=useRota(),path=rota.caminho
  const current=useRef(null);current.current=session
  // Retoma a sessão do cookie antes de desenhar: recarregar a página não derruba ninguém.
  function load(){fail('');Promise.all([post('session/mode'),post('account/eu')]).then(([m,s])=>{usarFuso(s.session?.zone);setSession(s.session);setMode(m)}).catch(e=>fail(e.message))}
  const tv=rota.texto==='/?tv',status=path==='/status'
  useEffect(()=>{if(!tv&&!status&&!mode)load()},[status])
  useEffect(()=>onExpired(csrf=>{if(current.current?.csrf===csrf)setGone(true)}),[])
  let wanted=rota.texto
  if(mode&&!tv&&!status){
    if(session)wanted=session.must||!session.project?wanted:FORA.includes(path)?volta(rota.consulta):wanted
    else if(mode.first)wanted='/primeiro-acesso'
    else if(!mode.simulation&&path==='/recuperar')wanted=path
    else if(path!=='/entrar')wanted='/entrar'+(path!=='/'&&conhecida(rota.texto)?'?volta='+encodeURIComponent(rota.texto):'')
  }
  useEffect(()=>{if(wanted!==rota.texto)ir(wanted,{trocar:true,forcar:true})},[wanted,rota.texto])
  if(tv)return <Suspense fallback={null}><Television/></Suspense>
  if(status)return <Suspense fallback={null}><Status/></Suspense>
  if(!mode)return <Card title={failed?'A plataforma não respondeu':'Abrindo…'} tag="Acesso"><Failure text={failed}/>{failed&&<div className="acoes"><Botao onClick={load}>Tentar de novo</Botao><Elo para="/status" className="botao">Ver a situação dos serviços</Elo></div>}</Card>
  async function leave(){try{await post('account/sair',{},session.csrf)}catch{}setGone(false);setSession(null);ir('/entrar',{trocar:true,forcar:true})}
  function enter(s){
    setGone(false);setError('')
    if(s&&mode.first)setMode({...mode,first:false})
    usarFuso(s?.zone)
    setSession(s)
  }
  async function change(project){try{enter(await post('account/trocar',{fabrica:project},session.csrf))}catch(e){setError(e.message)}}
  const go=para=>ir(para),again=gone&&session&&<Again {...{session,enter}} simulation={mode.simulation}/>
  if(session?.must)return <MustChange {...{session,enter,leave}}/>
  if(session&&!session.project)return <>{again}<Welcome {...{session,enter,leave}}/></>
  if(!session&&wanted==='/primeiro-acesso')return <FirstAccess enter={enter}/>
  if(!session&&wanted==='/recuperar')return <Recover {...{enter,go}}/>
  if(!session&&mode.simulation)return <Card title="Entrar" tag="Simulação"><p>Esta é a simulação: escolha uma pessoa de exemplo. Não há senha e todos os dados são inventados.</p><Exemplo perfis={mode.profiles} enter={enter}/></Card>
  if(!session)return <Login {...{enter,go}}/>
  return <>{again}<Avisador/><Plataforma key={session.person+session.project} {...{session,rota,enter}} simulacao={mode.simulation} perfis={mode.profiles} sair={leave} trocar={change} erro={error}/></>
}
createRoot(document.getElementById('root')).render(<Porta/>)
