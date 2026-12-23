import React,{useMemo,useState} from 'react'
import "./social71.css"

const form=e=>Object.fromEntries(new FormData(e.currentTarget))
const blobUrl=(data,type)=>URL.createObjectURL(new Blob([Uint8Array.from(atob(data),c=>c.charCodeAt(0))],{type}))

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

function Table({caption,head,rows,label}){
  return <div style={{overflowX:'auto',maxWidth:'100%'}}><table className="social-table" aria-label={label||caption}>
    <caption>{caption}</caption>
    <thead><tr>{head.map(h=><th key={h} scope="col">{h}</th>)}</tr></thead>
    <tbody>{rows.map((r,i)=><tr key={i}>{r.map((c,j)=><td key={j} data-label={head[j]}>{c}</td>)}</tr>)}</tbody>
  </table></div>
}

function Delivery({d,send,show,suggest,pieces}){
  const act=(op,args={})=>send(op,{id:d.id,...args})
  const ev=d.evidence,L=d.linguistica
  const [chosen,choose]=useState(pieces.slice(0,3).map(p=>p.id))
  return <article aria-label={'Entrega '+d.id}>
    <h3>{d.id} · {d.pauta.titulo} · {d.stage}</h3>
    <p>Pauta (dado, não instrução): {d.pauta.objetivo} · público: {d.pauta.publico} · início {d.pauta.inicio}</p>
    {d.draft_check&&<p>Rascunho de {d.agent}: calendário {d.draft_check.calendario?'válido':'inválido'} · carrossel {d.draft_check.carrossel?'nos limites':'fora dos limites'} · roteiro {d.draft_check.video?'válido':'inválido'} · e-book {d.draft_check.ebook?'válido':'inválido'} · e-mails {d.draft_check.emails?'válidos':'inválidos'} · {d.draft_check.textos} textos · fora do guia de marca: {d.draft_check.fora_da_marca.length}</p>}
    {L&&<p>Revisão linguística (62): rodada {L.rodadas} · {L.total} sugestões ({Object.entries(L.por_categoria).map(([k,v])=>`${k} ${v}`).join(', ')||'nenhuma'}) · aceitas {L.aceitas} · rejeitadas {L.rejeitadas.length} · pendentes {L.pendentes}</p>}
    {ev&&<ul aria-label={'Evidências de '+d.id}>
      <li>Calendário: {ev.calendario_dias} dias ({ev.datas_distintas} datas distintas) · pilares {Object.entries(ev.por_pilar).map(([k,v])=>`${k} ${v}`).join(', ')} · funil {Object.entries(ev.por_funil).map(([k,v])=>`${k} ${v}`).join(', ')} · válido {ev.calendario_valido?'sim':'não'}</li>
      <li>Carrossel: {ev.carrossel_cards} cards {ev.carrossel_dimensoes.join(', ')} com {ev.carrossel_imagens63} imagens aprovadas da 63 · dentro dos limites {ev.carrossel_dentro_limites?'sim':'não'}</li>
      <li>Vídeo da 64: {ev.video_duracao_s} s · faixas {ev.video_faixas.map(t=>`${t.tipo}/${t.codec}`).join(', ')} · conferido {ev.video_ok?'sim':'não'}</li>
      <li>E-book: PDF {ev.ebook_paginas} páginas · {ev.ebook_bytes} bytes · fontes {ev.ebook_fontes.join(', ')} · válido {ev.ebook_pdf_valido?'sim':'não'}</li>
      <li>E-mails: {ev.emails} com descadastro {ev.emails_descadastro?'sim':'não'} · consentimento obrigatório {ev.consentimento_obrigatorio?'sim':'não'} · inscritos previstos {ev.inscritos_previstos.join(', ')}</li>
      <li>Guia de marca {ev.marca_ok?'aplicado':'pendente'} · práticas proibidas {ev.praticas_proibidas} · rótulo de IA {ev.rotulo_ia?'em todas as peças':'ausente'} · markdownlint {ev.markdown_lint?'aprovado':'reprovado'}</li>
    </ul>}
    {d.review&&<p>Revisão: {d.review.human} com a persona {d.review.persona} · {d.review.automatic.verificados.length}/{d.review.automatic.total} verificações</p>}
    {d.approval&&<p>Aprovação: {d.approval.actor} · {d.approval.reason}</p>}
    {d.schedule&&<p>Agendamento simulado por {d.schedule.actor}: {d.schedule.total} itens de {d.schedule.primeiro} a {d.schedule.ultimo} · publicados {d.schedule.publicados} · {d.schedule.video64}</p>}
    <p>{d.label||'Conteúdo gerado por IA exige revisão humana.'}</p>
    <div className="actions">
      {['Pauta','Devolvida'].includes(d.stage)&&<button onClick={()=>act('generate')}>Gerar rascunho</button>}
      {['Rascunho','Revisado (62)'].includes(d.stage)&&<><button onClick={()=>suggest(d.id)}>Ver sugestões da 62</button><button onClick={()=>act('linguistic')}>Aceitar todas as sugestões da 62</button></>}
      {d.stage!=='Pauta'&&<button onClick={()=>show(d.id)}>Ver arquivos de {d.id}</button>}
      {d.stage==='Produzida'&&<button onClick={()=>act('review',{verdict:'aprovar',note:'Evidências conferidas'})}>Revisar com a persona Tereza</button>}
      {d.stage==='Revisada'&&<button onClick={()=>act('approve',{reason:'Pacote de conteúdo conferido'})}>Aprovar pacote</button>}
      {d.stage==='Aprovada'&&<button onClick={()=>act('schedule')}>Agendar em simulação</button>}
      {d.stage==='Agendada'&&<button onClick={()=>act('enroll')}>Inscrever contatos na sequência</button>}
    </div>
    {d.stage==='Revisado (62)'&&<fieldset><legend>Imagens aprovadas da 63 para o carrossel</legend>
      {pieces.length?pieces.map(p=><label key={p.id}><input type="checkbox" checked={chosen.includes(p.id)} onChange={e=>choose(e.target.checked?[...chosen,p.id]:chosen.filter(x=>x!==p.id))}/>{p.brief} ({p.paleta})</label>):<p>Nenhuma peça aprovada no Estúdio de imagem.</p>}
      <button disabled={!chosen.length} onClick={()=>act('produce',{pieces:chosen})}>Produzir peças</button>
    </fieldset>}
  </article>
}

