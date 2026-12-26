// Roteador sobre o histórico do navegador. Endereço: /<categoria>/<tela>/<registro>?aba=&busca=&pagina=
import {useSyncExternalStore} from 'react'

const ouvintes=new Set(),guardas=new Set()
let atual=ler(),posicao=history.state?.n||0
function ler(){return location.pathname+location.search}
const avisar=()=>{atual=ler();ouvintes.forEach(f=>f())}
// Quem tem alteração por salvar registra uma guarda: ela devolve uma promessa com a decisão da pessoa.
export function guardar(f){guardas.add(f);return ()=>guardas.delete(f)}
async function livre(){for(const f of [...guardas])if(!await f())return false;return true}
export async function ir(para,{trocar=false,forcar=false}={}){
  if(para===atual)return true
  const mesma=para.split('?')[0]===atual.split('?')[0]
  if(!forcar&&!mesma&&guardas.size&&!await livre())return false
  if(!trocar)posicao++
  history[trocar?'replaceState':'pushState']({n:posicao},'',para);avisar();return true
}
let volta=false
addEventListener('popstate',async e=>{
  if(volta){volta=false;return}
  const n=e.state?.n||0,passo=n-posicao,mesma=location.pathname===atual.split('?')[0]
  // O navegador já mudou o endereço. Se a pessoa preferir ficar, o endereço volta junto.
  if(guardas.size&&passo&&!mesma){
    volta=true;history.go(-passo)
    if(!await livre())return
    guardas.clear();history.go(passo);return
  }
  posicao=n;avisar()
})
addEventListener('beforeunload',e=>{if(guardas.size)e.preventDefault()})
export function useRota(){
  const texto=useSyncExternalStore(f=>{ouvintes.add(f);return ()=>ouvintes.delete(f)},()=>atual)
  const [caminho,busca='']=texto.split('?')
  return {texto,caminho,busca,consulta:Object.fromEntries(new URLSearchParams(busca))}
}
// Junta parâmetros ao endereço aberto. Valor vazio sai do endereço.
export function comConsulta(mudar,texto=atual){
  const [caminho,busca='']=texto.split('?'),q=new URLSearchParams(busca)
  for(const [k,v] of Object.entries(mudar))v===''||v===null||v===undefined?q.delete(k):q.set(k,v)
  const s=q.toString();return caminho+(s?'?'+s:'')
}
// Registro aberto a partir da lista: mesma tela, com a busca, os filtros e a página de quem estava olhando.
export function comRegistro(id='',texto=atual){
  const [caminho,busca='']=texto.split('?'),q=new URLSearchParams(busca);q.delete('ver')
  const s=q.toString();return caminho.split('/').slice(0,3).join('/')+(id?'/'+encodeURIComponent(id):'')+(s?'?'+s:'')
}
// Pergunta às guardas se dá para sair do que está aberto sem trocar de endereço.
export const podeSair=livre
