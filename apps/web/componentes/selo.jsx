// Selo curto. Adaptado do badge do TailGrids: a cor nunca é o único sinal, e o texto quebra entre palavras quando não cabe.
import React from 'react'
import {cva} from 'class-variance-authority'
import {cn} from './cn.js'
export const selo=cva('inline-flex max-w-full items-center gap-1.5 rounded-full border border-solid px-2.5 py-0.5 text-sm font-medium [&>svg]:size-3.5 [&>svg]:shrink-0',{
  variants:{tom:{neutro:'border-border bg-muted text-title',certo:'border-success bg-success-soft text-title',aviso:'border-warning bg-warning-soft text-title',erro:'border-destructive bg-destructive-soft text-title',destaque:'border-primary bg-primary-soft text-title',tracejado:'border-dashed border-input bg-transparent text-title'}},
  defaultVariants:{tom:'neutro'}
})
const TOM={Ativo:'certo',Ativa:'certo',Aprovado:'certo',Finalizada:'certo',Feito:'certo',Publicado:'certo',Entregue:'certo',Concluída:'certo',Inativo:'tracejado',Suspenso:'tracejado',Pausada:'tracejado',Cancelada:'tracejado','Substituído':'tracejado','Falta algo antes':'tracejado',
  Bloqueada:'erro',Reprovado:'erro',Falhou:'erro',Recusada:'erro','Sem saldo':'erro',Vencida:'erro','Não verificada':'aviso','Limite atingido':'aviso','Fora do ar':'aviso',Revogada:'tracejado','Fora de uso':'tracejado','Em andamento':'destaque','Com dúvida':'aviso','Aguardando aprovação':'aviso','Aguardando decisão':'aviso','Em revisão':'aviso','Ajustes pedidos':'aviso',Devolvida:'aviso'}
export const Etiqueta=({situacao,tom,className,...p})=><span data-slot="selo" data-situacao={situacao} className={cn(selo({tom:tom||TOM[situacao]}),'selo',className)} {...p}/>
