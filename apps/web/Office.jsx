// Fábrica ao vivo: o escritório com quem está em cada mesa. O quadro vem uma vez; depois, só os fatos novos, na ordem em que foram gravados.
import './escritorio.css'
import {Progresso} from './componentes/progresso.jsx'
import React,{useCallback,useEffect,useLayoutEffect,useMemo,useRef,useState,useSyncExternalStore} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {post,idle,lost} from './api.js'
import {rotaDe,sem} from './telas.js'
import {zone as fuso,duration} from './metrics.mjs'
import {Acoes} from './Acoes.jsx'
import {Campo,Dados,Estado} from './Pecas.jsx'
import Elo from './Elo.jsx'
import {Cena,salas,POR_PAGINA} from './cena.mjs'
import {Envelope,Icone,Personagem} from './Personagem.jsx'

const MODOS=['Ao vivo','Demonstração','Reprodução histórica']
const usa=(cena,chave)=>useSyncExternalStore(useCallback(f=>cena.assina(chave,f),[cena,chave]),()=>cena.le(chave))
const horas=(t,zona)=>t?new Date(t).toLocaleTimeString('pt-BR',{timeZone:zona}):''
const quando=(t,zona)=>new Date(t).toLocaleString('pt-BR',{timeZone:zona})
const plural=(n,um,varios)=>`${n.toLocaleString('pt-BR')} ${n===1?um:varios}`
const calma=()=>matchMedia('(prefers-reduced-motion:reduce)').matches

export default function Office({session}){
  const chama=useCallback((op,args={})=>post('cena/'+session.project,{op,...args},session.csrf),[session])
  const [modo,escolhe]=useState('Ao vivo'),[ligada,liga]=useState(true),[oculta,esconde]=useState(document.hidden),[quadro,poe]=useState(null),[queda,cai]=useState(null),[erro,falha]=useState(''),[zona,troca]=useState(fuso),[saiu,avisa]=useState(''),ensaia=useRef(false);if(quadro?.demonstra)ensaia.current=true
  const desvio=useRef(0),cena=useMemo(()=>new Cena({hora:()=>Date.now()+desvio.current}),[modo,session]),selo=useRef(0),visto=useRef(0),limpa=useRef(0)
  useEffect(()=>{const f=()=>esconde(document.hidden);document.addEventListener('visibilitychange',f);return ()=>document.removeEventListener('visibilitychange',f)},[])
  useEffect(()=>()=>{cena.para();clearTimeout(limpa.current)},[cena])
  useEffect(()=>{poe(null);falha('');cai(null);visto.current=0},[modo,session])
  const certo=useCallback(d=>{desvio.current=d.agora*1000-Date.now();visto.current=d.agora*1000},[])

  // Ao vivo: uma leitura inteira e, daí em diante, só o que foi gravado depois do cursor.
  useEffect(()=>{
    if(modo!=='Ao vivo'||!ligada||oculta){cena.para();if(modo==='Ao vivo'&&!ligada)cai(visto.current||Date.now());return}
    const corta=new AbortController();let relogio,tentativas=0
    async function abre(){const q=await chama('quadro');if(corta.signal.aborted)return;certo(q);selo.current=q.cadastro;cena.monta(q);poe(q)}
    async function trata(d){
      certo(d);if(d.refaz)return abre()
      cena.recebe(d.fatos,d.cursor);poe(q=>q&&q.fila!==d.fila?{...q,fila:d.fila}:q);tentativas=0;cai(null);falha('');cena.segue()
      if(d.fatos.some(x=>x.tipo==='Tarefa de plano'))chama('planos').then(r=>poe(q=>q&&{...q,...r})).catch(()=>{})
      if(d.cadastro!==selo.current){const q=await chama('cenario');if(corta.signal.aborted)return;selo.current=q.cadastro;const foi=cena.elenco(q);poe(a=>({...a,...q}));if(foi.length){avisa(foi.join(', ')+(foi.length>1?' saíram':' saiu')+' do escritório.');clearTimeout(limpa.current);limpa.current=setTimeout(()=>avisa(''),8000)}}
    }
    async function ouve(){
      // Silêncio longo também é queda: a resposta chega em pedaços a cada segundo.
      let mudo;const espera=new AbortController(),vigia=()=>{clearTimeout(mudo);mudo=setTimeout(()=>espera.abort(),9000)}
      try{
        if(!cena.regras){await abre()}
        vigia()
        const res=await fetch('/api/cena/'+session.project,{method:'POST',signal:AbortSignal.any([corta.signal,espera.signal]),headers:{'Content-Type':'application/json','X-Lab':'1','X-CSRF':session.csrf,...idle()},body:JSON.stringify({op:'novidades',cursor:cena.cursor,stream:true})})
        if(res.status===401)lost(session.csrf)
        if(!res.ok)throw Error(res.status===403||res.status===404?'Seu acesso a esta tela mudou. Entre de novo ou fale com quem administra.':'O servidor não respondeu.')
        let resto='';const texto=new TextDecoder()
        for await(const pedaco of res.body){vigia();resto+=texto.decode(pedaco,{stream:true});const partes=resto.split('\n\n');resto=partes.pop();for(const p of partes){if(corta.signal.aborted)return;await trata(JSON.parse(p.slice(p.indexOf('data: ')+6)))}}
      }catch(e){if(!corta.signal.aborted){tentativas++;cena.para();cai(visto.current||Date.now());falha(/acesso/.test(e.message)?e.message:'')}}
      finally{clearTimeout(mudo);if(!corta.signal.aborted)relogio=setTimeout(ouve,tentativas?Math.min(1000*tentativas,5000):250)}
    }
    ouve();return ()=>{corta.abort();clearTimeout(relogio)}
  },[modo,ligada,oculta,session,cena])

  // Demonstração: agentes e roteiro inventados. Repete do começo, sempre com o aviso.
  const [rajada,manda]=useState(0)
  useEffect(()=>{
    if(modo!=='Demonstração')return
    if(!quadro){let vivo=true;chama('demonstracao').then(q=>{if(!vivo)return;certo(q);cena.monta(q);poe(q)}).catch(e=>falha(e.message));return ()=>{vivo=false}}
    if(oculta){cena.para();return}
    cena.segue();const R=quadro.roteiro,proximos=n=>{const base=cena.cursor;return Array.from({length:n},(_,i)=>{const x=R[(base+i)%R.length],volta=Math.floor((base+i)/R.length);return {...x,n:base+i+1,atividade:x.atividade+'.'+volta,quando:cena.hora(),utc:new Date(cena.hora()).toISOString()}})}
    if(rajada)cena.recebe(proximos(300));const t=setInterval(()=>cena.recebe(proximos(2)),700);return ()=>clearInterval(t)
  },[modo,quadro,oculta,rajada])

  const parada=modo==='Ao vivo'&&!!queda
  const exibicao=<Campo rotulo="Exibição">{l=><Selecao {...l} value={modo} onChange={e=>escolhe(e.target.value)}>{MODOS.filter(m=>m!=='Demonstração'||ensaia.current).map(m=><option key={m}>{m}</option>)}</Selecao>}</Campo>
  const fusos=<Campo rotulo="Fuso horário">{l=><Selecao {...l} value={zona} onChange={e=>troca(e.target.value)}>{[...new Set([fuso,'UTC',...Intl.supportedValuesOf('timeZone')])].map(x=><option key={x}>{x}</option>)}</Selecao>}</Campo>
  return <div className="padrao escritorio" data-parada={parada||undefined}>
    {modo==='Ao vivo'&&<Acoes><Botao type="button" onClick={()=>liga(!ligada)}>{ligada?'Desconectar':'Reconectar'}</Botao></Acoes>}
    {modo==='Demonstração'&&<div className="faixa" role="note"><strong>Demonstração</strong> Agentes e trabalhos inventados. Nada aqui aconteceu na fábrica. <Botao type="button" disabled={!quadro} onClick={()=>manda(rajada+1)}>Simular rajada</Botao></div>}
    {parada?<div className="faixa queda-cena" role="status"><strong>Sem conexão desde {horas(queda,zona)}</strong> {erro||(ligada?'A cena parou nesse momento. Quando a conexão voltar, ela segue de onde estava.':'Você desconectou. A cena parou nesse momento.')} <Relogio {...{cena,zona,visto,parada}}/></div>:modo==='Ao vivo'&&quadro&&<div className="sincronia"><p role="status">Sincronizado com a fábrica.{saiu&&' '+saiu}</p><Relogio {...{cena,zona}}/></div>}
    {modo==='Reprodução histórica'?<Reproducao {...{chama,cena,zona,session,exibicao,fusos}}/>:!quadro?(erro||queda)?!parada&&<Estado tipo="erro" texto={erro}/>:<Estado tipo="carregando"/>:<Palco key={modo} {...{cena,quadro,chama,zona,parada,session,modo,exibicao,fusos}}/>}
  </div>
}

