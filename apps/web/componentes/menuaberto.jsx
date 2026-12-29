// Lista suspensa do menu, adaptada do dropdown do TailGrids. Baixada só quando alguém abre um menu.
import React from 'react'
import {Menu,MenuItem,Popover} from 'react-aria-components'
export default function MenuAberto({gatilho,fechar,itens,rotulo,foco}){
  return <Popover triggerRef={gatilho} isOpen onOpenChange={v=>{if(!v)fechar()}} placement="bottom end" offset={6} className="z-50 min-w-48 max-w-[min(22rem,92vw)] overflow-auto rounded-xl border border-solid border-input bg-popover p-1 text-title shadow-lg">
    <Menu aria-label={rotulo} autoFocus={foco} onClose={fechar} className="outline-none">{itens.map(x=><MenuItem key={x.nome} id={x.nome} textValue={x.nome} isDisabled={!!x.motivo} href={x.para} onAction={()=>{fechar();x.fazer?.()}} data-perigo={x.perigo||undefined}
      className="flex min-h-11 cursor-pointer flex-col justify-center rounded-md px-3 py-2 text-base text-title no-underline outline-none data-disabled:cursor-default data-disabled:text-muted-foreground data-focused:bg-secondary data-focused:text-secondary-foreground data-focused:inset-ring-2 data-focused:inset-ring-primary data-perigo:text-destructive"><span>{x.nome}</span>{x.motivo&&<small className="text-sm">{x.motivo}</small>}</MenuItem>)}</Menu></Popover>
}
