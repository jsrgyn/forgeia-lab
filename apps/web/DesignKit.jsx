import React,{useState} from 'react'
import {setPortalTheme} from './theme69.js'

const form=e=>Object.fromEntries(new FormData(e.currentTarget))
const lines=v=>String(v||'').split('\n').map(x=>x.trim()).filter(Boolean)
const blobUrl=(data,type,base64)=>URL.createObjectURL(new Blob([base64?Uint8Array.from(atob(data),c=>c.charCodeAt(0)):data],{type}))

function Status({title,s,send}){
  return <article aria-label={title}>
    <h3>{title}</h3>
    <p>Kit: {s.kit?`${s.kit.name} v${s.kit.version} · ${s.kit.status}`:'não preparado'} · Agente: {s.agent?.name||'—'} · Persona efetiva: {s.agent?.effective?.persona_name||'nenhuma'}</p>
    {s.skills.length>0&&<ul aria-label={'Skills de '+title}>{s.skills.map(k=><li key={k.id}>
      {k.name} v{k.version} · {k.status} · avaliação {k.evaluation?`${Math.round(k.evaluation.score*100)}% (${k.evaluation.tests} testes, ${k.evaluation.ms} ms)`:'pendente'}
      {' '}<button type="button" onClick={()=>send('evaluate',{id:k.id})}>Avaliar {k.name}</button></li>)}</ul>}
    {s.tools.length>0&&<p>Ferramentas: {s.tools.map(t=>`${t.name} (${t.risk}, ${t.status})`).join(' · ')}</p>}
  </article>
}

function Delivery({d,send,show}){
  const act=(op,args={})=>send(op,{id:d.id,...args})
  const ev=d.evidence
  return <article aria-label={'Entrega '+d.id}>
    <h3>{d.id} · {d.briefing.titulo} · {d.stage}</h3>
    <p>Briefing (dado, não instrução): {d.briefing.objetivo} · público: {d.briefing.publico} · semente {d.briefing.semente}</p>
    <p>Direção visual: <strong>{d.direction.direcao.nome}</strong> · tema {d.tema}</p>
    <ul aria-label="Justificativa">{d.direction.justificativa.map(x=><li key={x}>{x}</li>)}</ul>
    <p>Evitar: {d.direction.evitar}</p>
    {ev&&<ul aria-label={'Evidências de '+d.id}>
      <li>Contraste mínimo de texto {ev.contraste_minimo}:1 · recursos remotos {ev.remotos} · requisições bloqueadas {ev.requisicoes_bloqueadas}</li>
      <li>SVG sanitizado com {ev.svg_removidos} remoções · semente igual {ev.semente_igual?'sim':'não'} · outra semente difere {ev.semente_diferente_difere?'sim':'não'} · Canvas confere {ev.canvas_confere?'sim':'não'}</li>
      <li>Pôster {d.poster.largura}×{d.poster.altura} PNG {ev.png_valido?'válido':'inválido'} · PDF {ev.pdf_valido?`válido (${d.poster.pdf.paginas} página)`:'inválido'} · fontes do tema {d.poster.fontes.join(', ')} · arquivos usados {d.poster.fontes_usadas.join(', ')}</li>
      <li>Arte fnv1a {d.art.geometria_fnv1a} · app {d.app.bytes} bytes · Chromium {d.app.render.browser}</li>
    </ul>}
    {d.review&&<p>Revisão: {d.review.human} com a persona {d.review.persona} · {d.review.automatic.verificados.length}/{d.review.automatic.total} verificações</p>}
    {d.approval&&<p>Aprovação: {d.approval.actor}</p>}
    {d.design49&&<p>Fluxo da etapa 49: revisão automática {d.design49.review_passed?'aprovada':'pendente'} · contraste {d.design49.ratio}:1</p>}
    <p>{d.label||'Conteúdo gerado por IA exige revisão humana.'}</p>
    <div className="actions">
      {['Briefing','Devolvida'].includes(d.stage)&&<button onClick={()=>act('generate')}>Gerar app, pôster e arte</button>}
      {d.stage!=='Briefing'&&<button onClick={()=>show(d.id)}>Ver arquivos de {d.id}</button>}
      {d.stage==='Gerada'&&<button onClick={()=>act('review',{verdict:'aprovar',note:'Evidências conferidas'})}>Revisar com a persona Mila</button>}
      {d.stage==='Revisada'&&<button onClick={()=>act('approve',{reason:'Entrega conferida'})}>Aprovar entrega</button>}
      {d.stage==='Aprovada'&&!d.design49&&<button onClick={()=>act('handoff49')}>Enviar ao fluxo da etapa 49</button>}
      {d.stage==='Aprovada'&&<button onClick={()=>act('canva')}>Contrato Canva (desativado)</button>}
    </div>
  </article>
}