function Relogio({cena,parada,zona,visto}){
  const [agora,bate]=useState(()=>Date.now());useEffect(()=>{if(parada){bate(visto.current||Date.now());return}bate(cena.hora());const t=setInterval(()=>bate(cena.hora()),1000);return ()=>clearInterval(t)},[parada,cena])
  return <span className="relogio-cena"><small>Hora da fábrica</small> <time>{horas(agora,zona)}</time></span>
}

// ---------- A cena ----------
function Palco({cena,quadro,chama,zona,parada,session,modo,exibicao,fusos}){
  const [busca,procura]=useState(''),[setor,foca]=useState(''),[fase,filtra]=useState(''),[lista,troca]=useState(()=>matchMedia('(max-width:650px) and (orientation:portrait)').matches),[zoom,amplia]=useState(1),[pagina,vai]=useState(0),[aberto,abre]=useState(''),[quieto,aquieta]=useState(calma),[tv,falhaTv]=useState('')
  const mapa=useRef(null),piso=useRef(null),centro=useRef(''),conta=usa(cena,'conta')||{fases:{},bandejas:{},pessoas:[]},grava=modo==='Ao vivo'
  useEffect(()=>{const m=matchMedia('(prefers-reduced-motion:reduce)'),f=()=>aquieta(m.matches);m.addEventListener('change',f);return ()=>m.removeEventListener('change',f)},[])
  // O filtro por situação usa a conta gravada, que muda junto com os fatos.
  const fases=useMemo(()=>fase?cena.fases():null,[fase,conta,cena]),alvo=sem(busca.trim())
  const visiveis=useMemo(()=>quadro.mesas.filter(m=>(!setor||m.setor===setor)&&(!fases||fases[m.id]===fase)&&(!alvo||sem(m.nome+' '+m.codigo+' '+m.funcao+' '+m.profissao).includes(alvo))),[quadro.mesas,setor,fases,fase,alvo])
  const todas=useMemo(()=>salas(visiveis,alvo||fase?[]:(quadro.vazias||[]).filter(v=>!setor||v.id===setor)),[visiveis,quadro.vazias,alvo,fase,setor]),paginas=Math.max(1,Math.ceil(todas.length/POR_PAGINA)),p=Math.min(pagina,paginas-1),aqui=todas.slice(p*POR_PAGINA,(p+1)*POR_PAGINA)
  const setores=useMemo(()=>[...new Map([...quadro.mesas.map(m=>[m.setor,m.sala]),...(quadro.vazias||[]).map(v=>[v.id,v.nome])])].sort((a,b)=>a[1].localeCompare(b[1],'pt-BR')),[quadro.mesas,quadro.vazias])
  const recomeca=()=>vai(0)
  const mesaDe=useMemo(()=>new Map(quadro.mesas.map(m=>[m.id,m])),[quadro.mesas])
  // Centralizar: limpa o que esconde o agente, vai à sala dele e põe a mesa no meio.
  function centraliza(id){procura('');foca('');filtra('');troca(false);const t=salas([...quadro.mesas],quadro.vazias||[]),i=t.findIndex(s=>s.mesas.some(m=>m.id===id));vai(Math.floor(Math.max(0,i)/POR_PAGINA));centro.current=id}
  useLayoutEffect(()=>{const id=centro.current;if(!id||lista)return;const e=mapa.current?.querySelector(`[data-ponto="mesa:${id}"]`);if(!e)return;centro.current='';meio(mapa.current,e);e.focus({preventScroll:true})})
  useArrasto(mapa,zoom,amplia);useSoVisivel(mapa,[aqui,lista])
  async function exibe(){try{await post('display/'+session.project,{mode:modo},session.csrf);location.replace('/?tv')}catch(e){falhaTv(e.message)}}
  const escritorios=[...new Set(aqui.map(s=>s.escritorio))],pessoas=conta.pessoas||[],filaTotal=quadro.fila,mesa=mesaDe.get(aberto),abrir=useCallback(id=>abre(id),[])
  return <>
    <ul className="totais" aria-label="Agentes por situação">{Object.entries(conta.fases).sort((a,b)=>LEGENDA.findIndex(l=>l[0]===a[0])-LEGENDA.findIndex(l=>l[0]===b[0])).map(([f,n])=><li key={f}><Icone fase={f}/><strong>{n}</strong> {f}</li>)}<li><strong data-queue>{filaTotal}</strong> na fila</li></ul>
    <div className="consulta">{exibicao}
      <Campo rotulo="Buscar agente">{l=><Caixa {...l} type="search" value={busca} onChange={e=>{procura(e.target.value);recomeca()}}/>}</Campo>
      <Campo rotulo="Setor">{l=><Selecao {...l} value={setor} onChange={e=>{foca(e.target.value);recomeca()}}><option value="">Todos</option>{setores.map(([k,n])=><option key={k} value={k}>{n}</option>)}</Selecao>}</Campo>
      <Campo rotulo="Situação">{l=><Selecao {...l} value={fase} onChange={e=>{filtra(e.target.value);recomeca()}}><option value="">Todas</option>{[...new Set(quadro.regras.fases)].map(f=><option key={f}>{f}</option>)}</Selecao>}</Campo>
      <div className="acoes"><Botao type="button" onClick={()=>troca(!lista)}>{lista?'Ver salas':'Modo lista'}</Botao>{!lista&&<><Botao type="button" aria-label="Ampliar" disabled={zoom>=2} onClick={()=>amplia(z=>Math.min(2,+(z+.2).toFixed(1)))}>＋</Botao><Botao type="button" aria-label="Reduzir" disabled={zoom<=.6} onClick={()=>amplia(z=>Math.max(.6,+(z-.2).toFixed(1)))}>−</Botao></>}
        <Botao type="button" onClick={()=>{procura('');foca('');filtra('');amplia(1);recomeca();mapa.current?.scrollTo(0,0)}}>Mapa geral</Botao><Botao type="button" aria-pressed={quieto} onClick={()=>aquieta(!quieto)}>Reduzir movimento</Botao></div>
    </div>
    <div className="cena-e-linha" data-quieto={quieto||undefined}>
      <div className="cena-lado">
        <div className={lista?'cena-lista':'cena'} ref={mapa} tabIndex={0} role="region" aria-label={lista?'Agentes em lista':'Mapa do escritório'} onKeyDown={e=>{const d={ArrowRight:[90,0],ArrowLeft:[-90,0],ArrowDown:[0,90],ArrowUp:[0,-90]}[e.key];if(d&&e.target===mapa.current){e.preventDefault();mapa.current.scrollBy(...d)}}}>
          {lista?<ul className="mesas-lista">{aqui.flatMap(s=>s.mesas).map(m=><li key={m.id}><Mesa {...{cena,m,abrir,aberto:aberto===m.id}} lista/></li>)}{!visiveis.length&&<li>{quadro.mesas.length?'Nenhum agente com este filtro.':'Nenhum agente nesta fábrica.'}</li>}</ul>
          :<div className="piso" ref={piso} style={{zoom}}>
            <div className="sala recepcao" data-sala="recepcao"><div className="entrada" data-ponto="entrada"><Movel tipo="entrada"/><strong>Entrada</strong><span>{plural(filaTotal,'trabalho','trabalhos')} na fila</span></div>
              <Biblioteca cena={cena}/>
              <div className="bandejas" data-ponto="responsavel">{pessoas.slice(0,8).map(h=>{const b=conta.bandejas[h.id];return <div key={h.id} className="bandeja" data-ponto={'bandeja:'+h.id} data-cheia={b?'':undefined}><Movel tipo="bandeja" cheia={!!b}/><strong>{h.nome}</strong><span>{b?[b.decidir&&`${b.decidir} a decidir`,b.responder&&plural(b.responder,'dúvida','dúvidas')].filter(Boolean).join(' · '):'Bandeja vazia'}</span></div>})}{pessoas.length>8&&<p>E mais {pessoas.length-8} responsáveis.</p>}</div><i className="porta" aria-hidden="true"/></div>
            {escritorios.map(o=><section key={o} className="andar" aria-label={o}><h3>{o}</h3><div className="salas">{aqui.filter(s=>s.escritorio===o).map(s=><div key={s.id} className="sala" data-sala={s.id}><h4>{s.nome}{s.parte&&<small> · sala {s.parte[0]} de {s.parte[1]}</small>}</h4>
              {s.mesas.length?<div className="mesas">{s.mesas.map(m=><Mesa key={m.id} {...{cena,m,abrir,aberto:aberto===m.id}}/>)}</div>:<div className="mesas vazias"><Movel tipo="mesa"/><Movel tipo="mesa"/><p>Sem agentes neste setor.</p></div>}<i className="porta" aria-hidden="true"/></div>)}</div></section>)}
            {!quadro.mesas.length&&!aqui.length&&<div className="salas"><div className="sala" data-sala="vazia"><h4>Primeira sala</h4><div className="mesas vazias"><Movel tipo="mesa"/><Movel tipo="mesa"/><Movel tipo="mesa"/></div><i className="porta" aria-hidden="true"/></div></div>}
            {!!quadro.mesas.length&&!aqui.length&&<p>Nenhum agente com este filtro.</p>}
            <Trajetos {...{cena,piso,quieto,parada,mesaDe,chave:p+setor+fase+alvo}}/>
          </div>}
        </div>
        {!quadro.mesas.length&&<Estado titulo="O escritório está vazio" texto="Cadastre o primeiro agente para ele ocupar uma mesa.">{quadro.abre.cadastra&&<Elo para={rotaDe('Pessoas e agentes')} className="botao">Cadastrar agentes</Elo>}</Estado>}
        <nav className="paginas" aria-label="Páginas de salas"><p>{plural(visiveis.length,'agente','agentes')} · página {p+1} de {paginas}</p><Botao type="button" disabled={!p} onClick={()=>vai(p-1)}>Anterior</Botao><Botao type="button" disabled={p+1>=paginas} onClick={()=>vai(p+1)}>Próxima</Botao></nav>
        <details><summary>Legenda e fuso horário</summary>{fusos}<ul className="legenda-cena">{LEGENDA.map(([f,t])=><li key={f}><Icone fase={f}/><strong>{f}</strong> {t}</li>)}</ul></details>
        {!!quadro.planos?.length&&<Planos planos={quadro.planos}/>}
        {modo!=='Reprodução histórica'&&<div className="acoes"><Botao type="button" disabled={parada} onClick={exibe}>TV · encerrar sessão e exibir totais</Botao>{tv&&<p role="alert">{tv}</p>}</div>}
      </div>
      <aside className="cena-ao-lado">{mesa&&<Painel key={aberto} {...{cena,mesa,chama,zona,grava,centraliza}} fecha={()=>{abre('');requestAnimationFrame(()=>mapa.current?.querySelector(`[data-ponto="mesa:${aberto}"]`)?.focus())}}/>}<Linha {...{cena,zona,abrir,mesa,liga:quadro.abre.atividade}}/></aside>
    </div></>
}
const LEGENDA=[['Ocioso','Sem trabalho com ele.'],['Recebendo','Um trabalho foi atribuído e espera na mesa.'],['Lendo','Abriu a entrada.'],['Pesquisando','Consulta uma base ou fonte.'],['Pensando','Uma chamada ao motor de IA está em curso.'],['Trabalhando','Produz o resultado ou usa uma ferramenta.'],['Conversando','Trocou mensagem em uma conversa.'],['Passando','Entregou ou passou o trabalho adiante.'],['Com dúvida','Fez uma pergunta e espera a resposta.'],['Aguardando aprovação','Uma pessoa precisa decidir.'],['Revisando','Corrige uma entrega devolvida.'],['Pausado','Alguém pausou.'],['Bloqueado','Falta uma condição para seguir.'],['Falha','A execução terminou em erro.'],['Concluindo','A entrega foi aceita agora.']]

