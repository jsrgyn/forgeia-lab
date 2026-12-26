import React,{useState,useEffect} from 'react'
import {post} from './api.js'
import {local} from './metrics.mjs'
import {Usage} from './Usuarios.jsx'
import {Card,Input,NewPassword,Failure,useSend} from './Acesso.jsx'

export function Dialog({title,children,confirm,run,close,danger=false}){
  const box=React.useRef(null),s=useSend(async v=>{await run(v);close()})
  useEffect(()=>{box.current?.showModal()},[])
  return <dialog ref={box} className="acesso janela" aria-labelledby="janela-titulo" onClose={close}>
    <h2 id="janela-titulo">{title}</h2>
    <form className="ficha" onSubmit={s.submit} noValidate><Failure text={s.message}/>
      {typeof children==='function'?children(s.errors):children}
      <div className="acoes"><button className={danger?'principal perigo':'principal'} disabled={s.busy}>{s.busy?'Aguarde…':confirm}</button><button type="button" onClick={close}>Cancelar</button></div></form>
  </dialog>
}
function Password({session,enter,done}){
  const s=useSend(async v=>{enter(await post('account/senha',v,session.csrf));done('Senha trocada. As outras sessões foram encerradas.')})
  return <form className="ficha" onSubmit={s.submit} noValidate><Failure text={s.message}/>
    <Input label="Senha atual" name="atual" type="password" required autoComplete="current-password" maxLength={400} error={s.errors.atual}/>
    <NewPassword errors={s.errors} label="Nova senha" again="Repita a nova senha"/><button className="principal" disabled={s.busy}>{s.busy?'Salvando…':'Trocar senha'}</button></form>
}
function Rules({data,session,done}){
  const s=useSend(async v=>{await post('account/regras',v,session.csrf);done('Regras de entrada salvas.')}),L=data.limites
  return <form className="ficha" onSubmit={s.submit} noValidate><Failure text={s.message}/>
    <Input label="Minutos sem uso até pedir a senha" name="inatividade" inputMode="numeric" defaultValue={data.regras.inatividade} help={`De ${L.inatividade.minimo} a ${L.inatividade.maximo}. Vale já na próxima ação de todos.`} error={s.errors.inatividade}/>
    <Input label="Horas no total, mesmo em uso" name="total" inputMode="numeric" defaultValue={data.regras.total} help={`De ${L.total.minimo} a ${L.total.maximo}. Vale para quem entrar a partir de agora.`} error={s.errors.total}/>
    <button className="principal" disabled={s.busy}>{s.busy?'Salvando…':'Salvar regras'}</button></form>
}
export default function Account({session,simulation,enter,go}){
  const [data,setData]=useState(null),[failed,fail]=useState(''),[message,notify]=useState(''),[ask,setAsk]=useState(null)
  const load=text=>{fail('');return post('account/conta',{},session.csrf).then(d=>{setData(d);if(text)notify(text)}).catch(e=>fail(e.message))}
  useEffect(()=>{load()},[session.csrf])
  const act=(op,body,text)=>post('account/'+op,body,session.csrf).then(()=>load(text))
  return <Card title="Minha conta">
    <button type="button" onClick={()=>go('/')}>Voltar para a plataforma</button>
    <p role="status">{message}</p><Failure text={failed}/>
    {!data?!failed&&<p>Carregando…</p>:<>
    <section><h2>Seus dados</h2>
      <dl><dt>Nome</dt><dd>{data.nome}</dd><dt>Login</dt><dd>{data.login||'—'}</dd><dt>E-mail</dt><dd>{data.email||'—'}</dd><dt>Situação</dt><dd>{data.dono?'Dono da instância':'Usuário'} desde {local(data.criado)}</dd></dl>
      <p className="ajuda">Para corrigir nome, login ou e-mail, fale com um administrador.</p></section>
    <section><h2>Senha</h2>{data.senha?<Password {...{session,enter}} done={notify}/>:<p>{simulation?'Na simulação não há senha: a entrada é pela lista de pessoas de exemplo.':'Você ainda não tem senha.'}</p>}</section>
    <section><h2>Sessões abertas</h2>
      <ul className="lista">{data.sessoes.map(s=><li key={s.id}><div><strong>{s.place}</strong>{s.atual?' · esta sessão':''}{s.kind!=='portal'?' · Modo TV':''}<p className="ajuda">Aberta em {local(s.opened)} · último uso em {local(s.seen)}</p></div>
        {!s.atual&&<button onClick={()=>act('encerrar',{id:s.id},'Sessão encerrada.').catch(e=>fail(e.message))}>Encerrar</button>}</li>)}</ul>
      {data.sessoes.length>1&&<button onClick={()=>setAsk('outras')}>Encerrar as outras</button>}</section>
    <section><h2>Seu uso</h2><p>A plataforma registra quando você entra, sai, erra a senha e usa a conta, e quantas ações faz em cada módulo. Não registra as telas que você abre. Cada acesso fica por {data.uso.retencao} dias. Só você e os administradores veem estes números.</p><Usage uso={data.uso}/></section>
    {data.dono&&<section><h2>Regras de entrada da instância</h2><Rules key={JSON.stringify(data.regras)} {...{data,session}} done={load}/></section>}
    {data.dono&&<section><h2>Propriedade da instância</h2>
      {data.herdeiros.length?<><p>O dono não pode ser suspenso nem rebaixado. Você pode passar a propriedade a outro administrador ativo.</p><button onClick={()=>setAsk('dono')}>Passar a propriedade</button></>:<p>Só um administrador ativo pode receber a propriedade. Hoje não há outro nas suas fábricas.</p>}</section>}
    </>}
    {ask==='outras'&&<Dialog title="Encerrar as outras sessões?" confirm="Encerrar as outras" close={()=>setAsk(null)} run={()=>act('encerrar',{},'As outras sessões foram encerradas.')}><p>Quem estiver usando esta conta em outro navegador precisará entrar de novo. Esta sessão continua.</p></Dialog>}
    {ask==='dono'&&<Dialog title="Passar a propriedade?" confirm="Passar a propriedade" danger close={()=>setAsk(null)} run={v=>act('propriedade',v,'A propriedade mudou de pessoa.')}>{errors=><>
      <p>A pessoa escolhida passa a ser dona da instância. Você continua administrador, mas não pode desfazer sozinho.</p>
      <div className="campo"><label htmlFor="campo-pessoa">Novo dono</label><select id="campo-pessoa" name="pessoa">{data.herdeiros.map(h=><option key={h.id} value={h.id}>{h.name}</option>)}</select></div>
      <Input label="Sua senha atual" name="atual" type="password" required autoComplete="current-password" maxLength={400} error={errors.atual}/></>}</Dialog>}
  </Card>
}