function Files({f}){
  const dr=f.draft
  const urls=useMemo(()=>({mp4:f.video?.mp4&&blobUrl(f.video.mp4,'video/mp4'),pdf:f.pdf&&blobUrl(f.pdf,'application/pdf')}),[f])
  return <article aria-label="Arquivos da entrega">
    <h3>Arquivos de {f.id} · {f.stage}{f.same!==undefined&&` · regenerados e idênticos ao registro: ${f.same?'sim':'não'}`}</h3>
    <p>{f.label}</p>
    <Table caption={`Calendário editorial (${dr.calendario.itens.length} dias)`} label="Calendário editorial" head={['Dia','Data','Pilar','Funil','Rede','Formato','Tema','Caracteres']}
      rows={dr.calendario.itens.map(i=>[i.dia,`${i.data} (${i.dia_semana})`,i.pilar_nome,i.funil,i.rede,i.formato,i.tema+(i.peca?` · peça: ${i.peca}`:''),`${i.caracteres}/${i.limite}`])}/>
    <h4>Carrossel</h4>
    <p style={{whiteSpace:'pre-wrap'}} aria-label="Legenda do carrossel">{dr.carrossel.legenda}</p>
    {f.cards?<div className="social-slides">{f.cards.map((c,i)=><figure key={i}><img style={{maxWidth:'100%'}} alt={`Card ${i+1} do carrossel: ${dr.carrossel.slides[i].titulo}`} src={'data:image/png;base64,'+c}/><figcaption>Card {i+1}/{f.cards.length}</figcaption></figure>)}</div>
      :<ol>{dr.carrossel.slides.map((s,i)=><li key={i}>{s.titulo} · {s.texto}</li>)}</ol>}
    {f.imagens63&&<p>Imagens da 63: {f.imagens63.map(x=>`${x.id.slice(0,8)} (${x.hash.slice(0,12)})`).join(' · ')}</p>}
    <h4>Roteiro e vídeo</h4>
    <ol aria-label="Cenas do roteiro">{dr.video.cenas.map((s,i)=><li key={i}>{dr.video.segundos} s · {s}</li>)}</ol>
    <p>Briefing para a 64: {dr.video.briefing.formato} · {dr.video.briefing.duracao_s} s · {dr.video.briefing.legendas} · {dr.video.briefing.audio}</p>
    {f.video&&<><p>Trabalho {f.video.job.slice(0,8)} na fila da 64 · {f.video.status} · {f.video.mp4_info.duracao_s} s · sha256 {f.video.hash.slice(0,16)}</p>
      {f.video.mp4?<video aria-label="Vídeo local da etapa 64" controls width="270" style={{maxWidth:'100%'}} poster={'data:image/png;base64,'+f.video.thumbnail} src={urls.mp4}/>
        :f.video.thumbnail&&<img alt="Primeiro quadro do vídeo" width="270" src={'data:image/png;base64,'+f.video.thumbnail}/>}</>}
    <h4>E-book</h4>
    <p>{dr.ebook.titulo} · {dr.ebook.capitulos.length} capítulos · {dr.ebook.capitulos.reduce((n,c)=>n+c.checklist.length,0)} itens de checklist</p>
    {f.pdf&&<p aria-label="PDF do e-book">PDF pelo LibreOffice da 66: {f.pdf_info.paginas} páginas · {f.pdf_info.bytes} bytes · {f.pdf_info.produtor} · <a download="ebook-horta.pdf" href={urls.pdf}>Baixar e-book (PDF)</a></p>}
    <h4>Sequência de e-mails</h4>
    <ol aria-label="E-mails da sequência">{dr.emails.emails.map(e=><li key={e.n}><strong>Dia {e.dia} · {e.assunto}</strong> · {e.preheader}<p style={{whiteSpace:'pre-wrap'}}>{e.corpo.join('\n')}{'\n'}{e.cta}{'\n'}{e.rodape}</p></li>)}</ol>
    {f.contratos&&<details><summary>Contratos das redes ({f.contratos.enabled?'ativos':'desativados'}, enviado: {f.contratos.sent?'sim':'não'})</summary>
      <pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(f.contratos.requests,null,1)}</pre></details>}
  </article>
}