const Mesa=React.memo(function Mesa({cena,m,abrir,aberto,lista}){
  const v=usa(cena,'mesa:'+m.id)||{fase:'Ocioso',n:0,fato:''}
  return <button type="button" className="desk" data-ponto={'mesa:'+m.id} data-fase={v.fase} data-fato={v.n||undefined} aria-pressed={aberto} onClick={()=>abrir(m.id)} aria-label={`${m.nome}, ${m.profissao}${m.chefia?', chefia':''} · ${v.fase}${v.demanda?', '+v.demanda:''}`}>
    {!lista&&<Personagem m={m} fase={v.fase} tipo={v.tipo}/>}<strong>{m.nome}</strong><span className="fase-mesa"><Icone fase={v.fase}/>{v.fase}</span>{lista?<small>{[m.sala,m.profissao,m.chefia&&'chefia',v.fato].filter(Boolean).join(' · ')}</small>:<small>{v.demanda||(m.chefia?'Chefia':m.profissao)}</small>}</button>
})
const Movel=({tipo,cheia})=><svg className="movel-svg" viewBox="0 0 64 44" aria-hidden="true">{tipo==='entrada'?<><path className="movel" d="M6 20h52v22H6z"/><path className="papel" d="M14 10h16v10H14zM18 5h16v15H18z"/><path className="tampo" d="M2 18h60v5H2z"/></>:tipo==='estante'?<><path className="movel" d="M6 2h52v40H6zM6 15h52M6 28h52"/><g fill="#c9793a"><path d="M10 5h4v10h-4zM16 7h4v8h-4zM30 5h5v10h-5zM12 18h5v10h-5zM24 19h4v9h-4zM44 18h5v10h-5z"/></g><g fill="#3f7fd0"><path d="M22 5h5v10h-5zM40 6h4v9h-4zM32 18h5v10h-5zM14 31h5v11h-5zM36 32h4v10h-4z"/></g></>:tipo==='bandeja'?<>{cheia&&<><path className="papel" d="M16 8h32v20H16z"/><path className="traco" d="M21 14h22M21 19h22"/></>}<path className="tampo" d="M6 26h8l4 8h28l4-8h8v14H6z"/></>:<><path className="tampo" d="M4 18h56v6H4z"/><path className="movel" d="M8 24h5v18H8zM51 24h5v18h-5z"/><path className="tela" d="M24 7h16l2 11H22z"/></>}</svg>
function Biblioteca({cena}){const n=(usa(cena,'conta')?.fases||{}).Pesquisando||0;return <div className="biblioteca" data-ponto="biblioteca" data-uso={n||undefined}><Movel tipo="estante"/><strong>Biblioteca</strong><span>{n?plural(n,'agente consulta','agentes consultam')+' agora':'Ninguém consulta agora'}</span></div>}

