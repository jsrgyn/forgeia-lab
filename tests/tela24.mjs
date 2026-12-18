import {screen} from './tela-ciclo.mjs'
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
await screen(24,'Estrutura',async(p,click)=>{
 await click('Operação')
 const events=p.locator('[data-seq]')
 await events.first().waitFor()
 const initial=Number(execFileSync('python3',['-B','-c',`import sys;sys.path.insert(0,'tests');from ciclo import Client;print(Client('Ana').post('live/Aurora',{})['stats']['total'])`]))
 await events.nth(initial-1).waitFor()
 await click('Desconectar')
 const n=await events.count()
 assert.equal(n,initial)
 execFileSync('python3',['-B','tests/ciclo24.py'])
 await click('Reconectar')
 await events.nth(n).waitFor()
 const ids=await events.evaluateAll(es=>es.map(x=>x.dataset.seq))
 assert.equal(ids.length,n+1)
 assert.equal(new Set(ids).size,ids.length)
 assert(!(await p.getByText('Exportar eventos exibidos').getAttribute('href')).includes('MARCADOR_SINTETICO_24'))
 await p.getByLabel('Setor observado').selectOption('Administração')
 await events.first().waitFor()
})
