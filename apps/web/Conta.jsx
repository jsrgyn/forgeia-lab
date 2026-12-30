import React,{useState,useEffect} from 'react'
import {Botao,Selecao} from './componentes/base.jsx'
import {post} from './api.js'
import {local} from './metrics.mjs'
import {Usage} from './Usuarios.jsx'
import {Dialog} from './Dialogo.jsx'
import {Card,Input,NewPassword,Failure,useSend} from './Acesso.jsx'

function Password({session,enter,done}){
  const s=useSend(async v=>{enter(await post('account/senha',v,session.csrf));done('Senha trocada. As outras sessões foram encerradas.')})
  return <form className="ficha" onSubmit={s.submit} noValidate><Failure text={s.message}/>
    <Input label="Senha atual" name="atual" type="password" required autoComplete="current-password" maxLength={400} error={s.errors.atual}/>
    <NewPassword errors={s.errors} label="Nova senha" again="Repita a nova senha"/><Botao className="principal" disabled={s.busy}>{s.busy?'Salvando…':'Trocar senha'}</Botao></form>
}
function Rules({data,session,done}){
  const s=useSend(async v=>{await post('account/regras',v,session.csrf);done('Regras de entrada salvas.')}),L=data.limites
  return <form className="ficha" onSubmit={s.submit} noValidate><Failure text={s.message}/>
    <Input label="Minutos sem uso até pedir a senha" name="inatividade" inputMode="numeric" defaultValue={data.regras.inatividade} help={`De ${L.inatividade.minimo} a ${L.inatividade.maximo}. Vale já na próxima ação de todos.`} error={s.errors.inatividade}/>
    <Input label="Horas no total, mesmo em uso" name="total" inputMode="numeric" defaultValue={data.regras.total} help={`De ${L.total.minimo} a ${L.total.maximo}. Vale para quem entrar a partir de agora.`} error={s.errors.total}/>
    <Botao className="principal" disabled={s.busy}>{s.busy?'Salvando…':'Salvar regras'}</Botao></form>
}
const VAGAS={comuns:['Trabalhos de agente ao mesmo tempo','Na instalação inteira. A vaga de emergência é sempre uma a mais.'],fabrica:['No máximo por fábrica','Para uma fábrica não ocupar todas.'],setor:['No máximo por setor de cada fábrica',''],provedor:['No máximo por conexão de modelo','Evita passar do limite de pedidos do provedor.'],ferramenta:['No máximo por ferramenta de cada fábrica','Para um sistema lento não prender todos os agentes.']}
function Slots({data,session,done}){
  const s=useSend(async v=>{await post('account/vagas',v,session.csrf);done('Vagas salvas.')}),{valores,limites:L}=data.vagas
  return <form className="ficha" onSubmit={s.submit} noValidate><Failure text={s.message}/>
    {Object.entries(VAGAS).map(([k,[label,help]])=><Input key={k} label={label} name={k} inputMode="numeric" defaultValue={valores[k]} help={`${help} De ${L[k].minimo} a ${L[k].maximo}.`.trim()} error={s.errors[k]}/>)}
    <Botao className="principal" disabled={s.busy}>{s.busy?'Salvando…':'Salvar vagas'}</Botao></form>
}
export default function Account({session,simulation,enter,go}){
  const [data,setData]=useState(null),[failed,fail]=useState(''),[message,notify]=useState(''),[ask,setAsk]=useState(null)
  const load=text=>{fail('');return post('account/conta',{},session.csrf).then(d=>{setData(d);if(text)notify(text)}).catch(e=>fail(e.message))}
  useEffect(()=>{load()},[session.csrf])
  const act=(op,body,text)=>post('account/'+op,body,session.csrf).then(()=>load(text))
  return <Card title="Minha conta">
    <p role="status">{message}</p><Failure text={failed}/>
    {!data?!failed&&<p>Carregando…</p>:<>
    <section><h2>Seus dados</h2>
      <dl><dt>Nome</dt><dd>{data.nome}</dd><dt>Login</dt><dd>{data.login||'—'}</dd><dt>E-mail</dt><dd>{data.email||'—'}</dd><dt>Situação</dt><dd>{data.dono?'Dono da instância':'Usuário'} desde {local(data.criado)}</dd></dl>
      <p className="ajuda">Para corrigir nome, login ou e-mail, fale com um administrador.</p></section>
    <section><h2>Senha</h2>{data.senha?<Password {...{session,enter}} done={notify}/>:<p>{simulation?'Na simulação não há senha: a entrada é pela lista de pessoas de exemplo.':'Você ainda não tem senha.'}</p>}</section>
    <section><h2>Sessões abertas</h2>
      <ul className="lista">{data.sessoes.map(s=><li key={s.id}><div><strong>{s.place}</strong>{s.atual?' · esta sessão':''}{s.kind!=='portal'?' · Modo TV':''}<p className="ajuda">Aberta em {local(s.opened)} · último uso em {local(s.seen)}</p></div>
        {!s.atual&&<Botao onClick={()=>act('encerrar',{id:s.id},'Sessão encerrada.').catch(e=>fail(e.message))}>Encerrar</Botao>}</li>)}</ul>
      {data.sessoes.length>1&&<Botao onClick={()=>setAsk('outras')}>Encerrar as outras</Botao>}</section>
    <section><h2>Seu uso</h2><p>A plataforma registra quando você entra, sai, erra a senha e usa a conta, e quantas ações faz em cada módulo. Não registra as telas que você abre. Cada acesso fica por {data.uso.retencao} dias. Só você e os administradores veem estes números.</p><Usage uso={data.uso}/></section>
    {data.dono&&<section><h2>Regras de entrada da instância</h2><Rules key={JSON.stringify(data.regras)} {...{data,session}} done={load}/></section>}
    {data.dono&&data.vagas&&<section><h2>Vagas dos agentes</h2><Slots key={JSON.stringify(data.vagas.valores)} {...{data,session}} done={load}/></section>}
    {data.dono&&<section><h2>Propriedade da instância</h2>
      {data.herdeiros.length?<><p>O dono não pode ser suspenso nem rebaixado. Você pode passar a propriedade a outro administrador ativo.</p><Botao onClick={()=>setAsk('dono')}>Passar a propriedade</Botao></>:<p>Só um administrador ativo pode receber a propriedade. Hoje não há outro nas suas fábricas.</p>}</section>}
    </>}
    {ask==='outras'&&<Dialog title="Encerrar as outras sessões?" confirm="Encerrar as outras" close={()=>setAsk(null)} run={()=>act('encerrar',{},'As outras sessões foram encerradas.')}><p>Quem estiver usando esta conta em outro navegador precisará entrar de novo. Esta sessão continua.</p></Dialog>}
    {ask==='dono'&&<Dialog title="Passar a propriedade?" confirm="Passar a propriedade" danger close={()=>setAsk(null)} run={v=>act('propriedade',v,'A propriedade mudou de pessoa.')}>{errors=><>
      <p>A pessoa escolhida passa a ser dona da instância. Você continua administrador, mas não pode desfazer sozinho.</p>
      <div className="campo"><label htmlFor="campo-pessoa">Novo dono</label><Selecao id="campo-pessoa" name="pessoa">{data.herdeiros.map(h=><option key={h.id} value={h.id}>{h.name}</option>)}</Selecao></div>
      <Input label="Sua senha atual" name="atual" type="password" required autoComplete="current-password" maxLength={400} error={errors.atual}/></>}</Dialog>}
  </Card>
}
