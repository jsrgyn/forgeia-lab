import {screen} from './tela-ciclo.mjs'
await screen(25,'Execução durável',async p=>{
 await p.getByText(/Novas tarefas usam fila/).waitFor()
 await p.getByText(/durável · concluído/).waitFor()
},'Davi')
