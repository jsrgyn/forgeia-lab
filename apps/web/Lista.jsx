// Lista do padrão: busca, filtros, ordem e página no endereço; a conta é feita no servidor.
import React,{useEffect,useLayoutEffect,useRef,useState} from 'react'
import {LayoutGrid,ListChecks,Rows3} from 'lucide-react'
import {Passos} from './componentes/paginacao.jsx'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {Estado} from './Pecas.jsx'
import Elo from './Elo.jsx'
import {useRota,ir,comConsulta,comRegistro} from './rotas.js'
import {useMeu} from './pessoal.js'
import {avisar} from './Dialogo.jsx'

// Mede com a tabela inteira e só então escolhe a forma: tabela, menos colunas (só na lista, que avisa) ou cartões.
function useForma(menos,de){
  const caixa=useRef(null)
  useLayoutEffect(()=>{
    const e=caixa.current,mede=()=>{const t=e.querySelector('.tabela');if(!t)return;const cabe=()=>t.offsetWidth<=e.clientWidth+1;e.dataset.forma='tabela';if(e.clientWidth>=520&&cabe())return;if(menos)e.dataset.forma='menos';if(!menos||e.clientWidth<520||!cabe())e.dataset.forma='cartoes'}
    mede();const o=new ResizeObserver(mede);o.observe(e);const t=e.querySelector('.tabela tbody');if(t)o.observe(t);return ()=>o.disconnect()
  },de)
  return caixa
}
// Tabela dentro de um registro: sem largura, vira cartões e não perde coluna.
export function Cabe({children}){return <div ref={useForma(false,[children])} className="cabe">{children}</div>}

export const TAMANHOS=[10,25,50,100]
const lista=o=>(o||[]).map(x=>typeof x==='string'?{id:x,nome:x}:{id:x.id,nome:x.nome??x.name})
/* nome: [singular, plural]; ler(pedido) → {itens,total,pagina,paginas,de,ate,opcoes}; colunas: [{chave,nome,ordem,mostra(linha)}], a primeira abre o registro.
   filtros: [{chave,nome,tipo:'data',opcoes,todos}]; padrao: valores de filtro e ordem quando o endereço não diz nada.
   lote: [{nome,fazer(linhas)}], ações sobre as linhas escolhidas; capa(linha): imagem ou ícone do cartão na grade. */
