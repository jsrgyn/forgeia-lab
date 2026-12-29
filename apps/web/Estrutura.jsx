import React,{useEffect,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {hoje} from './metrics.mjs'
import {chama} from './chamada.js'
import {ir,comConsulta,comRegistro} from './rotas.js'
import {rotaDe} from './telas.js'
import {allowed} from './permissao.js'
import {Acoes} from './Acoes.jsx'
import {Dados,Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{Historico,useRegistro,doHistorico} from './Ficha.jsx'
import Elo from './Elo.jsx'
import {Afetados,Antes,Vindo,voltar} from './Dependencias.jsx'
import Configuracao,{Compartilhamento} from './Configuracao.jsx'

const SITUACAO=['Ativo','Inativo']
const FATO={create:'Criado',edit:'Dados alterados',move:'Mudou de lugar',link:'Vínculo incluído',archive:'Inativado',restore:'Reativado',allocate:'Demanda alocada',conceder:'Acesso concedido ao responsável'}
export const DIAS=['segunda','terça','quarta','quinta','sexta','sábado','domingo'].map((nome,i)=>({id:String(i),nome}))
const frase=h=>h?`${h.dias.map(d=>DIAS[d].nome).join(', ')}, das ${h.inicio} às ${h.fim}`:''
// Ficha guardada ↔ campos do formulário. Setor e equipe têm mais campos; os outros tipos, só o que usam.
const EQUIPE=['Setor','Equipe'],valoresDe=d=>({nome:d.nome,responsavel:d.responsavel,sobre:d.sobre,local:d.local,substituto:d.substituto,orquestrador:d.orquestrador,dias:(d.horario?.dias||[]).map(String),inicio:d.horario?.inicio||'',fim:d.horario?.fim||''})
const paraApi=(v,tipo)=>({name:v.nome,owner:v.responsavel,about:v.sobre||'',...(tipo==='Unidade'?{place:v.local||''}:{}),...(EQUIPE.includes(tipo)?{substitute:v.substituto||'',orchestrator:v.orquestrador||'',hours:v.dias?.length||v.inicio||v.fim?{dias:(v.dias||[]).map(Number),inicio:v.inicio||'',fim:v.fim||''}:{}}:{})})
const tipoNome=t=>t==='Unidade'?'Escritório':t
const dia=v=>v?v.split('-').reverse().join('/'):''

export default function Estrutura({session,registro,consulta}){
  const api=(op,args)=>chama(session,'Estrutura',op,args)
  const [opcoes,setOpcoes]=useState(null),[pode,setPode]=useState(null),[vez,recarrega]=useState(0),[janela,abre]=useState('')
  const novo=registro==='novo',r=useRegistro(id=>api('ver',{id}),novo?'':registro),d=r.dado
  const buscaOpcoes=()=>api('opcoes').then(setOpcoes).catch(()=>{})
  useEffect(()=>{buscaOpcoes()},[vez])
  const grava=pode?allowed(pode,'create'):false,feito=t=>{avisar(t);recarrega(n=>n+1)}
  const superiores=t=>{const ok=opcoes?.tipos.find(x=>x.id===t)?.superiores||[];return (opcoes?.lugares||[]).filter(l=>ok.includes(l.tipo)&&l.id!==registro).map(l=>({...l,sobre:tipoNome(l.tipo)}))}
  const pessoas=(opcoes?.pessoas||[]).map(p=>({id:p.id,nome:p.nome}))
  const deles={nome:'name',responsavel:'owner',sobre:'about',local:'place',substituto:'substitute',orquestrador:'orchestrator',dias:'hours'}
  // A API antiga usa nomes em inglês: a troca fica aqui, e o erro volta no campo certo.
  const manda=(op,args)=>api(op,args).catch(e=>{e.fields=Object.fromEntries(Object.entries(e.fields||{}).map(([k,v])=>[Object.keys(deles).find(x=>deles[x]===k)||k,v]));throw e})
  const nome={nome:'nome',rotulo:'Nome',obrigatorio:true,max:150,ajuda:'Como as pessoas chamam este lugar.'},responsavel={nome:'responsavel',rotulo:'Responsável',obrigatorio:true,opcoes:pessoas,ajuda:'Quem responde por ele. Só aparecem pessoas ativas da fábrica.',semOpcao:'Nenhuma pessoa ativa nesta fábrica.'}
  const equipe=v=>EQUIPE.includes(v.tipo),sobre=[{nome:'sobre',rotulo:'Finalidade',tipo:'longo',linhas:2,max:500,se:v=>v.tipo!=='Unidade',ajuda:'O que este lugar entrega, em uma ou duas frases.'},{nome:'local',rotulo:'Onde fica',max:150,se:v=>v.tipo==='Unidade',ajuda:'Endereço, cidade ou “remoto”.'},{nome:'sobre',rotulo:'Descrição',tipo:'longo',linhas:2,max:500,se:v=>v.tipo==='Unidade'}]
  const substituto={nome:'substituto',rotulo:'Substituto',opcoes:v=>pessoas.filter(p=>p.id!==v.responsavel),se:equipe,ajuda:'Assume o setor quando o responsável estiver afastado.'}
  const trabalho={titulo:'Como trabalha',ajuda:'Tudo aqui pode ser preenchido depois.',campos:[{nome:'orquestrador',rotulo:'Orquestrador',se:equipe,opcoes:opcoes?.orquestradores||[],vazio:'Definir depois',semOpcao:'Nenhum orquestrador ativo ainda. Pode ser definido depois.',ajuda:'O agente que divide o trabalho entre os outros.'},{nome:'dias',rotulo:'Dias de trabalho',tipo:'varios',se:equipe,opcoes:DIAS},{nome:'inicio',rotulo:'Começa às',tipo:'time',se:equipe},{nome:'fim',rotulo:'Termina às',tipo:'time',se:equipe}]}
  const base=consulta.de&&novo?opcoes?.lugares.find(l=>l.id===consulta.de):null
  const arvore=consulta.modo==='arvore',alterna=<div className="acoes" role="group" aria-label="Como mostrar">{[['','Lista'],['arvore','Árvore']].map(([k,n])=><Botao key={n} type="button" aria-pressed={arvore===!!k} onClick={()=>ir(comConsulta({modo:k}),{trocar:true})}>{n}</Botao>)}</div>
  const lista=arvore?<Arvore key={vez} {...{api,registro,alterna}} recebeu={x=>setPode(x.permissao)}/>:<Lista topo={x=><>{alterna}{x?.avisos?.length>0&&<section role="note" className="atencao"><h3>{x.avisos.length===1?'Um lugar está':`${x.avisos.length} lugares estão`} sem responsável com acesso</h3><ul>{x.avisos.map(a=><li key={a.id}><Elo para={comRegistro(a.id)}>{a.tipo} {a.nome}</Elo> · {a.responsavel} está sem acesso</li>)}</ul></section>}</>} nome={['lugar','lugares']} ler={p=>api('lista',p).then(x=>{setPode(x.permissao);return x})} aberto={registro} vez={vez} busca="Buscar por nome" padrao={{situacao:'Ativo',ordem:'nome'}}
    colunas={[{chave:'nome',nome:'Nome',ordem:true},{chave:'tipo',nome:'Tipo',ordem:true,mostra:l=>l.tipo_nome},{chave:'superior',nome:'Fica em',ordem:true},{chave:'responsavel_nome',nome:'Responsável',mostra:l=>l.sem_acesso?l.responsavel_nome+' · sem acesso':l.responsavel_nome},{chave:'pendencias',nome:'Demandas abertas',ordem:true},{chave:'situacao',nome:'Situação',ordem:true}]}
    filtros={[{chave:'tipo',nome:'Tipo',opcoes:opcoes?.tipos||[]},{chave:'responsavel',nome:'Responsável',opcoes:pessoas},{chave:'situacao',nome:'Situação',opcoes:SITUACAO,todos:'Todas'}]}
    vazio={{titulo:'Nenhum lugar cadastrado',texto:'Comece pelo escritório. Depois crie os setores dentro dele.'}}/>
  // Sem escritório ainda, o primeiro lugar a criar é ele.
  const tipo=base?.tipo||(['Unidade','Setor'].includes(consulta.tipo)?consulta.tipo:opcoes?.lugares.some(l=>l.tipo==='Unidade')?'Setor':'Unidade'),titulo=base?'Duplicar '+base.nome:{Unidade:'Novo escritório',Setor:'Novo setor'}[consulta.tipo]||'Novo lugar'
  const fecha=()=>{voltar(session)||ir(comRegistro())}
  let painel=null
  if(novo)painel=<article className="registro" aria-label="Novo lugar"><Vindo session={session}/><Antes key={tipo} {...{session,titulo}} cadastro={tipo==='Setor'?'setor':'escritorio'} fechar={fecha}>{({valores,atalho})=>!opcoes?<Estado tipo="carregando"/>:<Formulario titulo={titulo} botao="Criar" fechar={fecha} rascunho={valores}
      inicial={{tipo,superior:'',nome:base?base.nome+' (cópia)':'',responsavel:''}} grupos={[{titulo:'Identificação',campos:[{nome:'tipo',rotulo:'Tipo',obrigatorio:true,opcoes:opcoes.tipos,puxa:()=>({superior:''}),ajuda:'Setores ficam em escritórios; áreas, em setores; equipes, em áreas ou setores.'},nome,...sobre]},
        {titulo:'Onde fica e quem responde',campos:[{nome:'superior',rotulo:'Fica em',obrigatorio:true,se:v=>v.tipo!=='Unidade',opcoes:v=>superiores(v.tipo),ajuda:'O lugar que está acima deste.',semOpcao:'Falta criar o lugar que fica acima deste.',extra:atalho('escritorio','superior','Criar outro escritório','Estrutura','tipo=Unidade')},{...responsavel,extra:atalho('responsavel','responsavel','Criar outro usuário','Usuários')},substituto]},trabalho]}
      salvar={(v,_,chave)=>manda('create',{kind:v.tipo,...paraApi(v,v.tipo),parent:v.superior||'',chave})} depois={(x,v)=>{feito('Lugar criado.');return voltar(session,v.tipo==='Unidade'?'escritorio':'setor',{id:x.id,nome:v.nome})||ir(comRegistro(x.id,rotaDe('Estrutura')),{forcar:true})}}/>}</Antes></article>
  else if(registro)painel=<Ficha {...r} resumido={d&&{responsaveis:[['Responsável',d.responsavel_nome],['Substituto',d.substituto_nome]],ultimas:doHistorico(p=>api('historico',{...p,registro}),x=>FATO[x.action]),atalhos:[d.tipo==='Setor'&&{nome:'Arquivos deste setor',para:rotaDe('Arquivos')+'?visao=pastas&pasta='+encodeURIComponent(registro)}]}} titulo={d?.nome} resumo={d&&d.tipo_nome+(d.superior_nome?' em '+d.superior_nome:'')} situacao={d?.situacao}
      acoes={grava&&d?[{nome:'Duplicar',fazer:()=>ir(comRegistro('novo',rotaDe('Estrutura')+'?de='+registro))},{nome:'Mudar de lugar',some:d.situacao!=='Ativo'||!d.superior,fazer:()=>abre('mover')},{nome:'Inativar',some:d.situacao!=='Ativo',fazer:()=>abre('inativar')},{nome:'Reativar',principal:true,some:d.situacao==='Ativo',fazer:()=>abre('reativar')}]:[]}
      abas={d?{dados:{nome:'Dados',mostra:()=>grava&&d.situacao==='Ativo'&&opcoes?<Formulario key={d.versao} inicial={{...valoresDe(d),tipo:d.tipo}} versao={d.versao} grupos={[{campos:[nome,...sobre,responsavel,substituto]},trabalho]} botao="Salvar alterações" reler={async()=>{const x=await api('ver',{id:registro});return {valores:valoresDe(x),versao:x.versao}}}
            salvar={(v,versao)=>manda('edit',{id:registro,...paraApi(v,d.tipo),versao})} depois={()=>{feito('Alterações salvas.');return r.reler()}}/>:<Dados itens={[['Nome',d.nome],['Tipo',d.tipo_nome],['Fica em',d.superior_nome],d.tipo==='Unidade'&&['Onde fica',d.local],[d.tipo==='Unidade'?'Descrição':'Finalidade',d.sobre],['Responsável',d.responsavel_nome],...(EQUIPE.includes(d.tipo)?[['Substituto',d.substituto_nome],['Orquestrador',d.orquestrador_nome],['Horário de trabalho',frase(d.horario)]]:[])]}/>},
        vinculos:{nome:'Vínculos e trabalho',mostra:()=><Vinculos {...{d,grava:grava&&d.situacao==='Ativo',abre}}/>},...(d.tipo==='Projeto'?{}:{configuracao:{nome:'Configuração efetiva',mostra:()=><Configuracao session={session} tipo="lugar" id={registro}/>}}),...(d.tipo==='Setor'?{partilha:{nome:'Compartilhamento',mostra:()=><Compartilhamento session={session} id={registro}/>}}:{}),
        historico:{nome:'Histórico',mostra:()=><Historico key={d.versao} ler={p=>api('historico',{...p,registro})} frase={x=>FATO[x.action]}/>}}:{}}>{d&&d.situacao==='Ativo'&&<><Alcance key={d.versao+vez} {...{api,registro}} feito={()=>feito('Acesso concedido.')}/>{d.falta.length>0&&<section className="atencao" role="note"><h3>O que falta</h3><ul>{d.falta.map(x=><li key={x}>{x}</li>)}</ul></section>}</>}</Ficha>
  // Agente pode ficar sem setor; lugar abaixo, demanda e vínculo em vigor precisam de outro lugar.
  const prende=d&&(d.abaixo.length>0||d.pendencias.length>0||d.padrao||d.vinculos.some(x=>!x.fim||x.fim>=hoje()))
  const depois=async t=>{feito(t);await r.reler();}
  return <><Acoes principal={grava&&{nome:'Novo lugar',fazer:()=>ir(comRegistro('novo'))}} outras={[grava&&{nome:'Alocar demanda',fazer:()=>abre('alocar')}]}/>
    <Quadro lista={lista} registro={painel}/>
    {janela==='alocar'&&<Dialog title="Alocar demanda" confirm="Alocar" close={()=>abre('')} run={async v=>{await api('allocate',{name:v.codigo,target:v.lugar});feito('Demanda alocada.')}}><p>Leva a demanda ao lugar que cuida dela. Quem tem alcance limitado só vê as demandas do seu lugar.</p>
      <Escolha nome="codigo" rotulo="Código da demanda"/><Escolha nome="lugar" rotulo="Lugar" opcoes={(opcoes?.lugares||[]).map(l=>({id:l.id,nome:tipoNome(l.tipo)+' · '+l.nome}))}/></Dialog>}
    {janela==='mover'&&<Dialog title={`Mudar ${d.nome} de lugar?`} confirm="Mudar de lugar" close={()=>abre('')} run={async v=>{await api('move',{id:registro,parent:v.superior,versao:d.versao});await depois('Lugar mudado.')}}><Impacto d={d}/><p>Quem tem alcance no lugar atual pode deixar de ver este item. Tudo o que está abaixo vai junto.</p>
      <Escolha nome="superior" rotulo="Novo lugar" opcoes={superiores(d.tipo).filter(l=>l.id!==d.superior)}/></Dialog>}
    {janela==='vincular'&&<Vincular {...{d,opcoes,pessoas}} close={()=>abre('')} run={async v=>{await api('link',{id:registro,versao:d.versao,duty:v.funcao,owner:v.pessoa||'',target:v.equipe||'',scope:v.escopo,since:v.inicio,...(v.fim?{until:v.fim}:{})});await depois('Vínculo incluído.')}}/>}
    {janela==='inativar'&&<Dialog title={`Inativar ${d.nome}?`} confirm="Inativar" danger close={()=>abre('')} run={async v=>{await api('archive',{id:registro,target:v.destino||'',versao:d.versao});await depois('Lugar inativado.')}}><p>Ele sai das listas de escolha. O histórico continua, e você pode reativar.</p><Afetados session={session} tipo="lugar" id={registro}/>
      {(prende||d.agentes.length>0)&&<Escolha nome="destino" rotulo="Para onde vai o que está aqui" opcoes={[...(opcoes?.lugares||[]).filter(l=>l.tipo===d.tipo&&l.id!==registro),...(prende?[]:[{id:'fabrica',nome:'Fábrica inteira, sem setor'}])]} vazio={`Não há outro lugar do tipo ${d.tipo_nome}. Crie um antes de inativar.`}/>}</Dialog>}
    {janela==='reativar'&&<Dialog title={`Reativar ${d.nome}?`} confirm="Reativar" close={()=>abre('')} run={async()=>{await api('restore',{id:registro,versao:d.versao});await depois('Lugar reativado.')}}><p>Ele volta às listas de escolha, com o mesmo responsável. As demandas que passaram para outro lugar continuam lá.</p></Dialog>}</>
}
const Escolha=({nome,rotulo,opcoes,vazio})=><div className="campo"><label htmlFor={'jan-'+nome}>{rotulo}</label>{opcoes?opcoes.length?<Selecao id={'jan-'+nome} name={nome} required defaultValue=""><option value="">Selecione</option>{opcoes.map(o=><option key={o.id} value={o.id}>{o.nome}{o.sobre?' · '+o.sobre:''}</option>)}</Selecao>:<p className="sem-opcao">{vazio||'Não há opções cadastradas.'}</p>:<Caixa id={'jan-'+nome} name={nome} required/>}</div>
const Impacto=({d})=><p>{d.abaixo.length||d.pendencias.length?`Hoje há ${d.abaixo.length} lugar(es) logo abaixo e ${d.pendencias.length} demanda(s) aberta(s) aqui.`:'Nada depende deste lugar agora.'}</p>
function Vinculos({d,grava,abre}){return <>
  <h3>Lugares logo abaixo</h3>{d.abaixo.length?<ul className="ligados">{d.abaixo.map(x=><li key={x.id}><Elo para={comRegistro(x.id)}>{x.nome}</Elo><small>{x.tipo} · {x.responsavel}</small></li>)}</ul>:<p>Nenhum.</p>}
  <h3>Agentes que trabalham aqui</h3>{d.agentes.length?<ul className="ligados">{d.agentes.map(x=><li key={x.id}><Elo para={rotaDe('Pessoas e agentes',x.id)}>{x.nome}</Elo><small>{x.funcao} · {x.situacao}</small></li>)}</ul>:<p>Nenhum.</p>}
  <h3>Demandas abertas</h3><p>{d.pendencias.length?d.pendencias.map((c,i)=><React.Fragment key={c}>{i>0&&', '}<Elo para={rotaDe('Demandas',c)}>{c}</Elo></React.Fragment>):'Nenhuma.'}</p>
  <h3>Pessoas e equipes ligadas</h3>{d.vinculos.length?<ul className="ligados">{d.vinculos.map(x=><li key={x.id}><span>{x.funcao} · {x.pessoa||x.equipe}</span><small>{x.escopo} · de {dia(x.inicio)} {x.fim?'até '+dia(x.fim):'sem data de fim'}</small></li>)}</ul>:<p>Nenhuma.</p>}
  {grava&&<Botao type="button" onClick={()=>abre('vincular')}>Incluir vínculo</Botao>}</>}
function Vincular({d,opcoes,pessoas,close,run}){
  const [f,muda]=useState('Membro'),equipes=(opcoes?.lugares||[]).filter(l=>l.tipo==='Equipe'&&l.id!==d.id)
  return <Dialog title={`Incluir vínculo em ${d.nome}`} confirm="Incluir" close={close} run={run}><div className="campo"><label htmlFor="jan-funcao">Papel</label><Selecao id="jan-funcao" name="funcao" value={f} onChange={e=>muda(e.target.value)}>{['Membro','Líder','Orquestrador',...(d.tipo==='Equipe'?['Delegação']:[])].map(x=><option key={x}>{x}</option>)}</Selecao></div>
    {f==='Delegação'?<Escolha nome="equipe" rotulo="Equipe que recebe" opcoes={equipes} vazio="Não há outra equipe."/>:<Escolha nome="pessoa" rotulo="Pessoa" opcoes={pessoas}/>}
    <Escolha nome="escopo" rotulo="Assunto de que cuida"/><div className="campo"><label htmlFor="jan-inicio">Início</label><Caixa id="jan-inicio" name="inicio" type="date" required defaultValue={hoje()}/></div><div className="campo"><label htmlFor="jan-fim">Fim (opcional)</label><Caixa id="jan-fim" name="fim" type="date"/></div></Dialog>
}

// Responder pelo lugar não abre telas. Se faltar o perfil, um administrador concede daqui.
function Alcance({api,registro,feito}){
  const [a,set]=useState(null),[erro,fail]=useState(''),[on,abre]=useState(false),ler=()=>api('alcance',{id:registro}).then(set).catch(()=>{})
  useEffect(()=>{ler()},[registro])
  if(!a||a.tem)return null
  return <section role="note" className="atencao"><h3>{a.pessoa} ainda não vê este lugar</h3><p>Ser responsável não abre telas. Falta o perfil {a.perfil}{a.pode?'.':'. Peça a um administrador.'}</p>{erro&&<p role="alert" className="erro">{erro}</p>}
    {a.pode&&<Botao type="button" onClick={()=>abre(true)}>Conceder o perfil</Botao>}
    {on&&<Dialog title={`Conceder ${a.perfil} a ${a.pessoa}?`} confirm="Conceder" close={()=>abre(false)} run={async()=>{await api('conceder',{id:registro}).catch(e=>{fail(e.message);throw e});await ler();feito()}}><p>O perfil vale só para este lugar e o que está abaixo dele. Os perfis que a pessoa já tem continuam.</p></Dialog>}</section>
}
// Um nível por vez. A lista encadeada já é lida como árvore por leitor de tela, e cada botão diz se está aberto.
function Arvore({api,registro,alterna,recebeu}){
  return <section className="lista-padrao arvore" aria-label="lugares em árvore">{alterna}<Ramo {...{api,registro,recebeu}} pai="" aberto/></section>
}
function Ramo({api,registro,recebeu,pai}){
  const [d,set]=useState(null),[erro,fail]=useState(''),[abertos,abre]=useState([])
  const ler=n=>api('arvore',{...(pai?{pai}:{}),pagina:n}).then(r=>{set(x=>n>1?{...r,itens:[...x.itens,...r.itens]}:r);fail('');recebeu?.(r);if(!pai&&n===1)abre(r.itens.filter(x=>x.abaixo).slice(0,5).map(x=>x.id))}).catch(e=>fail(e.message))
  useEffect(()=>{ler(1)},[pai])
  if(!d)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  if(!d.itens.length)return <Estado titulo="Nenhum lugar cadastrado" texto="Comece pelo escritório. Depois crie os setores dentro dele."/>
  return <><ul>{d.itens.map(x=>{const on=abertos.includes(x.id);return <li key={x.id}><div data-aberto={x.id===registro||undefined}>{x.abaixo>0?<button type="button" className="abre-ramo" aria-expanded={on} aria-label={(on?'Recolher ':'Abrir ')+x.nome} onClick={()=>abre(on?abertos.filter(k=>k!==x.id):[...abertos,x.id])}><span aria-hidden="true">{on?'−':'+'}</span></button>:<i aria-hidden="true"/>}
      <span><Elo para={comRegistro(x.id)} aria-current={x.id===registro?'true':undefined}>{x.nome}</Elo><small>{x.tipo} · {x.responsavel}{x.sem_acesso?' · sem acesso':''}{x.agentes>0?` · ${x.agentes} agente(s)`:''}</small></span></div>{on&&<Ramo {...{api,registro}} pai={x.id}/>}</li>})}</ul>
    {d.mais&&<Botao type="button" onClick={()=>ler(d.pagina+1)}>Mostrar mais de {d.total}</Botao>}{erro&&<p role="alert">{erro}</p>}</>
}
