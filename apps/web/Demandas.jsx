import React,{useEffect,useRef,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {post} from './api.js'
import {ir,comRegistro} from './rotas.js'
import {rotaDe} from './telas.js'
import {local,duration} from './metrics.mjs'
import {Acoes} from './Acoes.jsx'
import {Dados,Detalhes,Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{useRegistro} from './Ficha.jsx'
import Elo from './Elo.jsx'
import Jobs from './Jobs.jsx'
import {Antes,Vindo} from './Dependencias.jsx'

const CAMPOS={problema:'Problema',objetivo:'Objetivo',perfis:'Quem usa',fluxo:'Passo a passo',regras:'Regras',referencias:'Referências',prioridade:'Prioridade',responsavel:'Responsável',dependencias:'Depende de'}
const VISAO={'Versões':'versoes','Suporte':'suporte'}
const LADO=['Editar','Bloquear','Falhar','Cancelar'],DESFAZ=['Editar','Rejeitar','Devolver','Cancelar','Bloquear','Falhar','Retomar']
const EFEITO={Rejeitar:'Encerra a demanda.',Cancelar:'Encerra a demanda. Não dá para reabrir; se precisar, duplique.',Devolver:'Volta para quem escreveu corrigir.',Bloquear:'Pausa a demanda até alguém retomar.',Retomar:'Volta para a análise.',Falhar:'Registra a falha e para o andamento.'}
const diz=v=>Array.isArray(v)?v.join(', '):v
const vazia={codigo:'',problema:'',objetivo:'',perfis:'',fluxo:'',regras:'',referencias:'',prioridade:'Média',responsavel:'',dependencias:'',motivo:'',evidencia:''}
const daFicha=c=>({...c,dependencias:c.dependencias.join(', ')})

export default function Demandas({session,rights,page,registro,consulta}){
  const filas=(op,args={})=>post('filas/'+session.project,{op,...args},session.csrf),visao=VISAO[page]||''
  const [vez,recarrega]=useState(0),[cria,podeCriar]=useState(false),mudou=()=>recarrega(n=>n+1),novo=registro==='novo'
  const lista=<Lista nome={['demanda','demandas']} busca="Buscar por código ou texto" ler={p=>filas('lista',{...p,...(visao?{visao}:{})}).then(x=>{podeCriar(x.pode.criar);return x})} aberto={registro} vez={vez} atualiza={30000} padrao={{ordem:'-movimento'}}
    colunas={[{chave:'id',nome:'Demanda',ordem:'codigo',abaixo:x=>x.problema},{chave:'estado',nome:'Situação',ordem:true,mostra:x=><>{x.estado}{x.avisos.map(a=><span key={a} className="alerta">Atenção: {a}</span>)}</>},{chave:'desde',nome:'Nesta etapa há',mostra:x=>duration(Math.max(0,Date.now()-Date.parse(x.desde)))},{chave:'prioridade',nome:'Prioridade',ordem:true},{chave:'responsavel',nome:'Responsável',ordem:true,mostra:x=>x.quem},{chave:'movimento',nome:'Última mudança',ordem:true,mostra:x=>local(x.movimento)}]}
    filtros={[{chave:'estado',nome:'Situação',todos:'Todas'},{chave:'prioridade',nome:'Prioridade',todos:'Todas'},{chave:'responsavel',nome:'Responsável'},{chave:'corte',nome:'Mostrar só',todos:'Tudo'},{chave:'de',nome:'Com atividade de',tipo:'data'},{chave:'ate',nome:'Até',tipo:'data'}]}
    topo={d=>visao==='versoes'&&d?.selecao&&<Escolhidas {...{s:d.selecao,session,mudou}} opera={d.funcao==='Operações'}/>}
    vazio={visao==='versoes'?{titulo:'Nenhuma versão pronta',texto:'Aparecem aqui as demandas já documentadas, prontas para congelar.'}:visao==='suporte'?{titulo:'Nada para acompanhar',texto:'Aparecem aqui as versões publicadas e as demandas de suporte.'}:{titulo:'Nenhuma demanda ainda',texto:cria?'Crie a primeira com o botão Nova demanda.':'Quem tem a função Autoria cria as demandas.'}}/>
  return <>{cria&&!['Suporte'].includes(page)&&<Acoes><Botao type="button" className="principal" onClick={()=>ir(rotaDe('Demandas','novo'))}>Nova demanda</Botao></Acoes>}
    {rights.limitado?.length>0&&<p>Você vê só o que está no seu alcance em {rights.limitado.join(', ')}.</p>}
    <Quadro lista={lista} registro={novo?<Nova key={consulta.de||''} {...{session,filas,mudou}} de={consulta.de}/>:registro?<Registro key={registro} {...{session,filas,mudou}} codigo={registro}/>:null}/></>
}
// A ficha inteira, em grupos. A mesma para criar, duplicar e editar.
function campos(session,criando){
  const pessoas=q=>post('users/escolher',{busca:q},session.csrf).then(r=>r.pessoas.map(p=>({id:p.nome,nome:p.nome,sobre:p.funcao})))
  return [{titulo:'O pedido',campos:[...(criando?[{nome:'codigo',rotulo:'Código',semRascunho:true,obrigatorio:true,max:7,ajuda:'Sugerimos o próximo livre. Use D e de 2 a 6 números.',confere:v=>/^D\d{2,6}$/.test(v)?'':'Use D seguido de 2 a 6 números'}]:[]),{nome:'prioridade',rotulo:'Prioridade',obrigatorio:true,opcoes:['Alta','Média','Baixa']},
      {nome:'problema',rotulo:'Problema',obrigatorio:true,max:350,largo:true,ajuda:'O que acontece hoje e incomoda.'},{nome:'objetivo',rotulo:'Objetivo',obrigatorio:true,max:350,largo:true,ajuda:'Como deve ficar.'}]},
    {titulo:'Como é o trabalho',campos:[{nome:'perfis',rotulo:'Quem usa',obrigatorio:true,max:350,ajuda:'Os perfis de quem usa a parte que muda.'},{nome:'responsavel',rotulo:'Responsável',obrigatorio:true,procurar:pessoas,ajuda:'Quem acompanha a demanda.'},{nome:'fluxo',rotulo:'Passo a passo',tipo:'longo',obrigatorio:true,max:350,ajuda:'O caminho que a pessoa faz na tela.'},
      {nome:'regras',rotulo:'Regras',tipo:'longo',max:350,ajuda:'O que precisa ser respeitado. Sem regra, a demanda fica bloqueada.'},{nome:'referencias',rotulo:'Referências',obrigatorio:true,max:350,ajuda:'Telas, documentos ou registros que ajudam a entender.'},
      {nome:'dependencias',rotulo:'Depende de',max:160,ajuda:'Códigos separados por vírgula. A demanda espera a publicação deles.',confere:v=>/^\s*D\d{2,6}(\s*,\s*D\d{2,6})*\s*$/.test(v)?'':'Use códigos como D01, D02'}]},
    {titulo:'Registro da mudança',campos:[{nome:'motivo',rotulo:'Motivo',obrigatorio:true,max:350,ajuda:criando?'Por que abrir agora.':'Por que mudar.'},{nome:'evidencia',rotulo:'Evidência',obrigatorio:true,max:500,ajuda:'Onde isso foi pedido ou combinado.'}]}]
}
const conteudo=v=>({...Object.fromEntries(Object.keys(CAMPOS).map(k=>[k,v[k]||''])),dependencias:(v.dependencias||'').split(',').map(x=>x.trim()).filter(Boolean)})
function Nova({session,filas,mudou,de}){
  const [ini,set]=useState(null),[erro,fail]=useState('')
  useEffect(()=>{Promise.all([filas('novo'),de?filas('ver',{codigo:de}):null]).then(([n,o])=>set({...vazia,...(o?daFicha(o.conteudo):{}),codigo:n.codigo})).catch(e=>fail(e.message))},[de])
  return <article className="registro" aria-label="Nova demanda"><Vindo session={session}/><Antes {...{session}} titulo="Nova demanda" cadastro="demanda" fechar={()=>ir(comRegistro('','/trabalho/demandas'))}>{({valores})=>!ini?<Estado tipo={erro?'erro':'carregando'} texto={erro}/>:<Formulario titulo={de?'Nova demanda a partir de '+de:'Nova demanda'} grupos={campos(session,true)} inicial={ini} rascunho={valores} botao="Criar demanda" fechar={()=>ir(comRegistro('','/trabalho/demandas'))}
    salvar={(v,_,key)=>post('backlog/'+session.project,{action:'Cadastrar',code:v.codigo,expected:0,key,reason:v.motivo,evidence:v.evidencia,content:conteudo(v)},session.csrf)} depois={r=>{avisar(`Demanda ${r.code} criada. Situação: ${r.state}.`);mudou();return ir(rotaDe('Demandas',r.code),{forcar:true})}}/>}</Antes></article>
}
function Registro({session,filas,mudou,codigo}){
  const r=useRegistro(id=>filas('ver',{codigo:id}),codigo),d=r.dado,[acao,faz]=useState(''),caixa=useRef(null)
  useEffect(()=>{faz('')},[d?.versao])
  useEffect(()=>{if(acao)caixa.current?.querySelector('input,textarea,select')?.focus()},[acao])
  const feito=async x=>{avisar(x.state==='Defeito registrado'?'Defeito registrado. A versão publicada não mudou.':`${x.code} agora está em ${x.state}.`);faz('');mudou();await r.reler()}
  const acoes=d?Object.keys(d.acoes):[],frente=acoes.filter(a=>!LADO.includes(a)),bt=a=>({nome:a,principal:frente.indexOf(a)===0,fazer:()=>faz(a)})
  const aplica=(v,versao,key)=>post('backlog/'+session.project,{action:acao,code:codigo,expected:versao,key,reason:v.motivo,evidence:v.evidencia,...(acao==='Editar'?{content:conteudo(v)}:{})},session.csrf)
  // Depois da mudança de outra pessoa, a ação pode já não existir nesta etapa.
  const reler=async()=>{const x=await filas('ver',{codigo});if(!(acao in x.acoes)){r.reler();throw Error()}return {valores:acao==='Editar'?daFicha(x.conteudo):{},versao:x.versao}}
  const efeito=acao&&d&&[`${acao} leva de ${d.estado} para ${d.destinos[acao]}${acao==='Editar'?', ou Bloqueada se faltarem regras ou dependências':''}.`,EFEITO[acao],DESFAZ.includes(acao)&&'As aprovações desta versão deixam de valer.',d.destinos[acao]==='Publicada em laboratório'&&'Registra a publicação na janela semanal, sem implantação real.'].filter(Boolean).join(' ')
  const doPasso=[{campos:[{nome:'motivo',rotulo:'Motivo',obrigatorio:true,max:350,largo:true},{nome:'evidencia',rotulo:'Evidência',obrigatorio:true,max:500,largo:true,ajuda:'O que comprova: '+(d?.acoes[acao]||'').toLowerCase()+'.'}]}]
  const abas=d&&!acao?{dados:{nome:'Dados',mostra:()=><Dados itens={[...Object.entries(CAMPOS).map(([k,n])=>[n,diz(k==='responsavel'?d.nomes[d.conteudo[k]]||d.conteudo[k]:d.conteudo[k])||(k==='regras'?'Regra ausente':'')]),['Escrita por',d.autor]]}/>},
    andamento:{nome:'Andamento',mostra:()=><Andamento d={d}/>},trabalhos:{nome:'Trabalhos dos agentes',mostra:()=><Jobs key={d.versao} {...{session}} item={{code:codigo,version:d.versao}} edit={'Editar' in d.acoes?()=>faz('Editar'):null}/>},
    vinculos:{nome:'Vínculos',mostra:()=><Vinculos d={d}/>},versoes:{nome:'Comparar versões',mostra:()=><Comparar d={d}/>}}:{}
  return <Ficha {...r} resumido={d&&{responsaveis:[['Responsável',d.nomes[d.conteudo.responsavel]||d.conteudo.responsavel],['Escrita por',d.autor]],ultimas:[...d.eventos].reverse().map(e=>({titulo:e.action+' → '+e.state,quando:local(e.utc)+' · por '+quem(d,e)})),atalhos:[{nome:'Arquivos desta demanda',para:rotaDe('Arquivos')+'?busca='+encodeURIComponent(codigo)}]}} titulo={codigo+(d?' · '+d.conteudo.problema:'')} resumo={d&&`Versão ${d.versao} · nesta etapa há ${duration(Math.max(0,Date.now()-Date.parse(d.desde)))}`} situacao={d?.estado} abas={abas}
      acoes={d&&!acao?[...frente.map(bt),...acoes.filter(a=>LADO.includes(a)).map(bt),{nome:'Registrar defeito',some:!d.pode.defeito,fazer:()=>faz('Registrar defeito')},{nome:'Duplicar',some:session.job!=='Autoria',fazer:()=>ir(comRegistro('novo','/trabalho/demandas?de='+codigo))}]:[]}>
    {d&&<>{d.avisos.map(a=><p key={a} className="atencao" role="note">Atenção: {a}</p>)}
      {d.falta&&<p className="atencao" role="note">Falta uma pessoa com a função {d.falta} para a próxima etapa. {session.admin?'Cadastre ou ajuste a função de alguém em Usuários.':'Peça a um administrador.'} A decisão continua exigindo outra pessoa.</p>}
      {acao&&<div ref={caixa}>{acao==='Registrar defeito'?<Formulario titulo={`Registrar defeito em ${codigo}`} grupos={[{ajuda:'O relato fica ligado à versão publicada. Nada é corrigido automaticamente.',campos:[{nome:'sintoma',rotulo:'O que deu errado',tipo:'longo',obrigatorio:true,max:500}]}]} botao="Registrar defeito" fechar={()=>faz('')} salvar={(v,_,key)=>post('defects/'+session.project,{code:codigo,version:d.versao,key,symptom:v.sintoma},session.csrf)} depois={feito}/>:
        <Formulario titulo={`${acao} ${codigo}`} versao={d.versao} inicial={acao==='Editar'?{...daFicha(d.conteudo),motivo:'',evidencia:''}:{motivo:'',evidencia:''}} grupos={acao==='Editar'?campos(session,false):doPasso} botao={'Confirmar · '+acao} fechar={()=>faz('')} salvar={aplica} depois={feito} reler={reler}><p className="ajuda">{efeito}</p></Formulario>}</div>}</>}</Ficha>
}
const quem=(d,e)=>d.nomes[e.actor]||e.actor
function Andamento({d}){return <ol className="historico">{[...d.eventos].reverse().map(e=><li key={e.version}><strong>{e.action} → {e.state}</strong><small>{local(e.utc)} · versão {e.version} · {quem(d,e)}{e.role?', '+e.role:''}</small><span>Motivo: {e.reason}</span><span>Evidência: {e.evidence}</span>
  {Object.keys(e.invalidated).length>0&&<span>Deixaram de valer as aprovações de: {Object.keys(e.invalidated).join(', ')}</span>}<Detalhes itens={{'Impressão desta versão (SHA-256)':e.hash,'Versão examinada':e.reviewedVersion?`${e.reviewedVersion} · ${e.reviewedHash}`:''}}/></li>)}</ol>}
const codigos=x=>x.length?x.map((c,i)=><React.Fragment key={c}>{i>0&&', '}<Elo para={rotaDe('Demandas',c)}>{c}</Elo></React.Fragment>):null
function Vinculos({d}){return <><Dados itens={[['Depende de',codigos(d.conteudo.dependencias)],['Dependem desta',codigos(d.dependentes)]]}/>
  <h3>Defeitos relatados</h3>{d.defeitos.length?<ul className="ligados">{d.defeitos.map((x,i)=><li key={i}><span>{x.symptom}</span><small>{local(x.utc)} · versão {x.version} · {x.quem}</small></li>)}</ul>:<p>Nenhum.</p>}</>}
function Comparar({d}){
  const n=d.eventos.length,[a,mudaA]=useState(Math.max(0,n-2)),[b,mudaB]=useState(n-1),v=[d.eventos[a],d.eventos[b]]
  if(n<2)return <p>Há uma versão só. A comparação aparece depois da primeira mudança.</p>
  return <div className="versoes">{v.map((e,i)=><div key={i}><div className="campo"><label htmlFor={'versao-'+i}>{i?'Com a versão':'Versão'}</label><Selecao id={'versao-'+i} value={i?b:a} onChange={x=>(i?mudaB:mudaA)(+x.target.value)}>{d.eventos.map((x,k)=><option key={k} value={k}>{x.version} · {x.action} · {x.state}</option>)}</Selecao></div>
    <dl className="dados">{Object.entries(CAMPOS).map(([k,r])=>{const m=JSON.stringify(v[0].content[k])!==JSON.stringify(v[1].content[k]);return <div key={k} data-mudou={m||undefined}><dt>{r}{m?' · mudou':''}</dt><dd>{diz(k==='responsavel'?d.nomes[e.content[k]]||e.content[k]:e.content[k])||'—'}</dd></div>})}</dl></div>)}</div>
}
// Seleção por organização: quando ligada, só o que tem todas as provas aparece para congelar.
function Escolhidas({s,session,opera,mudou}){
  const [on,abre]=useState(false),acao=s.enabled?'Desativar seleção':'Ativar seleção',chave=useRef(crypto.randomUUID())
  return <section className="execucao"><h3>Mostrar só o que está pronto para congelar: {s.enabled?'ligado':'desligado'}</h3><p>{s.enabled?'Aparecem só as demandas com todas as aprovações em dia. Abra uma para congelar.':'Aparecem todas as demandas da reta final.'}{s.actor?` Última mudança: ${s.quem}, ${local(s.created)}. ${s.reason}`:''}</p>
    {!s.ready&&<p role="alert">Ainda não dá para ligar: há versões sem conferência no índice. Quem opera precisa concluir o preenchimento.</p>}
    {opera&&<Botao type="button" disabled={!s.ready&&!s.enabled} onClick={()=>abre(true)}>{acao}</Botao>}
    {on&&<Dialog title={acao+'?'} confirm={acao} close={()=>abre(false)} run={async v=>{await post('backlog/'+session.project,{action:acao,expected:s.revision,reason:v.motivo,key:chave.current},session.csrf);chave.current=crypto.randomUUID();avisar(s.enabled?'Seleção desligada.':'Seleção ligada.');mudou()}}><p>{s.enabled?'A lista volta a mostrar todas as demandas da reta final.':'A lista passa a mostrar só o que pode ser congelado.'} Nada é publicado automaticamente.</p><div className="campo"><label htmlFor="jan-motivo">Motivo</label><Caixa id="jan-motivo" name="motivo" required maxLength={350}/></div></Dialog>}</section>
}
