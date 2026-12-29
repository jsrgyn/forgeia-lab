// Arquivos produzidos: lista, visualização segura, decisão sobre a versão aberta, versões lado a lado e trilha.
import React,{useEffect,useRef,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {post,lost} from './api.js'
import {AudioLines,Clapperboard,File,FileSpreadsheet,FileText,Folder,Image,Star} from 'lucide-react'
import {useRota,ir,comConsulta,comRegistro} from './rotas.js'
import {useMeu,meu,guardaMeu,comNovo,vira} from './pessoal.js'
import {Caminho} from './componentes/caminho.jsx'
import {Progresso} from './componentes/progresso.jsx'
import {rotaDe} from './telas.js'
import {local} from './metrics.mjs'
import {Dados,Estado} from './Pecas.jsx'
import {avisar,confirmar} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{useRegistro,Historico} from './Ficha.jsx'
import Diferenca from './Diferenca.jsx'
import {Preview,Codigo} from './Markdown.jsx'
import Elo from './Elo.jsx'
import {Acoes} from './Acoes.jsx'
import {baixar} from './Colecao.jsx'

const ACEITA='.pdf,.docx,.doc,.xlsx,.xls,.csv,.txt,.md,.json,.xml,.png,.jpg,.jpeg,.webp,.svg,.wav,.mp3,.ogg,.mp4,.webm,.zip,.pptx,.html,.css,.js,.jsx,.ts,.tsx,.py,.sql,.yaml,.yml,.log'
const campoArquivo={nome:'arquivo',rotulo:'Arquivo',tipo:'arquivo',aceita:ACEITA,max:10_000_000,obrigatorio:true,largo:true,ajuda:'Até 10 MB. O tipo é conferido pelo conteúdo. Arquivo com macro e programa executável são recusados.'}
const campoLegenda={nome:'legenda',rotulo:'Legenda para áudio ou vídeo',tipo:'arquivo',aceita:'.vtt',texto:true,max:200_000,ajuda:'Opcional, no formato WebVTT.'}
export const enderecoDe=(session,id,como)=>`/api/arquivo/${encodeURIComponent(session.project)}/${id}/${como}`
const tempo=s=>`${Math.floor(s/60)}:${String(Math.floor(s%60)).padStart(2,'0')}`

const NADA=[],VISOES={'':'Todos',pastas:'Pastas',recentes:'Abertos há pouco',favoritos:'Favoritos'},CARA={PDF:FileText,Documento:FileText,Texto:FileText,Planilha:FileSpreadsheet,Imagem:Image,'Áudio':AudioLines,'Vídeo':Clapperboard}
export default function Arquivos({session,registro}){
  const {consulta:q}=useRota(),visao=q.visao in VISOES?q.visao:'',[favoritos,marcaFav]=useMeu('arquivos.favoritos',NADA),[recentes]=useMeu('arquivos.recentes',NADA),ids=visao==='favoritos'?favoritos:visao==='recentes'?recentes:null
  const chama=(op,args={})=>post('arquivos/'+session.project,{op,...args},session.csrf),[vez,recarrega]=useState(0),[novo,abre]=useState(false),[d,recebe]=useState(null),mudou=()=>recarrega(n=>n+1)
  const filtros=[{chave:'tipo',nome:'Tipo'},{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'agente',nome:'Agente'},{chave:'setor',nome:'Setor'},{chave:'periodo',nome:'Período',todos:'Qualquer'}]
  const lista=<Lista nome={['arquivo','arquivos']} busca="Buscar por nome ou demanda" ler={p=>chama('lista',{...p,...(ids?{ids}:{}),...(visao==='pastas'&&q.pasta?{pasta:q.pasta}:{})})} aberto={registro} vez={vez+visao+(q.pasta||'')+(visao==='favoritos'?favoritos.length:'')}
    lote={[{nome:'Guardar nos favoritos',fazer:l=>{marcaFav(l.reduce((f,x)=>comNovo(f,x.id,200),favoritos));avisar(l.length===1?'1 arquivo nos favoritos.':l.length+' arquivos nos favoritos.')}}]} capa={x=><Capa {...{session,x}}/>} recebeu={recebe} atualiza={30000} padrao={{ordem:'-criado'}} filtros={filtros} topo={d=>d&&visao===''&&<div className="espaco"><Progresso rotulo="Espaço usado pela fábrica" valor={d.espaco.usado} max={d.espaco.limite} texto={d.espaco.texto} tom={d.espaco.usado>d.espaco.limite*.9?'erro':'destaque'}/><p className="ajuda">Só conta o que é guardado aqui. O que um módulo já guarda não ocupa espaço de novo.</p></div>}
    colunas={[{chave:'nome',nome:'Arquivo',ordem:true,abaixo:x=>`${x.tipo} · ${x.peso} · versão ${x.versao}`},{chave:'situacao',nome:'Situação',ordem:true,mostra:x=><><Situacao s={x.situacao}/>{x.sensibilidade==='Restrita'&&<small>Restrito</small>}</>},{chave:'agente_nome',nome:'Quem fez',mostra:x=><>{x.agente_nome||x.autor_nome}{x.setor_nome&&<small>{x.setor_nome}</small>}</>},{chave:'demanda',nome:'Demanda'},{chave:'criado',nome:'Registrado em',ordem:true,mostra:x=>local(x.criado)}]}
    vazio={{'':{titulo:'Nenhum arquivo ainda',texto:'O que os módulos e os agentes gerarem aparece aqui. Você também pode enviar um.'},pastas:{titulo:'Pasta vazia',texto:'Nenhum arquivo está ligado a este lugar.'},recentes:{titulo:'Nada aberto ainda',texto:'Os arquivos que você abrir neste navegador aparecem aqui.'},favoritos:{titulo:'Nenhum favorito',texto:'Abra um arquivo e use Guardar nos favoritos.'}}[visao]}/>
  return <div className="padrao"><Acoes principal={d?.envia&&!novo&&{nome:'Enviar arquivo',fazer:()=>abre(true)}}/>
    {novo&&<Formulario titulo="Enviar arquivo" inicial={{sensibilidade:'Interna'}} grupos={[{campos:[campoArquivo,{nome:'demanda',rotulo:'Demanda',max:40,ajuda:'Opcional. Escreva o código, como D12.'},{nome:'sensibilidade',rotulo:'Sensibilidade',opcoes:[{id:'Interna',nome:'Interna'},{id:'Restrita',nome:'Restrita'}],obrigatorio:true,ajuda:'Restrita: baixar exige a permissão Exportar.'},campoLegenda]}]} botao="Enviar" fechar={()=>abre(false)}
      salvar={(v,_,chave)=>chama('enviar',{nome:v.arquivo.nome,conteudo:v.arquivo.conteudo,demanda:v.demanda||'',sensibilidade:v.sensibilidade,legenda:v.legenda?.conteudo||'',chave})} depois={r=>{abre(false);mudou();avisar('Arquivo registrado.');ir(comRegistro(r.id))}}/>}
    <nav className="partes menores" aria-label="Visões">{Object.entries(VISOES).map(([k,n])=><Elo key={k} para={comConsulta({visao:k,pasta:'',pagina:'',ver:''},comRegistro())} aria-current={k===visao?'page':undefined}>{n}</Elo>)}</nav>
    {visao==='pastas'&&<Pastas key={q.pasta||''} {...{chama,vez,session}} pasta={q.pasta||''}/>}
    <Quadro lista={lista} registro={registro?<Registro key={registro} {...{session,chama,mudou}} id={registro}/>:null}/></div>
}
// Miniatura só de imagem leve e sem restrição. O resto mostra o tipo.
function Capa({session,x}){
  const [falhou,falha]=useState(false),D=CARA[x.tipo]||File
  return x.tipo==='Imagem'&&x.sensibilidade==='Interna'&&x.tamanho<=1_500_000&&!falhou?<img src={enderecoDe(session,x.id,'miniatura')} alt="" loading="lazy" decoding="async" onError={()=>falha(true)}/>:<D aria-hidden="true" size={36} strokeWidth={1.5}/>
}
// Pastas montadas dos registros: setor, equipe e demanda. Mudar o arquivo de lugar é mudar o registro, não mover um arquivo.
function Pastas({chama,pasta,session,vez}){
  const [d,set]=useState(null),[erro,fail]=useState(''),para=p=>comConsulta({pasta:p,pagina:''},comRegistro()),fundo=pasta.split('/').length>2
  useEffect(()=>{if(fundo&&d)return;let vivo=true;chama('pastas',pasta?{pasta:fundo?pasta.split('/').slice(0,2).join('/'):pasta}:{}).then(r=>vivo&&set(r)).catch(e=>vivo&&fail(e.message));return ()=>{vivo=false}},[pasta,vez])
  if(erro)return <Estado tipo="erro" texto={erro}/>;if(!d)return <Estado tipo="carregando"/>
  const ultima=fundo&&(pasta.split('/')[2]==='-'?'Sem demanda':pasta.split('/')[2]),trilha=[{nome:session.factory,para:pasta?para(''):undefined},...d.caminho.map((c,i)=>({nome:c.nome,para:fundo||i<d.caminho.length-1?para(c.pasta):undefined})),...(ultima?[{nome:ultima}]:[])]
  return <section className="pastas" aria-label="Pastas"><div className="pastas-topo"><Caminho rotulo="Pasta aberta" itens={trilha}/>{!fundo&&<p className="ajuda">{d.arquivos} {d.arquivos===1?'arquivo':'arquivos'} · {d.peso}, em pastas por {({setor:'setor',equipe:'equipe',demanda:'demanda'})[d.tipo]}</p>}</div>
    {!fundo&&<ul>{d.itens.map(x=><li key={x.pasta}><Elo para={para(x.pasta)}><Folder aria-hidden="true" size={22}/><span><strong>{x.nome}</strong>{x.dentro&&<small>{x.dentro}</small>}<small>{x.arquivos} {x.arquivos===1?'arquivo':'arquivos'} · {x.peso}</small></span></Elo></li>)}</ul>}{!fundo&&d.total>d.itens.length&&<p className="ajuda">Mostrando {d.itens.length} de {d.total} pastas. Use a busca abaixo para achar o arquivo.</p>}</section>
}
const Situacao=({s})=><span className="situacao" data-situacao={s}>{s}</span>

function Registro({session,chama,mudou,id}){
  const r=useRegistro(id=>chama('ver',{id}),id),d=r.dado,[acao,faz]=useState(''),[ponto,aponta]=useState(''),[perdeu,perde]=useState(''),caixa=useRef(null),espera=d?.pedidos.some(p=>p.situacao==='Aberto')
  const [favoritos,marcaFav]=useMeu('arquivos.favoritos',NADA),fav=favoritos.includes(id)
  useEffect(()=>{if(d)guardaMeu('arquivos.recentes',comNovo(meu('arquivos.recentes',NADA),id,50))},[!!d])
  useEffect(()=>{if(acao)caixa.current?.querySelector('input,textarea,select')?.focus()},[acao])
  // O agente trabalha à parte: enquanto há pedido aberto, a tela confere sozinha.
  useEffect(()=>{if(!espera||acao)return;const t=setInterval(()=>document.hidden||r.reler().catch(()=>{}),4000);return ()=>clearInterval(t)},[espera,acao,id])
  // Buscado pela página: com o certificado local aceito por exceção, o navegador cancela o download direto quando precisa abrir outra conexão.
  const baixa=async()=>{try{const x=await fetch(enderecoDe(session,id,'baixar'));if(!x.ok){if(x.status===401)lost(session.csrf);const e=await x.json().catch(()=>null);throw Error(typeof e?.detail==='string'?e.detail:'O servidor não entregou o arquivo')}baixar(await x.blob(),d.nome,false)}catch(e){avisar(`Não foi possível baixar. ${e instanceof TypeError?'Sem resposta do servidor. Confira se o portal está aberto e tente de novo':e.message}.`)}}
  const fim=async(x,frase)=>{avisar(frase||x.frase);await r.reler().catch(()=>{});faz('');mudou();dispatchEvent(new Event('forgeia-atividades'))}
  const decide=async(v,_,chave)=>{try{return await chama('decidir',{id,decisao:acao,hash:d.hash,texto:v.texto||'',ponto:v.ponto||'',pessoa:v.pessoa||'',chave})}catch(e){if(e.status===409){perde(`${e.message}${v.texto?` Você tinha escrito: ${v.texto}`:''}`);faz('');mudou();r.reler().catch(()=>{})}throw e}}
  const TEXTO={aprovar:['Comentário','Opcional.'],reprovar:['Motivo','Fica na decisão.'],ajustes:['O que precisa mudar',d?.ajusta&&`Vai para ${d.ajusta}. Agente do motor local entende: trocar "texto atual" por "texto novo".`],revisao:['O que a pessoa deve conferir','']}
  const EFEITO={aprovar:'Vale só para esta versão. Uma versão nova precisa de outra decisão.',reprovar:'Encerra esta versão sem pedir outra.',ajustes:'Abre uma atividade para quem vai ajustar. A nova versão volta para decisão.',revisao:'Abre uma atividade para a pessoa escolhida, que decide no seu lugar.'}
  const abas=d&&!acao?{ver:{nome:'Ver',mostra:()=><Visor {...{session,chama,d,aponta}}/>},decisoes:{nome:'Decisões',mostra:()=><Decisoes {...{d,chama,fim}}/>},versoes:{nome:`Versões · ${d.versoes.length}`,mostra:()=><Versoes {...{session,chama,d}}/>},
    dados:{nome:'Informações',mostra:()=><Dados itens={[['Tipo',`${d.tipo} · ${d.formato}`],['Tamanho',d.peso],['Versão',d.versao],['Sensibilidade',d.sensibilidade],['Demanda',d.demanda&&<Elo para={rotaDe('Demandas',d.demanda)}>{d.demanda}</Elo>],['Execução',d.execucao],['Agente',d.agente_nome],['Setor',d.setor_nome],['Enviado por',d.autor_nome],['Origem',d.origem],...(d.ia?[['Selo',d.ia.selo],['Como foi feito',d.ia.como],['Feito a partir de',d.ia.entradas.join('; ')]]:[]),['Registrado em',local(d.criado)],['Impressão SHA-256',<code className="impressao">{d.hash}</code>]]}/>},
    ...(d.trilha?{trilha:{nome:'Trilha',mostra:()=><Historico ler={p=>chama('trilha',{id,...p})}/>}}:{})}:{}
  return <Ficha {...r} resumido={d&&{responsaveis:[['Quem fez',d.agente_nome||d.autor_nome],['Setor',d.setor_nome],['Decisão',d.situacao]],ultimas:d.feitas.map(e=>({titulo:`${e.ato}, versão ${e.versao}`,quando:local(e.quando)+' · por '+e.quem})),atalhos:[{nome:fav?'Tirar dos favoritos':'Guardar nos favoritos',fazer:()=>marcaFav(vira(favoritos,id))},d.demanda&&{nome:'Abrir a demanda '+d.demanda,para:rotaDe('Demandas',d.demanda)}]}} titulo={d?.nome||'Arquivo'} resumo={d&&`${d.tipo} · ${d.peso} · versão ${d.versao} · ${d.agente_nome||d.autor_nome||d.origem}`} situacao={d?.situacao} abas={abas}
      acoes={d&&!acao?[...d.decisoes.map((x,i)=>({nome:x.nome,principal:i===0,perigo:x.id==='reprovar',fazer:()=>{perde('');faz(x.id)}})),{nome:'Baixar',motivo:d.baixa?'':'Baixar conteúdo restrito exige a permissão Exportar.',fazer:baixa},{nome:'Enviar nova versão',some:!d.envia,fazer:()=>faz('versao')}]:[]}>
    {d&&<>{perdeu&&<div className="conflito" role="alert"><p>{perdeu}</p></div>}{d.nasceu&&<p className="aviso-volta" role="note">Esta versão responde ao pedido de {d.nasceu.quem}: “{d.nasceu.texto}”{d.nasceu.ponto&&` (${d.nasceu.ponto})`}. Ela precisa de nova decisão.</p>}{d.ia&&<p role="note"><strong>{d.ia.selo}</strong> · {d.ia.como}</p>}{d.falta&&<p role="note">{d.falta}</p>}
      {acao&&<div ref={caixa}>{acao==='versao'?<Formulario titulo={'Nova versão de '+d.nome} grupos={[{campos:[campoArquivo,campoLegenda]}]} botao="Enviar nova versão" fechar={()=>faz('')} salvar={(v,_,chave)=>chama('enviar',{de:id,nome:v.arquivo.nome,conteudo:v.arquivo.conteudo,legenda:v.legenda?.conteudo||'',chave})} depois={x=>{faz('');mudou();avisar('Nova versão registrada.');ir(comRegistro(x.id))}}/>:
        <Formulario key={acao} titulo={`${d.decisoes.find(x=>x.id===acao)?.nome} · versão ${d.versao}`} inicial={{texto:'',ponto,pessoa:''}} botao={'Confirmar · '+d.decisoes.find(x=>x.id===acao)?.nome} fechar={()=>faz('')} salvar={decide} depois={x=>fim(x)}
          grupos={[{campos:[...(acao==='revisao'?[{nome:'pessoa',rotulo:'Quem vai revisar',obrigatorio:true,opcoes:d.revisores.map(p=>({id:p.id,nome:p.nome,sobre:p.funcao}))}]:[]),{nome:'texto',rotulo:TEXTO[acao][0],tipo:'longo',max:1000,min:acao==='aprovar'?0:3,obrigatorio:acao!=='aprovar',largo:true,ajuda:TEXTO[acao][1]},{nome:'ponto',rotulo:'Onde',max:120,ajuda:'Opcional: página, planilha e célula, ou minuto.'}]}]}><p className="ajuda"><strong>O que acontece:</strong> {EFEITO[acao]}</p></Formulario>}</div>}
      {ponto&&!acao&&<p role="status" className="ajuda">Apontado: {ponto}. Vai junto com a sua decisão. <Botao type="button" className="ligacao" onClick={()=>aponta('')}>Tirar</Botao></p>}</>}</Ficha>
}

// Cada tipo do seu jeito. Nada do arquivo roda na página: o conteúdo vem de rota própria, isolada pelo servidor.
export function Visor({session,chama,d,aponta,curto}){
  const url=enderecoDe(session,d.id,'ver'),[erro,fail]=useState(''),[pagina,vai]=useState(1),[convertido,pronto]=useState(d.convertido),midia=useRef(null)
  const converte=d.modo==='convertido'&&d.tipo==='Documento'
  useEffect(()=>{if(converte&&!convertido)chama('converter',{id:d.id}).then(()=>pronto(true)).catch(e=>fail(e.message))},[d.id])
  if(erro)return <Estado tipo="erro" titulo="Não foi possível mostrar" texto={erro}/>
  if(d.modo==='texto')return <Texto {...{chama,d}}/>
  if(d.tipo==='Planilha')return <Planilha {...{chama,d,aponta}}/>
  if(d.modo==='imagem')return <figure className="visor"><img src={url} alt={'Conteúdo de '+d.nome} onError={()=>fail('A imagem não abriu. Baixe o arquivo para conferir.')}/>{d.formato==='SVG'&&<figcaption>Mostrado sem scripts nem endereços externos. O arquivo baixado é o original.</figcaption>}</figure>
  if(d.modo==='audio'||d.modo==='video'){const M=d.modo;return <figure className="visor"><M ref={midia} controls preload="metadata" src={url} aria-label={d.nome} onError={()=>fail('Este navegador não abre esta mídia. Baixe o arquivo para conferir.')}>{d.legenda&&<track kind="captions" srcLang="pt-BR" label="Português" src={enderecoDe(session,d.id,'legenda')} default/>}</M><figcaption>{d.legenda?'Com legenda.':'Sem legenda.'}</figcaption>{aponta&&!curto&&<Botao type="button" onClick={()=>aponta('minuto '+tempo(midia.current?.currentTime||0))}>Apontar este momento</Botao>}</figure>}
  if(d.modo==='pdf'||converte)return <div className="visor">{converte&&<p className="aviso-volta" role="note">Esta é uma cópia convertida para PDF, só para ver. O layout pode mudar. O arquivo baixado é o original.</p>}
    {converte&&!convertido?<Estado tipo="carregando" texto="Convertendo para mostrar…"/>:<>{aponta&&!curto&&<div className="consulta"><div className="campo"><label htmlFor="visor-pagina">Ir para a página</label><Caixa id="visor-pagina" type="number" min="1" max="9999" value={pagina} onChange={e=>vai(Math.max(1,Math.min(9999,+e.target.value||1)))}/></div><Botao type="button" onClick={()=>aponta('página '+pagina)}>Apontar esta página</Botao></div>}<iframe key={pagina} title={'Conteúdo de '+d.nome} src={`${url}#page=${pagina}`}/></>}</div>
  return <Estado titulo="Sem visualização para este tipo" texto={d.aviso||'Baixe o arquivo para abrir no programa certo.'}/>
}
function Paginas({d,vai,nome}){return d.paginas>1?<nav className="paginas" aria-label={nome}><Botao type="button" disabled={d.pagina<2} onClick={()=>vai(d.pagina-1)}>Anterior</Botao><span>Parte {d.pagina} de {d.paginas}</span><Botao type="button" disabled={d.pagina>=d.paginas} onClick={()=>vai(d.pagina+1)}>Próxima</Botao></nav>:null}
function Texto({chama,d}){
  const [x,set]=useState(null),[p,vai]=useState(1),[erro,fail]=useState(''),[cru,troca]=useState(false)
  useEffect(()=>{let vivo=true;chama('texto',{id:d.id,pagina:p}).then(r=>vivo&&set(r)).catch(e=>vivo&&fail(e.message));return ()=>{vivo=false}},[d.id,p])
  if(erro)return <Estado tipo="erro" titulo="Não foi possível mostrar" texto={erro}/>;if(!x)return <Estado tipo="carregando"/>
  return <div className="visor">{d.formato==='MD'&&<Botao type="button" aria-pressed={cru} onClick={()=>troca(!cru)}>Ver o texto sem formatação</Botao>}{d.formato==='MD'&&!cru?<Preview value={x.texto} indice={false} label={d.nome}/>:<Codigo lang={x.linguagem==='mermaid'?'':x.linguagem} texto={x.texto||'(vazio)'}/>}<Paginas d={x} vai={vai} nome="Partes do texto"/></div>
}
const letra=n=>{let s='';for(;n>=0;n=Math.floor(n/26)-1)s=String.fromCharCode(65+n%26)+s;return s}
function Planilha({chama,d,aponta}){
  const [x,set]=useState(null),[p,vai]=useState(1),[aba,abre]=useState(0),[erro,fail]=useState(''),[cel,marca]=useState('')
  useEffect(()=>{let vivo=true;chama('planilha',{id:d.id,pagina:p,aba}).then(r=>vivo&&set(r)).catch(e=>vivo&&fail(e.message));return ()=>{vivo=false}},[d.id,p,aba])
  if(erro)return <Estado tipo="erro" titulo="Não foi possível mostrar" texto={erro}/>;if(!x)return <Estado tipo="carregando" texto={d.modo==='convertido'?'Convertendo para mostrar…':undefined}/>
  const n=Math.max(1,...x.linhas.map(l=>l.length)),onde=`${x.abas.length>1||d.formato!=='CSV'?x.abas[x.aba]+', ':''}célula ${cel}`
  return <div className="visor">{d.modo==='convertido'&&<p className="aviso-volta" role="note">Esta é uma cópia convertida, só para ver. O arquivo baixado é o original.</p>}
    {x.abas.length>1&&<div className="campo"><label htmlFor={'aba-'+d.id}>Planilha</label><Selecao id={'aba-'+d.id} value={aba} onChange={e=>{abre(+e.target.value);vai(1)}}>{x.abas.map((a,i)=><option key={i} value={i}>{a}</option>)}</Selecao></div>}
    {aponta&&<div className="consulta"><div className="campo"><label htmlFor={'celula-'+d.id}>Célula</label><Caixa id={'celula-'+d.id} maxLength={8} placeholder="B2" value={cel} onChange={e=>marca(e.target.value.toUpperCase().replace(/[^A-Z0-9]/g,''))}/></div><Botao type="button" disabled={!/^[A-Z]{1,2}[1-9]\d*$/.test(cel)} onClick={()=>aponta(onde)}>Apontar esta célula</Botao></div>}
    <div className="rola-tabela" role="region" aria-label={'Linhas de '+x.abas[x.aba]} tabIndex={0}><table className="planilha"><thead><tr><th scope="col"><span className="so-leitor">Linha</span></th>{Array.from({length:n},(_,i)=><th key={i} scope="col">{letra(i)}</th>)}</tr></thead><tbody>{x.linhas.map((l,i)=><tr key={i}><th scope="row">{x.inicio+i}</th>{Array.from({length:n},(_,c)=>{const v=l[c]||{},t=v.v||v.f||'';return <td key={c} title={v.f} data-apontada={cel===letra(c)+(x.inicio+i)||undefined} onClick={aponta&&t?()=>marca(letra(c)+(x.inicio+i)):undefined}>{t}</td>})}</tr>)}</tbody></table></div>
    <p className="ajuda">{x.total} {x.total===1?'linha':'linhas'}.{x.formulas&&' As fórmulas aparecem com o valor guardado no arquivo e não são calculadas aqui.'}{x.cortada&&' Só as primeiras 60 colunas aparecem.'}</p><Paginas d={x} vai={vai} nome="Partes da planilha"/></div>
}

function Decisoes({d,chama,fim}){
  const [resp,abre]=useState('')
  const cancela=async p=>{if(await confirmar({titulo:'Cancelar o pedido?',texto:['O arquivo volta a esperar uma decisão.'],botao:'Cancelar pedido',cancelar:'Voltar',perigo:true}))try{await fim(await chama('cancelar',{pedido:p.id}))}catch(e){avisar(e.message)}}
  return <>{d.pedidos.length>0&&<><h3>Pedidos sobre esta versão</h3><ul className="ligados">{d.pedidos.map(p=><li key={p.id}><strong>{p.tipo} para {p.para} · {p.situacao}</strong><span>{p.quem} em {local(p.quando)}: {p.texto}{p.ponto&&` (${p.ponto})`}</span>{p.pergunta&&<span><strong>O agente pergunta:</strong> {p.pergunta}</span>}{p.entrega&&<Elo para={comRegistro(p.entrega)}>Abrir a nova versão</Elo>}
      {p.meu&&['Aberto','Com dúvida'].includes(p.situacao)&&resp!==p.id&&<div className="acoes">{p.situacao==='Com dúvida'&&<Botao type="button" className="principal" onClick={()=>abre(p.id)}>Responder</Botao>}<Botao type="button" onClick={()=>cancela(p)}>Cancelar pedido</Botao></div>}
      {resp===p.id&&<Formulario titulo="Responder ao agente" inicial={{texto:p.texto}} grupos={[{campos:[{nome:'texto',rotulo:'Pedido corrigido',tipo:'longo',max:1000,min:3,obrigatorio:true,largo:true,ajuda:'Substitui o pedido que o agente lê.'}]}]} botao="Enviar resposta" fechar={()=>abre('')} salvar={v=>chama('responder',{pedido:p.id,texto:v.texto})} depois={x=>{abre('');fim(x)}}/>}</li>)}</ul></>}
    <h3>Decisões</h3>{d.feitas.length?<ol className="historico">{d.feitas.map((e,i)=><li key={i}><strong>{e.ato}{e.na_origem?' no módulo de origem':''}</strong><small>{local(e.quando)} · versão {e.versao} · {e.quem}</small>{e.ponto&&<span>Onde: {e.ponto}</span>}{e.texto&&<span>{e.texto}</span>}</li>)}</ol>:<p>Nenhuma decisão sobre esta versão ainda.</p>}</>
}
function Versoes({session,chama,d}){
  const outras=d.versoes.filter(v=>v.id!==d.id),[com,escolhe]=useState(''),[o,set]=useState(null),[erro,fail]=useState('')
  useEffect(()=>{set(null);fail('');if(com)chama('ver',{id:com}).then(set).catch(e=>fail(e.message))},[com])
  return <><ul className="ligados">{d.versoes.map(v=><li key={v.id}><strong>{v.id===d.id?`Versão ${v.versao} · aberta`:<Elo para={comRegistro(v.id)}>Versão {v.versao}</Elo>}</strong><span>{v.nome} · {v.quem} · {local(v.criado)}</span><Situacao s={v.situacao}/></li>)}</ul>
    {outras.length?<div className="campo"><label htmlFor="comparar-com">Comparar com</label><Selecao id="comparar-com" value={com} onChange={e=>escolhe(e.target.value)}><option value="">Escolha uma versão</option>{outras.map(v=><option key={v.id} value={v.id}>Versão {v.versao}</option>)}</Selecao></div>:<p>Esta é a única versão.</p>}
    {erro&&<Estado tipo="erro" texto={erro}/>}{com&&!o&&!erro&&<Estado tipo="carregando"/>}{o&&(()=>{const [a,b]=[o,d].sort((x,y)=>x.versao-y.versao);return a.modo==='texto'&&b.modo==='texto'?<Textos {...{chama,a,b}}/>:<div className="lado-a-lado">{[a,b].map(x=><section key={x.id} aria-label={'Versão '+x.versao}><h3>Versão {x.versao}</h3><Visor curto {...{session,chama}} d={x}/></section>)}</div>})()}</>
}
function Textos({chama,a,b}){
  const [t,set]=useState(null),[erro,fail]=useState('')
  useEffect(()=>{let vivo=true;Promise.all([a,b].map(x=>chama('texto',{id:x.id}))).then(r=>vivo&&set(r)).catch(e=>vivo&&fail(e.message));return ()=>{vivo=false}},[a.id,b.id])
  if(erro)return <Estado tipo="erro" texto={erro}/>;if(!t)return <Estado tipo="carregando"/>
  return <>{t.some(x=>x.paginas>1)&&<p role="note">Texto longo: a comparação mostra a primeira parte.</p>}<Diferenca de={t[0].texto} para={t[1].texto} nomes={['Versão '+a.versao,'Versão '+b.versao]}/></>
}
