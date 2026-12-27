// Quem está na mesa. Os traços saem do código do agente e a roupa sai da função; a fase muda o gesto e o objeto na mão.
import React from 'react'

const CORES={Verde:'#2f9c7c',Azul:'#3f7fd0',Roxo:'#8a63c9',Laranja:'#d0762c',Vermelho:'#c9503f',Cinza:'#6b7c90'}
const PELES=['#f2cdaa','#e2aa80','#c68a5e','#9a6440','#6f452b'],CABELOS=['#2a1f1b','#5a3a22','#8b5a2b','#c49a52','#7d7f86','#3b2b4a']
// Peça de roupa e o que leva na cabeça, por função do cadastro.
const ROUPAS={'Analista':['camisa','oculos'],'Arquiteto':['paleto',''],'Líder técnico':['gravata',''],'Programador':['moletom','fone'],'QA':['jaleco','oculos'],'Documentador':['sueter','oculos'],'Implantação':['colete','capacete'],'Suporte':['polo','headset'],'Conhecimento':['cardiga','oculos'],
  'Designer':['avental','boina'],'Pesquisa UX':['listras',''],'UI':['listras','boina'],'Acessibilidade':['polo','broche'],'Analista de dados':['xadrez',''],'Revisor de dados':['colete','oculos'],'DBA':['paleto','broche']}
const soma=t=>[...String(t)].reduce((a,c)=>(a*31+c.charCodeAt(0))>>>0,7)

// Um símbolo por fase. A cor ajuda; a forma e a palavra dizem.
const TRACOS={'Ocioso':'M3 6h7v4a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3zM10 7h2v3h-2M5 2v2M8 2v2','Recebendo':'M8 1v8M5 6l3 3 3-3M2 10v4h12v-4','Lendo':'M8 4C6 2 3 2 1 3v9c2-1 5-1 7 1 2-2 5-2 7-1V3c-2-1-5-1-7 1zM8 4v9','Pesquisando':'M7 2a5 5 0 1 0 0 10A5 5 0 0 0 7 2zM11 11l4 4','Pensando':'M2 3h12v7H8l-3 3v-3H2zM5 6.5h.5M8 6.5h.5M11 6.5h.5',
  'Trabalhando':'M1 4h14v8H1zM3 6.5h1M6 6.5h1M9 6.5h1M12 6.5h1M5 9.5h6','Conversando':'M1 2h9v6H5l-2 2V8H1zM12 6h3v6h-2v2l-2-2H7','Passando':'M1 8h12M9 4l4 4-4 4','Com dúvida':'M5 5a3 3 0 1 1 4 3c-1 .6-1 1-1 2M8 13v.5','Aguardando aprovação':'M4 1h8M4 15h8M5 1c0 4 6 5 6 7s-6 3-6 7M11 1c0 4-6 5-6 7s6 3 6 7',
  'Revisando':'M13 5A6 6 0 1 0 14 9M13 1v4H9','Pausado':'M5 3v10M11 3v10','Bloqueado':'M8 1a7 7 0 1 0 0 14A7 7 0 0 0 8 1zM3 3l10 10','Falha':'M8 1l7 13H1zM8 6v4M8 12v.5','Concluindo':'M2 9l4 4 8-10','Encerrando':'M4 2h8v12H4zM10 8h.5'}
export const Icone=({fase})=><svg className="icone-fase" viewBox="0 0 16 16" aria-hidden="true"><path d={TRACOS[fase]||TRACOS.Ocioso}/></svg>
export const Envelope=({tipo})=><svg viewBox="0 0 32 26" aria-hidden="true">{tipo==='fala'||tipo==='pergunta'||tipo==='resposta'?<><path className="papel" d="M2 2h28v17H14l-6 6v-6H2z"/>{tipo==='pergunta'?<path className="traco" d="M13 7a3 3 0 1 1 4 3c-1 .6-1 1-1 2M16 15v.5"/>:tipo==='resposta'?<path className="traco" d="M10 10l4 4 8-8"/>:<path className="traco" d="M9 10.5h1M15.5 10.5h1M22 10.5h1"/>}</>:<><path className="papel" d="M5 1h16l6 6v18H5z"/><path className="traco" d="M21 1v6h6M9 11h14M9 15h14M9 19h9"/></>}</svg>