// Põe o elemento no meio da área que rola, sem mexer na página.
function meio(mapa,e){const a=mapa.getBoundingClientRect(),b=e.getBoundingClientRect();mapa.scrollBy(b.left+b.width/2-a.left-a.width/2,b.top+b.height/2-a.top-a.height/2)}
function useArrasto(mapa,zoom,amplia){
  const escala=useRef(zoom);escala.current=zoom
  useEffect(()=>{
    const no=mapa.current;if(!no)return;let de=null,pinca=null,andou=false
    const baixa=e=>{if(e.pointerType==='mouse'&&e.button===0)de={x:e.clientX,y:e.clientY,l:no.scrollLeft,t:no.scrollTop,id:e.pointerId};andou=false}
    const anda=e=>{if(!de)return;const x=e.clientX-de.x,y=e.clientY-de.y;if(!andou&&Math.hypot(x,y)<6)return;if(!andou){andou=true;no.setPointerCapture(de.id);no.dataset.arrasta=''}no.scrollLeft=de.l-x;no.scrollTop=de.t-y}
    const solta=()=>{de=null;delete no.dataset.arrasta}
    // Quem arrastou não queria abrir a mesa onde soltou.
    const clique=e=>{if(andou){e.stopPropagation();e.preventDefault();andou=false}}
    const dist=e=>Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY)
    const aperta=e=>{if(e.touches.length!==2){pinca=null;return}e.preventDefault();pinca??={d:Math.max(dist(e),1),z:escala.current};amplia(+Math.min(2,Math.max(.6,pinca.z*dist(e)/pinca.d)).toFixed(2))}
    const L=[['pointerdown',baixa],['pointermove',anda],['pointerup',solta],['pointercancel',solta],['click',clique,true],['touchmove',aperta,{passive:false}],['touchend',aperta]];L.forEach(a=>no.addEventListener(...a));return ()=>L.forEach(a=>no.removeEventListener(...a))
  },[])
}
// Só anima o que está à vista.
function useSoVisivel(mapa,quando){useEffect(()=>{const o=new IntersectionObserver(l=>l.forEach(e=>e.target.classList.toggle('freeze',!e.isIntersecting)));mapa.current?.querySelectorAll('.desk').forEach(d=>o.observe(d));return ()=>o.disconnect()},quando)}