function Files({f}){
  return <article aria-label="Arquivos da entrega">
    <h3>Arquivos de {f.id} · regenerados e idênticos ao registro: {f.same?'sim':'não'}</h3>
    <p>{f.label}</p>
    <div className="cards">
      {f.screenshot&&<figure><img alt="Captura do app autocontido no navegador isolado" src={'data:image/png;base64,'+f.screenshot}/><figcaption>App em HTML único (Chromium isolado, 390 px)</figcaption></figure>}
      <figure><img alt="Arte generativa em SVG" src={'data:image/svg+xml;base64,'+btoa(unescape(encodeURIComponent(f.svg)))}/><figcaption>Arte por semente (SVG sanitizado)</figcaption></figure>
      <figure><img alt="Pôster em PNG" src={'data:image/png;base64,'+f.png}/><figcaption>Pôster A4 (PNG)</figcaption></figure>
    </div>
    <p><a download="app-autocontido.html" href={blobUrl(f.html,'text/html')}>Baixar app HTML</a> · <a download="poster.pdf" href={blobUrl(f.pdf,'application/pdf',true)}>Baixar pôster PDF</a> · <a download="arte.svg" href={blobUrl(f.svg,'image/svg+xml')}>Baixar arte SVG</a> · <a download="arte-canvas.html" href={blobUrl(f.canvas_html,'text/html')}>Baixar versão Canvas</a></p>
  </article>
}

function Theme({t,current,apply}){
  const c=t.cores
  return <article aria-label={'Tema '+t.nome} style={{background:c.superficie,color:c.texto,borderColor:c.borda}}>
    <div>
      <h4 style={{margin:0,color:c.texto,fontFamily:`'${t.tipografia.titulo}', serif`}}>{t.nome}{current?' · aplicado':''}</h4>
      <p style={{margin:'4px 0',color:c.suave}}>{t.modo} · {t.tipografia.titulo} / {t.tipografia.corpo} · par mais próximo do mínimo {t.par_critico} {t.menor_razao}:1 (mínimo {t.minimo_critico}:1) · {t.aprovado?'aprovado':'reprovado'}</p>
      <p aria-hidden="true" style={{display:'flex',gap:4,margin:0}}>{['fundo','destaque','botao','foco','aviso'].map(k=><span key={k} style={{display:'inline-block',width:28,height:28,borderRadius:6,background:c[k],border:'1px solid '+c.borda}}/>)}</p>
    </div>
    <button onClick={apply} disabled={!t.aprovado} style={{background:c.botao,color:c.texto_botao,borderColor:c.borda}}>Aplicar ao portal: {t.nome}</button>
  </article>
}

