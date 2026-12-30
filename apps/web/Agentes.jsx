// Agentes como profissionais: lista, ficha, cadastro em passos, organograma e catálogo de profissões.
// Cada passo grava o rascunho. Em quem já trabalha, o que muda o trabalho espera a próxima versão.
import React,{useEffect,useState} from 'react'
import {Avatar} from './componentes/avatar.jsx'
import {Etiqueta} from './componentes/selo.jsx'
import {Botao,Selecao} from './componentes/base.jsx'
import {chama} from './chamada.js'
import {ir,comConsulta,comRegistro,podeSair,useRota} from './rotas.js'
import {rotaDe} from './telas.js'
import {allowed} from './permissao.js'
import {Acoes} from './Acoes.jsx'
import {Dados,Detalhes,Estado,Tabela} from './Pecas.jsx'
import {baixar} from './Colecao.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Limites from './Limites.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{Historico,useRegistro,doHistorico} from './Ficha.jsx'
import Elo from './Elo.jsx'
import {Quem} from './Ligacoes.jsx'
import {Afetados,Antes,Vindo,voltar} from './Dependencias.jsx'
import {local} from './metrics.mjs'
import Configuracao,{Visao} from './Configuracao.jsx'

const AREA='Pessoas e agentes'
const FATO={create:'Cadastrado',duplicar:'Copiado de outro agente',edit:'Dados alterados',descartar:'Mudança descartada',place:'Mudou de setor',validate:'Exercício feito',activate:'Ativado',pause:'Pausado',drain:'Parou de receber trabalho',transfer:'Trabalhos passados',disable:'Inativado',migrar:'Cadastro completado','transferir responsável':'Mudou de responsável'}
const DE={nome:'name',cor:'color',profissao:'profession',nivel:'level',apresentacao:'intro',lugar:'node',turno:'shift',capacidade:'capacity',prioridade:'priority',repositorio:'repo',superior:'superior',responsavel:'human',persona:'persona',especialidades:'specialties',habilidades:'skill_ids',bases:'bases',documentos:'docs',ferramentas:'tools',motor:'engine',responsabilidades:'duties',instrucoes:'instructions',limites:'limits',autonomia:'autonomy',aprovacoes:'approvals',papel:'role',objetivo:'goal',historia:'backstory',delega:'delegates'}
// Ajustes do agente: vazio herda da configuração do lugar.
const AJUSTES={temperatura:'Temperatura',saida:'Teto de saída',voltas:'Limite de voltas',minutos:'Limite de minutos',pedidos_minuto:'Pedidos por minuto',gasto:'Teto de gasto por trabalho',idioma:'Idioma',formato_data:'Formato de data',memoria:'Memória',verboso:'Modo verboso'}
const LIGA=['memoria','verboso'],simNao=v=>v===true?'sim':v===false?'nao':v??''
const valoresDe=x=>({...Object.fromEntries(Object.keys(DE).map(k=>[k,x[k]])),...Object.fromEntries(Object.keys(AJUSTES).map(k=>['aj_'+k,simNao(x.ajustes?.[k])]))})
const NOME={nome:'Nome',cor:'Cor do avatar',profissao:'Profissão',funcao:'Tipo de execução',nivel:'Nível',apresentacao:'Apresentação',repositorio:'Repositório local',persona:'Persona',especialidades:'Especialidades',habilidades:'Habilidades',documentos:'Documentos',ferramentas:'Ferramentas',motor:'Motor de IA',responsabilidades:'O que ele faz',instrucoes:'Instruções',limites:'O que não pode fazer',autonomia:'Autonomia',aprovacoes:'O que exige aprovação',papel:'Papel',objetivo:'Objetivo',historia:'História',delega:'Pode delegar',ajustes:'Ajustes do modelo'}
const SOBRE={Executor:'Faz o trabalho e entrega.',Líder:'Revisa e distribui o trabalho dos executores.',Orquestrador:'Divide o trabalho entre setores e líderes.'}
const LIVRE={observar:'Só observa. Não sugere nem executa.',sugerir:'Prepara uma sugestão. Uma pessoa faz.','executar após aprovação':'Faz depois que uma pessoa aprova.','executar automaticamente':'Faz sozinho o que a política da fábrica permitir.'}
const PARA={Pausar:['pause','Ele para agora e pode voltar depois.'],Encerrar:['drain','Ele termina o que está fazendo e não recebe trabalho novo.'],Inativar:['disable','Ele sai do trabalho e perde a credencial de serviço. Para voltar, precisa de um novo exercício.'],'Passar trabalhos':['transfer','Os trabalhos em andamento passam a outro agente. Ele continua ativo.']}
const PASSOS=[['quem','Quem é'],['onde','Onde trabalha'],['responde','A quem responde'],['sabe','O que sabe'],['usa','O que usa'],['age','Como age'],['conferencia','Conferência']]
const VIVO=['Ativo','Pausado','Encerrando'],MUDA=['quem','sabe','usa','age']
const maiuscula=t=>t?t[0].toUpperCase()+t.slice(1):''
export {Avatar}
const Nomes=({itens,vazio='Nenhum.'})=>itens.length?<ul className="nomes">{itens.map((x,i)=><li key={x.id||i}>{typeof x==='string'?x:<>{x.nome}{x.versao&&` v${x.versao}`}{(x.efeito||x.sobre)&&<small> · {x.efeito||x.sobre}</small>}{x.situacao&&!['Ativa','Publicado'].includes(x.situacao)&&<small> · {x.situacao}</small>}</>}</li>)}</ul>:vazio

