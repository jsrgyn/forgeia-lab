import React,{useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {setPortalTheme} from './theme69.js'
import {Field,Form} from './campos.jsx'
import {Preparo,Status} from './AreaKit.jsx'
import {Ato,Bloco,Colecao,Consulta,Item,Operacao,Resultado,baixar} from './Colecao.jsx'
const lines=v=>String(v||'').split('\n').map(x=>x.trim()).filter(Boolean),sim=v=>v?'sim':'não'
const Files=({f,fechar})=><article aria-label="Arquivos da entrega" className="resultado">
  <h3>Arquivos de {f.id} · regenerados e idênticos ao registro: {sim(f.same)}</h3><p>{f.label}</p>
  <div className="cards">
    {f.screenshot&&<figure><img alt="Captura do app autocontido no navegador isolado" src={'data:image/png;base64,'+f.screenshot}/><figcaption>App em um arquivo só, em 390 px</figcaption></figure>}
    <figure><img alt="Arte generativa em SVG" src={'data:image/svg+xml;base64,'+btoa(unescape(encodeURIComponent(f.svg)))}/><figcaption>Arte</figcaption></figure>
    <figure><img alt="Pôster em PNG" src={'data:image/png;base64,'+f.png}/><figcaption>Pôster A4</figcaption></figure></div>
  <div className="acoes"><Botao type="button" onClick={()=>baixar(f.html,'app-autocontido.html',false,'text/html')}>Baixar app</Botao><Botao type="button" onClick={()=>baixar(f.pdf,'poster.pdf',true,'application/pdf')}>Baixar pôster PDF</Botao><Botao type="button" onClick={()=>baixar(f.svg,'arte.svg',false,'image/svg+xml')}>Baixar arte SVG</Botao><Botao type="button" onClick={()=>baixar(f.canvas_html,'arte-canvas.html',false,'text/html')}>Baixar arte animada</Botao><Botao type="button" onClick={fechar}>Fechar arquivos</Botao></div>
</article>
function Theme({t,current,refresh}){
  const c=t.cores
  return <article className="tema" aria-label={'Tema '+t.nome} style={{background:c.superficie,color:c.texto,borderColor:c.borda}}>
    <h4 style={{color:c.texto,fontFamily:`'${t.tipografia.titulo}', serif`}}>{t.nome}{current?' · aplicado':''}</h4>
    <p style={{color:c.suave}}>{t.modo} · contraste {t.menor_razao}:1 (mínimo {t.minimo_critico}:1) · {t.aprovado?'aprovado':'reprovado'}</p>
    <p aria-hidden="true" className="amostras">{['fundo','destaque','botao','foco','aviso'].map(k=><span key={k} style={{background:c[k],borderColor:c.borda}}/>)}</p>
    <Ato op="apply_theme" args={{theme:t.id}} depois={refresh} disabled={!t.aprovado} style={{background:c.botao,color:c.texto_botao,borderColor:c.borda}}>{'Aplicar ao portal: '+t.nome}</Ato>
  </article>
}
export default function DesignKit({data,send}){
  const [files,setFiles]=useState(),[contrato,mostra]=useState(null)
  const refresh=async()=>{const r=await send('theme',{});setPortalTheme(r?.css,r?.name)}
  const categories=[...new Set(data.guide.entradas.map(e=>e.categoria))]
  return <section>
    <h2>Kit de Design</h2>
    <p>Lia cria um app, um pôster e uma arte a partir do briefing. Mila revisa e uma pessoa aprova. Tudo é feito aqui, sem acesso à internet.</p>
    {!data.enabled&&<p role="status">Disponível somente no perfil de simulação.</p>}
    <Operacao titulo="Novo briefing" op="briefing" principal><Form op="briefing" send={send} title="Criar briefing" prepara={f=>({...f,tom:lines(f.tom),entregas:lines(f.entregas),semente:+f.semente})}>
      <Field name="titulo" label="Título" value={data.briefing.titulo}/><Field name="objetivo" label="Objetivo" value={data.briefing.objetivo}/><Field name="publico" label="Público" value={data.briefing.publico}/><Field name="tom" label="Tom" type="longo" value={data.briefing.tom.join('\n')} ajuda="Um por linha."/><Field name="entregas" label="Entregas do app" type="longo" value={data.briefing.entregas.join('\n')} ajuda="Uma por linha."/>
      <Field name="semente" label="Semente" type="number" min="0" max="4294967295" value={data.briefing.semente} ajuda="O mesmo número gera a mesma arte."/></Form></Operacao>
    <Colecao de="deliveries" nome={['entrega','entregas']} titulo="Entregas" ordem="recentes" filtros={{stage:'Etapa',tema:'Tema'}} vazio={['Nenhuma entrega','Crie um briefing e gere a primeira.']}>{d=>{const ev=d.evidence,a=(op,args={})=>({op,args:{id:d.id,...args}})
      return <Item key={d.id} nome={'Entrega '+d.id} titulo={`${d.id} · ${d.briefing.titulo} · ${d.stage}`} selo={d.stage} linhas={[`Objetivo: ${d.briefing.objetivo} · público: ${d.briefing.publico}`,`Direção visual: ${d.direction.direcao.nome} · tema ${d.tema} · evitar: ${d.direction.evitar}`,
        ev&&`Contraste mínimo de texto ${ev.contraste_minimo}:1 · recursos remotos ${ev.remotos} · requisições bloqueadas ${ev.requisicoes_bloqueadas}`,
        d.review&&`Revisão: ${d.review.human} com a persona ${d.review.persona} · ${d.review.automatic.verificados.length} de ${d.review.automatic.total} verificações`,d.approval&&'Aprovação: '+d.approval.actor,d.design49&&`Enviada a Design e UX · revisão automática ${d.design49.review_passed?'aprovada':'pendente'} · contraste ${d.design49.ratio}:1`,d.label||'Conteúdo gerado por IA exige revisão humana.']}
        tecnico={ev&&{'Impressão da arte':d.art.geometria_fnv1a,Semente:String(d.briefing.semente),Navegador:d.app.render.browser}} acoes={<>
        {['Briefing','Devolvida'].includes(d.stage)&&<Ato {...a('generate')} principal>Gerar app, pôster e arte</Ato>}{d.stage!=='Briefing'&&<Ato {...a('files',{screenshot:true})} depois={setFiles}>{'Ver arquivos de '+d.id}</Ato>}
        {d.stage==='Gerada'&&<Ato {...a('review',{verdict:'aprovar',note:'Evidências conferidas'})} principal>Revisar com a persona Mila</Ato>}{d.stage==='Revisada'&&<Ato {...a('approve',{reason:'Entrega conferida'})} principal>Aprovar entrega</Ato>}
        {d.stage==='Aprovada'&&<>{!d.design49&&<Ato {...a('handoff49')}>Enviar a Design e UX</Ato>}<Ato {...a('canva')} depois={mostra}>Ver contrato do Canva (desativado)</Ato></>}</>}>
        <Consulta titulo="Por que esta direção"><ul aria-label="Justificativa">{d.direction.justificativa.map(x=><li key={x}>{x}</li>)}</ul></Consulta>
        {ev&&<Consulta titulo="Evidências"><ul aria-label={'Evidências de '+d.id}><li>Arte limpa, com {ev.svg_removidos} remoções · mesma semente, mesma arte: {sim(ev.semente_igual)} · outra semente muda: {sim(ev.semente_diferente_difere)} · versão animada confere: {sim(ev.canvas_confere)}</li>
          <li>Pôster {d.poster.largura}×{d.poster.altura} {ev.png_valido?'válido':'inválido'} · PDF {ev.pdf_valido?`válido (${d.poster.pdf.paginas} página)`:'inválido'} · fontes {d.poster.fontes_usadas.join(', ')}</li></ul></Consulta>}</Item>}}</Colecao>
    {files&&<Files f={files} fechar={()=>setFiles()}/>}{contrato&&<Resultado titulo="Contrato do Canva" r={contrato} fechar={()=>mostra(null)}/>}
    <h3>Tema do portal</h3>
    <p role="status" aria-label="Tema do portal">Tema do portal: {data.portal?`${data.portal.name} (aplicado por ${data.portal.actor})`:'padrão'}</p>
    {data.portal&&<Ato op="reset_theme" depois={refresh}>Restaurar tema padrão</Ato>}
    <p>{data.themes.filter(t=>t.aprovado).length} de {data.themes.length} temas passaram na conferência de contraste. O tema vale para toda a fábrica e só Produto pode mudar.</p>
    <div className="cards" aria-label="Temas">{data.themes.map(t=><Theme key={t.id} t={t} current={data.portal?.theme===t.id} refresh={refresh}/>)}</div>
    <Consulta titulo="Fontes e licenças"><ul>{Object.entries(data.fonts).map(([k,v])=><li key={k}>{k} · {v.licenca} · {v.fonte} · disponível em: {v.disponivel.join(', ')}</li>)}</ul><p>A fonte só aparece se estiver instalada no computador de quem usa. Se não estiver, vale a do sistema.</p></Consulta>
    <Bloco titulo="Guia de estilos" aberto={false}><p aria-label="Contagem do guia">{data.guide.nome} v{data.guide.versao}: {data.guide.contagem} entradas contadas · {data.guide.contagem_declarada} declaradas · {data.guide.contagem===data.guide.contagem_declarada?'contagem confere':'contagem diverge'}</p>
      {categories.map(cat=>{const l=data.guide.entradas.filter(e=>e.categoria===cat);return <Consulta key={cat} titulo={`${cat} (${l.length})`}><ul>{l.map(e=><li key={e.id}><strong>{e.id} {e.nome}</strong> · usar: {e.quando_usar} · evitar: {e.evitar} · verificar: {e.verificacao}</li>)}</ul></Consulta>})}</Bloco>
    <Preparo ativo={data.status.kit?.status==='Ativo'}><Status title="Lia" s={data.status}/><Status title="Mila" s={data.reviewer}/><p>Canva: {data.canva.level} · {data.canva.status}</p></Preparo>
  </section>
}