// ---------- Documentos que andam ----------
function Trajetos({cena,piso,quieto,parada,mesaDe,chave}){
  const camada=useRef(null),vivos=useRef(new Map()),portas=useRef(new Set()),n=usa(cena,'passes'),modo=useRef({});modo.current={quieto,parada}
  // Onde fica cada ponto, em partes do piso: continua certo com qualquer ampliação.
  function acha(ponto,g){
    const no=piso.current,pega=k=>no.querySelector(`[data-ponto="${CSS.escape(k)}"]`),chefe=()=>{const c=mesaDe.get(g.agente)?.chefe;return c&&pega('mesa:'+c)}
    return ponto==='chefia'?chefe()||pega('entrada'):ponto==='responsavel'?pega('bandeja:'+mesaDe.get(g.agente)?.responsavel)||pega('responsavel'):pega(ponto)||(ponto.startsWith('bandeja:')?pega('responsavel'):null)
  }
  function caminho(a,b){
    const no=piso.current,f=no.getBoundingClientRect(),em=(x,y)=>[(x-f.left)/f.width*100,(y-f.top)/f.height*100],c=e=>{const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height*.45]},sa=a.closest('[data-sala]'),sb=b.closest('[data-sala]'),A=c(a),B=c(b)
    if(sa===sb)return {pontos:[A,[(A[0]+B[0])/2,Math.min(A[1],B[1])-14],B].map(p=>em(...p)),portas:[]}
    // Entre salas: sai pela porta, segue o corredor, sobe pelo vão ao lado da sala de destino e entra pela porta dela.
    const pa=sa.querySelector('.porta'),pb=sb.querySelector('.porta'),r=e=>e.getBoundingClientRect(),ra=r(pa),rb=r(pb),xa=ra.left+ra.width/2,xb=rb.left+rb.width/2,ca=r(sa).bottom+10,cb=r(sb).bottom+10,vao=Math.max(f.left+3,r(sb).left-8)
    const P=[A,[xa,r(sa).bottom-6],[xa,ca]];if(Math.abs(ca-cb)>12)P.push([vao,ca],[vao,cb]);P.push([xb,cb],[xb,r(sb).bottom-6],B);return {pontos:P.map(p=>em(...p)),portas:[pa,pb]}
  }
  const abrePorta=(p,atraso)=>{const an=p.animate([{transform:'scaleX(1)'},{transform:'scaleX(.25)',offset:.3},{transform:'scaleX(.25)',offset:.7},{transform:'scaleX(1)'}],{duration:520,delay:atraso});portas.current.add(an);an.onfinish=an.oncancel=()=>portas.current.delete(an)}
  function solta(g){
    const no=camada.current;if(!no||!piso.current)return false;const a=acha(g.de,g),b=acha(g.para,g)
    // Ponta em outra página de salas: a linha do tempo conta; a cena não inventa um trajeto que não cabe nela.
    if(!a||!b||a===b)return false
    const e=no.appendChild(document.createElement('i'));e.className='andando';e.dataset.tipo=g.tipo;e.dataset.fatos=g.fatos.join(' ');e.dataset.de=g.de;e.dataset.para=g.para;const id=g.n,conta=g.fatos.length
    const fim=()=>{e.remove();delete b.dataset.chegou;delete a.dataset.saiu;vivos.current.delete(id);segue()}
    if(modo.current.quieto){e.className='andando parado';a.dataset.saiu='';b.dataset.chegou='';const r=b.getBoundingClientRect(),f=piso.current.getBoundingClientRect();e.textContent=(g.tipo==='pergunta'?'Dúvida':g.tipo==='fala'?'Mensagem':'Recebeu')+(conta>1?` ×${conta}`:'');e.style.left=(r.left+r.width/2-f.left)/f.width*100+'%';e.style.top=(r.top-f.top)/f.height*100+'%';const t={pause(){clearTimeout(this.k)},play(){this.k=setTimeout(fim,1400)},cancel(){clearTimeout(this.k)}};t.play();vivos.current.set(id,t);return true}
    e.append(no.parentNode.querySelector(`template[data-tipo=${g.tipo}]`).content.cloneNode(true));if(conta>1){const s=document.createElement('b');s.textContent='×'+conta;e.append(s)}
    const {pontos,portas:saidas}=caminho(a,b),tam=pontos.slice(1).map((p,i)=>Math.hypot(p[0]-pontos[i][0],p[1]-pontos[i][1])),todo=tam.reduce((x,y)=>x+y,0)||1;let soma=0
    const quadros=pontos.map((p,i)=>{if(i)soma+=tam[i-1];return {left:p[0]+'%',top:p[1]+'%',offset:Math.min(1,soma/todo)}}),dura=cena.pressa()*(saidas.length?1.25:1),an=e.animate(quadros,{duration:dura,easing:'linear'});a.dataset.saiu=''
    saidas.forEach((p,i)=>abrePorta(p,i?Math.max(0,dura*quadros.at(-2).offset-250):Math.max(0,dura*quadros[1].offset-250)));an.onfinish=()=>{b.dataset.chegou='';e.style.left=quadros.at(-1).left;e.style.top=quadros.at(-1).top;setTimeout(fim,160)};vivos.current.set(id,an);return true
  }
  function segue(){if(modo.current.parada||document.hidden)return;while(vivos.current.size<6&&cena.passes.length)for(const g of cena.proximos(1))solta(g)}
  useEffect(()=>{if(n)segue()});useEffect(()=>{for(const a of [...vivos.current.values(),...portas.current])parada?a.pause():a.play();if(!parada)segue()},[parada])
  // Trocar de página encerra o que estava andando nela.
  useEffect(()=>()=>{for(const a of vivos.current.values())a.cancel();vivos.current.clear();camada.current?.replaceChildren()},[chave])
  return <><div className="trajetos" ref={camada} aria-hidden="true"/>{['documento','pergunta','resposta','fala'].map(t=><Molde key={t} tipo={t}/>)}</>
}
const Molde=({tipo})=>{const r=useRef(null),fonte=useRef(null);useEffect(()=>{r.current.content.replaceChildren(fonte.current.firstChild.cloneNode(true))},[]);return <><template ref={r} data-tipo={tipo}/><span hidden ref={fonte}><Envelope tipo={tipo}/></span></>}