/* ---------- Passos ---------- */
function campos(passo,o,d,atalho){
  const prof=id=>o.profissoes.find(p=>p.id===id),usa=v=>prof(v.profissao)?.funcao||d.funcao
  const antigo=(t,nome)=>t&&!d[nome].length?` No cadastro anterior estava escrito: “${t}”.`:''
  return {
    quem:[{campos:[{nome:'nome',rotulo:'Nome',obrigatorio:true,max:60,ajuda:'Como as pessoas o chamam. Pode ser igual ao de outro agente: quem identifica é o código.',confere:v=>/^[^\W\d_]|^[À-ÿ]/.test(v.trim())&&v.trim().length>1?'':'Use pelo menos 2 letras, começando por uma letra'},
        {nome:'profissao',rotulo:'Profissão',obrigatorio:true,opcoes:o.profissoes.map(p=>({id:p.id,nome:p.nome})),puxa:x=>prof(x)?{nivel:prof(x).nivel}:{},nomeDe:x=>prof(x)?.nome},
        {nome:'tipo',fora:true,largo:true,desenha:({valores:v})=>{const p=prof(v.profissao);return <p className="ajuda" role="status">{p?<>{p.sobre} <strong>Tipo de execução: {p.funcao}.</strong> É ele que diz qual trabalho a fila entrega.</>:'Escolha a profissão para ver que trabalho a fila entrega a ele.'}</p>}},
        {nome:'nivel',rotulo:'Nível',obrigatorio:true,opcoes:o.niveis.map(n=>({id:n,nome:n,sobre:SOBRE[n]})),ajuda:'O papel dele na equipe.'},
        {nome:'cor',rotulo:'Cor do avatar',obrigatorio:true,opcoes:o.cores},
        {nome:'apresentacao',rotulo:'Apresentação',max:200,largo:true,ajuda:'Uma frase que diz às pessoas com o que ele ajuda.'}]}],
    onde:[{campos:[{nome:'lugar',rotulo:'Setor',obrigatorio:true,opcoes:o.lugares.map(l=>({id:l.id,nome:l.nome,sobre:[l.tipo,l.escritorio].filter(Boolean).join(' em ')})),ajuda:'Setor ou equipe onde ele trabalha. Define também quem o vê, para quem tem alcance limitado.',extra:atalho?.('setor','lugar','Criar outro setor','Estrutura','tipo=Setor')},
        {nome:'turno',rotulo:'Turno',obrigatorio:true,max:100},{nome:'capacidade',rotulo:'Capacidade',tipo:'numero',obrigatorio:true,de:1,ate:100,unidade:'trabalhos',ajuda:'Quantos trabalhos ao mesmo tempo.'}]},
      {titulo:'Opções avançadas',avancado:true,campos:[{nome:'prioridade',rotulo:'Prioridade',tipo:'numero',obrigatorio:true,de:0,ate:10,ajuda:'De 0 a 10. Entre dois livres, o maior recebe primeiro.'},...(o.repositorios.length?[{nome:'repositorio',rotulo:'Repositório local',opcoes:o.repositorios,ajuda:'Só leitura, na simulação.'}]:[])]}],
    responde:[{campos:[{nome:'superior',rotulo:'Orquestrador ou líder',obrigatorio:!d.primeiro,opcoes:o.chefes.filter(c=>c.id!==d.id&&(o.niveis.indexOf(c.nivel)>o.niveis.indexOf(d.nivel)||c.nivel===d.nivel&&c.nivel==='Orquestrador')).map(c=>({...c,sobre:c.nivel})),semOpcao:d.primeiro?'Ele é o primeiro orquestrador do setor: responde só à pessoa abaixo.':'Nenhum orquestrador ou líder ativo que você possa ver.',
          ajuda:d.primeiro?'Opcional: ele é o primeiro orquestrador do setor.':'Quem divide o trabalho e recebe o que ele entrega.',extra:atalho?.('orquestrador','superior','Criar outro orquestrador',AREA,'nivel=Orquestrador')},
        {nome:'responsavel',rotulo:'Responsável',obrigatorio:true,opcoes:o.pessoas.map(p=>({...p,sobre:p.funcao})),ajuda:'A pessoa que responde pelo que ele faz.',semOpcao:'Nenhuma pessoa ativa com função no processo.',extra:atalho?.('responsavel','responsavel','Criar outro usuário','Usuários')}]}],
    sabe:[{campos:[{nome:'persona',rotulo:'Persona',opcoes:o.personas,vazio:'Sem persona',ajuda:'O jeito de trabalhar e de escrever. Não dá acesso a nada.',semOpcao:'Nenhuma persona ativa. Ela é opcional.'},
        {nome:'especialidades',rotulo:'Especialidades',tipo:'varios',se:v=>!!v.persona,opcoes:o.especialidades,semOpcao:'Nenhuma especialidade ativa.'},
        {nome:'habilidades',rotulo:'Habilidades',tipo:'varios',opcoes:o.habilidades,ajuda:'Instruções testadas, reaproveitadas entre agentes.'+antigo(d.antes.habilidades,'habilidades'),semOpcao:'Nenhuma habilidade ativa. Crie em Ferramentas e habilidades.'},
        {nome:'bases',rotulo:'Bases de conhecimento',tipo:'varios',opcoes:o.bases.map(b=>({id:b.id,nome:b.nome,sobre:[b.sobre,b.sensibilidade].filter(Boolean).join(' · ')})),ajuda:'Ao ativar, o pedido de ligação vai para outra pessoa aprovar. Antes disso ele não consulta a base.',semOpcao:'Nenhuma base ativa.'},
        {nome:'documentos',rotulo:'Documentos',tipo:'varios',opcoes:o.documentos,ajuda:'Documentos publicados que ele lê em toda atividade, no espaço que sobrar depois das regras.'+antigo(d.antes.documentos,'documentos'),semOpcao:'Nenhum documento publicado que todo agente possa ler.'}]}],
    usa:[{campos:[{nome:'ferramentas',rotulo:'Ferramentas',tipo:'varios',opcoes:o.ferramentas.filter(f=>!f.funcoes.length||f.funcoes.includes(d.funcao)).map(f=>({id:f.id,nome:f.nome,sobre:[f.efeito,f.sobre].filter(Boolean).join(' · ')})),ajuda:'Ele só usa as marcadas. Qualquer outra é recusada.',semOpcao:'Nenhuma ferramenta publicada para o tipo de execução dele.'},
        {nome:'motor',rotulo:'Motor de IA',opcoes:o.motores.filter(m=>m.id),vazio:'Automático',semOpcao:'Automático. Nenhum modelo liberado para escolher.',ajuda:'Automático escolhe pelo tipo de trabalho. Um modelo escolhido aqui vale para todos os trabalhos dele.'}]},
      {titulo:'Ajustes do modelo',avancado:true,campos:[{nome:'aj_temperatura',rotulo:'Temperatura',tipo:'numero',decimal:true,de:0,ate:2,ajuda:'De 0 a 2. Baixa repete mais; alta varia mais. Só vai no pedido se o provedor aceitar.'},{nome:'aj_saida',rotulo:'Teto de saída',tipo:'numero',de:100,ate:64000,unidade:'tokens'},{nome:'aj_voltas',rotulo:'Limite de voltas',tipo:'numero',de:1,ate:100,ajuda:'Respostas do modelo em um trabalho.'},{nome:'aj_minutos',rotulo:'Limite de minutos',tipo:'numero',de:1,ate:600},{nome:'aj_pedidos_minuto',rotulo:'Pedidos por minuto',tipo:'numero',de:1,ate:600},{nome:'aj_gasto',rotulo:'Teto de gasto por trabalho',tipo:'numero',decimal:true,de:0,ate:100000,ajuda:'Na moeda da conexão.'},
        {nome:'aj_idioma',rotulo:'Idioma',opcoes:['Português (Brasil)','Inglês','Espanhol'],vazio:'Herda do setor'},{nome:'aj_formato_data',rotulo:'Formato de data',opcoes:o.formatos,vazio:'Herda do setor'},{nome:'aj_memoria',rotulo:'Memória',opcoes:[{id:'sim',nome:'Usa'},{id:'nao',nome:'Não usa'}],vazio:'Herda do setor'},{nome:'aj_verboso',rotulo:'Modo verboso',opcoes:[{id:'sim',nome:'Ligado'},{id:'nao',nome:'Desligado'}],vazio:'Herda do setor',ajuda:'Guarda por 7 dias o que foi enviado e recebido.'},{nome:'herda',fora:true,largo:true,desenha:()=><p className="ajuda">Vazio herda do setor. Um limite preenchido só aperta o que vem de cima.</p>}]}],
    age:[{campos:[{nome:'papel',rotulo:'Papel',max:200,largo:true,ajuda:'Quem ele é para o modelo, em uma linha. '+(d.persona?'Vazio, vale a persona.':'Exemplo: analista de cadastro de uma loja.')},{nome:'objetivo',rotulo:'Objetivo',tipo:'longo',max:1000,linhas:2,ajuda:'O resultado que ele busca.'},{nome:'historia',rotulo:'História',tipo:'longo',max:3000,linhas:3,ajuda:'A experiência e o jeito dele. Muda o tom e o cuidado da resposta.'},
        {nome:'responsabilidades',rotulo:'O que ele faz',tipo:'longo',max:1000,linhas:3,ajuda:'Em poucas frases. Vazio, vale a descrição da profissão.'},
        {nome:'instrucoes',rotulo:'Instruções',tipo:'markdown',modelo:'instrucao',rascunho:'agente:'+(d?.id||'novo'),max:6000,ajuda:'Como ele deve trabalhar.'},
        {nome:'limites',rotulo:'O que não pode fazer',tipo:'longo',max:1000,linhas:2,obrigatorio:true},
        {nome:'autonomia',rotulo:'Autonomia',obrigatorio:true,opcoes:o.autonomias.map(a=>({id:a,nome:maiuscula(a)})),ajuda:'Só restringe: a política da fábrica continua valendo.'},
        {nome:'explica',fora:true,largo:true,desenha:({valores:v})=><p className="ajuda" role="status">{LIVRE[v.autonomia]}</p>},
        {nome:'aprovacoes',rotulo:'Sempre pedir aprovação para',tipo:'varios',opcoes:o.acoes.map(a=>({id:a.id,nome:a.nome,sobre:'Risco '+a.risco.toLowerCase()}))},
        {nome:'delega',rotulo:'Pode delegar',tipo:'sim',largo:true,ajuda:'Passa parte do trabalho a um colega da mesma equipe. Desligado, ele não consegue, mesmo que peça.'}]}],
  }[passo]
}
// O que a profissão sugere e ainda não está marcado. Só entra quando a pessoa confirma.
function Sugestao({o,d,passo,v,setV}){
  const p=o.profissoes.find(x=>x.id===d.profissao),tem=(l,id)=>l.find(x=>x.id===id),faltam=(k,l)=>(p?.[k]||[]).filter(i=>tem(l,i)&&!(v[k]||[]).includes(i))
  const h=passo==='sabe'?faltam('habilidades',o.habilidades):[],f=passo==='usa'?faltam('ferramentas',o.ferramentas):[],pe=passo==='sabe'&&p?.persona&&!v.persona&&tem(o.personas,p.persona)
  if(!h.length&&!f.length&&!pe)return null
  return <section role="note" className="atencao"><h3>A profissão {p.nome} sugere</h3><Nomes itens={[...(pe?[{...pe,sobre:'Persona'}]:[]),...h.map(i=>tem(o.habilidades,i)),...f.map(i=>tem(o.ferramentas,i))]}/><p>Nada foi marcado ainda.</p>
    <Botao type="button" onClick={()=>setV({...v,...(pe?{persona:pe.id}:{}),...(h.length?{habilidades:[...v.habilidades,...h]}:{}),...(f.length?{ferramentas:[...v.ferramentas,...f]}:{})})}>Marcar as sugestões</Botao></section>
}
const Trilha=({passo,d,vai})=><nav aria-label="Passos do cadastro" className="passos"><ol>{PASSOS.map(([k,n])=>{const falta=d?.falta.some(x=>x.passo===k);return <li key={k}><Botao type="button" aria-current={k===passo?'step':undefined} disabled={!d&&k!==passo} onClick={()=>vai(k)}>{n}{falta&&<small> falta algo</small>}</Botao></li>})}</ol></nav>
const Casos=({p})=><ul className="casos">{p.casos.map(x=><li key={x.nome} data-ok={x.ok}><strong>{x.ok?'Passou':x.aviso?'Atenção':'Não passou'}: {x.nome}</strong>{x.detalhe&&<span>{x.detalhe}</span>}</li>)}</ul>

