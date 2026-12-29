// Peças pequenas do padrão de cadastro: estados, selo, introdução e campos de formulário.
import './pecas.css'
import React,{useEffect,useId,useRef,useState} from 'react'
import {Cabeca,Celula,Rolavel,TabelaBase} from './componentes/tabela.jsx'
import {EnvioArquivo} from './componentes/arquivo.jsx'
import {EsqueletoLista} from './componentes/esqueleto.jsx'
import {AreaTexto,Botao,Caixa,Selecao} from './componentes/base.jsx'
import {sem} from './telas.js'
import {nomeado} from './nomes.js'
import Escrever from './Escrever.jsx'

export const NATUREZAS={'Cadastro':'Aqui você cria e altera registros.','Operação':'Aqui você muda o andamento de um trabalho.','Somente leitura':'Aqui você só consulta. Nada é gravado.','Padrão da plataforma':'Faz parte da plataforma e não muda pela tela.'}
export const Selo=({natureza})=><span className="natureza" data-natureza={natureza} title={NATUREZAS[natureza]}>{natureza}</span>

// Situações que toda tela precisa mostrar: carregando, vazio, erro e sem permissão.
export function Estado({tipo='vazio',titulo,texto,children}){
  if(tipo==='carregando')return <div className="estado" data-tipo={tipo}><p role="status">{texto||'Carregando…'}</p><EsqueletoLista linhas={3}/></div>
  return <section className="estado" role={tipo==='erro'?'alert':undefined} data-tipo={tipo}><h3>{titulo||{vazio:'Nada por aqui ainda',erro:'Não foi possível carregar','sem-permissao':'Você não tem acesso'}[tipo]}</h3>{texto&&<p>{texto}</p>}{children&&<div className="acoes">{children}</div>}</section>
}
const lembra=(k,v)=>{try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch{return null}}
// Texto de apoio de cada tela, em conteudo/introducoes.json. Quem recolhe continua com ele recolhido.
// Com um registro aberto ela fica recolhida, para o registro caber na tela.
export function Introducao({chave,sobre,natureza,quieta,guia}){
  const [t,set]=useState(null),onde='forgeia.intro.'+chave,[agora,espiar]=useState(false),[guardado,abrir]=useState(()=>{const v=lembra(onde);return v==='1'})
  const on=quieta?agora:guardado,vira=()=>{if(quieta)espiar(!on);else{abrir(!on);lembra(onde,on?'0':'1')}}
  useEffect(()=>{let vivo=true;import('./conteudo/introducoes.json').then(m=>{if(vivo)set(m.default[chave]||null)}).catch(()=>{});return ()=>{vivo=false}},[chave])
  if(!t)return <p className="sobre">{sobre}</p>
  return <details className="introducao" open={on}><summary onClick={e=>{e.preventDefault();vira()}}><span>{sobre}</span><b>{on?'Recolher ajuda':'O que é e como usar'}</b></summary>
    {on&&<div className="partes-intro"><section><h2>O que é</h2><p>{t.o_que}</p>{natureza&&<p>{NATUREZAS[natureza]}</p>}</section><section><h2>Para que serve</h2><p>{t.para_que}</p></section><section><h2>Quando usar</h2><p>{t.quando}</p></section>
      <section><h2>Como configurar</h2><ol>{t.como.map(x=><li key={x}>{x}</li>)}</ol></section>
      <section><h2>Exemplo preenchido</h2><dl>{Object.entries(t.exemplo).map(([k,v])=><React.Fragment key={k}><dt>{k}</dt><dd>{v}</dd></React.Fragment>)}</dl></section>{guia&&<p className="guia">Guia completo, na documentação da instalação: <code>docs/manuais/{guia}.md</code></p>}</div>}</details>
}

