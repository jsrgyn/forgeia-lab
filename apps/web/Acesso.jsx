import React,{createContext,useContext,useState,useEffect,useRef} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {post} from './api.js'
import {Faixa} from './Casca.jsx'
import './acesso.css'

export const RULE='De 12 a 128 caracteres. Espaços e acentos valem. Não é preciso usar símbolo. Uma frase curta funciona bem. Não use senha comum, nem seu nome, login ou e-mail.'
const JOBS=[['','Nenhuma por enquanto'],['Produto','Produto · define e aceita'],['Autoria','Autoria · escreve o pedido'],['Engenharia','Engenharia · revisa a solução'],['QA','QA · testa'],['Operações','Operações · aprova a entrega']]

// Força em texto, só como orientação. Quem decide é o servidor.
export function strength(text){
  const n=[...text].length,kinds=new Set(text).size
  if(!n)return ''
  if(n<12)return `Curta: faltam ${12-n} caracteres`
  if(kinds<5)return 'Fraca: repete poucos caracteres'
  if(n<16||kinds<9)return 'Aceitável: mais palavras deixam a senha melhor'
  return n<24?'Boa':'Muito boa'
}
export function Input({label,name,help,error,type='text',...rest}){
  const [seen,show]=useState(false),id='campo-'+name,secret=type==='password'
  const notes=[help&&id+'-ajuda',error&&id+'-erro'].filter(Boolean).join(' ')
  return <div className="campo">
    <label htmlFor={id}>{label}</label>
    <div className={secret?'com-botao':undefined}>
      <Caixa id={id} name={name} type={secret&&seen?'text':type} aria-invalid={!!error||undefined} aria-describedby={notes||undefined} {...rest}/>
      {secret&&<Botao type="button" aria-pressed={seen} aria-controls={id} aria-label={(seen?'Esconder ':'Mostrar ')+label.toLowerCase()} onClick={()=>show(!seen)}>{seen?'Esconder':'Mostrar'}</Botao>}
    </div>
    {help&&<p id={id+'-ajuda'} className="ajuda">{help}</p>}
    {error&&<p id={id+'-erro'} className="erro">{error}</p>}
  </div>
}
// Senha nova com a regra antes do erro, força em texto e confirmação.
export function NewPassword({errors={},label='Senha',again='Repita a senha'}){
  const [text,setText]=useState('')
  return <>
    <Input label={label} name="senha" type="password" required autoComplete="new-password" maxLength={400} help={RULE} error={errors.senha} onChange={e=>setText(e.target.value)}/>
    <p className="forca" role="status">{text&&<>Força da senha: <strong>{strength(text)}</strong></>}</p>
    <Input label={again} name="confirma" type="password" required autoComplete="new-password" maxLength={400} error={errors.confirma}/>
  </>
}
// Envia um formulário, mostra o erro junto do campo e leva o foco ao primeiro deles.
export function useSend(run){
  const [state,set]=useState({busy:false,message:'',errors:{}}),form=useRef(null)
  async function submit(e){
    e.preventDefault();form.current=e.currentTarget
    const values=Object.fromEntries(new FormData(e.currentTarget))
    set({busy:true,message:'',errors:{}})
    try{await run(values);set({busy:false,message:'',errors:{}})}
    catch(x){set({busy:false,message:x.message,errors:x.fields||{}})}
  }
  useEffect(()=>{if(state.message)(form.current?.querySelector('[aria-invalid]')||form.current?.querySelector('[role=alert]'))?.focus()},[state])
  return {...state,submit}
}
// Dentro da plataforma o título e a volta são da casca; fora dela, a ficha traz os seus.
export const Dentro=createContext(false)
export function Card({title,children,tag='Cadastro'}){
  const top=useRef(null),dentro=useContext(Dentro)
  useEffect(()=>{if(dentro)return;document.title=title+' · ForgeIA Lab';top.current?.focus()},[title])
  if(dentro)return <div className="acesso">{children}</div>
  return <main className="acesso fora"><Faixa/><header><strong><b>◈</b> ForgeIA Lab</strong><small>{tag}</small></header>
    <h1 ref={top} tabIndex={-1}>{title}</h1>{children}</main>
}
export const Failure=({text})=>text?<p role="alert" className="erro geral" tabIndex={-1}>{text}</p>:null