// ---------- Ao lado da cena ----------
function Painel({cena,mesa,chama,zona,grava,fecha,centraliza}){
  const v=usa(cena,'mesa:'+mesa.id),[d,poe]=useState(null),[erro,falha]=useState(''),titulo=useRef(null)
  useEffect(()=>{titulo.current?.focus({preventScroll:true});titulo.current?.scrollIntoView({block:'nearest'})},[])
  useEffect(()=>{if(!grava)return;let vivo=true;const t=setTimeout(()=>chama('agente',{id:mesa.id}).then(r=>{if(vivo){poe(r);falha('')}}).catch(e=>vivo&&falha(e.message)),d?600:0);return ()=>{vivo=false;clearTimeout(t)}},[mesa.id,v?.n,grava])
  const [,bate]=useState(0);useEffect(()=>{const t=setInterval(()=>bate(n=>n+1),5000);return ()=>clearInterval(t)},[]);const ha=t=>'há '+duration(Math.max(0,cena.hora()-(typeof t==='number'?t:Date.parse(t))))
  return <section className="painel-agente" aria-label="Ficha do agente" onKeyDown={e=>{if(e.key==='Escape')fecha()}}>
    <h3 tabIndex={-1} ref={titulo}>{mesa.nome}</h3><p className="fase-mesa"><Icone fase={v?.fase}/><strong>{v?.fase}</strong>{v?.n?` · ${v.fato}${v.desde?' · '+ha(v.desde):''}`:' · sem trabalho com ele agora'}</p>
    <Dados itens={[['Profissão',mesa.profissao],['Setor',mesa.sala],grava&&['Chefe',d?d.chefe||'Sem chefia':'…'],grava&&['Responsável',d?d.responsavel:'…']]}/>
    {erro&&<p role="alert">{erro}</p>}
    {d&&<>{d.persona&&<p>Personalidade {d.persona}{d.especialidades.length>0&&' · Especializações '+d.especialidades.join(', ')}</p>}
      {d.abertas.length>0&&<><h4>Com ele agora</h4><ul className="ligados">{d.abertas.map(x=><li key={x.id}><span>{d.abre.atividade?<Elo para={rotaDe('Minha fila',x.id)}>{x.titulo||x.demanda||x.tipo}</Elo>:x.demanda||x.tipo}<small>{x.fase} · {ha(x.desde)}</small></span></li>)}</ul>{d.total>d.abertas.length&&<p>E mais {d.total-d.abertas.length}.</p>}</>}
      <h4>Últimas passagens</h4>{d.passagens.length?<ol className="historico">{d.passagens.map(x=><li key={x.n}><strong>{x.texto}</strong><small>{quando(x.utc,zona)}{caminhoEm(x)}</small></li>)}</ol>:<p>Nenhum trabalho passou por ele ainda.</p>}</>}
    <div className="acoes">{d?.abre.monitor&&<Elo para={rotaDe('Agentes',mesa.id)} className="botao">Abrir no monitor</Elo>}<Botao type="button" onClick={()=>centraliza(mesa.id)}>Centralizar no mapa</Botao><Botao type="button" onClick={fecha}>Fechar ficha</Botao></div>
  </section>
}
const caminhoEm=x=>x.de&&x.para?` · de ${x.de.nome} para ${x.para.nome}`:x.para?` · para ${x.para.nome}`:x.de?` · de ${x.de.nome}`:''
const TIPOS={passagem:['Passagens',x=>['atribuída','transferida','entregue','retomada','devolvida'].includes(x.fato)],pessoas:['Dúvidas e decisões',x=>['pergunta','respondida','aguarda decisão','aceita','devolvida','reprovada'].includes(x.fato)],problemas:['Avisos e erros',x=>x.nivel!=='Informação'],conversas:['Conversas',x=>x.fato==='conversa']}
// Os mesmos fatos da cena, em texto. É por aqui que o leitor de tela acompanha.
function Linha({cena,zona,abrir,mesa,liga}){
  const linha=usa(cena,'linha')||[],novos=usa(cena,'novos')||0,[busca,procura]=useState(''),[tipo,filtra]=useState(''),[so,limita]=useState(false),[mais,mostra]=useState(30),[recado,diz]=useState(''),dito=useRef(novos),alvo=sem(busca.trim())
  // Um aviso a cada vinte segundos, no máximo, com o total. O detalhe está na lista.
  useEffect(()=>{const t=setInterval(()=>{const n=cena.le('novos')||0,d=n-dito.current;if(!d)return;dito.current=n;const x=cena.linha.at(-1);diz(`${plural(d,'fato novo','fatos novos')}. Último: ${x.nome}, ${x.texto.toLowerCase()}.`)},20000);return ()=>clearInterval(t)},[cena])
  const itens=useMemo(()=>linha.filter(x=>(!tipo||TIPOS[tipo][1](x))&&(!so||!mesa||x.agente===mesa.id)&&(!alvo||sem([x.nome,x.texto,x.demanda,x.de?.nome,x.para?.nome,x.fase].join(' ')).includes(alvo))).reverse(),[linha,tipo,so,mesa,alvo])
  return <section className="linha-cena" aria-label="Linha do tempo"><h3>Linha do tempo</h3><p className="so-leitor" role="status">{recado}</p>
    <div className="consulta"><Campo rotulo="Buscar na linha do tempo">{l=><Caixa {...l} type="search" value={busca} onChange={e=>procura(e.target.value)}/>}</Campo><Campo rotulo="Mostrar">{l=><Selecao {...l} value={tipo} onChange={e=>filtra(e.target.value)}><option value="">Todos os fatos</option>{Object.entries(TIPOS).map(([k,[n]])=><option key={k} value={k}>{n}</option>)}</Selecao>}</Campo></div>
    {mesa&&<label className="so-este"><Caixa type="checkbox" checked={so} onChange={e=>limita(e.target.checked)}/> Só {mesa.nome}</label>}
    {itens.length?<ol className="historico" aria-live="off">{itens.slice(0,mais).map(x=><li key={x.n} data-n={x.n} data-nivel={x.nivel}><strong>{x.nome}</strong><span>{x.fase&&<Icone fase={x.fase}/>}{x.texto}{caminhoEm(x)}</span><small>{x.utc&&horas(x.utc,zona)}{x.demanda&&' · '}{x.demanda&&(liga&&!x.atividade.startsWith('conversa-')?<Elo para={rotaDe('Minha fila',x.atividade)}>{x.demanda}</Elo>:x.demanda)}</small></li>)}</ol>:<p>{linha.length?'Nenhum fato com este filtro.':'Quando um agente receber trabalho, os fatos aparecem aqui.'}</p>}
    {itens.length>mais&&<Botao type="button" onClick={()=>mostra(mais+30)}>Mostrar mais {Math.min(30,itens.length-mais)}</Botao>}
  </section>
}
const Planos=({planos})=><section aria-label="Planos dos orquestradores"><h3>Planos dos orquestradores</h3>{planos.map((p,i)=><details key={p.id} open={!i}><summary>{p.title} · {p.status} · {p.done}/{p.total} tarefas aprovadas</summary><Progresso rotulo="Tarefas aprovadas" valor={p.done} max={p.total} texto={`${p.done} de ${p.total}`}/>
  <ul>{p.tree.map(n=><li key={n.orchestrator}><strong>{n.orchestrator}</strong><ul>{n.tasks.map((t,i)=><li key={i}>{t.title} · {t.persona} · {t.agent} · {t.status}</li>)}</ul></li>)}</ul></details>)}</section>

