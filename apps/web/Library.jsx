// Ferramentas: o que cada uma faz, o efeito, o risco, quem pode usar e a credencial, sempre por referência ao cofre.
import React,{useEffect,useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {chama} from './chamada.js'
import {ir,comRegistro} from './rotas.js'
import {rotaDe} from './telas.js'
import {allowed} from './permissao.js'
import {Acoes} from './Acoes.jsx'
import {Dados,Detalhes,Estado,Valor} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{Historico,useRegistro,doHistorico} from './Ficha.jsx'
import Elo from './Elo.jsx'
import Autoria from './Autoria.jsx'
import {Antes,Vindo,voltar} from './Dependencias.jsx'

const FATO={draft:'Rascunho criado',validate:'Conferida',review:'Revisada',publish:'Publicada',suspend:'Suspensa',deprecate:'Marcada como antiga',clone:'Copiada',rotate:'Credencial vinculada',revoke:'Revogada',run:'Executada',responsavel:'Responsável trocado'}
const TIPO={Ferramentas:'Ferramenta',Integrações:'Integração',Regras:'Condição',Documentos:'Referência a documento',Capacidades:'Referência a capacidade'}
const EFEITO={Lê:'Só lê. Não muda nada.',Grava:'Grava dentro da plataforma.','Envia para fora':'Manda dados a outro sistema.'}
const FAZ={validate:['Conferir','Confere a peça, a credencial e a dependência. Nada é executado.','Conferida. Falta outra pessoa revisar.'],review:['Aprovar revisão','Você confirma que leu o que ela faz, o efeito e o risco.','Revisada. Falta publicar.'],publish:['Publicar','Os agentes que podem usar passam a ter acesso.','Ferramenta publicada.'],suspend:['Suspender','Ninguém novo pode usar. Quem já usa continua.','Ferramenta suspensa.'],deprecate:['Marcar como antiga','Fica o aviso para preferir a versão nova.','Marcada como antiga.'],
  clone:['Nova versão','Nasce um rascunho igual, sem a credencial.','Rascunho da nova versão criado.'],rotate:['Vincular credencial','Cria uma referência nova no cofre. A anterior deixa de valer. O segredo nunca aparece na tela.','Credencial vinculada por referência.'],revoke:['Revogar','Quem usa perde o acesso agora. Não dá para desfazer.','Ferramenta revogada.']}
const PASSO={Rascunho:'validate',Validado:'review',Revisado:'publish'}
const grupos=o=>[{campos:[{nome:'tab',rotulo:'Tipo',obrigatorio:true,opcoes:o.tipos.map(id=>({id,nome:TIPO[id]})),puxa:t=>({adapter:o.pecas[t]?.length===1?o.pecas[t][0].id:''})},{nome:'adapter',rotulo:'O que ela executa',obrigatorio:true,opcoes:v=>o.pecas[v.tab]||[],ajuda:'A peça pronta da plataforma que faz o trabalho.'},{nome:'name',rotulo:'Nome',obrigatorio:true,min:2,max:70},
      {nome:'about',rotulo:'O que faz, em suas palavras',tipo:'longo',linhas:2,max:300,ajuda:'Quem escolhe a ferramenta lê este texto.'},{nome:'functions',rotulo:'Quem pode usar',tipo:'varios',opcoes:o.funcoes,ajuda:'Funções dos agentes. Sem marcar nenhuma, todos podem.'},{nome:'responsavel',rotulo:'Responsável',opcoes:o.pessoas.map(p=>({...p,sobre:p.funcao})),vazio:'Eu mesmo'},
      {nome:'comparison',rotulo:'Comparação',obrigatorio:true,opcoes:['mínimo','máximo','igual'],se:v=>v.tab==='Regras'},{nome:'threshold',rotulo:'Prioridade',tipo:'numero',de:0,ate:10,obrigatorio:true,se:v=>v.tab==='Regras',ajuda:'De 0 a 10.'}]},
    {titulo:'Avançado',avancado:true,campos:[{nome:'dependency',rotulo:'Depende de',opcoes:o.publicados,semOpcao:'Nada publicado para escolher.',ajuda:'Outro item que precisa estar publicado para este funcionar.'}]}]
export default function Library({session,registro}){
  const api=(op,args)=>chama(session,'Biblioteca',op,args),novo=registro==='novo'
  const [pode,setPode]=useState(null),[o,setO]=useState(null),[vez,recarrega]=useState(0),[janela,abre]=useState('')
  const r=useRegistro(id=>api('ver',{id}),novo?'':registro),d=r.dado,grava=pode?allowed(pode,'draft'):false
  useEffect(()=>{api('opcoes').then(setO).catch(()=>{})},[vez]);useEffect(()=>abre(''),[registro])
  const fecha=()=>{voltar(session)||ir(comRegistro())},feito=async t=>{avisar(t);recarrega(n=>n+1);await r.reler()}
  const lista=<Lista nome={['ferramenta','ferramentas']} ler={p=>api('lista',p).then(x=>{setPode(x.permissao);return x})} aberto={registro} vez={vez} busca="Buscar por nome" padrao={{ordem:'nome'}} topo={()=>pode&&!pode.gravar&&<p>Seu perfil só consulta este módulo.</p>}
    colunas={[{chave:'nome',nome:'Nome',ordem:true,abaixo:x=>`v${x.versao} · ${x.peca}`},{chave:'tipo',nome:'Tipo',ordem:true,mostra:x=>TIPO[x.tipo]},{chave:'efeito',nome:'Efeito',ordem:true},{chave:'risco',nome:'Risco',ordem:true},{chave:'usa',nome:'Quem pode usar'},{chave:'responsavel_nome',nome:'Responsável'},{chave:'situacao',nome:'Situação',ordem:true}]}
    filtros={[{chave:'tipo',nome:'Tipo',opcoes:Object.entries(TIPO).map(([id,nome])=>({id,nome}))},{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'efeito',nome:'Efeito'}]} vazio={{titulo:'Nenhuma ferramenta',texto:'Ferramenta é uma ação que o agente pode executar. Cadastre, peça a revisão de outra pessoa e publique.'}}/>
  let painel=null
  if(novo)painel=<article className="registro" aria-label="Nova ferramenta"><Vindo session={session}/><Antes session={session} cadastro="ferramenta" titulo="Nova ferramenta" fechar={fecha}>{({valores})=>!o?<Estado tipo="carregando"/>:<Formulario titulo="Nova ferramenta" botao="Salvar rascunho" fechar={fecha} grupos={grupos(o)} inicial={{tab:'Ferramentas',adapter:'',name:'',about:'',functions:[],responsavel:'',comparison:'mínimo',threshold:1,dependency:''}} rascunho={valores}
      salvar={(v,_,chave)=>api('draft',{tab:v.tab,adapter:v.adapter,name:v.name,about:v.about||'',functions:v.functions||[],responsavel:v.responsavel||'',dependency:v.dependency||'',...(v.tab==='Regras'?{comparison:v.comparison,threshold:String(v.threshold)}:{}),chave})} depois={x=>{avisar('Rascunho salvo. Confira e peça a revisão de outra pessoa.');recarrega(n=>n+1);return ir(comRegistro(x.id),{forcar:true})}}>{v=>{const p=(o.pecas[v.tab]||[]).find(x=>x.id===v.adapter);return p&&<p role="note" className="ajuda">{p.sobre} Efeito: {EFEITO[p.efeito]}</p>}}</Formulario>}</Antes></article>
  else if(registro){
    const s=d?.situacao,liga=d?.tipo==='Integrações',passo=PASSO[s],ato=(op,mais={})=>({nome:op==='rotate'&&d.credencial?'Trocar credencial':FAZ[op][0],fazer:()=>abre(op),...mais})
    painel=<Ficha {...r} resumido={d&&{ultimas:doHistorico(p=>api('historico',{...p,registro}),x=>FATO[x.action])}} titulo={d?.nome} resumo={d&&`${TIPO[d.tipo]} · versão ${d.numero}`} situacao={s} acoes={d?[...(passo&&(passo==='review'||grava)?[ato(passo,{principal:true,motivo:passo==='review'&&d.nao_revisa?d.nao_revisa:passo==='validate'&&liga&&!d.credencial?'vincule a credencial primeiro.':''})]:[]),...(grava?[ato('rotate',{some:!liga||!['Rascunho','Publicado'].includes(s)}),ato('suspend',{some:s!=='Publicado'}),ato('deprecate',{some:s!=='Publicado'}),ato('clone'),ato('revoke',{some:s==='Revogado'})]:[])]:[]}
      abas={d?{dados:{nome:'O que faz',mostra:()=><><p>{d.sobre}</p><Dados itens={[['Efeito',`${d.efeito}. ${EFEITO[d.efeito]}`],['Risco',d.risco],['Quem pode usar',d.funcoes.join(', ')||'Todos os agentes'],['Permissão que a pessoa precisa',d.exige],['Credencial',!liga?'Não usa':d.credencial?'Vinculada por referência ao cofre':'Falta vincular'],['Recebe',d.recebe],['Entrega',d.entrega],['Exemplo',d.exemplo],['Aceita quando a prioridade é',d.regra],['Depende de',d.depende],['Revisada por',d.revisor],['Limites',d.limite]]}/><Autoria session={session} tipo="Ferramentas" id={registro} mudou={()=>feito('Responsável trocado.')}/><Detalhes itens={{Identificador:d.id,'Referência no cofre':d.referencia,'Impressão (SHA-256)':d.impressao,Destino:d.destino,'Classe dos dados':d.classe}}/></>},
        testar:{nome:'Testar',mostra:()=><Testar {...{api,d}}/>},usa:{nome:'Quem usa',mostra:()=><><h3>Agentes</h3>{d.agentes.length?<ul className="ligados">{d.agentes.map(x=><li key={x.id}><Elo para={rotaDe('Pessoas e agentes',x.id)}>{x.nome}</Elo></li>)}</ul>:<p>Nenhum agente. Escolha a ferramenta no cadastro do agente.</p>}<h3>Itens que dependem dela</h3>{d.dependentes.length?<ul className="ligados">{d.dependentes.map(x=><li key={x.id}><Elo para={comRegistro(x.id)}>{x.nome}</Elo></li>)}</ul>:<p>Nenhum.</p>}</>},
        historico:{nome:'Histórico',mostra:()=><Historico key={d.versao} ler={p=>api('historico',{...p,registro})} frase={x=>FATO[x.action]}/>}}:{}}/>
  }
  const [nome,texto,ok]=FAZ[janela]||[]
  return <><Acoes>{grava&&<Botao type="button" className="principal" onClick={()=>ir(comRegistro('novo'))}>Nova ferramenta</Botao>}</Acoes><Quadro lista={lista} registro={painel}/>
    {nome&&d&&<Dialog title={`${nome}: ${d.nome}?`} confirm={nome} danger={['revoke','suspend'].includes(janela)} close={()=>abre('')} run={async()=>{const x=await api(janela,{id:registro,versao:d.versao});if(janela==='clone'){avisar(ok);recarrega(n=>n+1);await ir(comRegistro(x.id),{forcar:true});return}if(janela==='publish'&&voltar(session,'ferramenta',{id:registro,nome:d.nome})){avisar(ok);return}await feito(ok)}}><p>{texto}</p>{janela==='revoke'&&d.agentes.length>0&&<p>Agentes que perdem o acesso: {d.agentes.map(a=>a.nome).join(', ')}.</p>}</Dialog>}</>
}
function Testar({api,d}){
  const [r,show]=useState(null)
  if(d.situacao!=='Publicado')return <p>Só dá para testar depois de publicar.</p>
  return <><Formulario botao="Executar" inicial={{value:''}} grupos={[{campos:[{nome:'value',rotulo:'O que enviar',max:80,ajuda:`Recebe ${d.recebe}. Exemplo: ${d.exemplo}`}]}]} salvar={v=>api('run',{id:d.id,versao:d.versao,value:v.value||''})} depois={show}/>{r&&<section aria-label="Resultado da execução"><h3>Resultado</h3><Valor v={r}/></section>}</>
}