export default function DesignKit({data,send}){
  const [out,setOut]=useState()
  const [files,setFiles]=useState()
  const run=async(op,args)=>{const r=await send(op,args);setOut({op,r});return r}
  const refresh=async()=>{const r=await send('theme',{});setPortalTheme(r?.css,r?.name)}
  const show=async id=>{const r=await send('files',{id,screenshot:true});if(r){setFiles(r);setOut({op:'files',r:{id:r.id,same:r.same,html:`${r.html.length} caracteres`}})}}
  const categories=[...new Set(data.guide.entradas.map(e=>e.categoria))]
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Kit de Design</h2>
    <p>Persona Lia (designer de produto; não é a pessoa Lia da Autoria): direção visual justificada, app em HTML único, pôster PNG e PDF, arte por semente em SVG e Canvas, guia de estilos e temas com contraste WCAG 2.2 aferido. Executor simulado e local; navegador isolado sem rede. Revisão pela persona Mila e aprovação humana antes de qualquer uso externo.</p>
    {!data.enabled&&<p role="status">Disponível somente no perfil de simulação.</p>}
    <div className="actions"><button onClick={()=>run('setup',{})}>Preparar rascunhos do kit</button><button onClick={()=>run('agents',{})}>Criar agentes Lia e Mila</button></div>
    <Status title="Lia" s={data.status} send={run}/>
    <Status title="Mila" s={data.reviewer} send={run}/>

    <h3>Briefing</h3>
    <form className="decision" onSubmit={e=>{e.preventDefault();const f=form(e);run('briefing',{titulo:f.titulo,objetivo:f.objetivo,publico:f.publico,tom:lines(f.tom),entregas:lines(f.entregas),semente:Number(f.semente)})}}>
      <label>Título<input name="titulo" defaultValue={data.briefing.titulo}/></label>
      <label>Objetivo<input name="objetivo" defaultValue={data.briefing.objetivo}/></label>
      <label>Público<input name="publico" defaultValue={data.briefing.publico}/></label>
      <label>Tom (um por linha)<textarea name="tom" defaultValue={data.briefing.tom.join('\n')}/></label>
      <label>Entregas do app (uma por linha)<textarea name="entregas" defaultValue={data.briefing.entregas.join('\n')}/></label>
      <label>Semente<input name="semente" type="number" min="0" max="4294967295" defaultValue={data.briefing.semente}/></label>
      <button>Criar briefing</button>
    </form>
    <h3>Entregas</h3>
    {data.deliveries.length?data.deliveries.map(d=><Delivery key={d.id} d={d} send={run} show={show}/>):<p>Nenhuma entrega.</p>}
    {files&&<Files f={files}/>}

    <h3>Tema do portal</h3>
    <p role="status" aria-label="Tema do portal">Tema do portal: {data.portal?`${data.portal.name} (aplicado por ${data.portal.actor})`:'padrão'}</p>
    {data.portal&&<button onClick={async()=>{await run('reset_theme',{});await refresh()}}>Restaurar tema padrão</button>}
    <p>{data.themes.filter(t=>t.aprovado).length} de {data.themes.length} temas aprovados em {data.themes[0]?.pares.length} pares de contraste (texto 4,5:1; foco e bordas 3:1). Aplicação por Produto.</p>
    <div className="cards" aria-label="Temas">{data.themes.map(t=><Theme key={t.id} t={t} current={data.portal?.theme===t.id} apply={async()=>{await run('apply_theme',{theme:t.id});await refresh()}}/>)}</div>
    <details><summary>Fontes e licenças</summary>
      <ul>{Object.entries(data.fonts).map(([k,v])=><li key={k}>{k} · {v.licenca} · {v.fonte} · disponível em: {v.disponivel.join(', ')}</li>)}</ul>
      <p>Sem fontes remotas: no navegador de quem usa o portal a família só aparece se estiver instalada; caso contrário vale a genérica.</p>
    </details>

    <h3>Guia de estilos UI/UX</h3>
    <p aria-label="Contagem do guia">{data.guide.nome} v{data.guide.versao}: {data.guide.contagem} entradas contadas · {data.guide.contagem_declarada} declaradas · {data.guide.contagem===data.guide.contagem_declarada?'contagem confere':'contagem diverge'}</p>
    <p>{data.guide.origem}</p>
    {categories.map(cat=><details key={cat}><summary>{cat} ({data.guide.entradas.filter(e=>e.categoria===cat).length})</summary>
      <ul>{data.guide.entradas.filter(e=>e.categoria===cat).map(e=><li key={e.id}><strong>{e.id} {e.nome}</strong> · usar: {e.quando_usar} · evitar: {e.evitar} · verificar: {e.verificacao}</li>)}</ul></details>)}

    <h3>Canva</h3>
    <p>{data.canva.adapter} · {data.canva.level} · {data.canva.status}</p>

    {out&&<article aria-label="Resultado">
      <h3>Resultado · {out.op}</h3>
      <pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(out.r,(k,v)=>['png','pdf','screenshot','svg','canvas_html','html','css'].includes(k)&&typeof v==='string'&&v.length>200?`${v.length} caracteres`:v,2)}</pre>
    </article>}
  </section>
}
