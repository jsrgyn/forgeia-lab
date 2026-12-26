// Chamada única ao servidor. O erro leva a situação e, quando houver, a mensagem de cada campo.
let touched=Date.now(),expired=()=>{}
for(const e of ['pointerdown','keydown','wheel','touchstart'])addEventListener(e,()=>{touched=Date.now()},{passive:true,capture:true})
// Atualização automática sem ninguém mexendo não renova a sessão.
export const idle=()=>Date.now()-touched>60000?{'X-Idle':'1'}:{}
export function onExpired(f){expired=f}
export const lost=csrf=>expired(csrf)
export async function post(path,body={},csrf=''){
  let res
  try{res=await fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json','X-Lab':'1','X-CSRF':csrf,...idle()},body:JSON.stringify(body)})}
  catch{throw Error('Sem resposta do servidor. Confira se o portal está aberto e tente de novo')}
  if(res.status===413)throw Error('Conteúdo acima do limite aceito por esta tela')
  if(res.status===502)throw Error('Serviço temporariamente indisponível; tente novamente')
  // Resposta que não é da API (serviço reiniciando, erro interno) vira uma frase, nunca texto de programa.
  const result=await res.json().catch(()=>{throw Object.assign(Error('A plataforma não conseguiu responder agora. Tente de novo em instantes'),{status:res.status,fields:{}})})
  if(res.ok)return result
  // Sessão terminada no meio do trabalho: a entrada abre por cima e a tela de trás continua como estava.
  if(res.status===401&&csrf)expired(csrf)
  const fields=result.detail?.campos
  const error=Error(typeof result.detail==='string'?result.detail:fields?'Confira os campos marcados':'Verifique os dados da solicitação')
  throw Object.assign(error,{status:res.status,fields:fields||{}})
}