function Sequence({s,send}){
  const unsub=q=>send('unsubscribe',{token:/\/u\/([^>]+)>/.exec(q.capturado.headers['List-Unsubscribe'])[1]})
  return <article aria-label={'Sequência '+s.id}>
    <h3>Sequência {s.id} · entrega {s.delivery} · dia simulado {s.clock<0?'—':s.clock}</h3>
    <p>Omitidos: {s.omitidos.map(o=>`${o.id} (${o.motivo})`).join(' · ')||'nenhum'}</p>
    <form className="decision" onSubmit={e=>{e.preventDefault();send('tick',{sequence:s.id,dia:Number(form(e).dia)})}}>
      <label>Avançar até o dia<input name="dia" type="number" min={Math.max(0,s.clock)} max="60" defaultValue={Math.max(2,s.clock)}/></label>
      <button>Processar envios simulados</button>
    </form>
    <Table caption="Fila da sequência (caixa local da 44)" label={'Fila '+s.id} head={['Contato','E-mail','Dia','Estado','Motivo','Ação']}
      rows={s.queue.map(q=>[q.contato,q.email,q.dia,q.estado,q.motivo,q.capturado&&s.consent[q.contato]?<button onClick={()=>unsub(q)}>Descadastrar {q.contato} pelo link</button>:'—'])}/>
    <details><summary>Mensagens capturadas ({s.queue.filter(q=>q.capturado).length})</summary>
      {s.queue.filter(q=>q.capturado).map((q,i)=><div key={i}><p><strong>{q.contato} · e-mail {q.email} · {q.capturado.headers.Subject}</strong> · TLS {q.capturado.tls?'sim':'não'} · destino {q.capturado.destino}</p>
        <p style={{overflowWrap:'anywhere'}}>List-Unsubscribe: {q.capturado.headers['List-Unsubscribe']} · {q.capturado.headers['List-Unsubscribe-Post']}</p></div>)}
    </details>
  </article>
}

