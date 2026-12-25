// Chamada única ao servidor. O erro leva a situação e, quando houver, a mensagem de cada campo.
export async function post(path,body={},csrf=''){
  let res
  try{res=await fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json','X-Lab':'1','X-CSRF':csrf},body:JSON.stringify(body)})}
  catch{throw Error('Sem resposta do servidor. Confira se o portal está aberto e tente de novo')}
  if(res.status===413)throw Error('Conteúdo acima do limite aceito por esta tela')
  if(res.status===502)throw Error('Serviço temporariamente indisponível; tente novamente')
  const result=await res.json()
  if(res.ok)return result
  const fields=result.detail?.campos
  const error=Error(typeof result.detail==='string'?result.detail:fields?'Confira os campos marcados':'Verifique os dados da solicitação')
  throw Object.assign(error,{status:res.status,fields:fields||{}})
}
