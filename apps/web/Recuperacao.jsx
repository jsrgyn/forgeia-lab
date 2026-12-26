import React from 'react'
import {Dados,Detalhes} from './Pecas.jsx'
import {dataHora} from './Colecao.jsx'
export default function Recuperacao({data}){
 const r=data.status,atrasada=!r.time||Date.now()-Date.parse(r.time)>70*60000
 return <section><h2>Central de recuperação</h2>
   <p>Mostra se as cópias de segurança estão em dia. Elas guardam o banco, os documentos, as versões e as execuções. Nenhuma chave aparece no portal.</p>
   <p role={atrasada||r.category?'alert':'status'}>{r.state||'Sem comprovante de cópia'} {r.category}{atrasada&&' · Confira o agendamento e a última cópia.'}</p>
   {r.time&&<Dados itens={[['Última verificação',dataHora(r.time)],['Ambiente',{simulation:'Simulação',staging:'Homologação',production:'Produção'}[r.environment]||r.environment],['Duração',r.seconds===undefined?'':r.seconds+' s'],r.snapshotAge!==undefined&&['Idade da cópia testada',r.snapshotAge+' s']]}/>}
   <h3>Como agir</h3>
   <p>Copiar e restaurar são feitos por quem opera o servidor, no terminal. Restaure sempre em um destino vazio e confira os efeitos antes de liberar as filas.</p>
   <Detalhes titulo="Comandos para o operador" itens={{'Listar cópias':'sh recovery38 list','Fazer cópia':'sh recovery38 backup','Testar uma cópia':'sh recovery38 test ID','Restaurar uma cópia':'sh recovery38 restore ID'}}/>
 </section>
}