export default function SocialKit({data,send}){
  const [out,setOut]=useState()
  const [files,setFiles]=useState()
  const [sugg,setSugg]=useState()
  const run=async(op,args)=>{const r=await send(op,args);setOut({op,r});return r}
  const show=async id=>{const r=await send('files',{id,video:true});if(r){setFiles(r);setOut({op:'files',r:{id:r.id,same:r.same}})}}
  const suggest=async id=>{const r=await send('linguistic',{id,preview:true});if(r)setSugg({id,...r})}
  const N=data.limits.redes
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Kit de Social & Conteúdo</h2>
    <p>Persona Bia (editora de conteúdo; não é a pessoa Bia da Boreal): calendário editorial de 30 dias, carrossel com imagens aprovadas da 63, roteiro com vídeo local da 64, e-book em PDF pela 66 e sequência de cinco e-mails com consentimento e descadastro pelo transporte local da 44. Fluxo: pauta → rascunho → revisão linguística da 62 → produção → revisão pela persona Tereza → aprovação humana → agendamento simulado. Nada é publicado nem enviado.</p>
    {!data.enabled&&<p role="status">Disponível somente no perfil de simulação.</p>}
    <div className="actions"><button onClick={()=>run('setup',{})}>Preparar rascunhos do kit</button><button onClick={()=>run('agents',{})}>Criar agentes Bia e Tereza</button></div>
    <Status title="Bia" s={data.status} send={run}/>
    <Status title="Tereza" s={data.reviewer} send={run}/>

    <h3>Pauta</h3>
    <form className="decision" onSubmit={e=>{e.preventDefault();run('pauta',form(e))}}>
      <label>Título<input name="titulo" defaultValue={data.pauta.titulo}/></label>
      <label>Objetivo<input name="objetivo" defaultValue={data.pauta.objetivo}/></label>
      <label>Público<input name="publico" defaultValue={data.pauta.publico}/></label>
      <label>Mensagem-chave<textarea name="mensagem" defaultValue={data.pauta.mensagem}/></label>
      <label>Início do calendário<input name="inicio" type="date" defaultValue={data.pauta.inicio}/></label>
      <button>Criar pauta</button>
    </form>
    <h3>Entregas</h3>
    {data.deliveries.length?data.deliveries.map(d=><Delivery key={d.id} d={d} send={run} show={show} suggest={suggest} pieces={data.pieces63}/>):<p>Nenhuma entrega.</p>}
    {sugg&&<Table caption={`Sugestões da 62 para ${sugg.id} (${sugg.sugestoes.length} em ${sugg.textos} textos)`} label="Sugestões da revisão linguística" head={['Texto','Categoria','Antes','Depois','Motivo']}
      rows={sugg.sugestoes.map(s=>[s.texto,s.category,s.before,s.after,s.why])}/>}
    {files&&<Files f={files}/>}
    {data.sequences.length>0&&<><h3>Sequências de e-mail (simulação)</h3>{data.sequences.map(s=><Sequence key={s.id} s={s} send={run}/>)}</>}
    <p>Supressão (descadastrados): {data.suppressed.join(', ')||'nenhum'}</p>
    <Table caption="Contatos fictícios" head={['Contato','Segmento','Consentimento','Evento','Dia do evento']} rows={data.contacts.map(c=>[c.id,c.segmento,c.consentimento,c.evento,c.dia_evento])}/>

    <h3>Limites por rede</h3>
    <p>v{data.limits.versao} · data de conferência {data.limits.data_de_conferencia} · {data.limits.conferencia}</p>
    <Table caption="Limites registrados" head={['Rede','Campo','Máximo de caracteres','Itens','Fonte']} rows={Object.values(N).flatMap(n=>Object.entries(n.campos).map(([k,v])=>[n.rede,k,v.max_caracteres??'—',v.max_itens?`${v.min_itens??0}–${v.max_itens}`:'—',`${n.fonte} (${n.natureza})`]))}/>
    <h3>Guia de marca</h3>
    <p>{data.brand.marca} v{data.brand.versao} · tema {data.brand.tema_design69} da 69 · voz {data.brand.voz.join(', ')} · proibidos: {data.brand.proibidos.join(', ')} · glossário: {Object.entries(data.brand.glossario).map(([k,v])=>`${k} → ${v}`).join(', ')} · hashtags fixas {data.brand.hashtags.fixas.join(' ')} (máximo {data.brand.hashtags.max_por_post} por post)</p>
    <p>Pilares: {data.strategy.pilares.map(p=>`${p.nome} ${Math.round(p.peso*100)}% (${p.funil})`).join(' · ')}</p>
    <h3>Redes sociais</h3>
    <p>{data.social.adapter} · {data.social.level} · {data.social.status}</p>
    {data.refusals.length>0&&<ul aria-label="Recusas registradas">{data.refusals.map(r=><li key={r.id}>{r.id} · {r.actor} · {r.origin} · {r.motivo} · texto sha256 {String(r.texto_sha256).slice(0,12)} ({r.texto_tamanho} caracteres)</li>)}</ul>}
    {out&&<article aria-label="Resultado">
      <h3>Resultado · {out.op}</h3>
      <pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(out.r,(k,v)=>['cards','pdf','mp4','thumbnail','draft','calendario_md','sugestoes','queue'].includes(k)?(Array.isArray(v)?`${v.length} itens`:typeof v==='string'?`${v.length} caracteres`:'…'):v,2)}</pre>
    </article>}
  </section>
}
