export type Muda = {
  id: string
  nome: string
  quantidade: number
  situacao: 'Disponível' | 'Reservada'
}
export type NovaMuda = Omit<Muda, 'id'>

export type Servico = {
  listar: () => Promise<Muda[]>
  salvar: (nova: NovaMuda) => Promise<Muda>
}
