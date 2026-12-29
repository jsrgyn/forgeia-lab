// Troca de página. Adaptada do pagination do TailGrids: são botões, porque a página muda sem sair da tela.
import React from 'react'
import {ChevronLeft,ChevronRight} from 'lucide-react'
import {Botao} from './base.jsx'
export const Passos=({pagina,paginas,mudar})=><div className="flex flex-wrap items-center gap-2"><Botao type="button" tamanho="curto" disabled={pagina<2} onClick={()=>mudar(pagina-1)}><ChevronLeft aria-hidden="true" size={18}/>Anterior</Botao><span className="px-1 text-sm tabular-nums">Página {pagina} de {paginas}</span><Botao type="button" tamanho="curto" disabled={pagina>=paginas} onClick={()=>mudar(pagina+1)}>Próxima<ChevronRight aria-hidden="true" size={18}/></Botao></div>
