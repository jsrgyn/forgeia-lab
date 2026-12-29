import React,{useEffect,useMemo,useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {Field,Form,Marcas} from './campos.jsx'
import {Tabela} from './Pecas.jsx'
import {Preparo,Status} from './AreaKit.jsx'
import {Recusas} from './MarketingKit.jsx'
import {Ato,Bloco,Colecao,Consulta,Item,Leitura,Operacao,baixar} from './Colecao.jsx'
// A etapa guarda um código interno no fim; a tela mostra só o nome.
const etapa=v=>v.replace(/ \(\d+\)$/,'')
const sim=v=>v?'sim':'não',pares=o=>Object.entries(o).map(([k,v])=>`${k} ${v}`).join(', ')
function Files({f,fechar}){
  const dr=f.draft,mp4=useMemo(()=>f.video?.mp4&&URL.createObjectURL(new Blob([Uint8Array.from(atob(f.video.mp4),c=>c.charCodeAt(0))],{type:'video/mp4'})),[f])
  useEffect(()=>()=>{if(mp4)URL.revokeObjectURL(mp4)},[mp4])
  return <article aria-label="Arquivos da entrega" className="resultado">
    <h3>Arquivos de {f.id} · {etapa(f.stage)}{f.same!==undefined&&` · regenerados e idênticos ao registro: ${sim(f.same)}`}</h3><p>{f.label}</p><Botao type="button" onClick={fechar}>Fechar arquivos</Botao>
    <Tabela titulo="Calendário editorial" colunas={['Dia','Data','Pilar','Funil','Rede','Formato','Tema','Caracteres']} linhas={dr.calendario.itens.map(i=>[i.dia,`${i.data} (${i.dia_semana})`,i.pilar_nome,i.funil,i.rede,i.formato,i.tema+(i.peca?` · peça: ${i.peca}`:''),`${i.caracteres}/${i.limite}`])}/>
    <h4>Carrossel</h4><p className="quebras" aria-label="Legenda do carrossel">{dr.carrossel.legenda}</p>
    {f.cards?<div className="social-slides">{f.cards.map((c,i)=><figure key={i}><img alt={`Card ${i+1} do carrossel: ${dr.carrossel.slides[i].titulo}`} src={'data:image/png;base64,'+c}/><figcaption>Card {i+1} de {f.cards.length}</figcaption></figure>)}</div>:<ol>{dr.carrossel.slides.map((s,i)=><li key={i}>{s.titulo} · {s.texto}</li>)}</ol>}
    <h4>Roteiro e vídeo</h4><ol aria-label="Cenas do roteiro">{dr.video.cenas.map((s,i)=><li key={i}>{dr.video.segundos} s · {s}</li>)}</ol>
    {f.video&&<><p>{f.video.status} · {f.video.mp4_info.duracao_s} s</p>{f.video.mp4?<video aria-label="Vídeo da entrega" controls width="270" poster={'data:image/png;base64,'+f.video.thumbnail} src={mp4}/>:f.video.thumbnail&&<img alt="Primeiro quadro do vídeo" width="270" src={'data:image/png;base64,'+f.video.thumbnail}/>}</>}
    <h4>E-book</h4><p>{dr.ebook.titulo} · {dr.ebook.capitulos.length} capítulos · {dr.ebook.capitulos.reduce((n,c)=>n+c.checklist.length,0)} itens de lista de conferência</p>
    {f.pdf&&<p aria-label="PDF do e-book">{f.pdf_info.paginas} páginas · {f.pdf_info.bytes} bytes <Botao type="button" onClick={()=>baixar(f.pdf,'ebook-horta.pdf',true,'application/pdf')}>Baixar e-book (PDF)</Botao></p>}
    <h4>Sequência de e-mails</h4><ol aria-label="E-mails da sequência">{dr.emails.emails.map(e=><li key={e.n}><strong>Dia {e.dia} · {e.assunto}</strong> · {e.preheader}<p className="quebras">{[...e.corpo,e.cta,e.rodape].join('\n')}</p></li>)}</ol>
    {f.contratos&&<details><summary>Contratos das redes ({f.contratos.enabled?'ativos':'desativados'}, enviado: {sim(f.contratos.sent)})</summary><Leitura r={f.contratos.requests}/></details>}
  </article>
}
const Sequence=({s,send})=><Item nome={'Sequência '+s.id} titulo={`Sequência ${s.id} · entrega ${s.delivery} · dia simulado ${s.clock<0?'—':s.clock}`} linhas={[`Omitidos: ${s.omitidos.map(o=>`${o.id} (${o.motivo})`).join(' · ')||'nenhum'}`]}>
  <Form op="tick" send={send} title="Processar envios simulados" nome={'Avançar '+s.id} extra={{sequence:s.id}} prepara={f=>({dia:+f.dia})}><Field name="dia" label="Avançar até o dia" type="number" min={Math.max(0,s.clock)} max="60" value={Math.max(2,s.clock)}/></Form>
  <Tabela titulo={'Fila '+s.id} colunas={['Contato','E-mail','Dia','Estado','Motivo']} linhas={s.queue.map(q=>[q.contato,q.email,q.dia,q.estado,q.motivo||'—'])}/>
  <div className="acoes">{Object.entries(Object.fromEntries(s.queue.filter(q=>q.capturado&&s.consent[q.contato]).map(q=>[q.contato,q]))).map(([c,q])=><Ato key={c} op="unsubscribe" args={{token:/\/u\/([^>]+)>/.exec(q.capturado.headers['List-Unsubscribe'])[1]}} confirma="Os próximos envios para este contato são cancelados.">{`Descadastrar ${c} pelo link`}</Ato>)}</div>
  <Consulta titulo={`Mensagens capturadas (${s.queue.filter(q=>q.capturado).length})`}><ul>{s.queue.filter(q=>q.capturado).map((q,i)=><li key={i}>{q.contato} · e-mail {q.email} · {q.capturado.headers.Subject} · destino {q.capturado.destino} · conexão protegida: {sim(q.capturado.tls)} · link de descadastro: {sim(q.capturado.headers['List-Unsubscribe'])}</li>)}</ul></Consulta>
</Item>
export default function SocialKit({data,send}){
  const [files,setFiles]=useState(),[sugg,setSugg]=useState(),pecas=data.pieces63.map(p=>({id:p.id,name:`${p.brief} (${p.paleta})`}))
  return <section>
    <h2>Kit de Social & Conteúdo</h2>
    <p>Bia transforma uma pauta em calendário de 30 dias, carrossel, vídeo, e-book e e-mails. Tereza revisa, uma pessoa aprova e o agendamento é só simulado. Nada é publicado.</p>
    {!data.enabled&&<p role="status">Disponível somente no perfil de simulação.</p>}
    <Operacao titulo="Nova pauta" op="pauta" principal><Form op="pauta" send={send} title="Criar pauta"><Field name="titulo" label="Título" value={data.pauta.titulo}/><Field name="objetivo" label="Objetivo" value={data.pauta.objetivo}/><Field name="publico" label="Público" value={data.pauta.publico}/><Field name="mensagem" label="Mensagem principal" type="longo" value={data.pauta.mensagem}/><Field name="inicio" label="Início do calendário" type="date" value={data.pauta.inicio}/></Form></Operacao>
    <Colecao de="deliveries" nome={['entrega','entregas']} titulo="Entregas" ordem="recentes" filtros={{stage:'Etapa'}} vazio={['Nenhuma entrega','Crie uma pauta e gere o rascunho.']}>{d=>{const ev=d.evidence,L=d.linguistica,c=d.draft_check,a=(op,args={})=>({op,args:{id:d.id,...args}})
      return <Item key={d.id} nome={'Entrega '+d.id} titulo={`${d.id} · ${d.pauta.titulo} · ${etapa(d.stage)}`} selo={etapa(d.stage)} linhas={[`Objetivo: ${d.pauta.objetivo} · público: ${d.pauta.publico} · início ${d.pauta.inicio}`,
        c&&`Rascunho de ${d.agent}: calendário ${c.calendario?'válido':'inválido'} · carrossel ${c.carrossel?'nos limites':'fora dos limites'} · roteiro ${c.video?'válido':'inválido'} · e-book ${c.ebook?'válido':'inválido'} · e-mails ${c.emails?'válidos':'inválidos'} · ${c.fora_da_marca.length} texto(s) fora do guia de marca`,
        L&&`Revisão linguística: rodada ${L.rodadas} · ${L.total} sugestões (${pares(L.por_categoria)||'nenhuma'}) · aceitas ${L.aceitas} · rejeitadas ${L.rejeitadas.length} · pendentes ${L.pendentes}`,
        ev&&`Calendário: ${ev.calendario_dias} dias (${ev.datas_distintas} datas distintas)`,d.review&&`Revisão: ${d.review.human} com a persona ${d.review.persona} · ${d.review.automatic.verificados.length} de ${d.review.automatic.total} verificações`,d.approval&&`Aprovação: ${d.approval.actor} · ${d.approval.reason}`,
        d.schedule&&`Agendamento simulado por ${d.schedule.actor}: ${d.schedule.total} itens de ${d.schedule.primeiro} a ${d.schedule.ultimo} · publicados ${d.schedule.publicados}`,d.label||'Conteúdo gerado por IA exige revisão humana.']} acoes={<>
        {['Pauta','Devolvida'].includes(d.stage)&&<Ato {...a('generate')} principal>Gerar rascunho</Ato>}
        {['Rascunho','Revisado (62)'].includes(d.stage)&&<><Ato {...a('linguistic',{preview:true})} depois={r=>setSugg({id:d.id,...r})}>Ver sugestões de texto</Ato><Ato {...a('linguistic')} confirma="Todas as sugestões de texto entram no rascunho.">Aceitar todas as sugestões</Ato></>}
        {d.stage!=='Pauta'&&<Ato {...a('files',{video:true})} depois={setFiles}>{'Ver arquivos de '+d.id}</Ato>}{d.stage==='Produzida'&&<Ato {...a('review',{verdict:'aprovar',note:'Evidências conferidas'})} principal>Revisar com a persona Tereza</Ato>}
        {d.stage==='Revisada'&&<Ato {...a('approve',{reason:'Pacote de conteúdo conferido'})} principal>Aprovar pacote</Ato>}{d.stage==='Aprovada'&&<Ato {...a('schedule')} principal>Agendar em simulação</Ato>}{d.stage==='Agendada'&&<Ato {...a('enroll')}>Inscrever contatos na sequência</Ato>}</>}>
        {ev&&<Consulta titulo="Evidências"><ul aria-label={'Evidências de '+d.id}><li>Temas: {pares(ev.por_pilar)} · funil: {pares(ev.por_funil)} · calendário válido: {sim(ev.calendario_valido)}</li><li>Carrossel: {ev.carrossel_cards} cards {ev.carrossel_dimensoes.join(', ')} com {ev.carrossel_imagens63} imagens aprovadas · dentro dos limites: {sim(ev.carrossel_dentro_limites)}</li><li>Vídeo: {ev.video_duracao_s} s · conferido: {sim(ev.video_ok)}</li><li>E-book: {ev.ebook_paginas} páginas · válido: {sim(ev.ebook_pdf_valido)}</li><li>E-mails: {ev.emails} · descadastro: {sim(ev.emails_descadastro)} · consentimento obrigatório: {sim(ev.consentimento_obrigatorio)} · inscritos previstos {ev.inscritos_previstos.join(', ')}</li><li>Guia de marca {ev.marca_ok?'aplicado':'pendente'} · práticas proibidas {ev.praticas_proibidas} · aviso de IA {ev.rotulo_ia?'em todas as peças':'ausente'}</li></ul></Consulta>}
        {d.stage==='Revisado (62)'&&<Operacao titulo="Produzir peças" op="produce"><Form op="produce" send={send} title="Produzir peças" extra={{id:d.id}} prepara={(f,x)=>{const l=x.getAll('pieces');if(!l.length)throw Error('Escolha ao menos uma imagem.');return {pieces:l}}}><Marcas name="pieces" label="Imagens aprovadas para o carrossel" options={pecas} value={pecas.slice(0,3).map(p=>p.id)} ajuda="As imagens vêm do Estúdio de imagem."/></Form></Operacao>}</Item>}}</Colecao>
    {sugg&&<section className="resultado"><h3>{sugg.sugestoes.length} sugestões para {sugg.id}, em {sugg.textos} textos</h3><Tabela titulo="Sugestões da revisão linguística" colunas={['Texto','Categoria','Antes','Depois','Motivo']} linhas={sugg.sugestoes.map(s=>[s.texto,s.category,s.before,s.after,s.why])}/><Botao type="button" onClick={()=>setSugg()}>Fechar sugestões</Botao></section>}
    {files&&<Files f={files} fechar={()=>setFiles()}/>}
    <Colecao de="sequences" nome={['sequência','sequências']} titulo="Sequências de e-mail" ordem="recentes" vazio={['Nenhuma sequência','Inscreva os contatos depois de agendar uma entrega.']}>{s=><Sequence key={s.id} s={s} send={send}/>}</Colecao>
    <Bloco titulo="Contatos fictícios" aberto={false}><p>Descadastrados: {data.suppressed.join(', ')||'nenhum'}</p><Tabela titulo="Contatos fictícios" colunas={['Contato','Segmento','Consentimento','Evento','Dia do evento']} linhas={data.contacts.map(c=>[c.id,c.segmento,c.consentimento,c.evento,c.dia_evento])}/></Bloco>
    <Recusas/>
    <Bloco titulo="Limites por rede e guia de marca" aberto={false}><p>Versão {data.limits.versao} · conferido em {data.limits.data_de_conferencia} · {data.limits.conferencia}</p>
      <Tabela titulo="Limites registrados" colunas={['Rede','Campo','Máximo de caracteres','Itens','Fonte']} linhas={Object.values(data.limits.redes).flatMap(n=>Object.entries(n.campos).map(([k,v])=>[n.rede,k,v.max_caracteres??'—',v.max_itens?`${v.min_itens??0}–${v.max_itens}`:'—',`${n.fonte} (${n.natureza})`]))}/>
      <p>{data.brand.marca} v{data.brand.versao} · voz {data.brand.voz.join(', ')} · palavras proibidas: {data.brand.proibidos.join(', ')} · trocar: {Object.entries(data.brand.glossario).map(([k,v])=>`${k} → ${v}`).join(', ')} · hashtags fixas {data.brand.hashtags.fixas.join(' ')} (até {data.brand.hashtags.max_por_post} por post)</p>
      <p>Temas: {data.strategy.pilares.map(p=>`${p.nome} ${Math.round(p.peso*100)}% (${p.funil})`).join(' · ')}</p><p>Redes sociais: {data.social.level} · {data.social.status}</p></Bloco>
    <Preparo ativo={data.status.kit?.status==='Ativo'}><Status title="Bia" s={data.status}/><Status title="Tereza" s={data.reviewer}/></Preparo>
  </section>
}
