export const zone='America/Sao_Paulo'
export const published='Publicada em laboratório'
const date=new Intl.DateTimeFormat('sv-SE',{timeZone:zone})
export const day=utc=>date.format(new Date(utc))
export const local=utc=>new Date(utc).toLocaleString('pt-BR',{timeZone:zone})
export function duration(ms){
  if(ms<1000)return Math.round(ms)+' ms'
  const [unit,scale]=ms<60000?['s',1000]:ms<3600000?['min',60000]:ms<86400000?['h',3600000]:['d',86400000]
  return (ms/scale).toLocaleString('pt-BR',{maximumFractionDigits:1})+' '+unit
}
function monday(utc){
  const d=new Date(day(utc)+'T00:00Z')
  d.setUTCDate(d.getUTCDate()-(d.getUTCDay()+6)%7)
  return d.toISOString().slice(0,10)
}
const sectors={
  Produto:['Análise','Especificação em revisão','Documentação','Cancelada','Rejeitada'],
  Engenharia:['Viabilidade','Plano em revisão','Desenvolvimento','Revisão de código','Integração'],
  Qualidade:['QA','Versão congelada','Validação final'],
  Operações:['Elegível','Autorização de implantação',published],
  Suporte:['Falha']
}
export const teams=Object.keys(sectors)
function sector(event){
  const stage=['Bloqueada','Devolvida'].includes(event.state)?event.source:event.state
  return teams.find(t=>sectors[t].includes(stage))||'Produto'
}
export function dashboard(data,f){
  const within=e=>(!f.from||day(e.utc)>=f.from)&&(!f.to||day(e.utc)<=f.to)
  const rows=[]
  for(const [code,events] of Object.entries(data.items)){
    const item=events.at(-1), c=item.content
    if(f.priority&&c.prioridade!==f.priority||f.owner&&c.responsavel!==f.owner)continue
    if(![code,item.state,...Object.values(c)].join(' ').toLowerCase().includes((f.search||'').trim().toLowerCase()))continue
    const defects=data.defects.filter(d=>d.code===code&&within(d))
    const jobs=data.jobs.filter(j=>j.code===code)
    const activity=events.filter(within)
    if(!activity.length&&!defects.length)continue
    const blocked=c.dependencias.filter(id=>data.items[id].at(-1).state!==published)
    const alerts=[]
    if(blocked.length)alerts.push('Aguarda '+blocked.join(', '))
    if(!c.regras)alerts.push('Regra ausente')
    if(['Falha','Devolvida','Bloqueada'].includes(item.state))alerts.push(item.reason)
    if(jobs.some(j=>j.version===item.version&&j.state==='falhas'))alerts.push('Agente com falha')
    if(defects.length)alerts.push('Defeito pós-versão')
    const decisions=activity.filter(e=>['Aprovar','Devolver','Rejeitar'].includes(e.action))
    const qa=decisions.filter(e=>e.role==='QA')
    const wait=decisions.reduce((sum,e)=>sum+Date.parse(e.utc)-Date.parse(events[e.version-2].utc),0)
    const release=activity.find(e=>e.state===published)
    const start=events.findLastIndex(e=>e.state!==item.state)+1
    rows.push({code,item,alerts,defects,jobs,release,wait,qa,decisions,team:sector(item),
      since:events[start].utc,cycle:release&&Date.parse(release.utc)-Date.parse(events[0].utc),
      mine:Object.keys(data.options[code]).some(a=>!['Bloquear','Falhar','Editar','Cancelar'].includes(a))})
  }
  const cards=[]
  function card(label,list,value=list.length,n=list.length,note='demandas'){
    cards.push({label,list,value,n,note})
  }
  card('Com atividade',rows)
  card('Na minha fila',rows.filter(r=>r.mine))
  card('Bloqueadas',rows.filter(r=>r.item.state==='Bloqueada'))
  card('Com alertas',rows.filter(r=>r.alerts.length))
  const releases=rows.filter(r=>r.release)
  const waits=rows.filter(r=>r.decisions.length)
  const average=(list,key)=>list.length?duration(list.reduce((s,r)=>s+r[key],0)/list.length):'Sem dados'
  card('Criação até publicação',releases,average(releases,'cycle'),releases.length,'publicadas · média')
  card('Espera por aprovação',waits,average(waits,'wait'),waits.length,'demandas · média acumulada')
  const evaluated=rows.filter(r=>r.qa.length)
  const returned=evaluated.filter(r=>r.qa.some(e=>e.action==='Devolver'))
  card('Retrabalho de QA',returned,evaluated.length?(returned.length/evaluated.length).toLocaleString('pt-BR',{style:'percent',maximumFractionDigits:1}):'Sem dados',evaluated.length,'avaliadas · '+returned.length+' devolvidas')
  card('Avaliadas por QA',evaluated)
  const affected=rows.filter(r=>r.defects.length)
  card('Defeitos pós-versão',affected,affected.reduce((s,r)=>s+r.defects.length,0),affected.length,'demandas afetadas')
  const weeks=[...new Set(releases.map(r=>monday(r.release.utc)))].sort().reverse()
  for(const week of weeks)card('Semana de '+week.split('-').reverse().join('/'),releases.filter(r=>monday(r.release.utc)===week))
  if(!weeks.length)card('Concluídas por semana',[],'Sem dados')
  return {rows,cards}
}