// Rótulo acima, ajuda e erro abaixo. `children` recebe os atributos que ligam o controle a esses textos.
export function Campo({id:dado,rotulo,ajuda,erro,obrigatorio,largo,extra,children}){
  const novo=useId(),id=dado||novo,notas=[ajuda&&id+'-ajuda',erro&&id+'-erro'].filter(Boolean).join(' ')
  return <div className="campo" data-largo={largo||undefined}><div className="rotulo"><label htmlFor={id}>{rotulo}</label>{obrigatorio&&<span aria-hidden="true">obrigatório</span>}</div>
    {children({id,'aria-describedby':notas||undefined,'aria-invalid':erro?true:undefined,'aria-required':obrigatorio||undefined})}
    {ajuda&&<p id={id+'-ajuda'} className="ajuda">{ajuda}</p>}{erro&&<p id={id+'-erro'} className="erro">{erro}</p>}{extra}</div>
}
const deOpcao=o=>typeof o==='string'?{id:o,nome:nomeado(o)}:{...o,id:String(o.id),nome:nomeado(o.nome??o.name),sobre:o.sobre??o.funcao??o.tipo}
// Escolha com busca. `procurar` consulta o servidor; `opcoes` filtra o que já está na tela.
export function Procura({liga,opcoes,procurar,valor,nome,mudar,vazio='Nenhuma opção com este nome.',name}){
  const todas=opcoes&&opcoes.map(deOpcao),achou=valor&&(todas?.find(o=>o.id===valor)||{id:valor,nome:nome||valor})
  const [q,setQ]=useState(''),[on,abrir]=useState(false),[lista,setLista]=useState(null),[em,mover]=useState(-1),[falha,fail]=useState(''),vez=useRef(0),caixa=useRef(null)
  useEffect(()=>{
    if(!on||valor)return
    if(!procurar){setLista(todas.filter(o=>sem(o.nome+' '+(o.sobre||'')).includes(sem(q))).slice(0,50));return}
    const n=++vez.current,t=setTimeout(()=>procurar(q).then(r=>{if(n===vez.current){setLista(r.map(deOpcao));fail('')}}).catch(e=>{if(n===vez.current)fail(e.message)}),q?250:0)
    return ()=>clearTimeout(t)
  },[q,on,valor,opcoes])
  function escolhe(o){mudar(o.id,o);setQ('');abrir(false);mover(-1)}
  function tecla(e){
    if(e.key==='Escape'&&on){e.preventDefault();e.stopPropagation();abrir(false);return}
    if(e.key==='Enter'){e.preventDefault();if(em>=0&&lista?.[em])escolhe(lista[em]);return}
    if((e.key==='ArrowDown'||e.key==='ArrowUp')){e.preventDefault();if(!on){abrir(true);return}if(lista?.length)mover((em+(e.key==='ArrowDown'?1:lista.length-(em<0?0:1)))%lista.length)}
  }
  if(achou)return <div className="com-botao">{name&&<Caixa type="hidden" name={name} value={achou.id}/>}<Caixa {...liga} readOnly value={achou.nome+(achou.sobre?' · '+achou.sobre:'')}/><Botao type="button" onClick={()=>{mudar('');setLista(null);abrir(false);setTimeout(()=>document.getElementById(liga.id)?.focus())}}>Trocar</Botao></div>
  return <div className="procura" ref={caixa} onBlur={e=>{if(!caixa.current.contains(e.relatedTarget))abrir(false)}}>{name&&<Caixa type="hidden" name={name} value=""/>}
    <Caixa {...liga} role="combobox" aria-expanded={on&&!!lista?.length} aria-controls={liga.id+'-lista'} aria-autocomplete="list" aria-activedescendant={em>=0?liga.id+'-'+em:undefined} autoComplete="off" placeholder="Digite para procurar" value={q} onFocus={()=>abrir(true)} onClick={()=>abrir(true)} onChange={e=>{setQ(e.target.value);if(procurar)setLista(null);mover(-1);abrir(true)}} onKeyDown={tecla}/>
    {on&&<div className="achados"><ul id={liga.id+'-lista'} role="listbox" aria-label="Opções">{(lista||[]).map((o,i)=><li key={o.id} id={liga.id+'-'+i} role="option" aria-selected={i===em} onMouseDown={e=>e.preventDefault()} onClick={()=>escolhe(o)}>{o.nome}{o.sobre&&<small>{o.sobre}</small>}</li>)}</ul>
      <p role="status" className="ajuda">{falha||(!lista?'Buscando…':lista.length?'':vazio)}</p></div>}</div>
}
const lerArquivo=(f,texto)=>texto?f.text():f.arrayBuffer().then(a=>{const b=new Uint8Array(a);let s='';for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode(...b.subarray(i,i+8192));return btoa(s)})
// Desenha o campo pelo tipo: texto, longo, markdown, numero, data, sim, escolha, varios, pessoa, arquivo ou `desenha` próprio.
export function Entrada({c,valor,mudar,erro,valores,id,base}){
  const o=c.opcoes?.map(deOpcao),comum={rotulo:c.rotulo,ajuda:c.ajuda,erro,obrigatorio:c.obrigatorio,largo:c.largo||['longo','varios'].includes(c.tipo)||!!c.desenha,id,extra:c.extra?.({valores})}
  if(c.desenha)return <div className="campo" data-largo="true">{c.desenha({valor,mudar,erro,valores,id})}{erro&&<p id={id+'-erro'} className="erro">{erro}</p>}</div>
  if(c.tipo==='markdown')return <div className="campo" data-largo="true"><div className="rotulo"><span className="nome">{c.rotulo}</span>{c.obrigatorio&&<span aria-hidden="true">obrigatório</span>}</div><Escrever rotulo={c.rotulo} id={id} descrito={[c.ajuda&&id+'-ajuda',erro&&id+'-erro'].filter(Boolean).join(' ')||undefined} invalido={!!erro} valor={valor??''} inicial={base??''} mudar={mudar} max={c.max} compacta={c.compacta} modelo={c.modelo} rascunho={c.rascunho}/>{c.ajuda&&<p id={id+'-ajuda'} className="ajuda">{c.ajuda}</p>}{erro&&<p id={id+'-erro'} className="erro">{erro}</p>}</div>
  if(c.tipo==='sim')return <div className="campo marcar" data-largo={c.largo||undefined}><label><Caixa type="checkbox" id={id} checked={!!valor} disabled={c.fixo} aria-describedby={c.ajuda?id+'-ajuda':undefined} onChange={e=>mudar(e.target.checked)}/> {c.rotulo}</label>{c.ajuda&&<p id={id+'-ajuda'} className="ajuda">{c.ajuda}</p>}{erro&&<p className="erro">{erro}</p>}</div>
  if(c.tipo==='varios'){
    const v=valor||[]
    return <fieldset className="campo varios" data-largo="true" aria-describedby={[c.ajuda&&id+'-ajuda',erro&&id+'-erro'].filter(Boolean).join(' ')||undefined}><legend>{c.rotulo}{c.obrigatorio&&<span> · obrigatório</span>}</legend>
      {o.length?<div className="marcas">{o.map((x,i)=><label key={x.id}><Caixa type="checkbox" id={i?undefined:id} aria-invalid={erro&&!i?true:undefined} checked={v.includes(x.id)} onChange={e=>mudar(e.target.checked?[...v,x.id]:v.filter(k=>k!==x.id))}/> <span>{x.nome}{x.sobre&&<small>{x.sobre}</small>}</span></label>)}</div>:<p className="ajuda">{c.semOpcao||'Não há opções cadastradas.'}</p>}
      {c.ajuda&&<p id={id+'-ajuda'} className="ajuda">{c.ajuda}</p>}{erro&&<p id={id+'-erro'} className="erro">{erro}</p>}</fieldset>
  }
  return <Campo {...comum}>{liga=>{
    if(c.tipo==='pessoa'||c.procurar||o&&o.length>12)return <Procura liga={liga} opcoes={c.procurar?undefined:c.opcoes||[]} procurar={c.procurar} valor={valor} nome={c.nomeDe?.(valor)} mudar={mudar} vazio={c.semOpcao}/>
    if(o)return o.length?<Selecao {...liga} value={valor??''} disabled={c.fixo} onChange={e=>mudar(e.target.value)}>{(!c.obrigatorio||!valor)&&<option value="">{c.vazio||(c.obrigatorio?'Selecione':'Nenhum')}</option>}{o.map(x=><option key={x.id} value={x.id}>{x.nome}{x.sobre?' · '+x.sobre:''}</option>)}</Selecao>:<p {...liga} className="sem-opcao">{c.semOpcao||'Não há opções cadastradas.'}</p>
    if(c.tipo==='longo')return <AreaTexto {...liga} rows={c.linhas||4} maxLength={c.max} value={valor??''} onChange={e=>mudar(e.target.value)}/>
    if(c.tipo==='numero')return <div className="com-unidade"><Caixa {...liga} type="text" inputMode={c.decimal?'decimal':'numeric'} value={valor??''} onChange={e=>mudar(e.target.value)}/>{c.unidade&&<span>{c.unidade}</span>}</div>
    if(c.tipo==='arquivo')return <EnvioArquivo {...liga} accept={c.aceita} nome={valor?.nome} escolher={async f=>mudar(!f?null:f.size>(c.max||1200000)?{grande:true}:{nome:f.name,conteudo:await lerArquivo(f,c.texto)})}/>
    return <Caixa {...liga} type={c.tipo||'text'} maxLength={c.max} readOnly={c.fixo} autoComplete="off" value={valor??''} onChange={e=>mudar(e.target.value)} onBlur={c.saiu&&(e=>c.saiu(e.target.value))}/>
  }}</Campo>
}
// Pares de nome e valor para consulta. Valor vazio não some: aparece como traço.
export const Dados=({itens})=><dl className="dados">{itens.filter(Boolean).map(([k,v])=><div key={k}><dt>{k}</dt><dd>{v===''||v===null||v===undefined||Array.isArray(v)&&!v.length?'—':trechos(v)}</dd></div>)}</dl>
// Dado que veio de uma execução: chave vira rótulo, lista vira lista, objeto vira pares. Nunca texto cru de programa.
const PALAVRAS={id:'Identificador',cached:'Valor guardado no arquivo',split:'Parte separada',name:'Nome',status:'Situação',state:'Situação',actor:'Quem fez',author:'Autoria',reason:'Motivo',detail:'Detalhe',created:'Criado em',at:'Quando',kind:'Tipo',type:'Tipo',title:'Título',text:'Texto',label:'Rótulo',model:'Modelo',mode:'Modo',cost:'Custo',score:'Nota',size:'Tamanho',format:'Formato',provider:'Provedor',selected:'Escolhido',scores:'Notas',rejected:'Recusados',scope:'Escopo',result:'Resultado',results:'Resultados',passed:'Aprovado',failed:'Reprovado',success:'Acertos',errors:'Erros',error:'Erro',ok:'Certo',seconds:'Segundos',ms:'Milissegundos',version:'Versão',versao:'Versão',codigo:'Código',titulo:'Título',descricao:'Descrição',conteudo:'Conteúdo',situacao:'Situação',duracao:'Duração',aprovacao:'Aprovação',revisao:'Revisão',sessao:'Sessão',execucao:'Execução',evidencia:'Evidência',evidencias:'Evidências',numero:'Número',padrao:'Padrão',regiao:'Região',metrica:'Métrica',metricas:'Métricas',language:'Idioma',license:'Licença',rights:'Direitos',prompt:'Pedido',seed:'Semente',choices:'Escolhas',history:'Histórico',source:'Origem',sources:'Origens',owner:'Responsável',approved:'Aprovado',approver:'Quem aprovou',tool:'Ferramenta',tools:'Ferramentas',agent:'Agente',agents:'Agentes',input:'Entrada',output:'Saída',rows:'Linhas',columns:'Colunas',count:'Quantidade',total:'Total',latency_ms:'Tempo em ms',latency_us:'Tempo em µs',tokens:'Tokens',metadata:'Dados do arquivo',warnings:'Avisos',profile:'Perfil',project:'Projeto',env:'Ambiente',environment:'Ambiente',changes:'Mudanças',changed:'Mudou',before:'Antes',after:'Depois',expected:'Esperado',used:'Usado',priority:'Prioridade',method:'Método',path:'Caminho',url:'Endereço',body:'Conteúdo',operations:'Operações',steps:'Passos',spec:'Especificação',brief:'Descrição',scenes:'Cenas',storyboard:'Roteiro de cenas',duration:'Duração',voice:'Voz',checks:'Conferências',start:'Início',end:'Fim'}
// As chaves vêm sem acento. Terminações comuns seguem regra; o resto está na lista.
const ACENTOS=Object.fromEntries('após área áreas até ação cabeçalho catálogo código códigos conteúdo critério critérios crítico crítica diário diária escritório específico físico física gráfico grátis histórico horário índice índices início não necessário necessária nível níveis nó nós número números obrigatório obrigatória obrigatórios página páginas parâmetros período política políticas prévia próxima próximo próximos público pública preço preços relatório relatórios repositório repositórios responsável responsáveis rótulo saída saídas segurança serviço serviços só técnica técnicas técnico título títulos tráfego último última únicos único usuário usuários válida válidas válido válidos vínculo vínculos análise licença licenças média máximo máxima mínimo mínima máquina memória memórias mês mudança mudanças observatório laboratório domínio endereço dúvida diferença diferenças órfãos vídeo áudio visível disponível possível indisponível'.split(' ').map(p=>[p.normalize('NFD').replace(/[\u0300-\u036f]/g,''),p]))
const acentua=p=>ACENTOS[p]||p.replace(/cao$/,'ção').replace(/coes$/,'ções').replace(/([rsn])ao$/,'$1ão').replace(/([rsn])oes$/,'$1ões').replace(/encia(s?)$/,'ência$1').replace(/ancia(s?)$/,'ância$1').replace(/ario(s?)$/,'ário$1').replace(/aveis$/,'áveis')
export const legivel=k=>{if(PALAVRAS[k])return PALAVRAS[k];const t=String(k).replaceAll('_',' ').replace(/([a-zà-ú])([A-Z])/g,'$1 $2').replace(/[a-z]+/g,acentua);return t.charAt(0).toUpperCase()+t.slice(1)}
// Endereço, impressão e identificador no meio de uma frase podem partir em qualquer letra; o resto só entre palavras.
const PARTE=/(\S+:\/\/\S+|\b[0-9a-f]{16,}\b|\S{32,})/
export const trechos=t=>typeof t==='string'&&PARTE.test(t)?t.split(PARTE).map((x,i)=>i%2?<span key={i} className="codigo">{x}</span>:x):t
export function Valor({v}){
  if(v===null||v===undefined||v==='')return <span className="ajuda">sem dado</span>
  if(Array.isArray(v)){
    if(!v.length)return <span className="ajuda">nenhum</span>
    if(v.every(x=>x&&typeof x==='object'&&!Array.isArray(x)))return <Tabela colunas={[...new Set(v.flatMap(Object.keys))].slice(0,12)} linhas={v}/>
    return <ul>{v.map((x,i)=><li key={i}><Valor v={x}/></li>)}</ul>
  }
  if(typeof v==='object')return Object.keys(v).length?<Dados itens={Object.entries(v).map(([k,x])=>[legivel(k),<Valor v={x}/>])}/>:<span className="ajuda">nenhum</span>
  const t=nomeado(String(v))
  return t.includes('\n')?<pre tabIndex={0}>{t}</pre>:<>{v===true?'sim':v===false?'não':trechos(t)}</>
}
// Tabela que rola dentro da própria área. `linhas` traz listas na ordem das colunas ou objetos com essas chaves.
const coluna=c=>/^[a-z0-9_]+$/i.test(c)&&!/[A-Z]{2}/.test(c)?legivel(c):c
// Coluna com frase tem largura de frase: sem espaço, a tabela rola em vez de empilhar palavras.
const frase=(linhas,c,j)=>linhas.some(l=>{const v=Array.isArray(l)?l[j]:l[c];return typeof v==='object'&&v?!v.props||typeof v.props.children!=='string'||v.props.children.length>22:String(v??'').length>22})
export const Tabela=({titulo,colunas,linhas})=><Rolavel nome={titulo||'Tabela'}><TabelaBase className="evo-table">{titulo&&<caption>{titulo}</caption>}<thead><tr>{colunas.map((c,j)=><Cabeca key={c} className={frase(linhas,c,j)?'min-w-[18ch]':undefined}>{coluna(String(c))}</Cabeca>)}</tr></thead>
  <tbody>{linhas.length?linhas.map((l,i)=><tr key={i}>{colunas.map((c,j)=><Celula key={c}><Valor v={Array.isArray(l)?l[j]:l[c]}/></Celula>)}</tr>):<tr><Celula colSpan={colunas.length}>Sem registros.</Celula></tr>}</tbody></TabelaBase></Rolavel>
// Identificador, hash e dado técnico ficam recolhidos, com botão de copiar.
export function Detalhes({itens,titulo='Detalhes técnicos'}){
  const [feito,marca]=useState('')
  return <details className="tecnico"><summary>{titulo}</summary>{Object.entries(itens).filter(([,v])=>v!==undefined&&v!==null&&v!=='').map(([k,v])=>{const t=typeof v==='string'?v:JSON.stringify(v,null,2);return <div key={k}><p><strong>{k}</strong> <Botao type="button" onClick={()=>navigator.clipboard.writeText(t).then(()=>marca(k)).catch(()=>marca(''))}>{feito===k?'Copiado':'Copiar'}</Botao></p><pre tabIndex={0} aria-label={k}>{t}</pre></div>})}</details>
}