function Roupa({peca,cor}){
  const claro='#f3f0e8',escuro='#26364a'
  return <g><path d="M30 78Q31 56 48 53h24q17 3 18 25z" fill={peca==='jaleco'?claro:peca==='avental'||peca==='colete'||peca==='gravata'||peca==='cardiga'?'#e9e4d8':cor}/>
    {peca==='camisa'&&<path d="M54 53l6 8 6-8M60 61v17" className="fio"/>}
    {peca==='paleto'&&<><path d="M50 53l10 14 10-14-4-1H54z" fill={claro}/><path d="M50 53l10 16 10-16M60 69v9" className="fio"/></>}
    {peca==='gravata'&&<><path d="M30 78Q31 56 46 53l12 25zM90 78Q89 56 74 53L62 78z" fill={cor}/><path d="M57 54h6l-1 5 3 13-5 5-5-5 3-13z" fill="#b8432f"/></>}
    {peca==='moletom'&&<><path d="M46 54q14 14 28 0l3 5q-17 14-34 0z" fill={escuro} opacity=".35"/><path d="M56 62v8M64 62v8" className="fio"/></>}
    {peca==='jaleco'&&<><path d="M52 53l8 12 8-12z" fill={cor}/><path d="M60 65v13M68 68h8v6h-8z" className="fio"/></>}
    {peca==='sueter'&&<path d="M36 66h48M34 72h52" stroke={claro} strokeWidth="2.5" strokeDasharray="4 3"/>}
    {peca==='colete'&&<><path d="M38 56l14-3 5 25H36zM82 56l-14-3-5 25h21z" fill={cor}/><path d="M38 66h16M66 66h17" stroke="#ffe98a" strokeWidth="3"/></>}
    {peca==='polo'&&<><path d="M51 53l9 8 9-8-3-2H54z" fill={claro}/><path d="M60 61v7" className="fio"/></>}
    {peca==='cardiga'&&<><path d="M30 78Q31 56 46 53l9 25zM90 78Q89 56 74 53l-9 25z" fill={cor}/><circle cx="58" cy="70" r="1.3"/><circle cx="58" cy="75" r="1.3"/></>}
    {peca==='avental'&&<><path d="M47 59h26v19H47z" fill={cor}/><path d="M49 59l3-6M71 59l-3-6M54 68h12" className="fio"/></>}
    {peca==='listras'&&<path d="M34 62h52M32 68h56M31 74h58" stroke={claro} strokeWidth="2.5"/>}
    {peca==='xadrez'&&<path d="M44 55v23M54 54v24M66 54v24M76 55v23M33 64h54M31 72h58" stroke={claro} strokeWidth="1.5" opacity=".8"/>}
  </g>
}
function Cabeca({peca,pele,cabelo,corte,fase}){
  const triste=fase==='Falha'||fase==='Bloqueado'
  return <g className="cabeca"><rect x="55" y="45" width="10" height="10" fill={pele}/>{corte===2&&<path d="M41 34q0-20 19-20t19 20v14H72V32H48v16h-7z" fill={cabelo}/>}
    <circle cx="60" cy="34" r="16" fill={pele}/>
    {corte===0&&<path d="M43 34q-1-19 17-19t17 19q-5-9-12-9-13 0-22 9z" fill={cabelo}/>}{corte===1&&<path d="M44 30q2-14 16-14t16 14q-16-8-32 0z" fill={cabelo}/>}{corte===2&&<path d="M44 33q2-17 16-17t16 17q-8-8-14-8t-18 8z" fill={cabelo}/>}{corte===3&&<><path d="M44 32q0-16 16-16t16 16q-14-9-32 0z" fill={cabelo}/><circle cx="60" cy="13" r="6" fill={cabelo}/></>}{corte===4&&<path d="M43 35q-4-9 3-13 3-7 11-6 7-3 12 2 8 2 8 10 1 4-1 7-3-9-9-9-14 0-24 9z" fill={cabelo}/>}
    <g className="olhos" fill="#1d2733">{fase==='Pausado'?<path d="M51 36h5M64 36h5" stroke="#1d2733" strokeWidth="1.8"/>:<><circle cx="54" cy="36" r="1.9"/><circle cx="66" cy="36" r="1.9"/></>}</g>
    <path d={triste?'M55 45q5-4 10 0':fase==='Com dúvida'?'M57 44h6':'M55 42q5 5 10 0'} className="fio"/>
    {peca==='oculos'&&<path d="M49 33h9v6h-9zM62 33h9v6h-9zM58 35h4" className="fio"/>}
    {peca==='fone'&&<><path d="M43 34q0-20 17-20t17 20" stroke="#26364a" strokeWidth="3.5" fill="none"/><rect x="40" y="31" width="6" height="11" rx="3" fill="#26364a"/><rect x="74" y="31" width="6" height="11" rx="3" fill="#26364a"/></>}
    {peca==='headset'&&<><path d="M43 34q0-20 17-20t17 20" stroke="#26364a" strokeWidth="2.5" fill="none"/><rect x="40" y="31" width="6" height="10" rx="3" fill="#26364a"/><path d="M43 41q2 8 11 7" stroke="#26364a" strokeWidth="2" fill="none"/></>}
    {peca==='capacete'&&<><path d="M43 28q1-16 17-16t17 16z" fill="#f2b632"/><rect x="39" y="26" width="42" height="4" rx="2" fill="#d99a17"/></>}
    {peca==='boina'&&<><path d="M42 25q4-14 22-12 15 2 13 10-14-5-35 2z" fill="#b8432f"/><circle cx="62" cy="12" r="2" fill="#b8432f"/></>}
    {peca==='broche'&&<circle cx="72" cy="63" r="3.2" fill="#ffd45e" className="contorno"/>}
  </g>
}
// O objeto da fase. Um grupo por vez: cem mesas não carregam o que não mostram.
function Gesto({fase,pele,tipo}){
  const mao=(x,y)=><circle cx={x} cy={y} r="4.5" fill={pele}/>,balao=<path className="papel" d="M80 4h34v18H96l-6 6v-6H80z"/>
  switch(fase){
    case 'Recebendo':return <><g className="cai"><path className="papel" d="M88 52h18v22H88z"/><path className="traco" d="M91 58h12M91 62h12M91 66h7"/></g>{mao(42,80)}{mao(82,78)}</>
    case 'Lendo':return <><path className="papel" d="M40 70q10-5 20 1 10-6 20-1v15q-10-5-20 1-10-6-20-1z"/><path className="traco" d="M60 71v15M44 75h11M44 79h11M65 75h11M65 79h11"/><path className="papel folha" d="M60 71q10-6 20-1v15q-10-5-20 1z"/>{mao(39,80)}{mao(81,80)}</>
    case 'Pesquisando':return <><g className="estante"><path className="movel" d="M2 24h22v52H2zM2 41h22M2 58h22"/><path d="M5 28h3v13H5zM10 30h3v11h-3zM15 27h4v14h-4zM5 46h4v12H5zM11 44h3v14h-3zM16 47h4v11h-4z" fill="#c9793a"/></g>{mao(42,80)}<g className="lupa"><circle cx="86" cy="62" r="9" fill="#cfe6ff" fillOpacity=".55" stroke="#26364a" strokeWidth="3"/><path d="M80 69l-8 9" stroke="#26364a" strokeWidth="4" strokeLinecap="round"/></g>{mao(72,79)}</>
    case 'Pensando':return <>{balao}<g className="pontos"><circle cx="90" cy="13" r="2.5"/><circle cx="97" cy="13" r="2.5"/><circle cx="104" cy="13" r="2.5"/></g>{mao(42,80)}{mao(66,49)}</>
    case 'Trabalhando':return <><path className="papel" d="M80 4h24v20H80z"/><g className="engrenagem">{tipo==='motor'?<path className="traco" d="M85 14h14"/>:<><circle cx="92" cy="14" r="4" className="traco"/><path className="traco" d="M92 7v3M92 18v3M85 14h3M96 14h3M87 9l2 2M95 17l2 2M97 9l-2 2M89 17l-2 2"/></>}</g><g className="digita">{mao(49,80)}</g><g className="digita outra">{mao(71,80)}</g></>
    case 'Conversando':return <g>{balao}<path className="traco fala" d="M85 10h22M85 15h14"/>{mao(42,80)}{mao(84,70)}</g>
    case 'Passando':return <><g className="entrega"><path className="papel" d="M88 44h18v22H88z"/><path className="traco" d="M91 50h12M91 54h12M91 58h7"/>{mao(88,66)}</g>{mao(42,80)}</>
    case 'Com dúvida':return <>{balao}<path className="traco forte" d="M94 9.5a3 3 0 1 1 4 3c-1 .6-1 1-1 2M97 18v.5"/><g className="acena"><path d="M86 66l6-24" stroke={pele} strokeWidth="6" strokeLinecap="round"/>{mao(92,40)}</g>{mao(42,80)}</>
    case 'Aguardando aprovação':return <><g className="espera"><path className="papel" d="M80 4h22v22H80z"/><path className="traco" d="M86 7h10M86 23h10M87 7c0 4 8 5 8 8s-8 4-8 8M95 7c0 4-8 5-8 8s8 4 8 8"/></g>{mao(48,79)}{mao(72,79)}</>
    case 'Revisando':return <><path className="papel" d="M44 68h32v18H44z"/><path className="traco" d="M48 73h20M48 77h24M48 81h12"/><g className="marca"><path d="M66 82l16-20 4 3-16 20-5 1z" fill="#c9503f" className="contorno"/>{mao(80,72)}</g>{mao(42,82)}</>
    case 'Pausado':return <><path className="papel" d="M80 4h22v20H80z"/><path className="traco forte" d="M88 9v10M95 9v10"/>{mao(48,82)}{mao(72,82)}</>
    case 'Bloqueado':return <><circle cx="94" cy="15" r="11" fill="#c9503f" className="contorno"/><path d="M87 15h14" stroke="#fff" strokeWidth="4"/>{mao(46,66)}{mao(74,66)}</>
    case 'Falha':return <><path d="M94 3l13 22H81z" fill="#e2a21b" className="contorno"/><path d="M94 11v7M94 21v.5" stroke="#1d2733" strokeWidth="2.5" strokeLinecap="round"/>{mao(45,34)}{mao(75,34)}</>
    case 'Concluindo':return <><g className="feito"><circle cx="94" cy="15" r="11" fill="#2f9c7c" className="contorno"/><path d="M88 15l4 5 8-10" stroke="#fff" strokeWidth="3" fill="none"/></g>{mao(36,52)}{mao(84,52)}</>
    default:return <><g className="vapor"><path className="traco" d="M96 66q-3-3 0-6t0-6M102 66q-3-3 0-6t0-6"/></g><path d="M91 70h15v8a5 5 0 0 1-5 5h-5a5 5 0 0 1-5-5zM106 72h4v6h-4" className="papel"/>{mao(47,82)}{mao(73,82)}</>
  }
}
export const Personagem=React.memo(function Personagem({m,fase,tipo}){
  const h=soma(m.id),[peca,cabeca]=ROUPAS[m.funcao]||['camisa',''],pele=PELES[h%5],cor=CORES[m.cor]||CORES.Azul
  return <svg className="pessoa" viewBox="0 0 120 108" aria-hidden="true">
    <path className="movel" d="M38 62q0-12 10-12h24q10 0 10 12v24H38z"/>
    <g className="corpo"><Roupa peca={peca} cor={cor}/><Cabeca peca={cabeca} pele={pele} cabelo={CABELOS[(h>>>3)%6]} corte={(h>>>6)%5} fase={fase}/></g>
    <rect x={m.chefia?2:8} y="84" width={m.chefia?116:104} height="8" rx="3" className="tampo"/><path className="movel" d="M14 92h6v14h-6zM100 92h6v14h-6z"/>{m.chefia&&<><path className="movel" d="M34 92h52v12H34z"/><path d="M60 94l1.5 3 3.5.4-2.5 2.300.7 3.300-3.200-1.700-3.200 1.700.7-3.300-2.5-2.300 3.5-.4z" fill="#ffd45e"/></>}
    {!['Lendo','Revisando'].includes(fase)&&<path className="tela" d="M50 72h20l3 12H47z"/>}
    <Gesto fase={fase} pele={pele} tipo={tipo}/>
  </svg>
})
