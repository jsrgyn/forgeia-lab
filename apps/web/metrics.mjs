// Fuso da fábrica aberta. Vem com a sessão; antes de entrar vale o de Brasília.
export let zone='America/Sao_Paulo'
export const published='Publicada em laboratório'
let date=new Intl.DateTimeFormat('sv-SE',{timeZone:zone})
export function usarFuso(z){if(!z||z===zone)return;zone=z;date=new Intl.DateTimeFormat('sv-SE',{timeZone:z})}
export const hoje=()=>day(Date.now())
export const day=utc=>date.format(new Date(utc))
export const local=utc=>new Date(utc).toLocaleString('pt-BR',{timeZone:zone})
export function duration(ms){
  if(ms<1000)return Math.round(ms)+' ms'
  const [unit,scale]=ms<60000?['s',1000]:ms<3600000?['min',60000]:ms<86400000?['h',3600000]:['d',86400000]
  return (ms/scale).toLocaleString('pt-BR',{maximumFractionDigits:1})+' '+unit
}