function Acesso({api,id,versao}){
  const [a,set]=useState(null),[erro,fail]=useState('')
  useEffect(()=>{api('acesso',{id}).then(set).catch(e=>fail(e.message))},[id,versao])
  if(!a)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  return <><p className="ajuda">{a.trabalha?'O que ele alcança agora.':'Ele não está em trabalho. É isto que ele alcançará quando for ativado.'}</p>
    <Dados itens={[['Ferramentas que usa',<Nomes itens={a.ferramentas} vazio="Nenhuma. Toda ferramenta é recusada."/>],['Bases que consulta',<Nomes itens={a.bases} vazio="Nenhuma."/>],a.pedidas.length&&['Bases que ainda não consulta',<Nomes itens={a.pedidas}/>],['Kits da persona',<Nomes itens={a.kits}/>],['Autonomia',maiuscula(a.autonomia)],['Sempre pede aprovação para',<Nomes itens={a.aprovacoes.map(maiuscula)} vazio="O que a política da fábrica exigir."/>],['Motor de IA',a.motor.nome+(a.motor.atende?'':'. '+a.motor.motivo)]]}/>
    {a.sugeridas.length>0&&<section role="note" className="atencao"><h3>Sugeridas pela profissão, não concedidas</h3><Nomes itens={a.sugeridas}/><p>Ele não usa estas ferramentas. Para conceder, marque no passo O que usa.</p></section>}</>
}
const resumo=(x,d,o)=>{const n=x.nomes;return [['Profissão',n.profissao+(x.funcao?` · recebe trabalho de ${x.funcao}`:'')],['Nível',x.nivel],['Apresentação',x.apresentacao],['Setor',[d.setor,d.escritorio].filter(Boolean).join(' em ')],['Turno e capacidade',`${x.turno} · ${x.capacidade} trabalhos ao mesmo tempo`],['Responde a',d.superior_nome&&<Elo para={rotaDe(AREA,x.superior)}>{d.superior_nome}</Elo>],['Responsável',d.responsavel_nome],['Persona',[n.persona,...n.especialidades].filter(Boolean).join(' · ')],
  ['Habilidades',n.habilidades.length?<Nomes itens={n.habilidades}/>:d.antes.habilidades],['Documentos',n.documentos.length?<Nomes itens={n.documentos}/>:d.antes.documentos],['Ferramentas',n.ferramentas.length?<Nomes itens={n.ferramentas}/>:''],['Motor de IA',n.motor],['Papel',x.papel],['Objetivo',x.objetivo],['História',x.historia&&<span className="quebras">{x.historia}</span>],['Pode delegar',x.delega?'Sim':'Não'],Object.keys(x.ajustes||{}).length>0&&['Ajustes do modelo',<Nomes itens={Object.entries(x.ajustes).map(([k,v])=>`${AJUSTES[k]}: ${v===true?'ligado':v===false?'desligado':String(v).replace('.',',')}`)}/>],['O que ele faz',x.responsabilidades],['Instruções',x.instrucoes&&<span className="quebras">{x.instrucoes}</span>],['O que não pode fazer',x.limites],['Autonomia',maiuscula(x.autonomia)],['Sempre pede aprovação para',x.aprovacoes.length?<Nomes itens={x.aprovacoes.map(maiuscula)}/>:'']]}

