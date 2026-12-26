import React from 'react'

export default function Recuperacao({data}){
 const r=data.status
 const stale=!r.time||Date.now()-Date.parse(r.time)>70*60000
 return <section><h2>Central de recuperação</h2>
   <p>Operação restrita · PostgreSQL, documentos, versões, vínculos e execuções. Nenhuma chave disponível no portal.</p>
   <p role={stale||r.category?'alert':'status'}>{r.state||'Sem comprovante'} {r.category} {stale&&' · Verifique o agendamento e a última cópia.'}</p>
   {r.time&&<article>{r.environment} · {new Date(r.time).toLocaleString('pt-BR')} · {r.seconds??'—'} s</article>}
   {r.snapshotAge!==undefined&&<p>Idade da cópia no ensaio {r.snapshotAge} s · filas suspensas</p>}
   <h3>Console local do operador</h3>
   <pre>sh recovery38 list{'\n'}sh recovery38 backup{'\n'}sh recovery38 test ID{'\n'}sh recovery38 restore ID</pre>
   <p>Confira FORGEIA_ENV no terminal. Restaure em destino vazio e reconcilie os efeitos antes de liberar filas. Consulte docs/ciclo-3/etapa-38.md.</p>
 </section>
}
