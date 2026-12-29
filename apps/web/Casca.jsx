import React,{Suspense,lazy,useEffect,useRef,useState} from 'react'
import {ChevronDown,Factory,History,Moon,Star,Sun} from 'lucide-react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {post} from './api.js'
import {ir} from './rotas.js'
import Elo from './Elo.jsx'
import {categorias,visiveis,partes,podeParte,resolver,endereco,buscar} from './telas.js'
import {Caminho} from './componentes/caminho.jsx'
import {useMeu,meu,guardaMeu,comNovo,vira as alterna} from './pessoal.js'
import {useAtalhos} from './atalhos.js'
import {tema,mudarTema,TEMAS} from './tema.js'
import {Selo} from './Pecas.jsx'
import './casca.css'
const Atalhos=lazy(()=>import('./Atalhos.jsx')),Relogio=lazy(()=>import('./Relogio.jsx'))

const ICONES={visao:'M4 4h7v9H4zM13 4h7v5h-7zM13 11h7v9h-7zM4 15h7v5H4z',inicio:'M3 11 12 4l9 7v9h-6v-6H9v6H3z',trabalho:'M4 7h16v13H4zM9 7V4h6v3M4 12h16',acompanhar:'M3 20h18M6 16v-5M11 16V6M16 16v-8M20 16v-3',cadastros:'M4 5h16M4 12h16M4 19h16M8 3v4M15 10v4M10 17v4',conhecimento:'M12 6c-2-2-5-2-9-2v14c4 0 7 0 9 2 2-2 5-2 9-2V4c-4 0-7 0-9 2zM12 6v14',processos:'M4 4h6v5H4zM14 15h6v5h-6zM7 9v8h7',producao:'M4 20l4-1L19 8l-3-3L5 16zM14 7l3 3',engenharia:'M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16',qualidade:'M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM8 12l3 3 5-6',atendimento:'M4 13a8 8 0 0 1 16 0M4 13v5h3v-5zM17 13v5h3v-5zM20 18c0 2-3 3-6 3',inteligencia:'M8 8h8v8H8zM5 5h14v14H5zM9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3',integracoes:'M9 7V3M15 7V3M6 7h12v4a6 6 0 0 1-12 0zM12 17v4',governanca:'M12 3v18M5 7h14M5 7l-3 7h6zM19 7l-3 7h6zM8 21h8',sistema:'M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM12 3v3M12 18v3M3 12h3M18 12h3M6 6l2 2M16 16l2 2M18 6l-2 2M8 16l-2 2',menu:'M4 6h16M4 12h16M4 18h16',busca:'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM16 16l5 5',aviso:'M6 17V11a6 6 0 0 1 12 0v6l2 2H4zM10 21h4',conta:'M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM4 21c0-5 4-7 8-7s8 2 8 7',fechar:'M5 5l14 14M19 5L5 19'}
export const Icone=({nome})=><svg className="icone" viewBox="0 0 24 24" aria-hidden="true"><path d={ICONES[nome]}/></svg>
const guarda=(k,v)=>{try{if(v===undefined)return JSON.parse(localStorage.getItem('forgeia.'+k));localStorage.setItem('forgeia.'+k,JSON.stringify(v))}catch{return null}}
function useMedia(q){
  const [on,set]=useState(()=>matchMedia(q).matches)
  useEffect(()=>{const m=matchMedia(q),f=()=>set(m.matches);m.addEventListener('change',f);return ()=>m.removeEventListener('change',f)},[q])
  return on
}
export const Faixa=()=>{const d=document.getElementById('root').dataset;return d.ambiente?<p className="ambiente">{d.ambiente}<span> · {d.endereco}</span></p>:null}