// O texto que chega ao modelo, por parte e origem, e o que o agente mudou na persona.
function Instrucao({api,d}){
  const [x,set]=useState(null),[erro,fail]=useState(''),[prox,muda]=useState(false)
  useEffect(()=>{api('instrucao',{id:d.id,...(prox?{proxima:true}:{})}).then(set).catch(e=>fail(e.message))},[d.id,d.versao,prox])
  if(!x)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  return <><p className="ajuda">O texto que o modelo recebe, na ordem em que entra. A demanda, as fontes e as memórias mudam a cada trabalho.</p>
    {d.proxima&&<div className="acoes"><Botao type="button" aria-pressed={!prox} onClick={()=>muda(false)}>Em uso</Botao><Botao type="button" aria-pressed={prox} onClick={()=>muda(true)}>Próxima versão</Botao></div>}
    <ol className="partes-instrucao">{x.partes.map((p,i)=><li key={i}><h3>{p.parte}</h3><p className="ajuda">{p.origem}</p><p className="quebras">{p.texto}</p></li>)}</ol>
    <h3>Ajustes que valem</h3><Dados itens={x.ajustes.map(a=>[a.nome,a.valor])}/>
    {d.origem_persona.length>0&&<><h3>Diferença para a persona {d.nomes.persona}</h3><Tabela titulo="Persona e agente" colunas={['Campo','Na persona','Neste agente']} linhas={d.origem_persona.map(p=>[p.campo,p.persona||'—',p.mudou?p.agente:'Igual à persona'])}/></>}</>
}
function Versoes({session,d,pode}){
  const api=(op,a)=>chama(session,'Equipes de agentes',op,a),[x,set]=useState(null),[erro,fail]=useState(''),[r,mostra]=useState(null)
  const ler=()=>api('versoes',{id:d.id}).then(set).catch(e=>fail(e.message));useEffect(()=>{ler()},[d.id,d.versao])
  if(!x)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  const V=[...(x.proxima?[x.atual+1]:[]),...x.versoes],linhas=L=>L.map(l=>['Versão '+l.versao,l.modelo,`${l.acertos} de ${l.casos}`,l.custo,`${String(l.segundos).replace('.',',')} s`,l.erros.join('; ')||'—']),COL=['Versão','Modelo','Acertos','Custo','Tempo médio','O que faltou']
  return <><p className="ajuda">As duas versões respondem às mesmas perguntas de avaliação, com dados inventados. A comparação chama o modelo e gasta dentro do teto da conexão.</p>
    {V.length<2?<p>Este agente só tem uma versão. A comparação aparece quando houver outra.</p>:pode?<Formulario titulo="Comparar" botao="Comparar agora" inicial={{de:String(V[1]),ate:String(V[0]),casos:6}} grupos={[{campos:[{nome:'de',rotulo:'Versão',obrigatorio:true,opcoes:V.map(v=>({id:String(v),nome:'Versão '+v}))},{nome:'ate',rotulo:'Com a versão',obrigatorio:true,opcoes:V.map(v=>({id:String(v),nome:'Versão '+v}))},{nome:'casos',rotulo:'Perguntas',tipo:'numero',de:1,ate:12,obrigatorio:true}]}]} salvar={v=>api('provar',{id:d.id,de:+v.de,ate:+v.ate,casos:v.casos})} depois={async y=>{mostra(y);await ler()}}/>:<p>Seu perfil só consulta.</p>}
    {r&&<Tabela titulo="Resultado" colunas={COL} linhas={linhas(r.linhas)}/>}{x.provas.slice(r?1:0).map(p=><Tabela key={p.id} titulo={'Comparação de '+local(p.at)} colunas={COL} linhas={linhas(p.linhas)}/>)}</>
}
function Conferencia({api,d,reler,vai,fecha,ativou}){
  const [busy,wait]=useState(''),[erro,fail]=useState(''),p=d.proxima?d.proxima.exercicio:d.exercicio,feito=p&&p.aprovado&&(d.proxima||d.validado),pronto=d.situacao==='Ativo'&&!d.proxima
  const faz=(n,op)=>async()=>{wait(n);fail('');try{const r=await api(op,{id:d.id,versao:d.versao});await reler();if(op==='activate')await ativou(r);else avisar(r.aprovado?'Exercício aprovado.':'O exercício encontrou algo a corrigir.')}catch(e){fail(e.message);reler().catch(()=>{})}finally{wait('')}}
  return <section aria-label="Conferência" className="conferir"><h3>Resumo</h3><Dados itens={resumo(d.proxima?d.proxima.campos:d,d)}/>
    <h3>O que falta</h3>{d.falta.length?<ul className="ligados">{d.falta.map(x=><li key={x.campo}><span>{x.texto}</span><Botao type="button" onClick={()=>vai(x.passo)}>Resolver</Botao></li>)}</ul>:<p>Cadastro completo.</p>}
    <h3>Acesso efetivo</h3><Acesso {...{api}} id={d.id} versao={d.versao}/>
    <h3>Exercício</h3><p className="ajuda">Provas feitas com as mesmas regras do trabalho de verdade. Nada é enviado nem gravado em demandas.</p>{p?<><Casos p={p}/><p className="ajuda">Feito em {local(new Date(p.em*1000).toISOString())}.</p></>:<p>Ainda não foi feito para este cadastro.</p>}
    {erro&&<p role="alert" className="erro">{erro}</p>}
    <div className="barra-fixa">{pronto?<Botao type="button" className="principal" onClick={fecha}>Ver a ficha</Botao>:<><Botao type="button" className={feito?undefined:'principal'} disabled={!!busy||d.falta.length>0} onClick={faz('prova','validate')}>{busy==='prova'?'Fazendo…':feito?'Repetir o exercício':'Fazer o exercício'}</Botao>
      <Botao type="button" className={feito?'principal':undefined} disabled={!!busy||!feito||d.falta.length>0} onClick={faz('ativa','activate')}>{busy==='ativa'?'Ativando…':d.proxima?`Pôr a versão ${d.proxima.numero} em uso`:'Ativar'}</Botao><Botao type="button" onClick={fecha}>Deixar para depois</Botao></>}
      <span role="status">{pronto?'Em trabalho.':d.falta.length?'Complete o que falta para fazer o exercício.':feito?'Pronto para ativar.':'Faça o exercício para poder ativar.'}</span></div></section>
}

