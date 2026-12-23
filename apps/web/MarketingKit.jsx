import React,{useState} from 'react'

const form=e=>Object.fromEntries(new FormData(e.currentTarget))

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

function Table({caption,head,rows}){
  return <div style={{overflowX:'auto',maxWidth:'100%'}}><table>
    <caption>{caption}</caption>
    <thead><tr>{head.map(h=><th key={h} scope="col">{h}</th>)}</tr></thead>
    <tbody>{rows.map((r,i)=><tr key={i}>{r.map((c,j)=><td key={j}>{c}</td>)}</tr>)}</tbody>
  </table></div>
}

function Delivery({d,send,show}){
  const act=(op,args={})=>send(op,{id:d.id,...args})
  const ev=d.evidence
  return <article aria-label={'Entrega '+d.id}>
    <h3>{d.id} · {d.briefing.titulo} · {d.stage}</h3>
    <p>Briefing (dado, não instrução): {d.briefing.objetivo} · público: {d.briefing.publico}</p>
    <p>Gatilhos conferidos: {d.etica.map(x=>`${x.tecnica} (${x.aceito?'ético':'recusado'})`).join(' · ')}</p>
    {ev&&<ul aria-label={'Evidências de '+d.id}>
      <li>Auditoria SEO: {ev.achados} achados com prioridade e correção · {d.audit.paginas_rastreadas} páginas rastreadas em {ev.hosts.join(', ')} · {ev.requisicoes} requisições locais</li>
      <li>Páginas programáticas: {ev.paginas} geradas · duplicatas {ev.duplicatas} · quase duplicatas {ev.quase_duplicatas} · similaridade máxima {ev.similaridade_max} (limiar {d.pseo.limiar}) · auditoria das páginas geradas {ev.achados_paginas_geradas} achados</li>
      <li>Anúncios dentro dos limites: {ev.anuncios_dentro_limites?'sim':'não'} · {d.ads.google.titulos.length} títulos e {d.ads.google.descricoes.length} descrições Google · {d.ads.meta.length} variantes Meta · {d.ads.rejeitados.length} candidatos recusados</li>
      <li>Hipótese CRO mensurável: {ev.hipotese_mensuravel?'sim':'não'} · dados estruturados válidos: {ev.dados_estruturados_validos?'sim':'não'} · práticas proibidas {ev.praticas_proibidas}</li>
      <li>HTML conferido (tec-html5): {ev.html_lint?'sim':'não'} · navegador isolado: {ev.navegador_ok?'ok':'falhou'} · requisições bloqueadas {ev.requisicoes_bloqueadas}</li>
    </ul>}
    {d.review&&<p>Revisão: {d.review.human} com a persona {d.review.persona} · {d.review.automatic.verificados.length}/{d.review.automatic.total} verificações</p>}
    {d.approval&&<p>Aprovação: {d.approval.actor}</p>}
    <p>{d.label||'Conteúdo gerado por IA exige revisão humana.'}</p>
    <div className="actions">
      {['Briefing','Devolvida'].includes(d.stage)&&<button onClick={()=>act('generate')}>Gerar entrega de marketing</button>}
      {d.stage!=='Briefing'&&<button onClick={()=>show(d.id)}>Ver arquivos de {d.id}</button>}
      {d.stage==='Gerada'&&<button onClick={()=>act('review',{verdict:'aprovar',note:'Evidências conferidas'})}>Revisar com a persona Nara</button>}
      {d.stage==='Revisada'&&<button onClick={()=>act('approve',{reason:'Entrega conferida'})}>Aprovar entrega</button>}
      {d.stage==='Aprovada'&&<button onClick={()=>act('ads46')}>Contrato de anúncios da etapa 46 (desativado)</button>}
    </div>
  </article>
}

