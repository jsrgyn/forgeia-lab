// Minhas atividades: o que espera decisão, o trabalho dos setores e agentes da pessoa e tudo o que ela alcança.
import React,{useEffect,useRef,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {post} from './api.js'
import {useRota,ir,comConsulta,comRegistro} from './rotas.js'
import {rotaDe} from './telas.js'
import {local} from './metrics.mjs'
import {Dados,Estado,Valor} from './Pecas.jsx'
import {avisar,confirmar} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{useRegistro} from './Ficha.jsx'
import Elo from './Elo.jsx'

const VISOES={decidir:'Para eu decidir',meus:'Meus setores e agentes',tudo:'Tudo'},LOTE={aprovar:'Aprovar',pausar:'Pausar',retomar:'Retomar'}
const VAZIO={decidir:['Nada espera uma decisão sua agora','Quando algo precisar de você, aparece aqui e no número do menu.'],meus:['Nenhuma atividade sob a sua responsabilidade','Aparecem aqui os setores e agentes pelos quais você responde.'],tudo:['Nenhuma atividade ainda','Demandas, execuções, planos e delegações aparecem aqui.']}
const dia=d=>d.length===10?d.split('-').reverse().join('/'):local(d)
// O número do menu é relido na hora em que algo é decidido aqui.
const mudouConta=()=>dispatchEvent(new Event('forgeia-atividades'))

export default function Atividades({session,registro}){
  const {consulta:q}=useRota(),visao=q.visao in VISOES?q.visao:'decidir',quadro=q.modo==='quadro',chama=(op,args={})=>post('atividades/'+session.project,{op,...args},session.csrf)
  const [vez,recarrega]=useState(0),[marcadas,marca]=useState({}),mudou=()=>{marca({});recarrega(n=>n+1);mudouConta()}
  useEffect(()=>{marca({})},[visao,quadro,q.pagina,q.situacao])
  const filtros=[{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'tipo',nome:'Tipo'},{chave:'setor',nome:'Setor'},{chave:'agente',nome:'Agente'},{chave:'responsavel',nome:'Responsável'},{chave:'prazo',nome:'Prazo',todos:'Qualquer'}]
  const topo=d=>d&&<><Contagem {...{d}} atual={q.situacao}/>{d.substitui.map(s=><p key={s.pessoa} className="aviso-volta" role="note">Você substitui {s.nome} até {dia(s.ate)}. As pendências dessa pessoa aparecem aqui.{s.funcao&&` As que exigem a função ${s.funcao} não: peça a um administrador que alguém a assuma no período.`}</p>)}{Object.keys(marcadas).length>0&&<Lote {...{marcadas,chama,mudou}} limpa={()=>marca({})}/>}</>
  const pedido=p=>chama('lista',{...p,visao}),caixa=x=>x.lote.length>0?<label className="escolhe"><Caixa type="checkbox" checked={x.id in marcadas} onChange={e=>marca(m=>{const n={...m};if(e.target.checked)n[x.id]=x;else delete n[x.id];return n})}/><span className="so-leitor">Escolher {x.codigo}</span></label>:null
  const lista=quadro?<Colunas {...{chama,visao,filtros,vez,topo,registro}}/>:<Lista nome={['atividade','atividades']} busca="Buscar por código, texto, setor, agente ou pessoa" ler={pedido} aberto={registro} vez={vez} atualiza={30000} padrao={{ordem:'-movimento'}} filtros={filtros} topo={topo} acoes={registro?undefined:caixa}
    colunas={[{chave:'codigo',nome:'Atividade',ordem:true,abaixo:x=>x.tipo+' · '+x.titulo},{chave:'situacao',nome:'Situação',ordem:true,mostra:x=><><Situacao s={x.situacao}/>{x.atrasada&&<span className="alerta">Prazo vencido</span>}</>},{chave:'setor_nome',nome:'Setor e agente',ordem:'setor',mostra:x=>x.setor_nome||x.agente_nome?<>{x.setor_nome}{x.agente_nome&&<small>{x.agente_nome}</small>}</>:''},{chave:'responsavel_nome',nome:'Responsável',ordem:'responsavel'},{chave:'prazo',nome:'Prazo',ordem:true,mostra:x=><>{x.prazo?dia(x.prazo):'Sem prazo'}<small>Prioridade {x.prioridade.toLowerCase()}</small></>},{chave:'movimento',nome:'Última mudança',ordem:true,mostra:x=>x.movimento&&local(x.movimento)}]}
    vazio={{titulo:VAZIO[visao][0],texto:visao==='decidir'&&!session.job?'Você não tem função no processo, por isso as etapas das demandas não esperam por você.':VAZIO[visao][1],acao:visao!=='tudo'&&<Botao type="button" onClick={()=>ir(comConsulta({visao:'tudo'}))}>Ver tudo</Botao>}}/>
  return <div className="padrao"><Avisos {...{chama,vez}}/>
    <div className="troca-visao"><nav className="partes menores" aria-label="Visões">{Object.entries(VISOES).map(([k,n])=><Elo key={k} para={comConsulta({visao:k==='decidir'?'':k,pagina:'',situacao:'',ver:''},comRegistro())} aria-current={k===visao?'page':undefined}>{n}</Elo>)}</nav>
      <div role="group" aria-label="Como mostrar">{[['','Lista'],['quadro','Quadro']].map(([k,n])=><Botao type="button" key={n} aria-pressed={quadro===!!k} onClick={()=>ir(comConsulta({modo:k,pagina:''}),{trocar:true})}>{n}</Botao>)}</div></div>
    <Quadro lista={lista} registro={registro?<Registro key={registro} {...{session,chama,mudou}} id={registro}/>:null}/></div>
}
export const Situacao=({s})=><span className="situacao" data-situacao={s}>{s}</span>
function Contagem({d,atual}){
  return <ul className="contagem" aria-label="Quantas em cada situação">{Object.entries(d.contagem).map(([s,n])=><li key={s}><Botao type="button" aria-pressed={atual===s} disabled={!n&&atual!==s} onClick={()=>ir(comConsulta({situacao:atual===s?'':s,pagina:''}),{trocar:true})}><b>{n}</b> <Situacao s={s}/></Botao></li>)}</ul>
}
// Avisos internos da própria pessoa. Abrir o aviso leva à atividade.
function Avisos({chama,vez}){
  const [d,set]=useState(null),[todos,abre]=useState(false)
  useEffect(()=>{let vivo=true;const ver=()=>document.hidden||chama('avisos').then(r=>{if(vivo)set(r)}).catch(()=>{});ver();const t=setInterval(ver,60000);return ()=>{vivo=false;clearInterval(t)}},[vez])
  if(!d?.total)return null
  const ler=ids=>chama('avisos',{ler:ids}).then(()=>chama('avisos')).then(r=>{set(r);mudouConta()}).catch(e=>avisar(e.message))
  return <section className="avisos-atividade" aria-label="Avisos"><h2>Avisos · {d.total}</h2><ul>{(todos?d.itens:d.itens.slice(0,3)).map(a=><li key={a.id}><Elo para={a.atividade.startsWith('agente-')?rotaDe('Agentes',a.atividade.slice(7).split('|')[0]):comRegistro(a.atividade)} onClick={()=>ler([a.id])}>{a.texto}</Elo><small>{a.tipo} · {local(a.quando)}</small></li>)}</ul>
    <div className="acoes">{d.itens.length>3&&<Botao type="button" aria-expanded={todos} onClick={()=>abre(!todos)}>{todos?'Mostrar menos':'Mostrar mais'}</Botao>}<Botao type="button" onClick={()=>ler(d.itens.map(a=>a.id))}>Marcar {d.itens.length===1?'como lido':'todos como lidos'}</Botao></div></section>
}
// As mesmas atividades em colunas por situação. A busca e os filtros são os do endereço, iguais aos da lista.
function Colunas({chama,visao,filtros,vez,topo,registro}){
  const {consulta:q}=useRota(),[d,set]=useState(null),[erro,fail]=useState(''),ativos=Object.fromEntries(filtros.map(f=>[f.chave,q[f.chave]]).filter(([,v])=>v&&v!=='todos')),pedido={visao,modo:'quadro',busca:(q.busca||'').slice(0,80),filtros:ativos,ordem:'-movimento'},marca=JSON.stringify(pedido)
  const [texto,digita]=useState(q.busca||''),vivo=useRef(0)
  useEffect(()=>{const n=++vivo.current,ler=()=>document.hidden&&d||chama('lista',pedido).then(r=>{if(n===vivo.current){set(r);fail('')}}).catch(e=>{if(n===vivo.current)fail(e.message)});ler();const t=setInterval(ler,30000);return ()=>{vivo.current++;clearInterval(t)}},[marca,vez])
  useEffect(()=>{if(texto===(q.busca||''))return;const t=setTimeout(()=>ir(comConsulta({busca:texto}),{trocar:true}),300);return ()=>clearTimeout(t)},[texto])
  return <section className="lista-padrao" aria-label="Quadro de atividades"><div className="consulta" role="search"><div className="campo procurar"><label htmlFor="quadro-busca">Buscar por código, texto, setor, agente ou pessoa</label><Caixa id="quadro-busca" type="search" maxLength={80} value={texto} onChange={e=>digita(e.target.value)}/></div>
      <div className="filtros-p">{filtros.map(f=><div className="campo" key={f.chave}><label htmlFor={'quadro-'+f.chave}>{f.nome}</label><Selecao id={'quadro-'+f.chave} value={q[f.chave]||''} onChange={e=>ir(comConsulta({[f.chave]:e.target.value}),{trocar:true})}><option value="">{f.todos||'Todos'}</option>{(d?.opcoes?.[f.chave]||[]).map(o=><option key={o.id||o} value={o.id||o}>{o.nome||o}</option>)}</Selecao></div>)}</div></div>
    {topo(d)}{erro&&<Estado tipo="erro" texto={erro}/>}{!d?!erro&&<Estado tipo="carregando"/>:<div className="colunas" tabIndex={0} role="region" aria-label="Colunas por situação">{d.colunas.map(k=><section key={k.situacao} aria-label={k.situacao}><h3>{k.situacao} · {k.total}</h3>{k.itens.length?<ul>{k.itens.map(x=><li key={x.id} data-aberto={x.id===registro||undefined}><Elo para={comRegistro(x.id)}>{x.codigo}</Elo><span>{x.titulo}</span><small>{[x.tipo,x.setor_nome,x.agente_nome,x.responsavel_nome].filter(Boolean).join(' · ')}</small>{x.atrasada&&<small className="alerta">Prazo vencido</small>}</li>)}</ul>:<p>Nenhuma.</p>}{k.total>k.itens.length&&<Botao type="button" className="ligacao" onClick={()=>ir(comConsulta({modo:'',situacao:k.situacao}))}>Ver as {k.total}</Botao>}</section>)}</div>}</section>
}
// Só entra no lote o que o servidor marcou como de baixo risco. O resultado de cada item aparece separado.
function Lote({marcadas,chama,mudou,limpa}){
  const itens=Object.values(marcadas),tipos=new Set(itens.map(x=>x.tipo)),comuns=Object.keys(LOTE).filter(k=>itens.every(x=>x.lote.includes(k))),[acao,faz]=useState(''),[fim,mostra]=useState(null)
  if(fim)return <section className="execucao" aria-label="Resultado do lote"><h3>{fim.feitas} de {fim.itens.length} decisões gravadas</h3><ul className="ligados">{fim.itens.map(i=><li key={i.id}><strong>{marcadas[i.id]?.codigo||i.id}</strong><span>{i.ok?'Gravada. ':'Não gravada. '}{i.frase}</span></li>)}</ul><Botao type="button" className="principal" onClick={mudou}>Atualizar a lista</Botao></section>
  return <section className="execucao" aria-label="Decidir em lote"><h3>{itens.length} {itens.length===1?'escolhida':'escolhidas'}</h3>{tipos.size>1?<p role="status">Escolha atividades do mesmo tipo para decidir juntas.</p>:itens.length>20?<p role="status">Escolha até 20 por vez.</p>:!comuns.length?<p role="status">Estas atividades não têm uma decisão em comum.</p>:!acao&&<div className="acoes">{comuns.map(k=><Botao type="button" key={k} onClick={()=>faz(k)}>{LOTE[k]} as escolhidas</Botao>)}<Botao type="button" onClick={limpa}>Desmarcar</Botao></div>}
    {acao&&<Formulario titulo={`${LOTE[acao]} ${itens.length} ${itens.length===1?'atividade':'atividades'}`} grupos={[{campos:[{nome:'texto',rotulo:'O que você conferiu',obrigatorio:true,min:3,max:350,tipo:'longo',ajuda:'Fica no histórico de cada uma.'}]}]} botao={'Confirmar · '+LOTE[acao]} fechar={()=>faz('')} salvar={(v,_,chave)=>chama('lote',{itens:itens.map(x=>({id:x.id,versao:x.versao})),decisao:acao,texto:v.texto,chave})} depois={r=>{mostra(r);mudouConta()}}><ul className="ligados">{itens.map(x=><li key={x.id}><strong>{x.codigo}</strong><span>{x.titulo}</span></li>)}</ul></Formulario>}</section>
}
function Registro({session,chama,mudou,id}){
  const r=useRegistro(id=>chama('ver',{id}),id),d=r.dado,[acao,faz]=useState(''),[perdeu,perde]=useState(null),caixa=useRef(null)
  useEffect(()=>{if(acao)caixa.current?.querySelector('input,textarea')?.focus()},[acao])
  const m=d?.decisoes.find(x=>x.id===acao),avisa=['cancelar','pausar','reprovar'].includes(acao)
  async function salvar(v,versao,chave){
    if(m.perigo&&!await confirmar({titulo:`${m.nome} ${d.codigo}?`,texto:[m.efeito,d.feito.length?'O que já aconteceu continua registrado e não volta.':''].filter(Boolean),botao:m.nome,cancelar:'Voltar',perigo:true}))throw Error('Nada foi gravado.')
    try{return await chama('decidir',{id,decisao:acao,versao:d.versao,texto:v.texto||'',chave})}
    catch(e){if(e.status===409){perde({aviso:e.message,texto:v.texto});faz('');mudou();r.reler().catch(()=>{})}throw e}
  }
  const abas=d&&!acao?{dados:{nome:'Pedido',mostra:()=><><Dados itens={[...d.pedido,['Tipo',d.tipo],['Setor',d.setor_nome],['Agente',d.agente_nome],['Pedido por',d.solicitante_nome],['Responsável',d.responsavel_nome],['Prioridade',d.prioridade],['Prazo',d.prazo&&dia(d.prazo)],['Etapa na origem',d.etapa]]}/>{d.criterios.length>0&&<><h3>Critérios</h3><ul>{d.criterios.map((x,i)=><li key={i}>{x}</li>)}</ul></>}</>},
    resultado:{nome:'Resultado',mostra:()=><Resultado {...{session,d}} reler={r.reler}/>},andamento:{nome:'Linha do tempo',mostra:()=><ol className="historico">{d.linha.map((x,i)=><li key={i}><strong>{x.texto}</strong><small>{[x.quando&&local(x.quando),x.versao&&'versão '+x.versao,x.quem].filter(Boolean).join(' · ')}</small>{x.detalhe&&<span>{x.detalhe}</span>}{x.vencida?.length>0&&<span>Deixaram de valer as aprovações de: {x.vencida.join(', ')}</span>}</li>)}</ol>},
    anterior:{nome:'Versão anterior',mostra:()=>d.anterior?<><Dados itens={[['Versão',d.anterior.versao],['Situação',d.anterior.situacao],['Quem mudou',d.anterior.quem],['Quando',d.anterior.quando&&local(d.anterior.quando)]]}/>{d.anterior.mudou.length?d.anterior.mudou.map(x=><Dados key={x.campo} itens={[[x.campo+' · antes',x.antes],[x.campo+' · agora',x.depois]]}/>):<p>O texto do pedido não mudou entre as duas versões.</p>}</>:<p>Esta é a primeira versão.</p>}}:{}
  return <Ficha {...r} resumido={d&&{responsaveis:[['Responsável',d.responsavel_nome],['Setor',d.setor_nome],['Agente',d.agente_nome]],ultimas:d.linha.filter(x=>x.quando).toSorted((a,b)=>String(b.quando).localeCompare(String(a.quando))).map(x=>({titulo:x.texto,quando:local(x.quando)}))}} titulo={d?`${d.codigo} · ${d.titulo}`:'Atividade'} resumo={d&&`${d.tipo}${d.movimento?' · última mudança em '+local(d.movimento):''}`} situacao={d?.situacao} abas={abas}
      acoes={d&&!acao?[...d.decisoes.map((x,i)=>({nome:x.nome,principal:i===0,perigo:x.perigo,fazer:()=>{perde(null);faz(x.id)}})),{nome:d.prazo?'Mudar prazo':'Combinar prazo',some:!d.pode_prazo,fazer:()=>faz('prazo')},{nome:d.origem.tela==='Arquivos'?'Abrir o arquivo':'Abrir na origem',fazer:()=>ir(rotaDe(d.origem.tela,['Demandas','Arquivos'].includes(d.origem.tela)?d.origem.registro:'')+(d.origem.ver?'?ver='+d.origem.ver:''))}]:[]}>
    {d&&<>{perdeu&&<div className="conflito" role="alert"><p>{perdeu.aviso}</p>{perdeu.texto&&<p>Você tinha escrito: {perdeu.texto}</p>}</div>}
      {d.atrasada&&<p className="atencao" role="note">O prazo venceu em {dia(d.prazo)}.</p>}{d.pergunta&&<p className="atencao" role="note"><strong>O agente pergunta:</strong> {d.pergunta}</p>}{d.motivo&&<p className="atencao" role="note"><strong>{d.situacao==='Pausada'?'Motivo da pausa:':'O que corrigir:'}</strong> {d.motivo}</p>}{d.falta&&<p role="note">{d.falta}</p>}
      {acao&&<div ref={caixa}>{acao==='prazo'?<Formulario titulo={'Prazo de '+d.codigo} inicial={{prazo:d.prazo||''}} grupos={[{campos:[{nome:'prazo',rotulo:'Entregar até',tipo:'date',ajuda:'Vale também para as execuções desta demanda. Deixe vazio para tirar o prazo.'}]}]} botao="Salvar prazo" fechar={()=>faz('')} salvar={v=>chama('prazo',{id,versao:d.versao,prazo:v.prazo||''})} depois={async()=>{avisar('Prazo salvo.');await r.reler().catch(()=>{});faz('');mudou()}}/>:
        <Formulario key={acao} titulo={`${m.nome} ${d.codigo}`} inicial={{texto:acao==='reenviar'?d.texto||'':''}} grupos={[{campos:[{nome:'texto',rotulo:m.rotulo,obrigatorio:m.texto==='obrigatorio',...(m.opcoes?{opcoes:m.opcoes}:{tipo:'longo'}),max:m.longo?(d.tipo==='Tarefa de equipe'?60000:2000):d.tipo==='Tarefa de equipe'?2000:350,largo:true,ajuda:m.ajuda}]}]} botao={'Confirmar · '+m.nome} fechar={()=>faz('')} salvar={salvar} depois={async x=>{avisar(x.frase);await r.reler().catch(()=>{});faz('');mudou()}}>
          <p className="ajuda"><strong>O que acontece:</strong> {m.efeito}</p>{avisa&&d.feito.length>0&&<section className="nota-limite"><h3>Já aconteceu e não volta</h3><ul>{d.feito.map((x,i)=><li key={i}>{x}</li>)}</ul></section>}</Formulario>}</div>}</>}</Ficha>
}
function Resultado({session,d,reler}){
  const guarda=id=>post('arquivos/'+session.project,{op:'guardar',execucao:String(id)},session.csrf).then(()=>{avisar('Entrega guardada como arquivo.');return reler()}).catch(e=>avisar(e.message))
  return <>{d.resultados.length?d.resultados.map((x,i)=><section key={i} className="execucao"><h3>{x.titulo}</h3><Valor v={x.conteudo}/></section>):<p>Nenhum resultado entregue ainda.</p>}
    {d.arquivos&&<><h3>Arquivos</h3>{d.arquivos.length?<ul className="ligados">{d.arquivos.map(f=><li key={f.id}><Elo para={rotaDe('Arquivos',f.id)}>{f.nome}</Elo><span>versão {f.versao} · {f.peso}{f.agente_nome&&` · ${f.agente_nome}`}</span><Situacao s={f.situacao}/></li>)}</ul>:<p>Nenhum arquivo ligado a esta atividade.</p>}{d.guarda.length>0&&<div className="acoes">{d.guarda.map(id=><Botao type="button" key={id} onClick={()=>guarda(id)}>Guardar entrega{d.guarda.length>1?` da execução ${id}`:''} como arquivo</Botao>)}</div>}</>}
    <h3>Quem fez</h3>{d.quem.length?<ul className="ligados">{d.quem.map((x,i)=><li key={i}><strong>{x.nome}{x.codigo&&' · '+x.codigo}</strong><span>{x.papel}{x.versao?` · cadastro versão ${x.versao}`:''}</span></li>)}</ul>:<p>Nenhum agente trabalhou nesta atividade ainda.</p>}
    <h3>Fontes usadas</h3>{d.fontes.length?<ul className="trechos">{d.fontes.map((f,i)=><li key={i}><strong>{f.titulo}{f.versao?` · v${f.versao}`:''}</strong>{f.obrigatoria&&' · regra obrigatória'}<p>{f.trecho}</p></li>)}</ul>:<p>Nenhuma fonte registrada.</p>}
    {d.feito.length>0&&<><h3>O que já aconteceu</h3><ul>{d.feito.map((x,i)=><li key={i}>{x}</li>)}</ul></>}</>
}