export default function Lista({nome,ler,colunas,filtros=[],padrao={},aberto,rota=comRegistro,acoes,vazio,vez=0,busca='Buscar',topo,recebeu,atualiza=0,lote=[],capa}){
  const {caminho,consulta:q}=useRota(),onde=caminho.split('/').slice(1,3).join('/'),[emGrade,mostraGrade]=useMeu('grade:'+onde,false),[escolhendo,escolher]=useState(false),[escolhidas,marca]=useState({}),[d,set]=useState(null),[erro,fail]=useState(''),[lendo,wait]=useState(true),turno=useRef(0)
  const [texto,setTexto]=useState(q.busca||''),digitou=useRef(q.busca||''),[mais,abrir]=useState(()=>innerWidth>=900&&!aberto)
  const valor=k=>q[k]??padrao[k]??'',ativos=Object.fromEntries(filtros.map(f=>[f.chave,valor(f.chave)]).filter(([,v])=>v&&v!=='todos'))
  const tamanho=TAMANHOS.includes(+q.por)?+q.por:25,ordem=q.ordem||padrao.ordem||''
  const pedido={pagina:Math.max(1,parseInt(q.pagina)||1),tamanho,busca:(q.busca||'').slice(0,80),filtros:ativos,...(ordem?{ordem}:{})},oPedido=JSON.stringify(pedido)
  const muda=m=>ir(comConsulta({pagina:'',...m}),{trocar:true})
  async function carrega(){
    const n=++turno.current;wait(true)
    try{const r=await ler(pedido);if(n===turno.current){set(r);fail('');recebeu?.(r)}}catch(e){if(n===turno.current)fail(e.message)}finally{if(n===turno.current)wait(false)}
  }
  useEffect(()=>{carrega()},[oPedido,vez])
  useEffect(()=>{if(!atualiza)return;const t=setInterval(()=>{if(!document.hidden)carrega()},atualiza);return ()=>clearInterval(t)},[oPedido,atualiza])
  useEffect(()=>{if(texto===digitou.current)return;const t=setTimeout(()=>{digitou.current=texto;muda({busca:texto.trim()})},300);return ()=>clearTimeout(t)},[texto])
  useEffect(()=>{if((q.busca||'')!==digitou.current.trim()){digitou.current=q.busca||'';setTexto(q.busca||'')}},[q.busca])
  const filtrada=!!pedido.busca||filtros.some(f=>f.chave in q&&q[f.chave]!==(padrao[f.chave]??'')),por=ordem.replace(/^-/,''),desce=ordem.startsWith('-')
  const limpa=()=>{digitou.current='';setTexto('');muda({busca:'',...Object.fromEntries(filtros.map(f=>[f.chave,'']))})}
  const ordenaveis=colunas.filter(c=>c.ordem).map(c=>[c.ordem===true?c.chave:c.ordem,c.nome]),quantas=Object.keys(escolhidas).length
  const marcador=l=>escolhendo&&<label className="escolhe"><Caixa type="checkbox" checked={l.id in escolhidas} onChange={e=>marca(m=>{const n={...m};if(e.target.checked)n[l.id]=l;else delete n[l.id];return n})}/><span className="so-leitor">Escolher {l[colunas[0].chave]}</span></label>
  const copia=async l=>{try{await navigator.clipboard.writeText(l.map(x=>location.origin+rota(x.id).split('?')[0]).join('\n'));avisar(l.length===1?'Endereço copiado.':l.length+' endereços copiados.')}catch{avisar('O navegador não deixou copiar. Abra o registro e copie o endereço da barra.')}}
  const caixa=useForma(true,[d,emGrade,escolhendo,aberto])
  return <section ref={caixa} className="lista-padrao" aria-label={nome[1]} aria-busy={lendo}>
    <div className="consulta" role="search"><div className="campo procurar"><label htmlFor="lista-busca">{busca}</label><Caixa id="lista-busca" type="search" maxLength={80} value={texto} onChange={e=>setTexto(e.target.value)}/></div>
      {filtros.length>0&&<Botao type="button" aria-expanded={mais} aria-controls="lista-filtros" onClick={()=>abrir(!mais)}>Filtros{Object.keys(ativos).length?` · ${Object.keys(ativos).length}`:''}</Botao>}{filtrada&&<Botao type="button" onClick={limpa}>Limpar</Botao>}
      <div className="modos">{emGrade&&ordenaveis.length>0&&<div className="campo"><label htmlFor="lista-ordem">Ordem</label><Selecao id="lista-ordem" value={ordem} onChange={e=>muda({ordem:e.target.value})}>{ordenaveis.flatMap(([k,n])=>[[k,n+', crescente'],['-'+k,n+', decrescente']]).map(([k,n])=><option key={k} value={k}>{n}</option>)}</Selecao></div>}
        {d?.itens.length>0&&<Botao type="button" tamanho="icone" aria-pressed={escolhendo} aria-label="Escolher vários" title="Escolher vários" onClick={()=>{escolher(!escolhendo);marca({})}}><ListChecks aria-hidden="true" size={20}/></Botao>}
        <Botao type="button" tamanho="icone" data-modo-lista="" aria-label={emGrade?'Ver em lista':'Ver em grade'} title={(emGrade?'Ver em lista':'Ver em grade')+'. Atalho: G'} onClick={()=>mostraGrade(!emGrade)}>{emGrade?<Rows3 aria-hidden="true" size={20}/>:<LayoutGrid aria-hidden="true" size={20}/>}</Botao></div>
      {filtros.length>0&&mais&&<div id="lista-filtros" className="filtros-p">{filtros.map(f=><div className="campo" key={f.chave}><label htmlFor={'filtro-'+f.chave}>{f.nome}</label>{f.tipo==='data'?<Caixa id={'filtro-'+f.chave} type="date" value={valor(f.chave)} onChange={e=>muda({[f.chave]:e.target.value})}/>:
        <Selecao id={'filtro-'+f.chave} value={valor(f.chave)||'todos'} onChange={e=>muda({[f.chave]:e.target.value==='todos'&&!padrao[f.chave]?'':e.target.value})}><option value="todos">{f.todos||'Todos'}</option>{lista(f.opcoes||d?.opcoes?.[f.chave]).map(o=><option key={o.id} value={o.id}>{o.nome}</option>)}</Selecao>}</div>)}</div>}</div>
    {topo?.(d)}
    {erro&&<Estado tipo="erro" texto={erro}><Botao type="button" onClick={carrega}>Tentar de novo</Botao></Estado>}
    {!d?!erro&&<Estado tipo="carregando"/>:!d.itens.length?!erro&&(filtrada?<Estado titulo="Nada encontrado" texto={`Nenhum registro de ${nome[1]} com esta busca e estes filtros.`}><Botao type="button" onClick={limpa}>Limpar busca e filtros</Botao></Estado>:<Estado titulo={vazio?.titulo} texto={vazio?.texto}>{vazio?.acao}</Estado>):emGrade?
      <ul className="grade" aria-label={nome[1]}>{d.itens.map(l=>{const [c0,...outras]=colunas,on=String(l.id)===String(aberto);return <li key={l.id} data-id={l.id} data-aberto={on||undefined}>{capa&&<div className="capa" aria-hidden="true">{capa(l)}</div>}
          <div className="titulo">{marcador(l)}<span><Elo para={rota(l.id)} aria-current={on?'true':undefined}>{l[c0.chave]}</Elo>{c0.abaixo&&<small>{c0.abaixo(l)}</small>}</span></div>
          <dl>{outras.map(c=>[c,c.mostra?c.mostra(l):l[c.chave]]).filter(([,v])=>v!==''&&v!==null&&v!==undefined).map(([c,v])=><div key={c.chave}><dt>{c.nome}</dt><dd>{v}</dd></div>)}</dl>{acoes&&<div className="acoes">{acoes(l)}</div>}</li>})}</ul>:<>
      <table className="tabela"><caption>{nome[1]}</caption><thead><tr>{escolhendo&&<th scope="col" className="celula-marca"><span className="so-leitor">Escolher</span></th>}{colunas.map(c=><th key={c.chave} scope="col" aria-sort={c.ordem&&por===(c.ordem===true?c.chave:c.ordem)?desce?'descending':'ascending':undefined}>{c.ordem?<Botao type="button" onClick={()=>{const k=c.ordem===true?c.chave:c.ordem;muda({ordem:por===k&&!desce?'-'+k:k})}}>{c.nome}</Botao>:c.nome}</th>)}{acoes&&<th scope="col">Ações</th>}</tr></thead>
        <tbody>{d.itens.map(l=><tr key={l.id} data-id={l.id} data-aberto={String(l.id)===String(aberto)||undefined}>{escolhendo&&<td className="celula-marca">{marcador(l)}</td>}{colunas.map((c,i)=>{const v=c.mostra?c.mostra(l):l[c.chave];return i?<td key={c.chave} data-nome={c.nome}>{v===''||v===null||v===undefined?'—':v}</td>:<th key={c.chave} scope="row"><Elo para={rota(l.id)} aria-current={String(l.id)===String(aberto)?'true':undefined}>{l[c.chave]}</Elo>{c.abaixo&&<small>{c.abaixo(l)}</small>}</th>})}
          {acoes&&<td data-nome="Ações" className="celula-acoes">{acoes(l)}</td>}</tr>)}</tbody></table>{colunas.length+!!acoes+escolhendo>6&&<p className="ajuda colunas-fora">Faltou espaço para todas as colunas. Para ver tudo, use a grade ou recolha o menu.</p>}</>}
    {escolhendo&&<div className="barra-fixa" role="region" aria-label="Ações com os escolhidos"><span role="status">{quantas===1?'1 escolhido':quantas+' escolhidos'}</span><Botao type="button" onClick={()=>marca(m=>({...m,...Object.fromEntries(d.itens.map(l=>[l.id,l]))}))}>Escolher a página</Botao>
      {quantas>0&&<>{[...lote,{nome:'Copiar endereços',fazer:copia}].map(x=><Botao type="button" key={x.nome} onClick={()=>x.fazer(Object.values(escolhidas))}>{x.nome}</Botao>)}<Botao type="button" onClick={()=>marca({})}>Desmarcar</Botao></>}</div>}
    {d&&d.total>0&&<nav className="paginas" aria-label={'Páginas de '+nome[1]}><p role="status">{d.de}–{d.ate} de {d.total} {d.total===1?nome[0]:nome[1]}</p>
      <label>Por página<Selecao value={tamanho} onChange={e=>muda({por:e.target.value==='25'?'':e.target.value})}>{TAMANHOS.map(n=><option key={n}>{n}</option>)}</Selecao></label>
      <Passos pagina={d.pagina} paginas={d.paginas} mudar={n=>muda({pagina:n>1?n:''})}/></nav>}
  </section>
}
// Lista e registro lado a lado em tela larga; em tela estreita, um de cada vez. Fechar volta à mesma altura da lista e ao item que estava aberto.
export function Quadro({lista,registro}){
  const caixa=useRef(null),altura=useRef(0),aberto=useRef(''),{caminho}=useRota(),id=decodeURIComponent(caminho.split('/').slice(3).join('/')),tem=!!registro,antes=useRef(tem)
  useEffect(()=>{if(tem)return;const r=document.getElementById('rolagem'),f=()=>{altura.current=r.scrollTop};r?.addEventListener('scroll',f,{passive:true});return ()=>r?.removeEventListener('scroll',f)},[tem])
  useLayoutEffect(()=>{
    const r=document.getElementById('rolagem');if(id)aberto.current=id
    if(!r||antes.current===tem)return
    antes.current=tem;const linha=[...caixa.current.querySelectorAll('[data-id]')].find(e=>e.dataset.id===aberto.current)
    if(tem){if(caixa.current.querySelector('.lista-padrao')?.offsetParent)linha?.scrollIntoView({block:'nearest'});else r.scrollTop=0;return}
    r.scrollTop=altura.current;linha?.querySelector('a')?.focus({preventScroll:true})
  },[tem,id])
  return <div ref={caixa} className="padrao quadro" data-registro={tem?true:undefined}>{lista}{registro}</div>
}