export default function Agentes({session,registro,consulta}){
  const api=(op,args)=>chama(session,AREA,op,args),novo=registro==='novo',passo=PASSOS.some(([k])=>k===consulta.passo)?consulta.passo:''
  const [pode,setPode]=useState(null),[o,setO]=useState(null),[vez,recarrega]=useState(0),[janela,abre]=useState('')
  const r=useRegistro(id=>api('ver',{id}),novo?'':registro),d=r.dado,grava=pode?allowed(pode,'create'):false
  useEffect(()=>{api('opcoes').then(setO).catch(()=>{})},[vez]);useEffect(()=>{abre('')},[registro])
  const nome2=Object.fromEntries(Object.entries(DE).map(([k,v])=>[v,k]))
  const manda=(op,args)=>api(op,args).catch(e=>{e.fields=Object.fromEntries(Object.entries(e.fields||{}).map(([k,v])=>[nome2[k]||k,v]));throw e})
  const feito=async t=>{avisar(t);recarrega(n=>n+1);if(registro&&!novo)await r.reler()}
  // Só vai o que a pessoa mudou neste passo.
  const corpo=(v,antes={})=>{
    const mudou=k=>v[k]!==undefined&&JSON.stringify(v[k])!==JSON.stringify(antes[k]),aj=Object.keys(AJUSTES)
    return {...Object.fromEntries(Object.entries(DE).filter(([k])=>mudou(k)).map(([k,n])=>[n,v[k]??''])),...(aj.some(k=>mudou('aj_'+k))?{settings:Object.fromEntries(aj.map(k=>[k,v['aj_'+k]]).filter(([,x])=>x!==''&&x!==null&&x!==undefined).map(([k,x])=>[k,LIGA.includes(k)?x==='sim':x]))}:{})}
  }
  const vai=async k=>{if(await podeSair())await ir(comConsulta({passo:k,ver:''}),{forcar:true})},fecha=()=>ir(comConsulta({passo:'',volta:'',nivel:''}),{forcar:true})
  const lista=<Lista nome={['agente','agentes']} ler={p=>api('lista',p).then(x=>{setPode(x.permissao);return x})} aberto={registro} vez={vez} busca="Buscar por nome, código ou setor" padrao={{ordem:'nome'}} topo={()=>pode&&!pode.gravar&&<p>Seu perfil só consulta este módulo.</p>}
    colunas={[{chave:'nome',nome:'Nome',ordem:true,abaixo:x=>x.codigo},{chave:'profissao',nome:'Profissão',ordem:true},{chave:'nivel',nome:'Nível',ordem:true},{chave:'setor',nome:'Setor',ordem:true},{chave:'responsavel_nome',nome:'Responsável',ordem:'responsavel'},{chave:'situacao',nome:'Situação',ordem:true}]}
    filtros={[{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'nivel',nome:'Nível'},{chave:'funcao',nome:'Tipo de execução',todos:'Todos'},{chave:'lugar',nome:'Setor'},{chave:'responsavel',nome:'Responsável'}]} vazio={{titulo:'Nenhum agente cadastrado',texto:'Comece pelo orquestrador do setor. Depois cadastre os agentes que respondem a ele.'}}/>
  const nivel=consulta.nivel==='Orquestrador'?'Orquestrador':'Executor',cadastro=(d?d.nivel:nivel)==='Orquestrador'?'orquestrador':'agente',titulo=cadastro==='agente'?'Novo agente':'Novo orquestrador'
  const zero={id:'',nome:'',cor:'Verde',profissao:nivel==='Orquestrador'?'orquestrador':'',nivel,apresentacao:'',falta:[],antes:{}}
  const continua=k=>PASSOS[PASSOS.findIndex(([x])=>x===k)+1][0]
  let painel=null
  if(novo)painel=<article className="registro" aria-label={titulo}><Vindo session={session}/><Antes key={cadastro} {...{session,titulo,cadastro}} fechar={()=>{voltar(session)||ir(comRegistro())}}>{({valores})=>!o?<Estado tipo="carregando"/>:<><h2>{titulo}</h2><Trilha passo="quem" d={null}/>
      <Formulario titulo="Quem é" botao="Salvar e continuar" fechar={()=>{voltar(session)||ir(comRegistro())}} grupos={campos('quem',o,zero)} inicial={zero} rascunho={valores} salvar={(v,_,chave)=>manda('create',{...corpo(v),chave})} depois={x=>{recarrega(n=>n+1);avisar('Rascunho guardado com o código '+x.codigo+'.');return ir(comConsulta({passo:'onde',nivel:''},comRegistro(x.id)),{forcar:true})}}/></>}</Antes></article>
  else if(registro&&passo&&!r.erro)painel=<article className="registro" aria-label={d?'Cadastro de '+d.nome:'Cadastro'}><Vindo session={session}/>{!d||!o?<Estado tipo="carregando"/>:<>
      <div className="registro-topo"><Botao type="button" onClick={async()=>{if(await podeSair())fecha()}}>Fechar cadastro</Botao><h2><Avatar nome={d.nome} cor={d.cor}/> {d.nome}</h2><p>{d.codigo}</p><Etiqueta situacao={d.situacao}>{d.situacao}</Etiqueta></div><Trilha {...{passo,d,vai}}/>
      {passo==='conferencia'?<Conferencia {...{api,d,vai}} reler={r.reler} fecha={fecha} ativou={async x=>{recarrega(n=>n+1);const b=x.bases;avisar(['Agente em trabalho.',b?.pedidas&&`${b.pedidas} pedido(s) de base enviado(s) para aprovação.`,b?.sem_pedido.length&&`Quem responde pela base precisa pedir: ${b.sem_pedido.join(', ')}.`].filter(Boolean).join(' '));voltar(session,cadastro,{id:d.id,nome:d.nome})||fecha()}}/>
        :<Antes key={passo+cadastro} {...{session,cadastro}} titulo={'Cadastro de '+d.nome} fechar={fecha}>{({atalho,valores})=>{const x={...d,...d.proxima?.campos},base=valoresDe(x);return <>
          {VIVO.includes(d.situacao)&&MUDA.includes(passo)&&<p role="note" className="nota-limite">{d.nome} está em trabalho. O que mudar aqui vira a versão {d.numero+1} e só vale depois do exercício e da ativação.{passo==='quem'&&' Nome, cor e apresentação valem na hora.'}</p>}
          <Formulario key={passo+d.versao} titulo={PASSOS.find(([k])=>k===passo)[1]} botao="Salvar e continuar" fechar={fecha} grupos={campos(passo,o,x,atalho)} inicial={base} rascunho={valores} versao={d.versao} reler={async()=>{const y=await api('ver',{id:registro}),z={...y,...y.proxima?.campos};return {valores:valoresDe(z),versao:y.versao}}}
            salvar={(v,versao)=>{const c=corpo(v,base);return Object.keys(c).length?manda('edit',{id:registro,versao,...c}):Promise.resolve({})}} depois={async()=>{recarrega(n=>n+1);await r.reler();await ir(comConsulta({passo:continua(passo)}),{forcar:true})}}>{(v,setV)=><Sugestao {...{o,passo,v,setV}} d={x}/>}</Formulario></>}}</Antes>}</>}</article>
  else if(registro)painel=<Ficha {...r} resumido={d&&{responsaveis:[['Responsável',d.responsavel_nome],['Setor',d.setor]],ultimas:doHistorico(p=>api('historico',{...p,registro}),x=>FATO[x.action]),atalhos:[{nome:'Ver o trabalho dele',para:rotaDe('Agentes',registro)}]}} titulo={d&&<><Avatar nome={d.nome} cor={d.cor}/> {d.nome}</>} resumo={d&&`${d.codigo} · ${[d.nomes.profissao,d.setor&&'em '+d.setor].filter(Boolean).join(' ')} · versão ${d.numero}`} situacao={d?.situacao}
      acoes={grava&&d?[{nome:d.proxima?'Conferir mudança':VIVO.includes(d.situacao)?'Voltar ao trabalho':d.falta.length?'Continuar cadastro':'Conferir e ativar',principal:true,some:d.situacao==='Ativo'&&!d.proxima,fazer:()=>d.falta.length?vai(d.falta[0].passo):!d.proxima&&VIVO.includes(d.situacao)?abre('Voltar'):vai('conferencia')},{nome:'Mudar dados',fazer:()=>vai('quem')},{nome:'Duplicar',fazer:()=>abre('Duplicar')},{nome:'Baixar arquivo',fazer:()=>chama(session,'Equipes de agentes','agente',{id:registro}).then(x=>baixar(x.content,x.name)).catch(e=>avisar(e.message))},
        ...Object.keys(PARA).map(n=>({nome:n,some:!VIVO.includes(d.situacao)&&!(n==='Inativar'&&d.situacao!=='Inativo')||n==='Encerrar'&&d.situacao==='Encerrando'||n==='Pausar'&&d.situacao==='Pausado'||n==='Passar trabalhos'&&!d.trabalhos.length,fazer:()=>abre(n)}))]:[]}
      abas={d?{dados:{nome:'Dados',mostra:()=><>{d.apresentacao&&<p>{d.apresentacao}</p>}<Dados itens={resumo(d,d).filter(l=>l&&l[0]!=='Apresentação')}/><p><Elo para={rotaDe('Agentes',registro)}>Ver no monitor de agentes</Elo></p>
            <Detalhes itens={{'Identificador':d.id,'Código':d.codigo,'Credencial de serviço':d.servico,'Autoria nos repositórios':d.git?.author,'Repositórios':d.git?.repositories?.join(', ')}}/></>},
        conhecimento:{nome:'Conhecimento',mostra:()=><><p className="ajuda">Bases que este agente consulta. As regras da fábrica entram sempre, sem precisar de ligação.</p><Quem session={session} agente={registro} liga={grava}/></>},
        configuracao:{nome:'Configuração efetiva',mostra:()=><Configuracao session={session} tipo="agente" id={registro} niveis={d.nivel==='Orquestrador'?[['agente','Só este agente'],['orquestrador','Todos os que ele orquestra']]:[]}/>},
        alcance:{nome:'O que alcança',mostra:()=><Visao session={session} id={registro}/>},
        acesso:{nome:'Acesso',mostra:()=><Acesso {...{api}} id={registro} versao={d.versao}/>},
        instrucao:{nome:'O que o modelo recebe',mostra:()=><Instrucao {...{api,d}}/>},
        versoes:{nome:'Comparar versões',mostra:()=><Versoes session={session} d={d} pode={grava}/>},
        exercicio:{nome:'Exercício',mostra:()=>d.exercicio?<><p>{d.exercicio.aprovado?'Aprovado':'Não aprovado'} em {local(new Date(d.exercicio.em*1000).toISOString())}, versão {d.exercicio.versao}.</p><Casos p={d.exercicio}/></>:<p>Este agente foi ativado antes de existir exercício. Ele será pedido na próxima ativação.</p>},
        equipe:{nome:'Equipe e trabalhos',mostra:()=><><h3>Quem responde a ele</h3>{d.equipe.length?<ul className="ligados">{d.equipe.map(x=><li key={x.id}><Elo para={rotaDe(AREA,x.id)}>{x.nome}</Elo><small>{x.situacao}</small></li>)}</ul>:<p>Ninguém.</p>}<h3>Trabalhos em andamento</h3>{d.trabalhos.length?<ul className="ligados">{d.trabalhos.map(x=><li key={x.id}><Elo para={rotaDe('Demandas',x.codigo)}>{x.codigo}</Elo><small>{x.estado} · versão {x.versao} do agente</small></li>)}</ul>:<p>Nenhum.</p>}</>},
        historico:{nome:'Histórico',mostra:()=><Historico key={d.versao} ler={p=>api('historico',{...p,registro})} frase={x=>FATO[x.action]}/>}}:{}}>
      {d?.proxima&&<section role="note" className="atencao"><h3>A versão {d.proxima.numero} espera</h3><p>Mudou: {d.proxima.muda.map(k=>NOME[k]||k).join(', ')}. O agente continua trabalhando com a versão {d.numero}.</p>{grava&&<Botao type="button" onClick={()=>abre('Descartar')}>Descartar mudança</Botao>}</section>}
      {d&&d.situacao!=='Inativo'&&d.falta.length>0&&<section role="note" className="atencao"><h3>{VIVO.includes(d.situacao)?'Precisa de correção':'Falta para ativar'}</h3><ul>{d.falta.map(x=><li key={x.campo}>{x.texto}</li>)}</ul></section>}</Ficha>
  const parar=PARA[janela],rascunho=d&&!VIVO.includes(d.situacao)
  return <><Acoes principal={grava&&{nome:'Novo agente',fazer:()=>ir(comConsulta({passo:'',nivel:''},comRegistro('novo')))}} outras={[!registro&&{nome:'Limites dos alertas',fazer:()=>ir(comConsulta({limites:'sim'}))}]}/>{consulta.limites&&!registro&&<Limites session={session} fechar={()=>ir(comConsulta({limites:''}),{trocar:true})}/>}<Quadro lista={lista} registro={painel}/>
    {janela==='Voltar'&&<Dialog title={`Pôr ${d.nome} de volta ao trabalho?`} confirm="Voltar ao trabalho" close={()=>abre('')} run={async()=>{await api('activate',{id:registro,conferir:true,versao:d.versao});await feito('Agente em trabalho.')}}><p>O cadastro e a pessoa responsável são conferidos de novo agora.</p></Dialog>}
    {janela==='Descartar'&&<Dialog title="Descartar a mudança?" confirm="Descartar" danger close={()=>abre('')} run={async()=>{await api('descartar',{id:registro,versao:d.versao});await feito('Mudança descartada.')}}><p>O agente continua como está, na versão {d.numero}.</p></Dialog>}
    {janela==='Duplicar'&&<Dialog title={`Duplicar ${d.nome}?`} confirm="Duplicar" close={()=>abre('')} run={async()=>{const x=await api('duplicar',{id:registro,versao:d.versao});recarrega(n=>n+1);avisar('Cópia guardada como rascunho, com o código '+x.codigo+'.');await ir(comConsulta({passo:'quem'},comRegistro(x.id)),{forcar:true})}}><p>A cópia nasce como rascunho, com outro código. Credencial, histórico, exercício e aprovações não vão junto.</p></Dialog>}
    {parar&&<Dialog title={`${janela}: ${d.nome}?`} confirm={janela} danger={janela==='Inativar'} close={()=>abre('')} run={async v=>{await api(parar[0],{id:registro,...(rascunho?{}:{target:v.destino||''}),versao:d.versao});await feito(FATO[parar[0]]+'.')}}>{rascunho?<p>O rascunho sai do cadastro ativo e fica no histórico. Dá para retomar depois.</p>:<><p>{parar[1]}</p>{janela!=='Passar trabalhos'&&<Afetados {...{session}} tipo="agente" id={registro}/>}
      <div className="campo"><label htmlFor="jan-destino">Quem assume os trabalhos</label>{d.substitutos.length?<Selecao id="jan-destino" name="destino" required={janela==='Passar trabalhos'||d.trabalhos.length>0} defaultValue=""><option value="">{d.trabalhos.length?'Selecione':'Ninguém: não há trabalho em andamento'}</option>{d.substitutos.map(x=><option key={x.id} value={x.id}>{x.nome}</option>)}</Selecao>:<p className="sem-opcao">Não há outro agente ativo com o tipo de execução {d.funcao} e o nível {d.nivel}. Cadastre um substituto antes.</p>}</div></>}</Dialog>}</>
}