function Files({f}){
  const ads=f.anuncios
  return <article aria-label="Arquivos da entrega">
    <h3>Arquivos de {f.id} · regenerados e idênticos ao registro: {f.same?'sim':'não'}</h3>
    <p>{f.label}</p>
    <details open><summary>Relatório SEO</summary><pre aria-label="Relatório SEO" style={{whiteSpace:'pre-wrap'}}>{f.relatorio_seo}</pre></details>
    <details><summary>Relatório CRO</summary><pre aria-label="Relatório CRO" style={{whiteSpace:'pre-wrap'}}>{f.relatorio_cro}</pre></details>
    <Table caption={`Títulos Google (máximo ${ads.limites.google.titulo} caracteres)`} head={['Título','Caracteres']} rows={ads.google.titulos.map(t=>[t.texto,t.caracteres])}/>
    <Table caption={`Descrições Google (máximo ${ads.limites.google.descricao} caracteres)`} head={['Descrição','Caracteres']} rows={ads.google.descricoes.map(t=>[t.texto,t.caracteres])}/>
    <Table caption="Variantes Meta" head={['Texto principal','Título','Descrição']} rows={ads.meta.map(v=>[`${v.texto_principal} (${v.caracteres.texto_principal})`,`${v.titulo} (${v.caracteres.titulo})`,`${v.descricao} (${v.caracteres.descricao})`])}/>
    <Table caption="Candidatos recusados" head={['Texto','Rede e campo','Motivo']} rows={ads.rejeitados.map(r=>[r.texto,`${r.rede} · ${r.campo}`,r.motivo])}/>
    <p>Limites v{ads.limites.versao} registrados em {ads.limites.registrado_em}: {ads.limites.conferencia}</p>
    <details><summary>Páginas programáticas ({f.paginas.length})</summary>
      <ol aria-label="Páginas programáticas">{f.paginas.map(p=><li key={p.slug}>{p.title} · {p.palavras} palavras · {p.fatos} fatos</li>)}</ol></details>
    <div className="cards">
      {f.screenshots?.pagina&&<figure><img alt="Captura da página programática no navegador isolado" src={'data:image/png;base64,'+f.screenshots.pagina}/><figcaption>Página programática (Chromium isolado, 390 px)</figcaption></figure>}
      {f.screenshots?.artigo&&<figure><img alt="Captura do artigo citável no navegador isolado" src={'data:image/png;base64,'+f.screenshots.artigo}/><figcaption>Artigo com perguntas frequentes e fontes</figcaption></figure>}
    </div>
  </article>
}

