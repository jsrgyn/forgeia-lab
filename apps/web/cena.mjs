// A cena da fábrica, sem desenho: recebe fatos em ordem, diz a situação de cada agente e o que mostrar, e por quanto tempo.
// Nada aqui inventa estado. Toda mudança na tela traz o número do fato gravado que a originou.
const MINIMO=900,PRESSA=500,RAJADA=250,LINHA=400,TETO=60
export const FATOS_DE_PASSAGEM=['atribuída','transferida','entregue','pergunta','devolvida','retomada','respondida','conversa']

// A mesma conta do servidor (fatos.situacao): trabalho ativo vence; sinal breve cobre o que só espera; sem trabalho, vale o cadastro.
export function situacao(agente,regras,agora){
  const abertas=[...agente.abertas.values()],b=agente.breve,breve=b&&(agora-b.quando)/1000<regras.breves[b.fase]?b:null
  if(abertas.length){
    const topo=abertas.reduce((a,x)=>{const d=regras.ordem.indexOf(x.fase)-regras.ordem.indexOf(a.fase);return d<0||d===0&&x.n>a.n?x:a})
    return breve&&!regras.ativas.includes(topo.fase)&&breve.n>topo.n?breve:topo
  }
  return breve||null
}

export class Cena{
  // `hora`: relógio do servidor em milissegundos. `manual`: quem chama marca o tempo, com passo(). Serve ao teste.
  constructor({hora=()=>Date.now(),manual=false}={}){Object.assign(this,{hora,manual,mesas:new Map(),dono:new Map(),filas:new Map(),valor:new Map(),ouvem:new Map(),passes:[],linha:[],cursor:0,regras:null,parada:false,passou:new Map(),breves:new Set(),pessoas:new Map()})}
  // ---------- quem escuta ----------
  assina=(chave,f)=>{let s=this.ouvem.get(chave);if(!s)this.ouvem.set(chave,s=new Set());s.add(f);return ()=>s.delete(f)}
  le=chave=>this.valor.get(chave)
  poe(chave,v){this.valor.set(chave,v);this.ouvem.get(chave)?.forEach(f=>f())}
  // ---------- montagem ----------
  monta(q){
    this.regras=q.regras||this.regras;this.mesas.clear();this.dono.clear();this.filas.clear();this.passou.clear();this.breves.clear();this.passes=[]
    this.cursor=q.cursor??this.cursor;this.pessoas.clear();this.elenco(q,true);for(const x of q.abertas||[])this.aplica(x);for(const x of q.breves||[]){const m=this.mesas.get(x.agente);if(m){x.quando??=Date.parse(x.utc);m.breve=x;this.breves.add(x.agente)}}
    this.linha=(q.linha||[]).slice(-LINHA);for(const id of this.mesas.keys())this.assenta(id);this.poe('linha',this.linha);this.conta();this.poe('passes',0);if(this.breves.size)this.anda()
  }
  // Mudança de cadastro: quem continua fica como estava. Devolve quem saiu.
  elenco(q,calado){
    const velhas=this.mesas,novas=new Map();for(const m of q.mesas)novas.set(m.id,Object.assign(velhas.get(m.id)||{abertas:new Map(),breve:null},{cadastro:m.cadastro,nome:m.nome}))
    const saiu=[...velhas].filter(([k])=>!novas.has(k)).map(([,m])=>m.nome);this.mesas=novas;for(const h of q.pessoas||[])this.pessoas.set(h.id,h.nome);for(const k of [...this.filas.keys()])if(!novas.has(k))this.filas.delete(k)
    if(!calado){for(const id of novas.keys())if(!this.filas.get(id)?.length)this.assenta(id);this.conta()}return saiu
  }
  // ---------- fatos ----------
  aplica(x){
    if(!x.fase||x.marca==='fim')return
    // Quem recebe uma entrega ou uma dúvida ganha bandeja, mesmo sem responder por um agente.
    if(x.para?.quem==='pessoa'&&!this.pessoas.has(x.para.id))this.pessoas.set(x.para.id,x.para.nome)
    x.quando??=x.utc?Date.parse(x.utc):this.hora()
    const antes=this.dono.get(x.atividade);if(antes&&antes!==x.agente)this.mesas.get(antes)?.abertas.delete(x.atividade)
    const m=this.mesas.get(x.agente);if(!m){this.dono.delete(x.atividade);return}
    if(this.regras.passageira.includes(x.fase)){m.abertas.delete(x.atividade);this.dono.delete(x.atividade)}else{m.abertas.set(x.atividade,x);this.dono.set(x.atividade,x.agente)}
    if(x.fase in this.regras.breves&&(!m.breve||m.breve.n<x.n)){m.breve=x;this.breves.add(x.agente)}
  }
  // Fato já visto não entra de novo: a volta de uma queda não repete passagem.
  recebe(fatos,cursor){
    const novos=fatos.filter(x=>x.n>this.cursor);if(cursor!==undefined)this.cursor=Math.max(this.cursor,cursor);else if(novos.length)this.cursor=novos.at(-1).n
    if(!novos.length)return 0
    for(const x of novos){
      this.aplica(x);const g=this.gesto(x);if(g)this.passes.push(g)
      if(x.fase&&this.mesas.has(x.agente)){let f=this.filas.get(x.agente);if(!f)this.filas.set(x.agente,f=[]);f.push(x);if(f.length>TETO)f.splice(0,f.length-TETO)}
    }
    this.linha=[...this.linha,...novos].slice(-LINHA);this.poe('linha',this.linha);this.poe('novos',(this.valor.get('novos')||0)+novos.length);if(this.passes.length)this.poe('passes',this.passes.length)
    this.conta();this.anda();return novos.length
  }
  // O trajeto que o fato pede. A atribuição que já veio de uma transferência não desenha outra vez o mesmo documento.
  gesto(x){
    if(!FATOS_DE_PASSAGEM.includes(x.fato))return null
    const ponto=p=>p&&p.quem==='agente'&&this.mesas.has(p.id)?'mesa:'+p.id:p&&p.quem==='pessoa'?'bandeja:'+p.id:p&&p.quem==='orquestrador'?'chefia':'entrada',eu='mesa:'+x.agente,aqui=this.mesas.has(x.agente)
    const g=(de,para,tipo='documento')=>({n:x.n,de,para,tipo,agente:x.agente,texto:x.texto,demanda:x.demanda,fatos:[x.n]})
    if(x.fato==='transferida'){if(x.para)this.passou.set(x.atividade,x.para.id);return aqui?g(eu,ponto(x.para)):null}
    if(!aqui)return null
    if(x.fato==='atribuída'){const veio=this.passou.get(x.atividade)===x.agente;this.passou.delete(x.atividade);return veio?null:g(ponto(x.de),eu)}
    if(x.fato==='entregue')return g(eu,x.para?.quem==='pessoa'?ponto(x.para):'responsavel')
    if(x.fato==='pergunta')return g(eu,x.para?.quem==='pessoa'?ponto(x.para):'responsavel','pergunta')
    if(x.fato==='conversa')return x.para&&x.para.id!==x.agente?g(eu,ponto(x.para),'fala'):null
    return x.de?g(ponto(x.de),eu,x.fato==='respondida'?'resposta':'documento'):null
  }
  // Próximos trajetos a desenhar. Em rajada, trajetos iguais e seguidos viram um só, com a conta.
  proximos(vagas){
    const out=[];while(out.length<vagas&&this.passes.length){const g=this.passes.shift();if(this.passes.length>12)while(this.passes[0]&&['de','para','tipo'].every(k=>this.passes[0][k]===g[k]))g.fatos.push(...this.passes.shift().fatos);out.push(g)}
    return out
  }
  pressa(){return this.passes.length>12?500:this.passes.length>4?900:1500}
  // ---------- o que cada mesa mostra ----------
  mostra(id,x){const m=this.mesas.get(id),velho=this.valor.get('mesa:'+id),fase=x?x.fase:m.cadastro==='Ativo'?'Ocioso':m.cadastro,n=x?.n||0;if(velho&&velho.fase===fase&&velho.n===n)return;this.poe('mesa:'+id,{fase,n,fato:x?.texto||'',tipo:x?.fato||'',demanda:x?.demanda||'',desde:x?.quando||0})}
  assenta(id){const m=this.mesas.get(id);if(m)this.mostra(id,situacao(m,this.regras,this.hora()))}
  // Cada fase fica à vista por um tempo mínimo. O registro não muda; se juntar muita coisa, a troca acelera.
  passo(agora){
    let falta=false
    for(const [id,f] of this.filas){
      if(f.ate>agora){falta=true;continue}
      const x=f.shift();if(x){this.mostra(id,x);f.ate=agora+(f.length>12?RAJADA:f.length>4?PRESSA:MINIMO);falta=true}else{this.filas.delete(id);this.assenta(id)}
    }
    for(const id of this.breves){if(this.filas.has(id))continue;const b=this.mesas.get(id)?.breve;if(!b||(this.hora()-b.quando)/1000>=this.regras.breves[b.fase]){this.breves.delete(id);this.assenta(id);this.conta()}}
    return falta
  }
  anda(){
    if(this.manual||this.parada||this.relogio)return
    const bate=()=>{this.relogio=0;if(this.parada)return;const falta=this.passo(performance.now());if(falta||this.breves.size)this.relogio=setTimeout(bate,falta?90:700)};this.relogio=setTimeout(bate,0)
  }
  para(){this.parada=true;clearTimeout(this.relogio);this.relogio=0}
  segue(){this.parada=false;if(this.filas.size||this.breves.size)this.anda()}
  // Totais por fase e o que está na bandeja de cada pessoa. Saem da situação gravada, não do desenho.
  conta(){
    const fases={},bandejas={};let recebendo=0
    for(const m of this.mesas.values()){const s=situacao(m,this.regras,this.hora()),fase=s?s.fase:m.cadastro==='Ativo'?'Ocioso':m.cadastro;fases[fase]=(fases[fase]||0)+1;for(const x of m.abertas.values()){if(x.fase==='Recebendo')recebendo++;if(x.fase==='Aguardando aprovação'||x.fase==='Com dúvida'){const p=x.para?.quem==='pessoa'?x.para.id:'';const b=bandejas[p]??={decidir:0,responder:0};b[x.fase==='Com dúvida'?'responder':'decidir']++}}}
    this.poe('conta',{fases,bandejas,recebendo,pessoas:[...this.pessoas].map(([id,nome])=>({id,nome})).sort((a,b)=>!!bandejas[b.id]-!!bandejas[a.id]||a.nome.localeCompare(b.nome,'pt-BR'))})
  }
  fases(){return Object.fromEntries([...this.mesas].map(([k,m])=>{const s=situacao(m,this.regras,this.hora());return [k,s?s.fase:m.cadastro==='Ativo'?'Ocioso':m.cadastro]}))}
}

// ---------- salas ----------
export const POR_SALA=12,POR_PAGINA=6
export function salas(mesas,vazias=[]){
  const grupos=new Map();for(const m of mesas){const k=m.setor;if(!grupos.has(k))grupos.set(k,{id:k,nome:m.sala,escritorio:m.escritorio,mesas:[]});grupos.get(k).mesas.push(m)}
  const ordem=(a,b)=>a.escritorio.localeCompare(b.escritorio,'pt-BR')||a.nome.localeCompare(b.nome,'pt-BR'),out=[]
  for(const g of [...grupos.values()].sort(ordem)){
    g.mesas.sort((a,b)=>b.chefia-a.chefia||a.nome.localeCompare(b.nome,'pt-BR',{numeric:true}));const n=Math.ceil(g.mesas.length/POR_SALA)
    for(let i=0;i<n;i++)out.push({...g,id:g.id+':'+i,setor:g.id,parte:n>1?[i+1,n]:null,mesas:g.mesas.slice(i*POR_SALA,(i+1)*POR_SALA)})
  }
  return [...out,...[...vazias].sort(ordem).map(v=>({...v,id:v.id+':0',setor:v.id,parte:null,mesas:[]}))]
}