// Menu por categoria. A categoria da tela aberta fica sempre aberta; as outras, como a pessoa deixou.
// O que espera uma decisão da pessoa. O número também sai na descrição do endereço, para quem ouve a tela.
function useEspera(session,rights){
  const [n,set]=useState(0),tem=!rights?.paginas||rights.paginas.includes('Minha fila')
  useEffect(()=>{
    if(!tem||session.extras===false)return
    let vivo=true
    const ver=()=>document.hidden||post('atividades/'+session.project,{op:'contagem'},session.csrf).then(r=>{if(vivo)set(r.decidir)}).catch(()=>{})
    ver();const t=setInterval(ver,60000);addEventListener('forgeia-atividades',ver);return ()=>{vivo=false;clearInterval(t);removeEventListener('forgeia-atividades',ver)}
  },[session.csrf,tem])
  return n
}
function Menu({rights,session,rota,fechados,estreito,expandir,espera}){
  const [abertas,abrir]=useState(()=>guarda('menu.abertas')||[]),caixa=useRef(null),lista=visiveis(rights,session)
  useEffect(()=>{
    const e=caixa.current?.parentElement;if(!e)return
    e.scrollTop=guarda('menu.rolagem')||0;const f=()=>guarda('menu.rolagem',e.scrollTop);e.addEventListener('scroll',f)
    // Sem scrollIntoView: ele faria a tecla Tab começar no meio do menu.
    const aqui=e.querySelector('[aria-current=page]')?.getBoundingClientRect(),vista=e.getBoundingClientRect()
    if(aqui&&(aqui.top<vista.top||aqui.bottom>vista.bottom))e.scrollTop+=aqui.top-vista.top-vista.height/2
    return ()=>e.removeEventListener('scroll',f)
  },[estreito])
  const vira=k=>{const v=abertas.includes(k)?abertas.filter(x=>x!==k):[...abertas,k];abrir(v);guarda('menu.abertas',v)}
  return <nav aria-label="Menu principal" className="menu" ref={caixa}>
    <Elo para="/" className="item topo-menu" aria-current={rota.caminho==='/'?'page':undefined} title={estreito?'Início':undefined}><Icone nome="inicio"/><span>Início</span></Elo>
    {lista.filter(t=>t.categoria==='inicio').map(t=><Elo key={t.chave} para={endereco(t,partes(t,rights,session)[0])} className="item" aria-current={rota.tela===t?'page':undefined} title={estreito?t.nome:undefined}><Icone nome="visao"/><span>{t.nome}</span></Elo>)}
    {categorias.filter(c=>c.chave!=='inicio').map(c=>{
      const dela=lista.filter(t=>t.categoria===c.chave);if(!dela.length)return null
      const minha=rota.tela?.categoria===c.chave,on=!estreito&&(minha||abertas.includes(c.chave)),id='menu-'+c.chave
      return <div key={c.chave} className="grupo"><button type="button" className="item" aria-expanded={on} aria-controls={on?id:undefined} data-atual={minha||undefined} title={estreito?c.nome:undefined}
          onClick={()=>{if(estreito){expandir();if(!abertas.includes(c.chave))vira(c.chave)}else if(!minha)vira(c.chave)}}><Icone nome={c.chave}/><span>{c.nome}</span>{c.chave==='trabalho'&&!on&&espera>0&&<b className="aviso-menu" aria-hidden="true">{espera>99?'99+':espera}</b>}</button>
        {on&&<ul id={id}>{dela.map(t=>{const ps=partes(t,rights,session),fora=ps.every(p=>p.modulo&&fechados[p.modulo]);return <li key={t.chave}><Elo para={endereco(t,ps[0])} aria-current={rota.tela===t?'page':undefined} aria-description={t.chave==='atividades'&&espera?espera+(espera===1?' espera':' esperam')+' por você':undefined}>{t.nome}{t.chave==='atividades'&&espera>0&&<b className="aviso-menu" aria-hidden="true">{espera>999?'999+':espera}</b>}{fora&&<small> · indisponível</small>}</Elo></li>})}
          {c.chave==='sistema'&&<li><Elo para="/status">Status</Elo></li>}</ul>}</div>})}
    {!lista.some(t=>t.categoria==='sistema')&&<Elo para="/status" className="item" title={estreito?'Status':undefined}><Icone nome="sistema"/><span>Status</span></Elo>}
  </nav>
}
function Busca({rights,session,fechados}){
  const [q,setQ]=useState(''),[em,mover]=useState(0),[on,abrir]=useState(false),caixa=useRef(null),campo=useRef(null)
  const lista=buscar(q,rights,session),mostra=on&&!!q.trim()
  useEffect(()=>{
    const f=e=>{if(!caixa.current?.contains(e.target))abrir(false)}
    const t=e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();campo.current?.focus()}}
    addEventListener('pointerdown',f);addEventListener('keydown',t);return ()=>{removeEventListener('pointerdown',f);removeEventListener('keydown',t)}
  },[])
  async function escolher(x){if(await ir(endereco(x.tela,x.parte))){setQ('');abrir(false);campo.current?.blur()}}
  function tecla(e){
    if(e.key==='Escape'){setQ('');abrir(false)}
    if(!lista.length)return
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();mover((em+(e.key==='ArrowDown'?1:lista.length-1))%lista.length)}
    if(e.key==='Enter'){e.preventDefault();escolher(lista[Math.min(em,lista.length-1)])}
  }
  return <div className="busca" ref={caixa} role="search"><Icone nome="busca"/>
    <Caixa ref={campo} id="busca-telas" type="search" role="combobox" aria-label="Buscar telas" placeholder="O que você quer fazer?" title="Atalho: Ctrl+K, ⌘K ou /" aria-expanded={mostra} aria-controls="telas-achadas" aria-autocomplete="list" aria-activedescendant={mostra&&lista.length?'achada-'+Math.min(em,lista.length-1):undefined} autoComplete="off" value={q} onFocus={()=>abrir(true)} onChange={e=>{setQ(e.target.value);mover(0);abrir(true)}} onKeyDown={tecla}/>
    {mostra&&<div className="achadas"><ul id="telas-achadas" role="listbox" aria-label="Telas encontradas">{lista.map((x,i)=>{const nome=x.parte.modulo||x.parte.pagina,duas=x.tela.partes.length>1;return <li key={nome} id={'achada-'+i} role="option" aria-selected={i===Math.min(em,lista.length-1)} data-nome={nome} onClick={()=>escolher(x)}>
        <strong>{x.tela.nome}{duas&&' › '+x.parte.nome}</strong><small>{categorias.find(c=>c.chave===x.tela.categoria).nome} · {x.parte.sobre||x.tela.sobre}{fechados[nome]?' Indisponível neste ambiente.':''}</small></li>})}</ul>
      <p role="status">{lista.length?'':'Nenhuma tela com estas palavras. Tente outra, como “suspender” ou “custo”.'}</p></div>}
  </div>
}
// Indicador discreto. Texto e cor mudam juntos.
export function Sinal(){
  const [s,set]=useState(null)
  useEffect(()=>{
    let vivo=true
    const ver=()=>document.hidden||post('status/ver').then(r=>{if(vivo)set(r)}).catch(()=>{if(vivo)set({situacao:'indisponivel'})})
    ver();const t=setInterval(ver,20000);return ()=>{vivo=false;clearInterval(t)}
  },[])
  const [cor,texto]=!s?['','Verificando']:s.situacao!=='operacional'?['ruim','Com problema']:s.avisos?['aviso',s.avisos===1?'1 aviso':s.avisos+' avisos']:['bom','No ar']
  return <Elo para="/status" className="sinal" data-cor={cor} aria-label={'Situação dos serviços: '+texto}><i aria-hidden="true"/><span>{texto}</span></Elo>
}
function Avisos({session,rights}){
  const [n,set]=useState(0),tem=!rights?.modulos||'Notificações' in rights.modulos
  useEffect(()=>{
    if(!tem)return
    let vivo=true
    const ver=()=>document.hidden||post('admin/'+session.project,{area:'Notificações',op:'list',args:{},expected:0},session.csrf).then(d=>{if(vivo)set((d.jobs||[]).filter(j=>j.state==='Entregue'&&j.channel==='Interna').length)}).catch(()=>{})
    ver();const t=setInterval(ver,120000);return ()=>{vivo=false;clearInterval(t)}
  },[session.csrf,tem])
  if(!tem)return null
  const alvo=visiveis(rights,session).flatMap(t=>t.partes.map(p=>[t,p])).find(([,p])=>p.modulo==='Notificações')
  return alvo?<Elo para={endereco(...alvo)} className="botao-topo" aria-label={n?`Avisos: ${n} por ler`:'Avisos: nenhum por ler'}><Icone nome="aviso"/>{n>0&&<b>{n}</b>}</Elo>:null
}
function Conta({session,sair,atalhos}){
  const [on,abrir]=useState(false),[modo,setModo]=useState(tema()),caixa=useRef(null)
  useEffect(()=>{const f=()=>setModo(tema());addEventListener('forgeia-tema',f);return ()=>removeEventListener('forgeia-tema',f)},[])
  useEffect(()=>{const f=e=>{if(e.type==='keydown'?e.key==='Escape':!caixa.current?.contains(e.target))abrir(false)};addEventListener('pointerdown',f);addEventListener('keydown',f);return ()=>{removeEventListener('pointerdown',f);removeEventListener('keydown',f)}},[])
  return <div className="conta" ref={caixa}><button type="button" className="botao-topo" aria-expanded={on} aria-label={'Conta de '+session.name} onClick={()=>abrir(!on)}><Icone nome="conta"/><span className="so-largo">{session.name}</span></button>
    {on&&<div className="folha"><p><strong>{session.name}</strong><small>{session.job||'Sem função no processo'}{session.admin?' · administra a instância':''}</small></p>
      <Elo para="/minha-conta" onClick={()=>abrir(false)}>Minha conta</Elo>
      <label>Aparência<Selecao value={modo} onChange={e=>{mudarTema(e.target.value);setModo(e.target.value);dispatchEvent(new Event('forgeia-tema'))}}>{Object.entries(TEMAS).map(([k,v])=><option key={k} value={k}>{v}</option>)}</Selecao></label>
      <Botao type="button" onClick={()=>{abrir(false);atalhos()}}>Atalhos de teclado</Botao><a href="/?tv">Modo TV</a><Botao type="button" onClick={sair}>Sair</Botao></div>}</div>
}
// Claro ou escuro com um clique. A escolha completa, com "como no sistema", fica na conta.
function Tema(){
  const [escuro,set]=useState(()=>document.documentElement.dataset.modo==='escuro')
  useEffect(()=>{const o=new MutationObserver(()=>set(document.documentElement.dataset.modo==='escuro'));o.observe(document.documentElement,{attributes:true,attributeFilter:['data-modo']});return ()=>o.disconnect()},[])
  const D=escuro?Sun:Moon,nome=escuro?'Usar cores claras':'Usar cores escuras'
  return <button type="button" className="botao-topo troca-tema" aria-label={nome} title={nome} onClick={()=>{mudarTema(escuro?'claro':'escuro');dispatchEvent(new Event('forgeia-tema'))}}><D aria-hidden="true" size={20}/></button>
}
// Marca e fábrica ativa, no alto do menu. Com o menu recolhido, a fábrica vira um botão que o abre.
function Lugar({session,exemplo,trocar,estreito,expandir}){
  const varias=!exemplo&&session.factories?.length>1
  return <div className="lugar"><Elo para="/" className="marca" aria-label="ForgeIA Lab, início"><b aria-hidden="true">◈</b>{!estreito&&<span>ForgeIA Lab</span>}</Elo>
    {estreito?<button type="button" className="botao-topo" aria-label={'Fábrica: '+session.factory} title={session.factory} onClick={expandir}><Factory aria-hidden="true" size={20}/></button>:
      <div className="fabrica"><Factory aria-hidden="true" size={18}/>{varias?<Selecao aria-label="Fábrica" value={session.project} onChange={e=>trocar(e.target.value)}>{session.factories.map(f=><option key={f.project} value={f.project}>{f.name}</option>)}</Selecao>:<span>{session.factory}</span>}</div>}</div>
}
// Telas que a pessoa marcou e as que abriu há pouco. Só aparecem as que ela ainda pode abrir.
function Minhas({rights,session,rota,estreito}){
  const [favoritas]=useMeu('telas.favoritas',NADA),[recentes]=useMeu('telas.recentes',NADA),[on,abrir]=useMeu('telas.recentes.on',false)
  if(estreito)return null
  const mostra=l=>l.map(u=>[u,resolver(u.split('?')[0],Object.fromEntries(new URLSearchParams(u.split('?')[1]||'')))]).filter(([,x])=>x?.tela&&podeParte(x.parte,rights,session)),fav=mostra(favoritas),rec=mostra(recentes).filter(([u])=>u!==rota.aqui&&!favoritas.includes(u)).slice(0,5)
  if(!fav.length&&!rec.length)return null
  const nome=x=>x.tela.nome+(x.parte!==x.tela.partes[0]?' › '+x.parte.nome:''),lista=l=><ul>{l.map(([u,x])=><li key={u}><Elo para={u} aria-current={u===rota.aqui?'true':undefined}>{nome(x)}</Elo></li>)}</ul>
  return <nav className="minhas" aria-label="Favoritos e recentes">{fav.length>0&&<><p><Star aria-hidden="true" size={16}/> Favoritos</p>{lista(fav)}</>}
    {rec.length>0&&<><button type="button" className="item" aria-expanded={on} onClick={()=>abrir(!on)}><History aria-hidden="true" size={16}/><span>Abertos há pouco</span><ChevronDown aria-hidden="true" size={16} className="ponta"/></button>{on&&lista(rec)}</>}</nav>
}
const NADA=[]
function Favorita({aqui,titulo}){
  const [l,set]=useMeu('telas.favoritas',NADA),on=l.includes(aqui),nome=on?'Tirar dos favoritos':'Guardar nos favoritos'
  return <button type="button" className="botao-topo favorita" aria-pressed={on} aria-label={nome+': '+titulo} title={nome} onClick={()=>set(alterna(l,aqui,30))}><Star aria-hidden="true" size={20} fill={on?'currentColor':'none'}/></button>
}
function Gaveta({fechar,children}){
  const caixa=useRef(null)
  useEffect(()=>{caixa.current?.showModal()},[])
  return <dialog ref={caixa} className="gaveta" aria-label="Menu" onClose={fechar} onClick={e=>{if(e.target===caixa.current||e.target.closest('a'))fechar()}}><button type="button" className="botao-topo" aria-label="Fechar menu" onClick={fechar}><Icone nome="fechar"/></button>{children}</dialog>
}
export default function Casca({session,rights,rota,fechados,trocar,sair,erro,exemplo,titulo,categoria,selo,abas,children}){
  const largo=useMedia('(min-width:1101px)'),tablet=useMedia('(min-width:641px) and (max-width:1100px)'),comecouMini=useState(()=>matchMedia('(max-width:280px)').matches)[0],mini=useMedia('(max-width:280px)')&&comecouMini,[inteira,mostraTudo]=useState(()=>{try{return sessionStorage.getItem('forgeia.inteira')==='sim'}catch{return false}}),folgado=useMedia('(min-width:1180px)'),[estreito,encolher]=useState(()=>!!guarda('menu.estreito')),[gaveta,abrir]=useState(false),[atalhos,listar]=useState(false),h1=useRef(null),primeira=useRef(true),conteudo=useRef(null)
  const lugar=rota.caminho,aqui=rota.aqui
  useAtalhos({mostrar:()=>listar(true)})
  // Trocou de tela: o leitor de tela e o teclado começam pelo título novo.
  useEffect(()=>{if(primeira.current){primeira.current=false;return}if(conteudo.current)conteudo.current.scrollTop=0;h1.current?.focus({preventScroll:true});abrir(false)},[lugar.split('/').slice(0,3).join('/')])
  useEffect(()=>{document.title=titulo+' · ForgeIA Lab'},[titulo])
  useEffect(()=>{if(aqui)guardaMeu('telas.recentes',comNovo(meu('telas.recentes',NADA),aqui,8))},[aqui])
  const espera=useEspera(session,rights),vira=v=>{encolher(v);guarda('menu.estreito',v)},fino=!gaveta&&(tablet||largo&&estreito),amplia=()=>largo?vira(false):abrir(true)
  const trilha=lugar!=='/'&&<Caminho className="trilha" itens={[{nome:'Início',para:'/'},...(categoria&&categoria!=='Início'?[{nome:categoria}]:[]),...(folgado?[{nome:titulo,para:rota.registro?aqui:undefined}]:[])]}/>
  const menu=<><Lugar {...{session,exemplo,trocar}} estreito={fino} expandir={amplia}/><div className="rola-menu"><Minhas {...{rights,session,rota}} estreito={fino}/><Menu {...{rights,session,rota,fechados,espera}} estreito={fino} expandir={amplia}/></div></>
  // A tela pequena demais mostra só as pendências. Só vale para quem abriu já pequena: o zoom alto no meio de um cadastro não pode apagar o que foi digitado.
  if(mini&&!inteira&&lugar!=='/minha-conta')return <Suspense fallback={null}><Relogio {...{session,rota}} completa={()=>{try{sessionStorage.setItem('forgeia.inteira','sim')}catch{}mostraTudo(true)}}>{children}</Relogio></Suspense>
  return <div className="casca" data-menu={tablet||largo&&estreito?'estreito':largo?'aberto':'gaveta'}>
    <a className="pular" href="#conteudo" onClick={e=>{e.preventDefault();h1.current?.focus()}}>Ir para o conteúdo</a>
    {(largo||tablet)&&<aside className="lateral">{!gaveta&&menu}</aside>}{!largo&&gaveta&&<Gaveta fechar={()=>abrir(false)}>{menu}</Gaveta>}
    <div className="palco"><header className="barra"><button type="button" className="botao-topo" aria-label={!largo?'Abrir menu':estreito?'Mostrar os nomes do menu':'Recolher o menu'} aria-expanded={largo?!estreito:gaveta} onClick={()=>largo?vira(!estreito):abrir(true)}><Icone nome="menu"/></button>
      {folgado&&trilha}<Faixa/><Busca {...{rights,session,fechados}}/><Sinal/><Avisos {...{session,rights}}/><Tema/><Conta {...{session,sair}} atalhos={()=>listar(true)}/></header>
    {exemplo}
    {erro&&<p role="alert" className="recado">{erro}</p>}
      <main id="conteudo"><div className="cabeca"><div className="nome">{!folgado&&trilha}
          <h1 ref={h1} tabIndex={-1}>{titulo}</h1>{aqui&&<Favorita {...{aqui,titulo}}/>}{selo&&<Selo natureza={selo}/>}</div>
          <div id="acoes-tela" className="acoes-tela"/>{abas}</div>
        <div className="rolagem-tela" ref={conteudo} id="rolagem" tabIndex={-1}>{children}</div></main></div>
    {atalhos&&<Suspense fallback={null}><Atalhos fechar={()=>listar(false)}/></Suspense>}</div>
}
