// Cadastro de agentes: lista, ficha e formulário. Os trabalhos em andamento passam a outro agente antes de parar um.
import React,{useEffect,useState} from 'react'
import {chama} from './chamada.js'
import {ir,comRegistro} from './rotas.js'
import {rotaDe} from './telas.js'
import {allowed} from './permissao.js'
import {Acoes} from './Acoes.jsx'
import {Dados,Detalhes,Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{Historico,useRegistro} from './Ficha.jsx'
import Elo from './Elo.jsx'
import {Quem} from './Ligacoes.jsx'
import {Afetados,Antes,Vindo,voltar} from './Dependencias.jsx'

const FATO={create:'Cadastrado',edit:'Dados alterados',place:'Mudou de setor',validate:'Conferido',activate:'Ativado',pause:'Pausado',drain:'Parou de receber trabalho',transfer:'Trabalhos passados',disable:'Inativado'}
const DE={nome:'name',funcao:'function',nivel:'level',responsavel:'human',superior:'superior',turno:'shift',capacidade:'capacity',prioridade:'priority',habilidades:'skills',ferramenta:'tool',limites:'limits',documentos:'documents',repositorio:'repo',lugar:'node'}
const VAZIO={nome:'',funcao:'Analista',nivel:'Executor',responsavel:'',superior:'',turno:'Integral',capacidade:12,prioridade:1,habilidades:'Análise local',ferramenta:'',limites:'Sem implantação',documentos:'DNA',repositorio:'',lugar:'',ativar:true}
const SOBRE={Executor:'Faz o trabalho e entrega.',Líder:'Revisa e distribui o trabalho dos executores.',Orquestrador:'Divide o trabalho entre setores e líderes.'}
const PARA={Pausar:['pause','Ele para agora e pode voltar depois.'],Drenar:['drain','Ele termina o que está fazendo e não recebe trabalho novo.'],Inativar:['disable','Ele sai do trabalho e perde a credencial de serviço. Para voltar, precisa ser conferido de novo.'],'Passar trabalhos':['transfer','Os trabalhos em andamento passam a outro agente. Ele continua ativo.']}

function grupos(o,atalho,novo){
  const chefes=v=>o.chefes.filter(c=>o.niveis.indexOf(c.nivel)>o.niveis.indexOf(v.nivel)).map(c=>({...c,sobre:c.nivel}))
  return [{titulo:'Identificação',campos:[{nome:'nome',rotulo:'Nome',obrigatorio:true,max:50,confere:v=>/^[a-zA-ZÀ-ÿ0-9 -]{2,50}$/.test(v.trim())?'':'Use de 2 a 50 letras, números, espaço ou hífen'},
      {nome:'nivel',rotulo:'Nível',obrigatorio:true,opcoes:o.niveis.map(n=>({id:n,nome:n,sobre:SOBRE[n]})),puxa:()=>({superior:''}),ajuda:'O papel dele na equipe.'},{nome:'funcao',rotulo:'Função',obrigatorio:true,opcoes:o.funcoes.map(f=>({id:f.id,nome:f.nome,sobre:f.setor})),ajuda:'O tipo de trabalho que ele prepara.'}]},
    {titulo:'Onde trabalha e quem responde',campos:[{nome:'lugar',rotulo:'Setor',obrigatorio:true,opcoes:o.lugares.map(l=>({...l,sobre:l.tipo})),ajuda:'Onde ele trabalha. Define também quem o vê, para quem tem alcance limitado.',extra:atalho?.('setor','lugar','Criar outro setor','Estrutura','tipo=Setor')},
      {nome:'superior',rotulo:'Orquestrador ou líder',obrigatorio:true,se:v=>v.nivel!=='Orquestrador',opcoes:chefes,semOpcao:'Nenhum orquestrador ativo que você possa ver.',ajuda:'Quem divide o trabalho e recebe o que ele entrega.',extra:atalho?.('orquestrador','superior','Criar outro orquestrador','Pessoas e agentes','nivel=Orquestrador')},
      {nome:'responsavel',rotulo:'Responsável',obrigatorio:true,opcoes:o.pessoas.map(p=>({...p,sobre:p.funcao})),ajuda:'A pessoa que responde pelo que ele faz.',semOpcao:'Nenhuma pessoa ativa com função no processo.',extra:atalho?.('responsavel','responsavel','Criar outro usuário','Usuários')}]},
    {titulo:'Trabalho',campos:[{nome:'habilidades',rotulo:'Habilidades',obrigatorio:true,max:100,ajuda:'O que ele sabe fazer, em poucas palavras.'},{nome:'documentos',rotulo:'Documentos que consulta',obrigatorio:true,max:100},{nome:'limites',rotulo:'O que não pode fazer',obrigatorio:true,max:100},{nome:'ferramenta',rotulo:'Ferramenta',opcoes:o.ferramentas,semOpcao:'Nenhuma ferramenta publicada. Ela é opcional: publique em Ferramentas e habilidades.'}]},
    {titulo:'Capacidade e opções avançadas',avancado:true,campos:[{nome:'turno',rotulo:'Turno',obrigatorio:true,max:100},{nome:'capacidade',rotulo:'Capacidade',tipo:'numero',obrigatorio:true,de:1,ate:100,unidade:'trabalhos',ajuda:'Quantos trabalhos ao mesmo tempo.'},{nome:'prioridade',rotulo:'Prioridade',tipo:'numero',obrigatorio:true,de:0,ate:10,ajuda:'De 0 a 10. Entre dois livres, o maior recebe primeiro.'},...(o.repositorios.length?[{nome:'repositorio',rotulo:'Repositório local',opcoes:o.repositorios,ajuda:'Só leitura, na simulação.'}]:[])]},
    ...(novo?[{campos:[{nome:'ativar',rotulo:'Já deixar ativo',tipo:'sim',largo:true,ajuda:'Confere o responsável e a ferramenta e põe para trabalhar. Desmarcado, fica como rascunho.'}]}]:[])]
}
export default function Agentes({session,registro,consulta}){
  const api=(op,args)=>chama(session,'Pessoas e agentes',op,args),novo=registro==='novo'
  const [pode,setPode]=useState(null),[o,setO]=useState(null),[vez,recarrega]=useState(0),[janela,abre]=useState(''),[edita,editar]=useState(false),[tick,setTick]=useState(0)
  const r=useRegistro(id=>api('ver',{id}),novo?'':registro),d=r.dado,grava=pode?allowed(pode,'create'):false
  useEffect(()=>{api('opcoes').then(setO).catch(()=>{})},[vez,tick]);useEffect(()=>{editar(false);abre('')},[registro])
  const nome2=Object.fromEntries(Object.entries(DE).map(([k,v])=>[v,k]))
  const manda=(op,args)=>api(op,args).catch(e=>{e.fields=Object.fromEntries(Object.entries(e.fields||{}).map(([k,v])=>[nome2[k]||k,v]));throw e})
  const corpo=v=>Object.fromEntries(Object.entries(DE).filter(([k])=>v[k]!==undefined).map(([k,n])=>[n,v[k]])),feito=async t=>{avisar(t);recarrega(n=>n+1);if(registro&&!novo)await r.reler()}
  const lista=<Lista nome={['agente','agentes']} ler={p=>api('lista',p).then(x=>{setPode(x.permissao);return x})} aberto={registro} vez={vez} busca="Buscar por nome, função ou setor" padrao={{ordem:'nome'}} topo={()=>pode&&!pode.gravar&&<p>Seu perfil só consulta este módulo.</p>}
    colunas={[{chave:'nome',nome:'Nome',ordem:true},{chave:'nivel',nome:'Nível',ordem:true},{chave:'funcao',nome:'Função',ordem:true},{chave:'setor',nome:'Setor',ordem:true},{chave:'responsavel_nome',nome:'Responsável',ordem:'responsavel'},{chave:'situacao',nome:'Situação',ordem:true}]}
    filtros={[{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'nivel',nome:'Nível'},{chave:'funcao',nome:'Função',todos:'Todas'},{chave:'lugar',nome:'Setor'},{chave:'responsavel',nome:'Responsável'}]} vazio={{titulo:'Nenhum agente cadastrado',texto:'Comece pelo orquestrador do setor. Depois cadastre os agentes que respondem a ele.'}}/>
  const nivel=consulta.nivel==='Orquestrador'?'Orquestrador':'Executor',quer=nivel==='Orquestrador'?'orquestrador':'agente',titulo=quer==='agente'?'Novo agente':'Novo orquestrador',fecha=()=>{voltar(session)||ir(comRegistro())}
  let painel=null
  if(novo)painel=<article className="registro" aria-label={titulo}><Vindo session={session}/><Antes key={quer} {...{session,titulo}} cadastro={quer} fechar={fecha}>{({atalho,valores})=>!o?<Estado tipo="carregando"/>:<Formulario titulo={titulo} botao="Cadastrar" fechar={fecha} grupos={grupos(o,atalho,true)} inicial={{...VAZIO,nivel,...(nivel==='Orquestrador'?{funcao:'Líder técnico'}:{})}} rascunho={valores}
      salvar={(v,_,chave)=>manda('create',{...corpo(v),ativar:v.ativar,chave})} depois={(x,v)=>{avisar(v.ativar?'Agente cadastrado e ativo.':'Agente cadastrado como rascunho. Ative quando estiver pronto.');recarrega(n=>n+1);return (v.ativar&&voltar(session,v.nivel==='Orquestrador'?'orquestrador':'agente',{id:x.id,nome:v.nome}))||ir(comRegistro(x.id,rotaDe('Pessoas e agentes')),{forcar:true})}}/>}</Antes></article>
  else if(registro)painel=<Ficha {...r} titulo={d?.nome} resumo={d&&`${d.nivel} · ${d.funcao}${d.setor?' em '+d.setor:''}`} situacao={d?.situacao}
      acoes={grava&&d?[{nome:'Ativar',principal:true,some:d.situacao==='Ativo',fazer:()=>abre('Ativar')},{nome:'Mudar dados',some:edita,motivo:d.situacao==='Inativo'?'':'inative o agente para mudar os dados dele.',fazer:()=>editar(true)},{nome:'Mudar de setor',fazer:()=>abre('lugar')},...Object.keys(PARA).map(n=>({nome:n,some:d.situacao==='Inativo'||n==='Passar trabalhos'&&!d.trabalhos.length,fazer:()=>abre(n)}))]:[]}
      abas={d&&!edita?{dados:{nome:'Dados',mostra:()=><><Dados itens={[['Setor',d.setor||'Fábrica inteira'],['Responde a',d.superior_nome&&<Elo para={rotaDe('Pessoas e agentes',d.superior)}>{d.superior_nome}</Elo>],['Responsável',d.responsavel_nome],['Habilidades',d.habilidades],['Documentos que consulta',d.documentos],['O que não pode fazer',d.limites],['Ferramenta',d.ferramenta_nome],['Turno',d.turno],['Capacidade',d.capacidade+' trabalhos ao mesmo tempo'],['Prioridade',d.prioridade]]}/>
            <Detalhes itens={{'Identificador':d.id,'Credencial de serviço':d.servico,'Autoria nos repositórios':d.git?.author,'Repositórios':d.git?.repositories?.join(', ')}}/></>},
        conhecimento:{nome:'Conhecimento',mostra:()=><><p className="ajuda">Bases que este agente consulta. As regras da fábrica entram sempre, sem precisar de ligação.</p><Quem session={session} agente={registro} liga={grava}/></>},
        equipe:{nome:'Equipe e trabalhos',mostra:()=><><h3>Quem responde a ele</h3>{d.equipe.length?<ul className="ligados">{d.equipe.map(x=><li key={x.id}><Elo para={rotaDe('Pessoas e agentes',x.id)}>{x.nome}</Elo><small>{x.situacao}</small></li>)}</ul>:<p>Ninguém.</p>}<h3>Trabalhos em andamento</h3>{d.trabalhos.length?<ul className="ligados">{d.trabalhos.map(x=><li key={x.id}><Elo para={rotaDe('Demandas',x.codigo)}>{x.codigo}</Elo><small>{x.estado}</small></li>)}</ul>:<p>Nenhum.</p>}</>},
        historico:{nome:'Histórico',mostra:()=><Historico key={d.versao} ler={p=>api('historico',{...p,registro})} frase={x=>FATO[x.action]}/>}}:{}}>
      {edita&&d&&o&&<Formulario key={d.versao} titulo={'Mudar dados de '+d.nome} grupos={grupos(o)} inicial={Object.fromEntries(Object.keys(DE).map(k=>[k,d[k]??'']))} versao={d.versao} botao="Salvar alterações" fechar={()=>editar(false)} reler={async()=>{const x=await api('ver',{id:registro});return {valores:Object.fromEntries(Object.keys(DE).map(k=>[k,x[k]??''])),versao:x.versao}}}
        salvar={(v,versao)=>manda('edit',{id:registro,versao,...corpo({...v,superior:v.superior||''})})} depois={async()=>{editar(false);await feito('Alterações salvas.')}}/>}</Ficha>
  const parar=PARA[janela]
  return <><Acoes>{grava&&<button type="button" className="principal" onClick={()=>ir(comRegistro('novo'))}>Novo agente</button>}</Acoes><Quadro lista={lista} registro={painel}/>
    {janela==='Ativar'&&<Dialog title={`Ativar ${d.nome}?`} confirm="Ativar" close={()=>abre('')} run={async()=>{await api('activate',{id:registro,conferir:true,versao:d.versao});await feito('Agente ativo.')}}><p>O responsável e a ferramenta são conferidos agora. Depois ele passa a receber trabalho da função {d.funcao}.</p></Dialog>}
    {janela==='lugar'&&<Dialog title={`Mudar ${d.nome} de setor?`} confirm="Mudar de setor" close={()=>abre('')} run={async v=>{await api('place',{id:registro,node:v.lugar,versao:d.versao});await feito('Setor mudado.')}}><p>Quem tem alcance só no setor atual deixa de ver este agente.</p><div className="campo"><label htmlFor="jan-lugar">Setor</label><select id="jan-lugar" name="lugar" defaultValue={d.lugar}><option value="">Fábrica inteira</option>{(o?.lugares||[]).map(l=><option key={l.id} value={l.id}>{l.nome} · {l.tipo}</option>)}</select></div></Dialog>}
    {parar&&<Dialog title={`${janela}: ${d.nome}?`} confirm={janela} danger={janela==='Inativar'} close={()=>abre('')} run={async v=>{await api(parar[0],{id:registro,target:v.destino||'',versao:d.versao});await feito(FATO[parar[0]]+'.')}}><p>{parar[1]}</p>{janela!=='Passar trabalhos'&&<Afetados {...{session}} tipo="agente" id={registro}/>}
      <div className="campo"><label htmlFor="jan-destino">Quem assume os trabalhos</label>{d.substitutos.length?<select id="jan-destino" name="destino" required={janela==='Passar trabalhos'||d.trabalhos.length>0} defaultValue=""><option value="">{d.trabalhos.length?'Selecione':'Ninguém: não há trabalho em andamento'}</option>{d.substitutos.map(x=><option key={x.id} value={x.id}>{x.nome}</option>)}</select>:<p className="sem-opcao">Não há outro agente ativo com a função {d.funcao} e o nível {d.nivel}. Cadastre um substituto antes.</p>}</div></Dialog>}</>
}
