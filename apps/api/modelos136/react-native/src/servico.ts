import type {Muda, Servico} from './tipos'

export const EXEMPLOS: Muda[] = [
  {id: 'm1', nome: 'Ipê-amarelo', quantidade: 40, situacao: 'Disponível'},
  {id: 'm2', nome: 'Jabuticabeira', quantidade: 12, situacao: 'Reservada'},
  {id: 'm3', nome: 'Pitangueira', quantidade: 25, situacao: 'Disponível'},
]

// Guarda na memória. Para usar uma API, mantenha o mesmo contrato e confira a resposta antes de devolver.
export function servicoEmMemoria(inicio: Muda[] = EXEMPLOS): Servico {
  let itens = [...inicio]
  return {
    listar: async () => [...itens],
    salvar: async (nova) => {
      const muda = {...nova, id: `m${itens.length + 1}`}
      itens = [...itens, muda]
      return muda
    },
  }
}
