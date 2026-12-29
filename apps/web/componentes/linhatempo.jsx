// Linha do tempo. O TailGrids não tem esta peça; escrita aqui, com o mesmo estilo. itens: [{id,titulo,quando,texto}]
import React from 'react'
export const LinhaTempo=({itens,rotulo})=><ol data-slot="linha-tempo" aria-label={rotulo} className="historico">{itens.map(x=><li key={x.id}><strong>{x.titulo}</strong>{x.texto&&<span>{x.texto}</span>}<small>{x.quando}</small></li>)}</ol>
