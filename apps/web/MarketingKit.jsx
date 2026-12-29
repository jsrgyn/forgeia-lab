import React,{useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Tabela} from './Pecas.jsx'
import {Preparo,Status} from './AreaKit.jsx'
import {Ato,Bloco,Colecao,Consulta,Item,Operacao,Resultado} from './Colecao.jsx'
const sim=v=>v?'sim':'não'
export const Recusas=()=><Colecao de="refusals" nome={['recusa','recusas']} titulo="Recusas registradas" ordem="recentes" vazio={['Nenhuma recusa','Textos com prática proibida aparecem aqui.']} desenha={l=><ul aria-label="Recusas registradas">{l.map(r=><li key={r.id}>{r.id} · {r.actor} · {r.origin} · {r.motivo} · {r.texto_tamanho} caracteres</li>)}</ul>}/>
function Files({f,fechar}){
  const ads=f.anuncios,conta=t=>t.map(x=>[x.texto,x.caracteres])
  return <article aria-label="Arquivos da entrega" className="resultado">
    <h3>Arquivos de {f.id} · regenerados e idênticos ao registro: {sim(f.same)}</h3><p>{f.label}</p><Botao type="button" onClick={fechar}>Fechar arquivos</Botao>
    <Bloco titulo="Relatório de SEO"><pre aria-label="Relatório SEO" tabIndex={0}>{f.relatorio_seo}</pre></Bloco>
    <Consulta titulo="Relatório de conversão"><pre aria-label="Relatório CRO" tabIndex={0}>{f.relatorio_cro}</pre></Consulta>
    <Tabela titulo={`Títulos Google (máximo ${ads.limites.google.titulo} caracteres)`} colunas={['Título','Caracteres']} linhas={conta(ads.google.titulos)}/>
    <Tabela titulo={`Descrições Google (máximo ${ads.limites.google.descricao} caracteres)`} colunas={['Descrição','Caracteres']} linhas={conta(ads.google.descricoes)}/>
    <Tabela titulo="Variantes Meta" colunas={['Texto principal','Título','Descrição']} linhas={ads.meta.map(v=>['texto_principal','titulo','descricao'].map(k=>`${v[k]} (${v.caracteres[k]})`))}/>
    <Tabela titulo="Candidatos recusados" colunas={['Texto','Rede e campo','Motivo']} linhas={ads.rejeitados.map(r=>[r.texto,`${r.rede} · ${r.campo}`,r.motivo])}/>
    <p>Limites v{ads.limites.versao} registrados em {ads.limites.registrado_em}: {ads.limites.conferencia}</p>
    <details><summary>Páginas programáticas ({f.paginas.length})</summary><ol aria-label="Páginas programáticas">{f.paginas.map(p=><li key={p.slug}>{p.title} · {p.palavras} palavras · {p.fatos} fatos</li>)}</ol></details>
    <div className="cards">
      {f.screenshots?.pagina&&<figure><img alt="Captura da página programática no navegador isolado" src={'data:image/png;base64,'+f.screenshots.pagina}/><figcaption>Página programática em 390 px</figcaption></figure>}
      {f.screenshots?.artigo&&<figure><img alt="Captura do artigo citável no navegador isolado" src={'data:image/png;base64,'+f.screenshots.artigo}/><figcaption>Artigo com perguntas frequentes e fontes</figcaption></figure>}</div>
  </article>
}
export default function MarketingKit({data,send}){
  const [files,setFiles]=useState(),[check,setCheck]=useState(),[contrato,mostra]=useState(null)
  return <section>
    <h2>Kit de Marketing</h2>
    <p>Rui audita um site fictício, escreve páginas e artigos e cria anúncios dentro dos limites. Nara revisa e uma pessoa aprova. Os números são inventados e nada é publicado.</p>
    {!data.enabled&&<p role="status">Disponível somente no perfil de simulação.</p>}
    <Operacao titulo="Novo briefing" op="briefing" principal><Form op="briefing" send={send} title="Criar briefing"><Field name="titulo" label="Título" value={data.briefing.titulo}/><Field name="objetivo" label="Objetivo" value={data.briefing.objetivo}/><Field name="publico" label="Público" value={data.briefing.publico}/>
      <p>Gatilhos do briefing: {data.briefing.gatilhos.map(g=>`${g.tecnica}: ${g.texto}`).join(' · ')}</p></Form></Operacao>
    <Colecao de="deliveries" nome={['entrega','entregas']} titulo="Entregas" ordem="recentes" filtros={{stage:'Etapa'}} vazio={['Nenhuma entrega','Crie um briefing e gere a primeira.']}>{d=>{const ev=d.evidence,a=(op,args={})=>({op,args:{id:d.id,...args}})
      return <Item key={d.id} nome={'Entrega '+d.id} titulo={`${d.id} · ${d.briefing.titulo} · ${d.stage}`} selo={d.stage} linhas={[`Objetivo: ${d.briefing.objetivo} · público: ${d.briefing.publico}`,`Gatilhos conferidos: ${d.etica.map(x=>`${x.tecnica} (${x.aceito?'ético':'recusado'})`).join(' · ')}`,d.review&&`Revisão: ${d.review.human} com a persona ${d.review.persona} · ${d.review.automatic.verificados.length} de ${d.review.automatic.total} verificações`,d.approval&&'Aprovação: '+d.approval.actor,d.label||'Conteúdo gerado por IA exige revisão humana.']} acoes={<>
        {['Briefing','Devolvida'].includes(d.stage)&&<Ato {...a('generate')} principal>Gerar entrega de marketing</Ato>}{d.stage!=='Briefing'&&<Ato {...a('files',{screenshot:true})} depois={setFiles}>{'Ver arquivos de '+d.id}</Ato>}
        {d.stage==='Gerada'&&<Ato {...a('review',{verdict:'aprovar',note:'Evidências conferidas'})} principal>Revisar com a persona Nara</Ato>}{d.stage==='Revisada'&&<Ato {...a('approve',{reason:'Entrega conferida'})} principal>Aprovar entrega</Ato>}
        {d.stage==='Aprovada'&&<Ato {...a('ads46')} depois={mostra}>Ver contrato de anúncios (desativado)</Ato>}</>}>
        {ev&&<ul aria-label={'Evidências de '+d.id}>
          <li>Auditoria SEO: {ev.achados} achados com prioridade e correção · {d.audit.paginas_rastreadas} páginas lidas</li>
          <li>Páginas programáticas: {ev.paginas} geradas · duplicatas {ev.duplicatas} · quase duplicatas {ev.quase_duplicatas} · {ev.achados_paginas_geradas} achados nelas</li>
          <li>Anúncios dentro dos limites: {sim(ev.anuncios_dentro_limites)} · {d.ads.google.titulos.length} títulos e {d.ads.google.descricoes.length} descrições Google · {d.ads.meta.length} variantes Meta · {d.ads.rejeitados.length} recusados</li>
          <li>Hipótese que dá para medir: {sim(ev.hipotese_mensuravel)} · dados estruturados válidos: {sim(ev.dados_estruturados_validos)} · práticas proibidas: {ev.praticas_proibidas}</li>
          <li>HTML conferido: {sim(ev.html_lint)} · navegador isolado: {ev.navegador_ok?'ok':'falhou'} · pedidos bloqueados: {ev.requisicoes_bloqueadas}</li></ul>}</Item>}}</Colecao>
    {files&&<Files f={files} fechar={()=>setFiles()}/>}{contrato&&<Resultado titulo="Contrato de anúncios" r={contrato} fechar={()=>mostra(null)}/>}
    <Operacao titulo="Verificar um texto" op="ethics" sobre={`Confere o texto contra ${data.ethics.praticas.length} práticas proibidas.`}><Form op="ethics" send={send} title="Verificar texto" prepara={f=>({texto:f.texto,tecnica:f.tecnica||null,evidencias:f.fonte?{fonte_dados:f.fonte}:{}})} depois={setCheck}>
      <Field name="texto" label="Texto do material" type="longo" placeholder="Não, prefiro pagar mais caro"/><Field name="tecnica" label="Técnica" options={data.ethics.tecnicas.map(t=>({id:t.id,name:t.nome}))} optional vazio="Nenhuma"/><Field name="fonte" label="Fonte dos dados" optional ajuda="Se o texto citar um número, diga de onde ele veio."/></Form>
      {check&&<p role={check.aceito?'status':'alert'} aria-label="Resultado da verificação ética">{check.aceito?'Aceito':`Recusado (${check.status})`}: {check.motivo}</p>}</Operacao>
    <Recusas/>
    <Consulta titulo={`Práticas proibidas (${data.ethics.praticas.length})`}><p>Versão {data.ethics.versao} · {data.ethics.aprovacao} {data.ethics.conferencia}</p><ul>{data.ethics.praticas.map(p=><li key={p.id}><strong>{p.id} {p.nome}</strong> · {p.descricao}</li>)}</ul><p>Referências: {data.ethics.referencias.join(' · ')}</p></Consulta>
    <Bloco titulo="Limites de anúncios" aberto={false}><p>Versão {data.limits.versao} · {data.limits.conferencia}</p>
      <Tabela titulo="Limites por rede" colunas={['Rede','Campo','Máximo','Itens','Fonte']} linhas={Object.values(data.limits.redes).flatMap(n=>Object.entries(n.campos).map(([k,v])=>[n.rede,k,v.max_caracteres,`${v.min_itens}–${v.max_itens}`,`${n.fonte} (${n.natureza})`]))}/>
      <p>Critérios de SEO v{data.criteria.versao}: {data.criteria.regras} regras · imagem até {data.criteria.limiares.imagem_kb} KB · mínimo de {data.criteria.limiares.palavras_min} palavras. {data.criteria.origem}</p>
      <p>Google Ads e Meta: {data.ads46.level} · {data.ads46.status}</p></Bloco>
    <Preparo ativo={data.status.kit?.status==='Ativo'}><Status title="Rui" s={data.status}/><Status title="Nara" s={data.reviewer}/></Preparo>
  </section>
}
