// Telas da plataforma. O registro único é telas.json: menu, busca, endereços e proxy leem dali.
import registro from './telas.json'

export const categorias=registro.categorias
export const telas=registro.telas
const antigos=registro.antigos||{}
export const sem=t=>String(t).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
// Página que não é módulo da API e a permissão de página que a abre.
export const PAGINA={'Fábrica ao vivo':'Operação','Regras':'Conhecimento'}
// Página que conversa com um módulo da API: abre para quem pode ler esse módulo.
const DO_MODULO={'Conteúdo das bases':'Conhecimento · RAG','Testar conhecimento':'Conhecimento e RAG','Memória':'Memória e provas','Memória por agente':'Memória e provas','Organograma':'Pessoas e agentes','Profissões':'Pessoas e agentes'}

export function podeParte(p,rights,session){
  const modulo=p.modulo||DO_MODULO[p.pagina]
  if(modulo)return !rights?.modulos||modulo in rights.modulos
  if(['Usuários','Perfis','Padrões','Telas','Fábricas'].includes(p.pagina))return !!session.admin
  if(p.pagina==='Regras'&&!session.editorial)return false
  // O roteiro fala da fábrica inteira: aparece para quem lê a estrutura.
  if(['Roteiro','Prontidão','Modelos prontos','Afastamentos'].includes(p.pagina))return session.extras!==false&&(!rights?.modulos||'Estrutura' in rights.modulos)
  if(p.pagina==='Peças da interface')return !!session.trial
  return !rights?.paginas||rights.paginas.includes(PAGINA[p.pagina]||p.pagina)
}
export const partes=(t,rights,session)=>t.partes.filter(p=>podeParte(p,rights,session))
export const visiveis=(rights,session)=>telas.filter(t=>partes(t,rights,session).length)
export const endereco=(t,p,registro='')=>`/${t.categoria}/${t.chave}`+(registro?'/'+encodeURIComponent(registro):'')+(p&&t.partes.length>1&&p!==t.partes[0]?'?aba='+p.chave:'')
// Tela e aba de um módulo pelo nome que a API usa, ou pela página.
export function achar(nome){for(const t of telas)for(const p of t.partes)if((p.modulo||p.pagina)===nome||p.tambem?.includes(nome))return {tela:t,parte:p}}
export function rotaDe(nome,registro=''){const x=achar(nome);return x?endereco(x.tela,x.parte,registro):'/'}

// Endereço → tela. Endereço antigo devolve o destino novo.
export function resolver(caminho,consulta={}){
  const [cat,chave,...resto]=caminho.split('/').filter(Boolean)
  const t=telas.find(x=>x.categoria===cat&&x.chave===chave)
  let registro=''
  try{registro=decodeURIComponent(resto.join('/'))}catch{}
  if(t){
    // Aba com nome antigo: leva à atual. O registro que ela abria vira filtro quando deixou de ser um registro.
    const velha=consulta.aba&&t.partes.find(p=>consulta.aba in (p.antes||{}))
    if(velha){const filtro=velha.antes[consulta.aba];return {ir:endereco(t,velha,filtro?'':registro)+(filtro&&registro?`&${filtro}=${encodeURIComponent(registro)}`:'')}}
  }
  if(t)return {tela:t,parte:t.partes.find(p=>p.chave===consulta.aba)||t.partes[0],registro}
  const novo=antigos[`${cat}/${chave}`]
  if(novo){const [c,q]=novo.split('?');return {ir:'/'+c+(resto.length?'/'+resto.join('/'):'')+(q?'?'+q:'')}}
  return null
}
// Busca por nome atual, nome antigo, descrição e palavras de uso comum. Quem casa melhor vem primeiro.
const VAZIAS=new Set('a o as os um uma de da do das dos em no na nos nas para por com que e ou meu minha ver abrir este esta'.split(' '))
// Casa pelo começo da palavra: “ia” não pode achar “avaliação”.
const tem=(texto,raiz)=>texto.split(/[^a-z0-9]+/).some(y=>y.startsWith(raiz))
export function buscar(texto,rights,session){
  const q=sem(texto).trim();if(!q)return []
  const todas=q.split(/[^a-z0-9]+/).filter(Boolean),pede=todas.filter(x=>!VAZIAS.has(x)&&x.length>1),termos=pede.length?pede:todas,achados=[]
  for(const t of visiveis(rights,session))for(const p of partes(t,rights,session)){
    const nomes=[t.nome,p.nome,p.modulo||p.pagina].map(sem),frase=sem(p.sobre||t.sobre),fracas=sem(t.palavras+' '+(p.palavras||''))+' '+sem(t.sobre)
    let n=nomes.includes(q)?1000:nomes.some(x=>x.startsWith(q))?300:0,casou=0
    for(const w of termos){
      const raiz=w.length>5?w.slice(0,-2):w
      const v=nomes.some(x=>x.split(/[^a-z0-9]+/).some(y=>y.startsWith(raiz)))?12:tem(sem(p.palavras||''),raiz)?10:tem(frase,raiz)?7:tem(fracas,raiz)?5:0
      if(v){casou++;n+=v}
    }
    if(n&&casou+(n>=300)>=Math.ceil(termos.length/2))achados.push({tela:t,parte:p,n:n+casou*4})
  }
  return achados.sort((a,b)=>b.n-a.n).slice(0,12)
}