/* ---------- Organograma ---------- */
export function Organograma({session}){
  const api=(op,args)=>chama(session,AREA,op,args)
  return <Quadro lista={<section className="lista-padrao arvore" aria-label="organograma dos agentes"><Galho api={api} pai="" abertos/></section>}/>
}
function Galho({api,pai,abertos}){
  const [d,set]=useState(null),[erro,fail]=useState(''),[on,abre]=useState([]),[pagina,vira]=useState(1)
  const ler=n=>api('organograma',{...(pai?{pai}:{}),pagina:n}).then(r=>{set(x=>n>1?{...r,itens:[...x.itens,...r.itens]}:r);vira(n);fail('');if(abertos&&n===1)abre(r.itens.filter(x=>x.abaixo).slice(0,5).map(x=>x.id))}).catch(e=>fail(e.message))
  useEffect(()=>{ler(1)},[pai])
  if(!d)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  if(!d.itens.length)return <Estado titulo="Nenhum agente no organograma" texto="Cadastre o orquestrador de um setor. Quem responder a ele aparece abaixo."/>
  return <><ul>{d.itens.map(x=>{const aberto=on.includes(x.id);return <li key={x.id}><div>{x.abaixo>0?<button type="button" className="abre-ramo" aria-expanded={aberto} aria-label={`${aberto?'Recolher':'Abrir'} a equipe de ${x.nome}, ${x.codigo}`} onClick={()=>abre(aberto?on.filter(k=>k!==x.id):[...on,x.id])}><span aria-hidden="true">{aberto?'−':'+'}</span></button>:<i aria-hidden="true"/>}<Avatar nome={x.nome} cor={x.cor}/>
      <span><Elo para={rotaDe(AREA,x.id)}>{x.nome}</Elo><small>{[x.nivel,x.profissao,x.setor,x.codigo].join(' · ')}</small><small>Responsável: {x.responsavel||'ninguém'}{x.abaixo>0?` · ${x.abaixo} ${x.abaixo===1?'responde':'respondem'} a ele`:''}</small></span>{x.situacao!=='Ativo'&&<Etiqueta situacao={x.situacao}>{x.situacao}</Etiqueta>}</div>{aberto&&<Galho api={api} pai={x.id}/>}</li>})}</ul>
    {d.mais&&<Botao type="button" onClick={()=>ler(pagina+1)}>Mostrar mais de {d.total}</Botao>}{erro&&<p role="alert">{erro}</p>}</>
}