export function FirstAccess({enter}){
  const s=useSend(async v=>enter(await post('account/primeiro',v)))
  return <Card title="Primeiro acesso">
    <p>Crie o dono desta instância. Ele administra usuários, perfis e fábricas. O convite aparece no terminal de quem instalou a plataforma.</p>
    <form className="ficha" onSubmit={s.submit} noValidate>
      <Failure text={s.message}/>
      <Input label="Convite" name="convite" required autoComplete="off" spellCheck={false} maxLength={200} help="Cole o código inteiro. Vale 24 horas e uma única vez." error={s.errors.convite}/>
      <Input label="Nome completo" name="nome" required autoComplete="name" maxLength={120} error={s.errors.nome}/>
      <Input label="E-mail" name="email" type="email" required autoComplete="email" maxLength={254} help="Também serve para entrar. A plataforma não envia mensagens." error={s.errors.email}/>
      <Input label="Login" name="login" required autoComplete="username" autoCapitalize="none" spellCheck={false} maxLength={40} help="De 3 a 40 letras sem acento, números, ponto, hífen ou sublinhado." error={s.errors.login}/>
      <NewPassword errors={s.errors}/>
      <Botao className="principal" disabled={s.busy}>{s.busy?'Criando…':'Criar conta e entrar'}</Botao>
    </form>
  </Card>
}
export function LoginForm({enter,fabrica='',quem=''}){
  const s=useSend(async v=>enter(await post('account/entrar',{...v,fabrica})))
  return <form className="ficha" onSubmit={s.submit} noValidate>
    <Failure text={s.message}/>
    <Input label="Login ou e-mail" name="quem" defaultValue={quem} required autoComplete="username" autoCapitalize="none" spellCheck={false} maxLength={254} error={s.errors.quem}/>
    <Input label="Senha" name="senha" type="password" required autoComplete="current-password" maxLength={400} error={s.errors.senha}/>
    <Botao className="principal" disabled={s.busy}>{s.busy?'Entrando…':'Entrar'}</Botao>
  </form>
}
export function Login({enter,go}){
  return <Card title="Entrar" tag="Acesso">
    <LoginForm enter={enter}/>
    <details><summary>Esqueci a senha</summary>
      <p>Peça a um administrador. Ele cria uma senha provisória, e você escolhe outra ao entrar. A plataforma não envia mensagens.</p>
      <p>Você é o dono e não há outro administrador? Peça a quem instalou para rodar <code>sh lab32 recuperar</code> no terminal e use o código recebido.</p>
      <Botao type="button" onClick={()=>go('/recuperar')}>Tenho um código de recuperação</Botao></details>
  </Card>
}
export function Recover({enter,go}){
  const s=useSend(async v=>enter(await post('account/recuperar',v)))
  return <Card title="Recuperar o acesso do dono" tag="Acesso">
    <p>Use o código mostrado no terminal. A senha nova encerra as sessões abertas dessa conta.</p>
    <form className="ficha" onSubmit={s.submit} noValidate>
      <Failure text={s.message}/>
      <Input label="Código de recuperação" name="codigo" required autoComplete="off" spellCheck={false} maxLength={200} help="Vale 1 hora e uma única vez." error={s.errors.codigo}/>
      <NewPassword errors={s.errors} label="Nova senha" again="Repita a nova senha"/>
      <Botao className="principal" disabled={s.busy}>{s.busy?'Salvando…':'Definir senha e entrar'}</Botao>
    </form>
    <Botao type="button" onClick={()=>go('/entrar')}>Voltar para a entrada</Botao>
  </Card>
}
export function MustChange({session,enter,leave}){
  const s=useSend(async v=>enter(await post('account/senha',v,session.csrf)))
  return <Card title="Escolha sua senha" tag="Acesso">
    <p>{session.name}, você entrou com uma senha provisória. Escolha a sua para continuar.</p>
    <form className="ficha" onSubmit={s.submit} noValidate>
      <Failure text={s.message}/><NewPassword errors={s.errors} label="Nova senha" again="Repita a nova senha"/>
      <Botao className="principal" disabled={s.busy}>{s.busy?'Salvando…':'Salvar senha e continuar'}</Botao>
    </form>
    <Botao type="button" onClick={leave}>Sair</Botao>
  </Card>
}
// Sessão terminada: a entrada abre por cima. O que estava digitado atrás continua lá.
export function Again({session,simulation,enter}){
  const box=useRef(null),[error,fail]=useState('')
  useEffect(()=>{box.current?.showModal()},[])
  const back=()=>post('session/'+session.person,{project:session.project}).then(enter,e=>fail(e.message))
  return <dialog ref={box} className="acesso janela" aria-labelledby="sessao-terminou" onCancel={e=>e.preventDefault()}>
    <h1 id="sessao-terminou" tabIndex={-1}>Sua sessão terminou</h1>
    <p>Entre de novo para continuar de onde parou. O que você digitou nesta tela não foi perdido.</p>
    {simulation?<><Failure text={error}/><Botao className="principal" onClick={back}>Voltar como {session.name}</Botao></>:<LoginForm enter={enter} fabrica={session.project||''}/>}
  </dialog>
}
export function Welcome({session,enter,leave}){
  const s=useSend(async v=>enter(await post('account/fabrica',v,session.csrf)))
  return <Card title={'Boas-vindas, '+session.name.split(' ')[0]}>
    <p>Sua conta está pronta e você é o dono desta instância. Falta criar a primeira fábrica: a organização em que ficam escritórios, setores, pessoas, agentes e demandas. Depois dela, o roteiro de implantação mostra cada próximo passo.</p>
    <form className="ficha" onSubmit={s.submit} noValidate>
      <Failure text={s.message}/>
      <Input label="Nome da fábrica" name="nome" required maxLength={80} help="Pode ser alterado depois." error={s.errors.nome}/>
      <Input label="Primeiro módulo" name="modulo" defaultValue="Geral" maxLength={60} help="Um assunto ou produto da fábrica. Se não souber, deixe Geral." error={s.errors.modulo}/>
      <div className="campo"><label htmlFor="campo-funcao">Sua função no processo</label>
        <Selecao id="campo-funcao" name="funcao" defaultValue="" aria-describedby="campo-funcao-ajuda">{JOBS.map(([v,t])=><option key={v} value={v}>{t}</option>)}</Selecao>
        <p id="campo-funcao-ajuda" className="ajuda">O perfil abre as telas. A função diz quais etapas de uma demanda você decide. Quem escreve não aprova o próprio trabalho.</p></div>
      <Botao className="principal" disabled={s.busy}>{s.busy?'Criando…':'Criar a primeira fábrica'}</Botao>
    </form>
    <Botao type="button" onClick={leave}>Sair</Botao>
  </Card>
}