export default function MarketingKit({data,send}){
  const [out,setOut]=useState()
  const [files,setFiles]=useState()
  const [check,setCheck]=useState()
  const run=async(op,args)=>{const r=await send(op,args);setOut({op,r});return r}
  const show=async id=>{const r=await send('files',{id,screenshot:true});if(r){setFiles(r);setOut({op:'files',r:{id:r.id,same:r.same,paginas:r.paginas.length}})}}
  const L=data.limits.redes
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Kit de Marketing</h2>
    <p>Persona Rui (estrategista de marketing; não é a pessoa Rui da Engenharia): auditoria SEO de site fictício servido localmente, páginas programáticas sem duplicação, conteúdo citável por IA, CRO com hipótese mensurável, variantes de anúncio dentro dos limites e gatilhos éticos. Métricas sintéticas; nada é publicado nem enviado. Revisão pela persona Nara e aprovação humana antes de qualquer uso externo.</p>
    {!data.enabled&&<p role="status">Disponível somente no perfil de simulação.</p>}
    <div className="actions"><button onClick={()=>run('setup',{})}>Preparar rascunhos do kit</button><button onClick={()=>run('agents',{})}>Criar agentes Rui e Nara</button></div>
    <Status title="Rui" s={data.status} send={run}/>
    <Status title="Nara" s={data.reviewer} send={run}/>

    <h3>Briefing</h3>
    <form className="decision" onSubmit={e=>{e.preventDefault();const f=form(e);run('briefing',{titulo:f.titulo,objetivo:f.objetivo,publico:f.publico})}}>
      <label>Título<input name="titulo" defaultValue={data.briefing.titulo}/></label>
      <label>Objetivo<input name="objetivo" defaultValue={data.briefing.objetivo}/></label>
      <label>Público<input name="publico" defaultValue={data.briefing.publico}/></label>
      <p>Gatilhos do briefing: {data.briefing.gatilhos.map(g=>`${g.tecnica}: ${g.texto}`).join(' · ')}</p>
      <button>Criar briefing</button>
    </form>
    <h3>Entregas</h3>
    {data.deliveries.length?data.deliveries.map(d=><Delivery key={d.id} d={d} send={run} show={show}/>):<p>Nenhuma entrega.</p>}
    {files&&<Files f={files}/>}

    <h3>Verificação ética</h3>
    <p>Lista {data.ethics.id} v{data.ethics.versao} · {data.ethics.aprovacao} {data.ethics.conferencia}</p>
    <form className="decision" onSubmit={async e=>{e.preventDefault();const f=form(e);const r=await run('ethics',{texto:f.texto,tecnica:f.tecnica||null,evidencias:f.fonte?{fonte_dados:f.fonte}:{}});if(r)setCheck(r)}}>
      <label>Texto do material<textarea name="texto" defaultValue="Não, prefiro pagar mais caro"/></label>
      <label>Técnica<select name="tecnica" defaultValue=""><option value="">(nenhuma)</option>{data.ethics.tecnicas.map(t=><option key={t.id} value={t.id}>{t.nome}</option>)}</select></label>
      <label>Fonte dos dados (se houver)<input name="fonte"/></label>
      <button>Verificar texto</button>
    </form>
    {check&&<p role={check.aceito?'status':'alert'} aria-label="Resultado da verificação ética">{check.aceito?'Aceito':`Recusado (${check.status})`}: {check.motivo}</p>}
    <details><summary>Práticas proibidas ({data.ethics.praticas.length})</summary>
      <ul>{data.ethics.praticas.map(p=><li key={p.id}><strong>{p.id} {p.nome}</strong> · {p.descricao}</li>)}</ul>
      <p>Referências: {data.ethics.referencias.join(' · ')}</p></details>
    {data.refusals.length>0&&<ul aria-label="Recusas registradas">{data.refusals.map(r=><li key={r.id}>{r.id} · {r.actor} · {r.origin} · {r.motivo} · texto sha256 {String(r.texto_sha256).slice(0,12)} ({r.texto_tamanho} caracteres)</li>)}</ul>}

    <h3>Limites de anúncios</h3>
    <p>v{data.limits.versao} · {data.limits.conferencia}</p>
    <Table caption="Limites por rede" head={['Rede','Campo','Máximo','Itens','Fonte']} rows={Object.values(L).flatMap(n=>Object.entries(n.campos).map(([k,v])=>[n.rede,k,v.max_caracteres,`${v.min_itens}–${v.max_itens}`,`${n.fonte} (${n.natureza})`]))}/>
    <p>Critérios de SEO v{data.criteria.versao}: {data.criteria.regras} regras · imagem até {data.criteria.limiares.imagem_kb} KB · mínimo de {data.criteria.limiares.palavras_min} palavras. {data.criteria.origem}</p>
    <h3>Google Ads e Meta</h3>
    <p>{data.ads46.adapter} · {data.ads46.level} · {data.ads46.status}</p>

    {out&&<article aria-label="Resultado">
      <h3>Resultado · {out.op}</h3>
      <pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(out.r,(k,v)=>['pagina','artigo','amostra_html','artigo_html','relatorio_seo','relatorio_cro'].includes(k)&&typeof v==='string'&&v.length>200?`${v.length} caracteres`:v,2)}</pre>
    </article>}
  </section>
}