/* ---------- Profissões ---------- */
export function Profissoes({session,registro}){
  const api=(op,args)=>chama(session,AREA,op,args),[o,setO]=useState(null),[adm,setAdm]=useState(false),[vez,recarrega]=useState(0),[edita,editar]=useState(false),novo=registro==='novo'
  const r=useRegistro(id=>api('profissoes',{filtros:{id}}).then(x=>{if(!x.itens[0])throw Error('Profissão indisponível');return x.itens[0]}),novo?'':registro),d=r.dado
  useEffect(()=>{api('opcoes').then(setO).catch(()=>{})},[vez]);useEffect(()=>{editar(false)},[registro])
  const fecha=()=>ir(comRegistro()),nomes=(l,ids)=>ids.map(i=>l.find(x=>x.id===i)).filter(Boolean)
  const form=(inicial,titulo,botao,fechar)=><Formulario titulo={titulo} botao={botao} fechar={fechar} inicial={inicial} grupos={[{campos:[{nome:'nome',rotulo:'Nome',obrigatorio:true,max:60},{nome:'funcao',rotulo:'Tipo de execução',obrigatorio:true,opcoes:o.funcoes.map(f=>({id:f.id,nome:f.nome,sobre:f.setor})),ajuda:'Que trabalho a fila entrega a quem tem esta profissão.'},{nome:'nivel',rotulo:'Nível mais comum',obrigatorio:true,opcoes:o.niveis},{nome:'sobre',rotulo:'O que faz',tipo:'longo',linhas:3,max:300,min:10,obrigatorio:true}]},
      {titulo:'O que sugerir ao cadastrar',ajuda:'São só sugestões. Quem cadastra o agente confirma cada uma, e nada é concedido por aqui.',campos:[{nome:'persona',rotulo:'Persona',opcoes:o.personas,vazio:'Nenhuma',semOpcao:'Nenhuma persona ativa.'},{nome:'habilidades',rotulo:'Habilidades',tipo:'varios',opcoes:o.habilidades,semOpcao:'Nenhuma habilidade ativa.'},{nome:'ferramentas',rotulo:'Ferramentas',tipo:'varios',opcoes:o.ferramentas.map(f=>({id:f.id,nome:f.nome,sobre:f.efeito})),semOpcao:'Nenhuma ferramenta publicada.'}]}]}
      salvar={v=>api('profissao',{...(d?{id:d.id}:{}),...v})} depois={async x=>{avisar('Profissão salva.');recarrega(n=>n+1);if(novo)return ir(comRegistro(x.id),{forcar:true});editar(false);await r.reler()}}/>
  const painel=novo?<article className="registro" aria-label="Nova profissão">{o?form({nome:'',funcao:'',nivel:'Executor',sobre:'',persona:'',habilidades:[],ferramentas:[]},'Nova profissão','Criar',fecha):<Estado tipo="carregando"/>}</article>
    :registro?<Ficha {...r} titulo={d?.nome} resumo={d&&`${d.origem} · ${d.agentes} agente(s)`} situacao={d?.situacao} acoes={adm&&d&&d.origem!=='Plataforma'?[{nome:'Editar',some:edita,fazer:()=>editar(true)},{nome:d.ativa?'Tirar de uso':'Voltar a usar',fazer:()=>api('profissao-situacao',{id:d.id,ativa:!d.ativa}).then(()=>{avisar('Pronto.');recarrega(n=>n+1);return r.reler()}).catch(e=>avisar(e.message))}]:[]}
        abas={d&&o&&!edita?{dados:{nome:'Dados',mostra:()=><><Dados itens={[['O que faz',d.sobre],['Tipo de execução',d.funcao],['Nível mais comum',d.nivel],['Persona sugerida',nomes(o.personas,[d.persona])[0]?.nome],['Habilidades sugeridas',<Nomes itens={nomes(o.habilidades,d.habilidades)} vazio="Nenhuma."/>],['Ferramentas sugeridas',<Nomes itens={nomes(o.ferramentas,d.ferramentas)} vazio="Nenhuma."/>]]}/>{d.origem==='Plataforma'&&<p className="ajuda">Faz parte da plataforma e não muda. Para outra descrição, crie uma profissão desta fábrica.</p>}</>}}:{}}>{edita&&d&&o&&form(Object.fromEntries(['nome','funcao','nivel','sobre','persona','habilidades','ferramentas'].map(k=>[k,d[k]])),'Editar '+d.nome,'Salvar',()=>editar(false))}</Ficha>:null
  return <><Acoes principal={adm&&{nome:'Nova profissão',fazer:()=>ir(comRegistro('novo'))}}/><Quadro registro={painel} lista={<Lista nome={['profissão','profissões']} ler={p=>api('profissoes',p).then(x=>{setAdm(x.administra);return x})} aberto={registro} vez={vez} busca="Buscar por nome, tipo ou descrição" padrao={{ordem:'nome'}} topo={()=>!adm&&<p>Só um administrador cria profissões. Todas as pessoas podem usá-las.</p>}
      colunas={[{chave:'nome',nome:'Profissão',ordem:true},{chave:'funcao',nome:'Tipo de execução',ordem:true},{chave:'origem',nome:'Origem'},{chave:'agentes',nome:'Agentes',ordem:true},{chave:'situacao',nome:'Situação'}]} filtros={[{chave:'origem',nome:'Origem',todos:'Todas',opcoes:['Plataforma','Desta fábrica']},{chave:'situacao',nome:'Situação',todos:'Todas',opcoes:['Em uso','Fora de uso']}]} vazio={{titulo:'Nenhuma profissão encontrada',texto:'Mude a busca ou crie uma profissão desta fábrica.'}}/>}/></>
}
