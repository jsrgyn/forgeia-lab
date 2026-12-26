import React,{useEffect,useState} from 'react'
import {chama} from './chamada.js'
import {ir,comRegistro} from './rotas.js'
import {rotaDe} from './telas.js'
import {allowed} from './permissao.js'
import {Acoes} from './Acoes.jsx'
import {Dados,Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{Historico,useRegistro} from './Ficha.jsx'
import Elo from './Elo.jsx'
import {Afetados,Antes,Vindo,voltar} from './Dependencias.jsx'

const SITUACAO=['Ativo','Inativo']
const FATO={create:'Criado',edit:'Dados alterados',move:'Mudou de lugar',link:'Vínculo incluído',archive:'Inativado',restore:'Reativado',allocate:'Demanda alocada'}
const dia=v=>v?v.split('-').reverse().join('/'):''

export default function Estrutura({session,registro,consulta}){
  const api=(op,args)=>chama(session,'Estrutura',op,args)
  const [opcoes,setOpcoes]=useState(null),[pode,setPode]=useState(null),[vez,recarrega]=useState(0),[janela,abre]=useState('')
  const novo=registro==='novo',r=useRegistro(id=>api('ver',{id}),novo?'':registro),d=r.dado
  const buscaOpcoes=()=>api('opcoes').then(setOpcoes).catch(()=>{})
  useEffect(()=>{buscaOpcoes()},[vez])
  const grava=pode?allowed(pode,'create'):false,feito=t=>{avisar(t);recarrega(n=>n+1)}
  const superiores=t=>{const ok=opcoes?.tipos.find(x=>x.id===t)?.superiores||[];return (opcoes?.lugares||[]).filter(l=>ok.includes(l.tipo)&&l.id!==registro).map(l=>({...l,sobre:l.tipo}))}
  const pessoas=(opcoes?.pessoas||[]).map(p=>({id:p.id,nome:p.nome}))
  const deles={nome:'name',responsavel:'owner'}
  // A API antiga usa nomes em inglês: a troca fica aqui, e o erro volta no campo certo.
  const manda=(op,args)=>api(op,args).catch(e=>{e.fields=Object.fromEntries(Object.entries(e.fields||{}).map(([k,v])=>[Object.keys(deles).find(x=>deles[x]===k)||k,v]));throw e})
  const campos=[{nome:'nome',rotulo:'Nome',obrigatorio:true,max:150,ajuda:'Como as pessoas chamam este lugar.'},{nome:'responsavel',rotulo:'Responsável',obrigatorio:true,opcoes:pessoas,ajuda:'Quem responde por ele. Só aparecem pessoas ativas da fábrica.',semOpcao:'Nenhuma pessoa ativa nesta fábrica.'}]
  const base=consulta.de&&novo?opcoes?.lugares.find(l=>l.id===consulta.de):null
  const lista=<Lista nome={['lugar','lugares']} ler={p=>api('lista',p).then(x=>{setPode(x.permissao);return x})} aberto={registro} vez={vez} busca="Buscar por nome" padrao={{situacao:'Ativo',ordem:'nome'}}
    colunas={[{chave:'nome',nome:'Nome',ordem:true},{chave:'tipo',nome:'Tipo',ordem:true},{chave:'superior',nome:'Fica em',ordem:true},{chave:'responsavel_nome',nome:'Responsável'},{chave:'pendencias',nome:'Demandas abertas',ordem:true},{chave:'situacao',nome:'Situação',ordem:true}]}
    filtros={[{chave:'tipo',nome:'Tipo',opcoes:(opcoes?.tipos||[]).map(t=>t.id)},{chave:'responsavel',nome:'Responsável',opcoes:pessoas},{chave:'situacao',nome:'Situação',opcoes:SITUACAO,todos:'Todas'}]}
    vazio={{titulo:'Nenhum lugar cadastrado',texto:'Comece pelo escritório. Depois crie os setores dentro dele.'}}/>
  // Sem escritório ainda, o primeiro lugar a criar é ele.
  const tipo=base?.tipo||(['Unidade','Setor'].includes(consulta.tipo)?consulta.tipo:opcoes?.lugares.some(l=>l.tipo==='Unidade')?'Setor':'Unidade'),titulo=base?'Duplicar '+base.nome:{Unidade:'Novo escritório',Setor:'Novo setor'}[consulta.tipo]||'Novo lugar'
  const fecha=()=>{voltar(session)||ir(comRegistro())}
  let painel=null
  if(novo)painel=<article className="registro" aria-label="Novo lugar"><Vindo session={session}/><Antes key={tipo} {...{session,titulo}} cadastro={tipo==='Setor'?'setor':'escritorio'} fechar={fecha}>{({valores,atalho})=>!opcoes?<Estado tipo="carregando"/>:<Formulario titulo={titulo} botao="Criar" fechar={fecha} rascunho={valores}
      inicial={{tipo,superior:'',nome:base?base.nome+' (cópia)':'',responsavel:''}} grupos={[{titulo:'Identificação',campos:[{nome:'tipo',rotulo:'Tipo',obrigatorio:true,opcoes:opcoes.tipos.map(t=>t.id),puxa:()=>({superior:''}),ajuda:'Unidade é o escritório. Setores ficam em unidades; áreas, em setores; equipes, em áreas ou setores.'},campos[0]]},
        {titulo:'Onde fica e quem responde',campos:[{nome:'superior',rotulo:'Fica em',obrigatorio:true,se:v=>v.tipo!=='Unidade',opcoes:v=>superiores(v.tipo),ajuda:'O lugar que está acima deste.',semOpcao:'Falta criar o lugar que fica acima deste.',extra:atalho('escritorio','superior','Criar outro escritório','Estrutura','tipo=Unidade')},{...campos[1],extra:atalho('responsavel','responsavel','Criar outro usuário','Usuários')}]}]}
      salvar={(v,_,chave)=>manda('create',{kind:v.tipo,name:v.nome,owner:v.responsavel,parent:v.superior||'',chave})} depois={(x,v)=>{feito('Lugar criado.');return voltar(session,v.tipo==='Unidade'?'escritorio':'setor',{id:x.id,nome:v.nome})||ir(comRegistro(x.id,rotaDe('Estrutura')),{forcar:true})}}/>}</Antes></article>
  else if(registro)painel=<Ficha {...r} titulo={d?.nome} resumo={d&&d.tipo+(d.superior_nome?' em '+d.superior_nome:'')} situacao={d?.situacao}
      acoes={grava&&d?[{nome:'Duplicar',fazer:()=>ir(comRegistro('novo',rotaDe('Estrutura')+'?de='+registro))},{nome:'Mudar de lugar',some:d.situacao!=='Ativo'||!d.superior,fazer:()=>abre('mover')},{nome:'Inativar',some:d.situacao!=='Ativo',fazer:()=>abre('inativar')},{nome:'Reativar',principal:true,some:d.situacao==='Ativo',fazer:()=>abre('reativar')}]:[]}
      abas={d?{dados:{nome:'Dados',mostra:()=>grava&&d.situacao==='Ativo'&&opcoes?<Formulario key={d.versao} inicial={{nome:d.nome,responsavel:d.responsavel}} versao={d.versao} grupos={[{campos}]} botao="Salvar alterações" reler={async()=>{const x=await api('ver',{id:registro});return {valores:{nome:x.nome,responsavel:x.responsavel},versao:x.versao}}}
            salvar={(v,versao)=>manda('edit',{id:registro,name:v.nome,owner:v.responsavel,versao})} depois={()=>{feito('Alterações salvas.');return r.reler()}}/>:<Dados itens={[['Nome',d.nome],['Tipo',d.tipo],['Fica em',d.superior_nome],['Responsável',d.responsavel_nome]]}/>},
        vinculos:{nome:'Vínculos',mostra:()=><Vinculos {...{d,grava:grava&&d.situacao==='Ativo',abre}}/>},historico:{nome:'Histórico',mostra:()=><Historico key={d.versao} ler={p=>api('historico',{...p,registro})} frase={x=>FATO[x.action]}/>}}:{}}/>
  const depois=async t=>{feito(t);await r.reler();}
  return <><Acoes>{grava&&<><button type="button" onClick={()=>abre('alocar')}>Alocar demanda</button><button type="button" className="principal" onClick={()=>ir(comRegistro('novo'))}>Novo lugar</button></>}</Acoes>
    <Quadro lista={lista} registro={painel}/>
    {janela==='alocar'&&<Dialog title="Alocar demanda" confirm="Alocar" close={()=>abre('')} run={async v=>{await api('allocate',{name:v.codigo,target:v.lugar});feito('Demanda alocada.')}}><p>Leva a demanda ao lugar que cuida dela. Quem tem alcance limitado só vê as demandas do seu lugar.</p>
      <Escolha nome="codigo" rotulo="Código da demanda"/><Escolha nome="lugar" rotulo="Lugar" opcoes={(opcoes?.lugares||[]).map(l=>({id:l.id,nome:l.tipo+' · '+l.nome}))}/></Dialog>}
    {janela==='mover'&&<Dialog title={`Mudar ${d.nome} de lugar?`} confirm="Mudar de lugar" close={()=>abre('')} run={async v=>{await api('move',{id:registro,parent:v.superior,versao:d.versao});await depois('Lugar mudado.')}}><Impacto d={d}/><p>Quem tem alcance no lugar atual pode deixar de ver este item. Tudo o que está abaixo vai junto.</p>
      <Escolha nome="superior" rotulo="Novo lugar" opcoes={superiores(d.tipo).filter(l=>l.id!==d.superior)}/></Dialog>}
    {janela==='vincular'&&<Vincular {...{d,opcoes,pessoas}} close={()=>abre('')} run={async v=>{await api('link',{id:registro,versao:d.versao,duty:v.funcao,owner:v.pessoa||'',target:v.equipe||'',scope:v.escopo,since:v.inicio,...(v.fim?{until:v.fim}:{})});await depois('Vínculo incluído.')}}/>}
    {janela==='inativar'&&<Dialog title={`Inativar ${d.nome}?`} confirm="Inativar" danger close={()=>abre('')} run={async v=>{await api('archive',{id:registro,target:v.destino||'',versao:d.versao});await depois('Lugar inativado.')}}><p>Ele sai das listas de escolha. O histórico continua, e você pode reativar.</p><Afetados session={session} tipo="lugar" id={registro}/>
      {d.abaixo.length===0&&(d.pendencias.length>0||d.padrao)&&<Escolha nome="destino" rotulo="Para onde vão as demandas" opcoes={(opcoes?.lugares||[]).filter(l=>l.tipo===d.tipo&&l.id!==registro)} vazio={`Não há outro lugar do tipo ${d.tipo}. Crie um antes de inativar.`}/>}</Dialog>}
    {janela==='reativar'&&<Dialog title={`Reativar ${d.nome}?`} confirm="Reativar" close={()=>abre('')} run={async()=>{await api('restore',{id:registro,versao:d.versao});await depois('Lugar reativado.')}}><p>Ele volta às listas de escolha, com o mesmo responsável. As demandas que passaram para outro lugar continuam lá.</p></Dialog>}</>
}
const Escolha=({nome,rotulo,opcoes,vazio})=><div className="campo"><label htmlFor={'jan-'+nome}>{rotulo}</label>{opcoes?opcoes.length?<select id={'jan-'+nome} name={nome} required defaultValue=""><option value="">Selecione</option>{opcoes.map(o=><option key={o.id} value={o.id}>{o.nome}{o.sobre?' · '+o.sobre:''}</option>)}</select>:<p className="sem-opcao">{vazio||'Não há opções cadastradas.'}</p>:<input id={'jan-'+nome} name={nome} required/>}</div>
const Impacto=({d})=><p>{d.abaixo.length||d.pendencias.length?`Hoje há ${d.abaixo.length} lugar(es) logo abaixo e ${d.pendencias.length} demanda(s) aberta(s) aqui.`:'Nada depende deste lugar agora.'}{d.abaixo.length>0&&' Lugares abaixo precisam mudar de lugar antes de inativar.'}</p>
function Vinculos({d,grava,abre}){return <>
  <h3>Lugares logo abaixo</h3>{d.abaixo.length?<ul className="ligados">{d.abaixo.map(x=><li key={x.id}><Elo para={comRegistro(x.id)}>{x.nome}</Elo><small>{x.tipo} · {x.responsavel}</small></li>)}</ul>:<p>Nenhum.</p>}
  <h3>Demandas abertas</h3><p>{d.pendencias.length?d.pendencias.map((c,i)=><React.Fragment key={c}>{i>0&&', '}<Elo para={rotaDe('Demandas',c)}>{c}</Elo></React.Fragment>):'Nenhuma.'}</p>
  <h3>Pessoas e equipes ligadas</h3>{d.vinculos.length?<ul className="ligados">{d.vinculos.map(x=><li key={x.id}><span>{x.funcao} · {x.pessoa||x.equipe}</span><small>{x.escopo} · de {dia(x.inicio)} {x.fim?'até '+dia(x.fim):'sem data de fim'}</small></li>)}</ul>:<p>Nenhuma.</p>}
  {grava&&<button type="button" onClick={()=>abre('vincular')}>Incluir vínculo</button>}</>}
function Vincular({d,opcoes,pessoas,close,run}){
  const [f,muda]=useState('Membro'),equipes=(opcoes?.lugares||[]).filter(l=>l.tipo==='Equipe'&&l.id!==d.id)
  return <Dialog title={`Incluir vínculo em ${d.nome}`} confirm="Incluir" close={close} run={run}><div className="campo"><label htmlFor="jan-funcao">Papel</label><select id="jan-funcao" name="funcao" value={f} onChange={e=>muda(e.target.value)}>{['Membro','Líder','Orquestrador',...(d.tipo==='Equipe'?['Delegação']:[])].map(x=><option key={x}>{x}</option>)}</select></div>
    {f==='Delegação'?<Escolha nome="equipe" rotulo="Equipe que recebe" opcoes={equipes} vazio="Não há outra equipe."/>:<Escolha nome="pessoa" rotulo="Pessoa" opcoes={pessoas}/>}
    <Escolha nome="escopo" rotulo="Assunto de que cuida"/><div className="campo"><label htmlFor="jan-inicio">Início</label><input id="jan-inicio" name="inicio" type="date" required defaultValue={new Date().toLocaleDateString('sv-SE')}/></div><div className="campo"><label htmlFor="jan-fim">Fim (opcional)</label><input id="jan-fim" name="fim" type="date"/></div></Dialog>
}