// ---------- Reprodução ----------
function Reproducao({chama,cena,zona,session,exibicao,fusos}){
  const [base,poe]=useState(null),[trecho,muda]=useState(null),[em,vai]=useState(0),[toca,liga]=useState(false),[erro,falha]=useState(''),relogio=useRef(0);relogio.current=trecho?.fatos[em-1]?.utc||trecho?.fatos[0]?.utc
  cena.hora=()=>relogio.current?Date.parse(relogio.current):Date.now()
  const monta=(q,t,n)=>{cena.monta({...q,cursor:t.fatos[0]?t.fatos[0].n-1:0,abertas:t.abertas,breves:t.breves,linha:[]});for(const x of t.fatos.slice(0,n))cena.aplica(x);cena.cursor=n?t.fatos[n-1].n:cena.cursor;for(const id of cena.mesas.keys())cena.assenta(id);cena.linha=t.fatos.slice(0,n);cena.poe('linha',cena.linha);cena.conta()}
  async function le(antes){liga(false);try{const q=base||await chama('quadro'),t=await chama('reproducao',antes?{antes}:{});relogio.current=t.fatos[0]?.utc;monta(q,t,0);poe({...q,fila:0,planos:[]});muda(t);vai(0);falha('')}catch(e){falha(e.message)}}
  useEffect(()=>{le()},[cena])
  // Para trás, refaz a partir do começo do trecho. Para a frente, um fato por vez, com o trajeto dele.
  const salta=n=>{liga(false);relogio.current=trecho.fatos[Math.max(0,n-1)]?.utc;if(n===em+1)cena.recebe([trecho.fatos[em]]);else monta(base,trecho,n);vai(n)}
  useEffect(()=>{if(!toca||!trecho)return;if(em>=trecho.fatos.length){liga(false);return}const t=setTimeout(()=>{relogio.current=trecho.fatos[em].utc;cena.recebe([trecho.fatos[em]]);vai(em+1)},1100);return ()=>clearTimeout(t)},[toca,em,trecho])
  if(erro)return <>{exibicao}<Estado tipo="erro" texto={erro}/></>;if(!trecho)return <Estado tipo="carregando"/>
  if(!trecho.fatos.length)return <>{exibicao}<Estado titulo="Nada para reproduzir" texto="Os fatos dos últimos 30 dias aparecem aqui."/></>
  const x=trecho.fatos[Math.max(0,em-1)]
  return <><div className="faixa" role="note"><strong>Reprodução</strong> Isto já aconteceu. Um fato por vez, na ordem em que foi gravado. Os últimos 30 dias ficam disponíveis.</div>
    <div className="reproducao"><Campo rotulo="Fato">{l=><Caixa {...l} type="range" min={0} max={trecho.fatos.length} value={em} aria-valuetext={`${em} de ${trecho.fatos.length}, ${quando(x.utc,zona)}`} onChange={e=>salta(+e.target.value)}/>}</Campo><p>{em} de {trecho.fatos.length} · {quando(x.utc,zona)}{em>0&&<> · <strong>{x.nome}</strong>: {x.texto}{caminhoEm(x)}</>}</p>
      <div className="acoes"><Botao type="button" className="principal" onClick={()=>{if(em>=trecho.fatos.length)salta(0);liga(!toca)}}>{toca?'Pausar':'Reproduzir'}</Botao><Botao type="button" disabled={!em} onClick={()=>salta(em-1)}>Voltar um</Botao><Botao type="button" disabled={em>=trecho.fatos.length} onClick={()=>salta(em+1)}>Avançar um</Botao><Botao type="button" disabled={!trecho.antes} onClick={()=>le(trecho.antes)}>Trecho anterior</Botao></div></div>
    <Palco {...{cena,chama,zona,session,exibicao,fusos}} quadro={base} parada={false} modo="Reprodução histórica"/></>
}
