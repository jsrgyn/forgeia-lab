// Botão, campo, escolha e texto longo. Adaptados do TailGrids (MIT, ver LICENCA.md) sobre os controles do próprio navegador:
// envio de formulário, validação, teclado e leitor de tela continuam os nativos.
import React from 'react'
import {cva} from 'class-variance-authority'
import {cn} from './cn.js'

export const botao=cva('inline-flex max-w-full cursor-pointer items-center justify-center gap-2 rounded-lg border border-solid text-center font-semibold no-underline disabled:cursor-default disabled:opacity-55 aria-disabled:cursor-default aria-disabled:opacity-55 [&_svg]:shrink-0',{
  variants:{
    tipo:{
      comum:'border-input bg-card text-title shadow-xs hover:not-disabled:bg-secondary hover:not-disabled:text-secondary-foreground aria-pressed:border-primary aria-pressed:bg-secondary aria-pressed:text-secondary-foreground aria-pressed:inset-ring-1 aria-pressed:inset-ring-primary',
      principal:'border-primary bg-primary text-primary-foreground shadow-xs hover:not-disabled:bg-primary-hover hover:not-disabled:border-primary-hover',
      perigo:'border-destructive bg-destructive text-destructive-foreground shadow-xs hover:not-disabled:bg-destructive-hover',
      discreto:'border-transparent bg-transparent text-foreground hover:not-disabled:bg-secondary hover:not-disabled:text-secondary-foreground',
      ligacao:'justify-start rounded-sm border-0 bg-transparent p-0 text-left text-link underline underline-offset-4 hover:not-disabled:decoration-2'
    },
    tamanho:{normal:'min-h-11 px-4 py-2 text-base',curto:'min-h-9 px-3 py-1 text-sm',icone:'size-11 p-0'}
  },
  compoundVariants:[{tipo:'ligacao',className:'min-h-7 px-0 py-1'}],
  defaultVariants:{tipo:'comum',tamanho:'normal'}
})
// A classe que a tela já usa escolhe o tipo: principal, perigo e ligacao (ou link).
const tipoDe=c=>{const n=(c||'').split(/\s+/);return n.includes('perigo')?'perigo':n.includes('principal')?'principal':n.includes('ligacao')||n.includes('link')?'ligacao':'comum'}
// Sem `type` nem clique próprio, o botão envia o formulário: é a ação principal dele.
export function Botao({className,tipo,tamanho,...p}){
  const dito=tipoDe(className)
  return <button data-slot="botao" className={cn(botao({tipo:tipo||(dito==='comum'&&!p.type&&!p.onClick?'principal':dito),tamanho}),className)} {...p}/>
}

const caixa='w-full min-w-0 rounded-lg border border-solid border-input bg-field text-base text-title placeholder:text-muted-foreground placeholder:opacity-100 hover:not-disabled:border-title aria-invalid:border-2 aria-invalid:border-destructive disabled:cursor-not-allowed disabled:opacity-55'
export const campo=cn(caixa,'min-h-11 px-3 py-2 [&[readonly]]:bg-muted')
const arquivo='w-full max-w-full min-w-0 cursor-pointer rounded-lg border border-dashed border-input bg-field p-2 text-sm text-foreground file:mr-3 file:min-h-8 file:cursor-pointer file:rounded-md file:border file:border-solid file:border-input file:bg-card file:px-3 file:font-semibold file:text-title aria-invalid:border-2 aria-invalid:border-destructive disabled:cursor-not-allowed disabled:opacity-55'
// Marca de verdade, com desenho próprio. Em alto contraste do sistema, volta o desenho do navegador.
const marca='m-0 size-6 min-h-0 shrink-0 cursor-pointer appearance-none border border-solid border-input bg-field p-0 hover:not-disabled:border-primary checked:border-primary checked:bg-primary aria-invalid:border-2 aria-invalid:border-destructive disabled:cursor-not-allowed disabled:opacity-55 forced-colors:appearance-auto'
export function Caixa({className,type='text',...p}){
  if(type==='hidden')return <input type="hidden" {...p}/>
  const jeito=type==='checkbox'?marca+' marca-certa rounded-md':type==='radio'?marca+' marca-uma rounded-full':type==='file'?arquivo:type==='range'?'w-full accent-primary':campo
  return <input data-slot="caixa" type={type} className={cn(jeito,className)} {...p}/>
}
export function AreaTexto({className,...p}){return <textarea data-slot="caixa" className={cn(caixa,'block min-h-28 resize-y px-3 py-2',className)} {...p}/>}
export function Selecao({className,...p}){return <select data-slot="escolha" className={cn(campo,'seta cursor-pointer appearance-none truncate pr-9 forced-colors:appearance-auto',className)} {...p}/>}
